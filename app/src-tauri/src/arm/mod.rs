//! Verbindung zum echten Arm. Stand: Achstest J1 mit Arduino Uno und GRBL 1.1 (docs/grbl-j1.md).
//! Hier stehen nur Anschluss, Faden und Tauri-Befehle; gefahren wird in `kern.rs`.

mod kern;
mod simgrbl;

use std::fs::File;
use std::io::{self, Read, Write};
use std::sync::atomic::Ordering;
use std::sync::mpsc::{channel, Sender};
use std::sync::{Arc, Mutex};
use std::time::{Duration, Instant, SystemTime, UNIX_EPOCH};

use serde::Serialize;
use serialport::{SerialPort, SerialPortType};
use tauri::{AppHandle, Emitter, Manager, State};

use kern::{ArmStatus, Befehl, Kern, Leitung, Meldung};
use simgrbl::SimGrbl;

const SIMULATION: &str = "simulation";

#[derive(Default)]
pub struct Arm {
    sender: Mutex<Option<Sender<Befehl>>>,
    status: Arc<Mutex<Option<ArmStatus>>>,
}

#[derive(Serialize)]
pub struct Anschluss {
    pub port: String,
    pub titel: String,
    /// Hersteller-Kennung passt zu einem Arduino oder seinem USB-Wandler
    pub arduino: bool,
}

struct Seriell {
    port: Box<dyn SerialPort>,
    start: Instant,
}

impl Leitung for Seriell {
    fn schreibe(&mut self, daten: &[u8]) -> io::Result<()> {
        self.port.write_all(daten)
    }
    fn lies(&mut self) -> io::Result<Vec<u8>> {
        let mut b = [0u8; 512];
        match self.port.read(&mut b) {
            Ok(n) => Ok(b[..n].to_vec()),
            Err(e) if matches!(e.kind(), io::ErrorKind::TimedOut | io::ErrorKind::Interrupted) => Ok(vec![]),
            Err(e) => Err(e),
        }
    }
    fn jetzt(&self) -> u64 {
        self.start.elapsed().as_millis() as u64
    }
}

/// Simulierter Arduino in Echtzeit; die Nabe steht beim Start etwas neben der Mitte.
struct SimLeitung {
    sim: SimGrbl,
    start: Instant,
    zuletzt: Instant,
}

impl Leitung for SimLeitung {
    fn schreibe(&mut self, daten: &[u8]) -> io::Result<()> {
        self.sim.empfange(daten);
        Ok(())
    }
    fn lies(&mut self) -> io::Result<Vec<u8>> {
        std::thread::sleep(Duration::from_millis(5));
        let mut dt = self.zuletzt.elapsed().as_secs_f64();
        self.zuletzt = Instant::now();
        while dt > 0.0 {
            self.sim.schritt(dt.min(0.001));
            dt -= 0.001;
        }
        Ok(self.sim.hole())
    }
    fn jetzt(&self) -> u64 {
        self.start.elapsed().as_millis() as u64
    }
}

fn oeffne(port: &str) -> Result<Seriell, String> {
    let port = serialport::new(port, 115_200)
        .timeout(Duration::from_millis(5))
        .dtr_on_open(true) // startet den Uno neu, damit der Zustand bekannt ist
        .open()
        .map_err(|e| match e.kind() {
            serialport::ErrorKind::NoDevice | serialport::ErrorKind::Io(io::ErrorKind::PermissionDenied) => format!(
                "{port} lässt sich nicht öffnen ({e}). Steckt das USB-Kabel, und sind Arduino-IDE und J1-Testseite geschlossen?"
            ),
            _ => format!("{port} lässt sich nicht öffnen: {e}"),
        })?;
    Ok(Seriell { port, start: Instant::now() })
}

#[tauri::command(async)]
pub fn arm_ports() -> Vec<Anschluss> {
    let mut l: Vec<Anschluss> = serialport::available_ports()
        .unwrap_or_default()
        .into_iter()
        .filter_map(|p| match p.port_type {
            SerialPortType::UsbPort(u) => Some(Anschluss {
                arduino: matches!(u.vid, 0x2341 | 0x2A03 | 0x1A86 | 0x0403 | 0x10C4),
                titel: format!("{} ({})", u.product.unwrap_or_else(|| "USB-Gerät".into()).replace(&format!(" ({})", p.port_name), ""), p.port_name),
                port: p.port_name,
            }),
            _ => None,
        })
        .collect();
    l.sort_by_key(|a| !a.arduino);
    l
}

#[tauri::command]
pub fn arm_status(arm: State<Arm>) -> ArmStatus {
    arm.status.lock().unwrap().clone().unwrap_or_else(ArmStatus::getrennt)
}

#[tauri::command]
pub fn arm_befehl(arm: State<Arm>, befehl: Befehl) {
    if let Some(s) = arm.sender.lock().unwrap().as_ref() {
        let _ = s.send(befehl);
    }
}

/// Protokoll jeder Sitzung im Benutzerordner der App (Planung 12.3)
fn protokolldatei(app: &AppHandle) -> Option<File> {
    let ordner = app.path().app_log_dir().ok()?;
    std::fs::create_dir_all(&ordner).ok()?;
    let t = SystemTime::now().duration_since(UNIX_EPOCH).ok()?.as_secs();
    File::create(ordner.join(format!("arm_{t}.log"))).ok()
}

#[tauri::command(async)]
pub fn arm_verbinden(app: AppHandle, arm: State<Arm>, port: String) -> Result<(), String> {
    let mut platz = arm.sender.lock().unwrap();
    if platz.is_some() {
        return Err("Es ist schon ein Arm verbunden.".into());
    }
    let (tx, rx) = channel();
    let start = Instant::now();
    let datei = Mutex::new(protokolldatei(&app));
    let protokoll = {
        let app = app.clone();
        Box::new(move |z: &str| {
            if let Some(d) = datei.lock().unwrap().as_mut() {
                let _ = writeln!(d, "{:9.3}  {z}", start.elapsed().as_secs_f64());
            }
            let _ = app.emit("arm-protokoll", z);
        })
    };
    let melde = {
        let (app, status) = (app.clone(), arm.status.clone());
        Box::new(move |s: &ArmStatus| {
            *status.lock().unwrap() = Some(s.clone());
            let _ = app.emit("arm-status", s);
        })
    };
    if port == SIMULATION {
        let jetzt = Instant::now();
        let leitung = SimLeitung { sim: SimGrbl::neu(-20.0), start: jetzt, zuletzt: jetzt };
        let mut kern = Kern::neu(leitung, rx, true, "Simulation".into(), melde, protokoll);
        starte(&app, move || kern.laufe());
    } else {
        let leitung = oeffne(&port)?;
        let mut kern = Kern::neu(leitung, rx, false, port, melde, protokoll);
        // Die KI darf ab jetzt nur lesen (Planung 12.5.1)
        app.state::<crate::mcp::Kern>().arm_verbunden.store(true, Ordering::SeqCst);
        starte(&app, move || kern.laufe());
    }
    *platz = Some(tx);
    Ok(())
}

/// Das Fenster wird geschlossen: J1 bremsen und den Anschluss freigeben. Bleibt danach etwas hängen
/// (am 22.12.2026 mit echtem Arduino passiert, COM-Port blieb belegt), beendet Windows den Prozess nach 5 s.
pub fn fenster_zu(app: &AppHandle) {
    if let Some(s) = app.state::<Arm>().sender.lock().unwrap().as_ref() {
        let _ = s.send(Befehl::Trennen);
    }
    std::thread::spawn(|| {
        std::thread::sleep(Duration::from_secs(5));
        let mut c = std::process::Command::new("taskkill");
        #[cfg(windows)]
        std::os::windows::process::CommandExt::creation_flags(&mut c, 0x0800_0000); // ohne Konsolenfenster
        let _ = c.args(["/F", "/PID", &std::process::id().to_string()]).status();
    });
}

/// Vor dem Beenden warten, bis der Faden des Arms fertig ist (höchstens 3 s)
pub fn warte_auf_ende(app: &AppHandle) {
    let start = Instant::now();
    while start.elapsed() < Duration::from_secs(3) {
        // try_lock: hält der Faden das Schloss gerade, einfach nochmals schauen
        if app.state::<Arm>().sender.try_lock().is_ok_and(|s| s.is_none()) {
            return;
        }
        std::thread::sleep(Duration::from_millis(20));
    }
}

fn starte(app: &AppHandle, laufe: impl FnOnce() -> Option<Meldung> + Send + 'static) {
    let app = app.clone();
    std::thread::spawn(move || {
        let meldung = laufe(); // gibt beim Ende auch die Leitung frei
        let arm = app.state::<Arm>();
        let s = ArmStatus { meldung, ..ArmStatus::getrennt() };
        *arm.status.lock().unwrap() = Some(s.clone());
        *arm.sender.lock().unwrap() = None;
        app.state::<crate::mcp::Kern>().arm_verbunden.store(false, Ordering::SeqCst);
        let _ = app.emit("arm-status", s);
    });
}
