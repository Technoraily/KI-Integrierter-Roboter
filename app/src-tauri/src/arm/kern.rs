//! Fahrkern für den Achstest J1 (GRBL 1.1 auf Arduino Uno, docs/grbl-j1.md, Planung 7.3 und 12).
//!
//! Läuft in einem eigenen Faden und hängt nicht an der Oberfläche:
//! - Jede Fahrt geht in kurzen Stücken hinaus. Fällt die App oder das USB-Kabel aus, läuft nur der
//!   kleine Vorrat aus (bei 6 °/s höchstens etwa 2,7°, an J1 in 300 mm Abstand etwa 14 mm).
//! - Halten zum Fahren braucht alle 150 ms ein Lebenszeichen, alle übrigen Fahrten jede Sekunde.
//! - Die Grenzen rechnet dieser Kern; GRBL selbst begrenzt hier nichts ($20 = 0).
//!
//! `pumpe` ist die einzige Stelle, die liest, Befehle annimmt und überwacht. Alle Abläufe (Fahrt,
//! Referenz, Prüfung) sind gewöhnliche Funktionen, die über `pumpe` warten und mit `?` abbrechen.

use std::collections::BTreeMap;
use std::io;
use std::sync::mpsc::{Receiver, TryRecvError};

use serde::{Deserialize, Serialize};

// Werte aus docs/grbl-j1.md und software/j1_einfach.html (am Gerät erprobt), J1 steckt im Steckplatz Z
const ACHSE: char = 'Z';
const ACHSE_INDEX: usize = 2;
const ACHSE_MASKE: i64 = 4;
pub const BESCHLEUNIGUNG: f64 = 20.0;
/// Schritte pro Grad: 200 Vollschritte × 8 Mikroschritte × 20 / 360. Mit 1/16 drehte J1 am Gerät doppelt so weit
/// (Anschläge bei angezeigten +91° und −90° statt ±173°). Steht der Treiber doch auf 1/16, fährt J1 nur halb so weit.
pub const SCHRITTE_PRO_GRAD: f64 = 88.889;
const EINSTELLUNGEN: [(u32, f64); 9] = [
    (102, SCHRITTE_PRO_GRAD), (112, 1200.0), (122, BESCHLEUNIGUNG), (132, 340.0),
    (1, 255.0), (10, 1.0), (20, 0.0), (21, 0.0), (22, 0.0),
];
/// Flanke des Halbmonds neben der Mitte. Am Gerät bestimmt (22.12.2026): Mit gerechneten 8,5° lagen die
/// Anschläge bei +178° und −168°, die Mitte also 5° daneben.
const FLANKE: f64 = 3.5;
/// 5° vor dem festen Anschlag (gemessen ±173°), Wunsch des Nutzers 22.12.2026
pub const GRENZE_REF: f64 = 168.0;
/// Auf den letzten Grad vor der Grenze wird J1 stetig langsamer, bis auf V_GRENZE
const BREMSZONE: f64 = 15.0;
const V_GRENZE: f64 = 2.0;
/// Ab dieser Abweichung wird die Stellung beim Überfahren der Flanke korrigiert (darunter: Schaltspiel, Messtakt)
const KORREKTUR_AB: f64 = 3.0;
/// Mehr darf die Stellung gegenüber der letzten Referenzfahrt nicht abweichen, sonst hält J1 an
const KORREKTUR_MAX: f64 = 10.0;
/// Hier wird der Schalter beim Zurückfahren wieder frei (gerechnet)
const FLANKE_FREI: f64 = 2.6;
pub const GRENZE_ROH: f64 = 10.0;
pub const TEMPO_REF: f64 = 12.0;
pub const TEMPO_ROH: f64 = 3.0;

const V_GROB: f64 = 6.0;
const V_MITTEL: f64 = 1.0;
const V_FEIN: f64 = 0.5;
/// So weit vor der Flanke beginnt das genaue Anfahren
const VOR: f64 = 2.5;
/// Suchweg, solange die Seite des Halbmonds unbekannt ist (Start nahe der Mitte)
const SUCHE_NAH: f64 = 40.0;

/// Programm: Länge eines Fahrstücks und Anlauf nach einer Pause in s
const TAKT: f64 = 0.1;
const ANLAUF: f64 = 1.0;
/// Weiter darf J1 dem Zeitplan nicht hinterherfahren (Grad)
const FOLGE_MAX: f64 = 6.0;
/// kleinere Wege als etwa ein Mikroschritt gelten als Stillstand
const RUHE: f64 = 0.01;

const STATUS_MS: u64 = 40;
const HALTEN_MS: u64 = 150;
const LEBT_MS: u64 = 1000;
const STUMM_MS: u64 = 1500;
const ANTWORT_MS: u64 = 4000;

/// Verbindung zum Arduino. `lies` wartet höchstens einige Millisekunden.
pub trait Leitung {
    fn schreibe(&mut self, daten: &[u8]) -> io::Result<()>;
    fn lies(&mut self) -> io::Result<Vec<u8>>;
    fn jetzt(&self) -> u64;
}

#[derive(Clone, Debug, Deserialize)]
#[serde(tag = "art", rename_all = "snake_case")]
pub enum Befehl {
    /// Oberfläche lebt; `halten` = eine Fahrtaste ist gerade gedrückt
    Lebt { halten: bool },
    Halten { richtung: f64, tempo: f64 },
    FahreUm { grad: f64, tempo: f64 },
    FahreZu { winkel: f64, tempo: f64 },
    Halt,
    NotHalt,
    Quittieren,
    Referenz,
    Pruefung { grad: f64, runden: u32, tempo: f64 },
    Umkehren,
    HierNull,
    Stift { stift: char },
    /// Anschlagschutz ein- oder ausschalten (aus = der Nutzer fährt auf eigene Verantwortung)
    Schutz { an: bool },
    /// Programm abfahren: Stützstellen (Zeit in s, Winkel in °), dazwischen gerade. `messen` = danach die Flanke prüfen
    Programm { punkte: Vec<(f64, f64)>, messen: bool },
    /// nach einer Pause (= `Halt` während des Programms)
    Weiter,
    Abbruch,
    Trennen,
}

#[derive(Clone, Debug, PartialEq, Serialize)]
pub struct Meldung {
    pub art: &'static str,
    pub was: String,
    pub tun: String,
}

#[derive(Clone, Debug, PartialEq, Serialize)]
pub struct Pruefstand {
    pub runde: u32,
    pub runden: u32,
    /// Abweichung der Flanke nach der Prüfung in Grad
    pub abweichung: Option<f64>,
}

/// Stand eines Programms am Arm
#[derive(Clone, Debug, PartialEq, Serialize)]
pub struct Lauf {
    /// anfahrt, laeuft, pause, messen, fertig oder abgebrochen
    pub phase: &'static str,
    pub zeit: f64,
    pub dauer: f64,
    /// grösster Abstand zwischen Zeitplan und gemeldeter Stellung in Grad
    pub folge_max: f64,
    /// Abweichung der Flanke nach dem Programm in Grad
    pub abweichung: Option<f64>,
}

#[derive(Clone, Debug, Serialize)]
pub struct ArmStatus {
    /// getrennt, verbindet, bereit, stumm oder nothalt
    pub phase: &'static str,
    pub simulation: bool,
    pub port: String,
    /// halten, fahren, referenz, pruefung, programm oder null
    pub taetigkeit: Option<&'static str>,
    pub winkel: Option<f64>,
    pub referenziert: bool,
    pub schutz: bool,
    pub grenze: f64,
    pub tempo_max: f64,
    pub schalter: bool,
    pub stift: char,
    pub umgekehrt: bool,
    /// Seite des Halbmonds in Fahrtrichtung: +1, −1 oder 0 = noch unbekannt
    pub halbmond: i8,
    pub meldung: Option<Meldung>,
    pub pruefung: Option<Pruefstand>,
    pub lauf: Option<Lauf>,
}

impl ArmStatus {
    pub fn getrennt() -> Self {
        ArmStatus {
            phase: "getrennt", simulation: false, port: String::new(), taetigkeit: None, winkel: None,
            referenziert: false, schutz: true, grenze: GRENZE_ROH, tempo_max: TEMPO_ROH, schalter: false, stift: 'X',
            umgekehrt: false, halbmond: 0, meldung: None, pruefung: None, lauf: None,
        }
    }
}

/// Warum ein Ablauf endet.
#[derive(Debug)]
enum Stopp {
    /// sanft bremsen, die Stellung bleibt gültig
    Halt(Option<Meldung>),
    NotHalt,
    Neustart,
    Stumm,
    Trennen,
    Leitung(String),
}

type Erg<T> = Result<T, Stopp>;

fn meldung(art: &'static str, was: impl Into<String>, tun: impl Into<String>) -> Meldung {
    Meldung { art, was: was.into(), tun: tun.into() }
}
fn fehler(was: impl Into<String>, tun: impl Into<String>) -> Stopp {
    Stopp::Halt(Some(meldung("fehler", was, tun)))
}
fn zahl(w: f64, stellen: usize) -> String {
    format!("{w:.stellen$}").replace('.', ",").replace('-', "−")
}

/// Winkel des Zeitplans zur Zeit t, gerade zwischen den Stützstellen
fn winkel_bei(p: &[(f64, f64)], t: f64) -> f64 {
    let i = p.partition_point(|x| x.0 <= t);
    if i == 0 { return p[0].1 }
    if i == p.len() { return p[i - 1].1 }
    let (a, b) = (p[i - 1], p[i]);
    a.1 + (b.1 - a.1) * (t - a.0) / (b.0 - a.0)
}

/// Inhalt des Startblocks $N0 (gleich wie in software/j1_einfach.html): ein harmloses Warten,
/// dessen Millisekunden Halbmond-Seite, Drehrichtung und Schalter-Stift tragen.
fn codiere(halbmond: i8, umgekehrt: bool, stift: char) -> String {
    let h = match halbmond { 0 => 0, 1 => 1, _ => 2 };
    let s = match stift { 'X' => 0, 'Y' => 1, _ => 2 };
    format!("G4P{:.3}", (1 + h + 3 * umgekehrt as i32 + 6 * s) as f64 / 1000.0)
}
fn decodiere(s: &str) -> Option<(i8, bool, char)> {
    let c = (s.strip_prefix("G4P")?.parse::<f64>().ok()? * 1000.0).round() as i64 - 1;
    if !(0..=17).contains(&c) {
        return None;
    }
    Some(([0, 1, -1][(c % 3) as usize], (c / 3) % 2 == 1, ['X', 'Y', 'Z'][(c / 6) as usize]))
}

pub struct Kern<L: Leitung> {
    pub leitung: L,
    befehle: Receiver<Befehl>,
    melde: Box<dyn Fn(&ArmStatus) + Send>,
    protokoll: Box<dyn Fn(&str) + Send>,
    pub status: ArmStatus,
    puffer: Vec<u8>,
    einstellungen: BTreeMap<u32, f64>,
    // aus GRBL
    mpos: f64,
    zustand: String,
    status_nr: u64,
    status_zeit: u64,
    gefragt: u64,
    /// gesendete Zeilen ohne Antwort
    offen: u32,
    fehlercode: Option<String>,
    /// während GRBL ins EEPROM schreibt, können Zeichen verloren gehen: dann keine Statusfrage
    ruhig: bool,
    /// MPos der Mitte
    null: f64,
    /// Mitte bei der letzten Referenzfahrt
    null_ref: f64,
    // Lebenszeichen
    faehrt: bool,
    lebt: u64,
    gehalten: u64,
    /// prüfen, ob der Schalter zum Winkel passt (nicht während der Referenzfahrt)
    wache: bool,
    /// Fahrbefehle, die ausserhalb eines Ablaufs eintreffen
    auftrag: Option<Befehl>,
}

impl<L: Leitung> Kern<L> {
    pub fn neu(
        leitung: L,
        befehle: Receiver<Befehl>,
        simulation: bool,
        port: String,
        melde: Box<dyn Fn(&ArmStatus) + Send>,
        protokoll: Box<dyn Fn(&str) + Send>,
    ) -> Self {
        let status = ArmStatus { phase: "verbindet", simulation, port, ..ArmStatus::getrennt() };
        Kern {
            leitung, befehle, melde, protokoll, status, puffer: vec![], einstellungen: BTreeMap::new(),
            mpos: 0.0, zustand: String::new(), status_nr: 0, status_zeit: 0, gefragt: 0, offen: 0,
            fehlercode: None, ruhig: true, null: 0.0, null_ref: 0.0, faehrt: false, lebt: 0, gehalten: 0, wache: false, auftrag: None,
        }
    }

    // ---------- Hauptablauf ----------

    /// Läuft bis zum Trennen oder bis die Leitung ausfällt. Gibt die letzte Meldung zurück.
    pub fn laufe(&mut self) -> Option<Meldung> {
        let mut grund = Stopp::Neustart;
        let mut erster = true;
        loop {
            grund = match grund {
                Stopp::Neustart => {
                    let e = if erster { self.warte_auf_grbl().and_then(|_| self.einrichten()) } else { self.einrichten() };
                    let war_erster = std::mem::replace(&mut erster, false);
                    match e {
                        Ok(()) => {
                            if !war_erster {
                                self.sage(meldung("warnung", "Der Arduino wurde neu gestartet. Die Stellung ist unbekannt.", "Neu referenzieren."));
                            }
                            self.betrieb()
                        }
                        // beim Einrichten ist jeder Fehler endgültig: nicht mit halben Einstellungen fahren
                        Err(Stopp::Halt(m)) => return m,
                        Err(Stopp::Stumm) => {
                            return Some(meldung("fehler", "Am gewählten Anschluss antwortet kein GRBL 1.1.",
                                "Not-Aus entriegeln, Anschluss prüfen und nochmals verbinden."));
                        }
                        Err(x) => x,
                    }
                }
                Stopp::NotHalt => self.not_halt(),
                Stopp::Stumm => self.stumm(),
                Stopp::Halt(m) => match self.bremse() {
                    Ok(()) => {
                        if let Some(m) = m { self.sage(m) }
                        self.betrieb()
                    }
                    Err(x) => x,
                },
                Stopp::Trennen => {
                    let ok = self.bremse().is_ok();
                    (self.protokoll)(if ok { "Getrennt, J1 steht" } else { "Getrennt, ohne Bestätigung vom Arduino" });
                    return None;
                }
                Stopp::Leitung(e) => {
                    (self.protokoll)(&format!("Leitung: {e}"));
                    return Some(meldung("fehler", "Verbindung verloren. Die Stellung ist unbekannt.",
                        "USB-Kabel prüfen, neu verbinden und referenzieren."));
                }
            };
        }
    }

    fn betrieb(&mut self) -> Stopp {
        self.status.phase = "bereit";
        loop {
            self.faehrt = false;
            self.status.taetigkeit = None;
            self.status.pruefung = self.status.pruefung.take().filter(|p| p.abweichung.is_some());
            self.zeige();
            let b = loop {
                if let Some(b) = self.auftrag.take() { break b }
                if let Err(e) = self.pumpe() { return e }
                if self.zustand == "Alarm" { return Stopp::NotHalt }
            };
            if let Err(e) = self.fuehre_aus(b) { return e }
        }
    }

    fn fuehre_aus(&mut self, b: Befehl) -> Erg<()> {
        self.status.meldung = None;
        self.wache = false;
        let lage = |k: &Self| format!("{:.2}° ({}, Schalter {})", k.mpos - k.null,
            if k.status.referenziert { "referenziert" } else { "ohne Referenz" }, if k.status.schalter { "gedrückt" } else { "frei" });
        let was = match &b {
            Befehl::Programm { punkte, messen } => format!("Programm ({} Stützstellen, {:.1} s, messen {messen})", punkte.len(), punkte.last().map_or(0.0, |p| p.0)),
            b => format!("{b:?}"),
        };
        if !matches!(b, Befehl::Schutz { .. }) { self.status.lauf = None }
        (self.protokoll)(&format!("{was} ab {}", lage(self)));
        let e = self.fuehre_aus_ohne_protokoll(b);
        (self.protokoll)(&format!("bei {}{}", lage(self), if e.is_err() { ", abgebrochen" } else { "" }));
        e
    }

    fn fuehre_aus_ohne_protokoll(&mut self, b: Befehl) -> Erg<()> {
        self.faehrt = true;
        // Der Befehl selbst zählt als Lebenszeichen
        self.lebt = self.leitung.jetzt();
        self.gehalten = self.lebt;
        match b {
            Befehl::Halten { richtung, tempo } => {
                self.taetig("halten");
                let ende = self.null + richtung.signum() * self.grenze();
                self.fahre_begrenzt(ende, tempo, true)
            }
            Befehl::FahreUm { grad, tempo } => {
                self.taetig("fahren");
                self.fahre_begrenzt(self.mpos + grad, tempo, false)
            }
            Befehl::FahreZu { winkel, tempo } => {
                self.taetig("fahren");
                let null = self.null;
                self.fahre_begrenzt(null + winkel, tempo, false)?;
                if self.status.referenziert && self.null != null {
                    // unterwegs an der Flanke korrigiert: den Rest zum richtigen Winkel fahren
                    let m = self.status.meldung.clone();
                    self.fahre_begrenzt(self.null + winkel, tempo, false)?;
                    if self.status.meldung.is_none() { self.status.meldung = m }
                }
                Ok(())
            }
            Befehl::Referenz => self.referenz(),
            Befehl::Pruefung { grad, runden, tempo } => self.pruefung(grad, runden, tempo),
            Befehl::Umkehren => {
                self.status.umgekehrt = !self.status.umgekehrt;
                self.status.halbmond = -self.status.halbmond;
                self.schreibe_richtung()?;
                self.merke()?;
                self.stellung_unbekannt();
                self.sage(meldung("hinweis", "Drehrichtung umgekehrt.", "Mit 1° nochmals prüfen, dann neu referenzieren."));
                Ok(())
            }
            Befehl::HierNull => {
                self.stellung_unbekannt();
                Ok(())
            }
            Befehl::Stift { stift } if "XYZ".contains(stift) => {
                self.status.stift = stift;
                self.stellung_unbekannt();
                self.merke()
            }
            Befehl::Programm { punkte, messen } => {
                let e = self.programm(&punkte, messen);
                if let Some(l) = &mut self.status.lauf {
                    if l.phase != "fertig" { l.phase = "abgebrochen" }
                }
                e
            }
            Befehl::Schutz { an } => {
                self.status.schutz = an;
                self.status.grenze = self.grenze();
                Ok(())
            }
            _ => Ok(()),
        }
    }

    fn taetig(&mut self, t: &'static str) {
        self.status.taetigkeit = Some(t);
        self.zeige();
    }

    fn grenze(&self) -> f64 {
        match (self.status.schutz, self.status.referenziert) {
            (true, true) => GRENZE_REF,
            (true, false) => GRENZE_ROH,
            // hinter dem mechanischen Anschlag: Er allein begrenzt den Weg
            (false, true) => 180.0,
            (false, false) => 360.0,
        }
    }

    /// Mitte = jetzige Stellung, kleiner Bereich, bis zur nächsten Referenzfahrt.
    fn stellung_unbekannt(&mut self) {
        self.null = self.mpos;
        self.setze_referenz(false);
    }

    fn setze_referenz(&mut self, r: bool) {
        self.status.referenziert = r;
        self.status.grenze = self.grenze();
        self.status.tempo_max = if r { TEMPO_REF } else { TEMPO_ROH };
        self.status.winkel = Some(self.mpos - self.null);
    }

    // ---------- Verbinden ----------

    fn warte_auf_grbl(&mut self) -> Erg<()> {
        let start = self.leitung.jetzt();
        let mut geweckt = false;
        loop {
            match self.pumpe() {
                Err(Stopp::Neustart) => return Ok(()),
                Err(e) => return Err(e),
                Ok(()) => {}
            }
            let t = self.leitung.jetzt() - start;
            if t > 3000 && !geweckt {
                geweckt = true;
                self.roh(&[0x18])?;
            }
            if t > 6000 {
                return Err(Stopp::Stumm);
            }
        }
    }

    /// Liest alle Einstellungen und schreibt nur, was abweicht (schont das EEPROM).
    fn einrichten(&mut self) -> Erg<()> {
        self.status.phase = "verbindet";
        self.faehrt = false;
        self.zeige();
        self.einstellungen.clear();
        self.sende("$N")?;
        self.sende("$$")?;
        for (k, soll) in EINSTELLUNGEN {
            let Some(ist) = self.einstellungen.get(&k).copied() else {
                return Err(fehler(format!("Der Arduino kennt die Einstellung ${k} nicht."), "Ist GRBL 1.1 aufgespielt?"));
            };
            if (ist - soll).abs() > 0.001 {
                self.sende(&format!("${k}={soll}"))?;
            }
        }
        self.schreibe_richtung()?;
        // Öffner: GRBL 1.1 kennt bei $5 nur ja oder nein
        if self.einstellungen.get(&5).copied().unwrap_or(0.0) == 0.0 {
            self.sende("$5=1")?;
        }
        self.ruhig = false;
        self.status_zeit = self.leitung.jetzt();
        self.warte_status(2)?;
        self.stellung_unbekannt();
        Ok(())
    }

    fn schreibe_richtung(&mut self) -> Erg<()> {
        let ist = self.einstellungen.get(&3).copied().unwrap_or(0.0) as i64;
        let soll = if self.status.umgekehrt { ist | ACHSE_MASKE } else { ist & !ACHSE_MASKE };
        if ist != soll {
            self.sende(&format!("$3={soll}"))?;
            self.einstellungen.insert(3, soll as f64);
        }
        Ok(())
    }

    fn merke(&mut self) -> Erg<()> {
        let c = codiere(self.status.halbmond, self.status.umgekehrt, self.status.stift);
        self.sende(&format!("$N0={c}"))
    }

    // ---------- Halten, Not-Halt, Ausfälle ----------

    /// Sanft bremsen und warten, bis GRBL steht. Die Stellung bleibt gültig.
    fn bremse(&mut self) -> Erg<()> {
        self.faehrt = false;
        self.roh(&[0x85])?;
        if self.ruhig {
            return Ok(()); // nach einem Not-Halt oder beim Verbinden fährt nichts
        }
        let start = self.leitung.jetzt();
        let mut nr = self.status_nr;
        let mut gesehen = nr;
        loop {
            match self.pumpe() {
                Ok(()) | Err(Stopp::Halt(_)) => {}
                Err(e) => return Err(e),
            }
            if self.leitung.jetzt() - start > 5000 {
                return Err(Stopp::NotHalt);
            }
            if self.status_nr == gesehen {
                continue;
            }
            gesehen = self.status_nr;
            if self.zustand == "Jog" || self.offen > 0 {
                // Ein Fahrstück im Empfangspuffer könnte nach dem Halt noch anlaufen: nochmals halten
                self.roh(&[0x85])?;
                nr = self.status_nr;
            } else if self.status_nr >= nr + 3 {
                self.fehlercode = None;
                self.auftrag = None;
                return Ok(());
            }
        }
    }

    /// Sofort stehen (Soft-Reset). Dabei können Schritte verloren gehen: Stellung unbekannt.
    fn not_halt(&mut self) -> Stopp {
        self.faehrt = false;
        if let Err(e) = self.roh(&[0x18]) {
            return e;
        }
        self.offen = 0;
        self.auftrag = None;
        self.status.phase = "nothalt";
        self.status.taetigkeit = None;
        self.status.pruefung = None;
        self.stellung_unbekannt();
        self.status.winkel = None;
        self.sage(meldung("fehler", "Not-Halt: J1 steht, die Stellung ist unbekannt.",
            "Bereich prüfen, dann «Quittieren» und neu referenzieren."));
        loop {
            match self.pumpe() {
                // der Soft-Reset meldet sich selbst mit der Startzeile
                Ok(()) | Err(Stopp::Halt(_)) | Err(Stopp::Neustart) | Err(Stopp::NotHalt) => {}
                Err(e) => return e,
            }
            if matches!(self.auftrag.take(), Some(Befehl::Quittieren)) {
                self.status.meldung = None;
                return match self.sende("$X").and_then(|_| self.einrichten()) {
                    Ok(()) => self.betrieb(),
                    Err(e) => e,
                };
            }
        }
    }

    /// Keine Antwort: meist ist der Not-Aus gedrückt (Block 2 hält den Arduino im Reset).
    fn stumm(&mut self) -> Stopp {
        self.faehrt = false;
        self.offen = 0;
        self.ruhig = false;
        self.status.phase = "stumm";
        self.status.taetigkeit = None;
        self.status.pruefung = None;
        self.stellung_unbekannt();
        self.status.winkel = None;
        self.sage(meldung("fehler", "Der Arduino antwortet nicht. Die Stellung ist unbekannt.",
            "Not-Aus entriegeln und das USB-Kabel prüfen. Die App verbindet sich danach selbst."));
        // Antwortet er wieder ohne Neustart, könnte noch etwas laufen: darum zuerst zurücksetzen
        let nr = self.status_nr;
        loop {
            self.auftrag = None;
            match self.pumpe() {
                Ok(()) | Err(Stopp::Halt(_)) | Err(Stopp::Stumm) | Err(Stopp::NotHalt) => {}
                Err(e) => return e,
            }
            if self.status_nr > nr {
                return Stopp::NotHalt;
            }
        }
    }

    // ---------- Fahren ----------

    fn fahre_begrenzt(&mut self, ziel: f64, tempo: f64, halten: bool) -> Erg<()> {
        let h = self.status.halbmond as f64;
        if self.status.schutz && !self.status.referenziert && h != 0.0 && ziel.is_finite() {
            return self.zur_mitte(ziel, tempo, halten);
        }
        self.wache = self.status.referenziert;
        let g = self.grenze();
        let z = ziel.clamp(self.null - g, self.null + g);
        if !z.is_finite() || !tempo.is_finite() {
            return Ok(());
        }
        let tempo = tempo.clamp(0.1, self.status.tempo_max);
        self.strecke(z, tempo, None, halten)?;
        if halten || (z - ziel).abs() > 1e-6 {
            let tun = if self.status.referenziert { "In die andere Richtung fahren." }
                else { "Für den ganzen Bereich zuerst die Referenzfahrt machen." };
            self.sage(meldung("warnung", format!("J1 steht an der Grenze {}°.", zahl(self.mpos - self.null, 1)), tun));
        }
        Ok(())
    }

    /// Ohne Referenz zeigt nur der Schalter, auf welcher Seite der Mitte J1 steht. Darum geht es nur zur
    /// Mitte hin und höchstens bis zur Flanke: So ist kein Anschlag erreichbar, egal wo J1 gestartet ist.
    fn zur_mitte(&mut self, ziel: f64, tempo: f64, halten: bool) -> Erg<()> {
        let an = self.status.schalter;
        let r = self.status.halbmond as f64 * if an { -1.0 } else { 1.0 };
        let z = ziel.clamp(self.null - GRENZE_ROH, self.null + GRENZE_ROH);
        if (ziel - self.mpos) * r <= 0.0 {
            self.sage(meldung("warnung", "In dieser Richtung liegt der Anschlag. Ohne Referenz fährt J1 nur zur Mitte.",
                format!("Nach {} fahren oder die Referenzfahrt machen.", if r > 0.0 { "Plus" } else { "Minus" })));
            return Ok(());
        }
        if (z - self.mpos) * r > 0.0 && self.strecke(z, tempo.clamp(0.1, TEMPO_ROH), Some(!an), halten)?.is_some() {
            self.sage(meldung("hinweis", "J1 ist nahe der Mitte, der Endschalter hat gewechselt.", "Jetzt die Referenzfahrt machen."));
        } else if halten || (z - ziel).abs() > 1e-6 {
            self.sage(meldung("warnung", format!("J1 steht an der Grenze {}°.", zahl(self.mpos - self.null, 1)),
                "Für den ganzen Bereich zuerst die Referenzfahrt machen."));
        }
        Ok(())
    }

    /// Passt der Schalter zum Winkel? Kleinere Abweichungen behebt `korrigiere` an der Flanke, darum darf
    /// J1 dann noch auf die Flanke zu fahren, aber nicht von ihr weg (`rest` = Weg bis zum Ziel).
    fn schalter_passt(&self, rest: f64) -> bool {
        let h = self.status.halbmond as f64;
        let an = self.status.schalter;
        let falsch = |null: f64, spiel: f64| self.widerspruch(null, spiel);
        let weg_von_der_flanke = rest * h * if an { 1.0 } else { -1.0 } > 0.0;
        let misst = self.status.taetigkeit == Some("pruefung");
        !falsch(self.null_ref, KORREKTUR_MAX) && (misst || !weg_von_der_flanke || !falsch(self.null, KORREKTUR_AB))
    }

    /// Schalter und Winkel passen mehr als `spiel` Grad neben der Flanke nicht zusammen
    fn widerspruch(&self, null: f64, spiel: f64) -> bool {
        let w = (self.mpos - null) * self.status.halbmond as f64 - FLANKE;
        w.abs() > spiel && self.status.schalter != (w > 0.0)
    }

    /// Der Schalter hat während der Fahrt gewechselt: J1 steht jetzt sicher an der Flanke. Weicht der
    /// gerechnete Winkel ab (z. B. nach verlorenen Schritten), gilt der Schalter, die Fahrt läuft weiter.
    fn korrigiere(&mut self, bewegt: f64) {
        let h = self.status.halbmond as f64;
        let an = self.status.schalter;
        // Gedrückt wird er nur auf den Halbmond zu, frei nur davon weg; alles andere ist ein Wackelkontakt
        if bewegt * h * if an { 1.0 } else { -1.0 } <= 0.0 {
            return;
        }
        let null = self.mpos - h * if an { FLANKE } else { FLANKE_FREI };
        let diff = self.null - null;
        if diff.abs() < KORREKTUR_AB || (self.status.schutz && (null - self.null_ref).abs() > KORREKTUR_MAX) {
            return;
        }
        self.null = null;
        self.sage(meldung("hinweis", format!("Stellung am Endschalter um {}° korrigiert.", zahl(diff, 1)),
            "J1 hatte Schritte verloren, zum Beispiel am Anschlag. Du kannst weiterfahren."));
    }

    /// Fährt in kurzen Stücken nach `ziel` (MPos). Mit `bis` endet die Fahrt, sobald der Schalter diesen
    /// Zustand meldet; dann kommt die Stellung dieser Meldung zurück.
    fn strecke(&mut self, ziel: f64, tempo: f64, bis: Option<bool>, halten: bool) -> Erg<Option<f64>> {
        let mut gesendet = self.mpos;
        let beginn = self.status_nr;
        let mut nr = beginn;
        let mut ziel = ziel;
        self.fehlercode = None;
        loop {
            self.pumpe()?;
            if self.wache {
                // nach einer Korrektur gelten die Grenzen ab der neuen Mitte
                ziel = ziel.clamp(self.null - self.grenze(), self.null + self.grenze());
            }
            if self.zustand == "Alarm" {
                return Err(Stopp::NotHalt);
            }
            if let Some(f) = self.fehlercode.take() {
                return Err(fehler(format!("Der Arduino lehnt die Fahrt ab ({f})."), "Trennen und neu verbinden."));
            }
            if self.wache && self.status.schutz && !self.schalter_passt(ziel - self.mpos) {
                self.wache = false;
                self.halte_an()?;
                self.stellung_unbekannt();
                return Err(fehler("Der Endschalter passt nicht zum Winkel. J1 wurde angehalten, die Stellung ist unbekannt.",
                    "Endschalter und Draht prüfen, dann neu referenzieren."));
            }
            if bis.is_some_and(|an| self.status_nr > beginn && self.status.schalter == an) {
                let p = self.mpos;
                self.halte_an()?;
                return Ok(Some(p));
            }
            if halten && self.leitung.jetzt() - self.gehalten > HALTEN_MS {
                return Err(Stopp::Halt(None));
            }
            if self.offen > 0 {
                continue;
            }
            let rest = ziel - gesendet;
            // Nach aussen vor der Grenze langsamer werden
            let bis_grenze = GRENZE_REF - (gesendet - self.null) * rest.signum();
            let tempo = if self.wache && self.status.schutz && bis_grenze < BREMSZONE {
                tempo.min(V_GRENZE + (TEMPO_REF - V_GRENZE) * (bis_grenze / BREMSZONE).max(0.0))
            } else {
                tempo
            };
            let stueck = (tempo * 0.05).max(0.02);
            let vorrat = tempo * 0.25 + tempo * tempo / (2.0 * BESCHLEUNIGUNG);
            if rest.abs() > 1e-9 {
                if (gesendet - self.mpos).abs() < vorrat {
                    gesendet = if rest.abs() < 1.5 * stueck { ziel } else { gesendet + rest.signum() * stueck };
                    self.roh(format!("$J=G90G21{ACHSE}{gesendet:.3}F{:.1}\n", tempo * 60.0).as_bytes())?;
                    self.offen += 1;
                    nr = self.status_nr;
                }
            } else if self.zustand == "Idle" && self.status_nr >= nr + 3 {
                if (self.mpos - ziel).abs() > 0.05 {
                    return Err(fehler("J1 hat das Ziel nicht erreicht.", "Trennen und neu verbinden."));
                }
                return Ok(None);
            }
        }
    }

    /// Bremsen mitten in einem Ablauf: ein Halt des Nutzers während des Bremsens beendet den Ablauf trotzdem.
    fn halte_an(&mut self) -> Erg<()> {
        self.roh(&[0x85])?;
        let mut nr = self.status_nr;
        let mut gesehen = nr;
        loop {
            self.pumpe()?;
            if self.status_nr == gesehen {
                continue;
            }
            gesehen = self.status_nr;
            if self.zustand == "Jog" || self.offen > 0 {
                self.roh(&[0x85])?;
                nr = self.status_nr;
            } else if self.status_nr >= nr + 3 {
                return Ok(());
            }
        }
    }

    fn suche(&mut self, richtung: f64, weg: f64, tempo: f64, an: bool) -> Erg<Option<f64>> {
        self.strecke(self.mpos + richtung * weg, tempo, Some(an), false)
    }

    // ---------- Referenz und Prüfung ----------

    /// Findet die Flanke des Halbmonds und gibt ihre MPos zurück. Angefahren wird sie immer von der
    /// freien Seite, damit das Schaltspiel nicht zählt.
    fn flanke(&mut self) -> Erg<f64> {
        let nicht_frei = || fehler("Der Endschalter wird nicht frei.", "Lampe, Draht und Stift des Endschalters prüfen.");
        let nicht_aus = || fehler("Der Endschalter löst nicht aus.", "Lampe, Draht und Stift des Endschalters prüfen.");
        let bekannt = self.status.halbmond as f64;
        let an = self.status.schalter;
        let start = self.mpos;
        // Suchrichtung: vom Halbmond weg, wenn er drückt, sonst auf ihn zu
        let zu = if an { -1.0 } else { 1.0 };
        let (rf, p) = if bekannt != 0.0 {
            let weg = if an { 170.0 } else { 185.0 };
            match self.suche(zu * bekannt, weg, V_GROB, !an)? {
                Some(p) => (bekannt, p),
                None => return Err(if an { nicht_frei() } else { nicht_aus() }),
            }
        } else {
            let mut fund = None;
            for d in [1.0, -1.0] {
                if let Some(p) = self.suche(d, SUCHE_NAH, V_GROB, !an)? {
                    fund = Some((zu * d, p));
                    break;
                }
                self.strecke(start, V_GROB, None, false)?;
            }
            match fund {
                Some(f) => f,
                None => return Err(if an { nicht_frei() } else { nicht_aus() }),
            }
        };
        self.strecke(p - rf * VOR, V_GROB, None, false)?;
        if self.status.schalter {
            let q = self.suche(-rf, SUCHE_NAH, V_MITTEL, false)?.ok_or_else(nicht_frei)?;
            self.strecke(q - rf * VOR, V_GROB, None, false)?;
        }
        let z = self.suche(rf, 10.0, V_FEIN, true)?.ok_or_else(nicht_aus)?;
        if self.status.halbmond != rf as i8 {
            self.status.halbmond = rf as i8;
            self.merke()?;
        }
        Ok(z)
    }

    fn in_die_mitte(&mut self, flanke: f64) -> Erg<()> {
        self.null = flanke - self.status.halbmond as f64 * FLANKE;
        self.null_ref = self.null;
        self.setze_referenz(true);
        self.strecke(self.null, V_GROB, None, false)?;
        Ok(())
    }

    fn referenz(&mut self) -> Erg<()> {
        self.status.pruefung = None;
        self.taetig("referenz");
        let z = self.flanke()?;
        self.in_die_mitte(z)?;
        self.sage(meldung("hinweis", "J1 ist referenziert und steht in der Mitte.", format!("Frei bis ±{GRENZE_REF}°.")));
        Ok(())
    }

    /// Schrittverlust-Prüfung: hin und her fahren, dann die Flanke nochmals messen.
    fn pruefung(&mut self, grad: f64, runden: u32, tempo: f64) -> Erg<()> {
        if !self.status.referenziert {
            self.sage(meldung("warnung", "Die Prüfung braucht eine Referenz.", "Zuerst die Referenzfahrt machen."));
            return Ok(());
        }
        let g = grad.abs().clamp(1.0, GRENZE_REF);
        let runden = runden.clamp(1, 100);
        let tempo = tempo.clamp(0.1, TEMPO_REF);
        for runde in 1..=runden {
            self.status.pruefung = Some(Pruefstand { runde, runden, abweichung: None });
            self.taetig("pruefung");
            self.wache = true; // ohne Korrektur: Hier sollen verlorene Schritte sichtbar bleiben
            self.strecke(self.null + g, tempo, None, false)?;
            self.strecke(self.null - g, tempo, None, false)?;
        }
        self.wache = false;
        let soll = self.null + self.status.halbmond as f64 * FLANKE;
        let z = self.flanke()?;
        let abw = z - soll;
        self.in_die_mitte(z)?;
        self.status.pruefung = Some(Pruefstand { runde: runden, runden, abweichung: Some(abw) });
        (self.protokoll)(&format!("Prüfung ±{g}° × {runden} mit {tempo} °/s: Abweichung {abw:.3}°"));
        Ok(())
    }

    // ---------- Programm ----------

    fn lauf(&mut self, f: impl FnOnce(&mut Lauf)) {
        if let Some(l) = &mut self.status.lauf { f(l) }
        self.zeige();
    }

    /// Fährt J1 nach einem Zeitplan ab. Die Grenze ±GRENZE_REF gilt hier immer, auch ohne Anschlagschutz.
    fn programm(&mut self, p: &[(f64, f64)], messen: bool) -> Erg<()> {
        let nein = |k: &mut Self, was: &str, tun: &str| {
            k.sage(meldung("warnung", was, tun));
            Ok(())
        };
        if !self.status.referenziert {
            return nein(self, "Ein Programm braucht eine Referenz.", "Im Schritt «Einrichten» die Referenzfahrt machen.");
        }
        let gueltig = p.len() >= 2 && p[0].0 == 0.0 && p.iter().all(|x| x.0.is_finite() && x.1.is_finite()) && p.windows(2).all(|w| w[1].0 > w[0].0);
        if !gueltig {
            return nein(self, "Der Zeitplan des Programms ist ungültig.", "Programm neu simulieren.");
        }
        if p.iter().any(|x| x.1.abs() > GRENZE_REF + 1e-6) {
            return nein(self, "Das Programm fährt J1 über die Grenze hinaus.", "Punkte so legen, dass J1 innerhalb ±168° bleibt.");
        }
        if p.windows(2).any(|w| (w[1].1 - w[0].1).abs() / (w[1].0 - w[0].0) > TEMPO_REF * 1.05) {
            return nein(self, "Das Programm fährt J1 zu schnell.", "Tempo kleiner wählen.");
        }
        self.status.lauf = Some(Lauf { phase: "anfahrt", zeit: 0.0, dauer: p[p.len() - 1].0, folge_max: 0.0, abweichung: None });
        self.taetig("programm");
        self.strecke(self.null + p[0].1, V_GROB, None, false)?;
        let mut zeit = 0.0;
        loop {
            self.lauf(|l| l.phase = "laeuft");
            match self.abfahren(p, &mut zeit) {
                Ok(()) => break,
                // Fehler beenden das Programm, ein gewöhnlicher Halt ist eine Pause
                Err(Stopp::Halt(m)) if !m.as_ref().is_some_and(|m| m.art == "fehler") => self.pause(p, &mut zeit, m)?,
                Err(e) => return Err(e),
            }
            if zeit < 0.0 {
                self.sage(meldung("hinweis", "Programm abgebrochen. J1 steht, die Stellung bleibt gültig.", "Neu starten oder von Hand fahren."));
                return Ok(());
            }
        }
        if messen {
            self.lauf(|l| l.phase = "messen");
            let soll = self.null + self.status.halbmond as f64 * FLANKE;
            let z = self.flanke()?;
            self.in_die_mitte(z)?;
            self.lauf(|l| l.abweichung = Some(z - soll));
        }
        self.lauf(|l| l.phase = "fertig");
        if let Some(l) = &self.status.lauf {
            (self.protokoll)(&format!("Programm fertig: grösster Folgeabstand {:.3}°, Abweichung {:.3?}", l.folge_max, l.abweichung));
        }
        Ok(())
    }

    /// Bremsen, warten auf «Weiter» oder «Abbruch» (dann ist `zeit` danach negativ).
    fn pause(&mut self, p: &[(f64, f64)], zeit: &mut f64, m: Option<Meldung>) -> Erg<()> {
        self.bremse()?;
        // Der Bremsweg liegt auf der Bahn: dort weitermachen, wo J1 jetzt steht
        let w = self.mpos - self.null;
        let bis = (*zeit + 2.0).min(p[p.len() - 1].0);
        let (mut t, mut beste) = (*zeit, (winkel_bei(p, *zeit) - w).abs());
        while t < bis && beste > RUHE {
            t += 0.01;
            let d = (winkel_bei(p, t.min(bis)) - w).abs();
            if d < beste - 1e-6 { (beste, *zeit) = (d, t.min(bis)) }
        }
        let bei = *zeit;
        (self.protokoll)(&format!("Pause bei {bei:.2} s, {w:.2}°"));
        self.lauf(|l| (l.phase, l.zeit) = ("pause", bei));
        if let Some(m) = m { self.sage(m) }
        loop {
            match self.auftrag.take() {
                Some(Befehl::Weiter) => break,
                Some(Befehl::Abbruch) => {
                    *zeit = -1.0;
                    return Ok(());
                }
                _ => {}
            }
            self.pumpe()?;
            if self.zustand == "Alarm" { return Err(Stopp::NotHalt) }
        }
        self.status.meldung = None;
        self.faehrt = true;
        self.lebt = self.leitung.jetzt();
        Ok(())
    }

    /// Schickt die Fahrstücke mit etwas Vorlauf und vergleicht laufend mit der Uhr. `zeit` = Programmzeit.
    fn abfahren(&mut self, p: &[(f64, f64)], zeit: &mut f64) -> Erg<()> {
        let ende = p[p.len() - 1].0;
        let start = *zeit;
        let anlauf = if start > 0.0 { ANLAUF } else { 0.0 };
        if start > 0.0 {
            self.strecke(self.null + winkel_bei(p, start), TEMPO_ROH, None, false)?;
        }
        let t0 = self.leitung.jetzt();
        // Programmzeit zur Uhrzeit; nach einer Pause läuft sie sanft an
        let uhr = |ms: u64| {
            let w = ms.saturating_sub(t0) as f64 / 1000.0;
            (start + if w < anlauf { w * w / (2.0 * anlauf) } else { w - anlauf / 2.0 }).min(ende)
        };
        let takt = |t: f64| if t - start < anlauf / 2.0 { (2.0 * (t - start + TAKT / 2.0) / anlauf).sqrt().clamp(0.2, 1.0) } else { 1.0 };
        let mut bis = start;
        let mut gesendet = self.mpos;
        let mut ruht = true;
        let mut folge = 0.0;
        let mut nr = self.status_nr;
        let mut gesehen = nr;
        self.fehlercode = None;
        loop {
            self.pumpe()?;
            if self.zustand == "Alarm" {
                return Err(Stopp::NotHalt);
            }
            if let Some(f) = self.fehlercode.take() {
                return Err(fehler(format!("Der Arduino lehnt die Fahrt ab ({f})."), "Trennen und neu verbinden."));
            }
            let jetzt = uhr(self.leitung.jetzt());
            *zeit = jetzt;
            if self.status_nr > gesehen {
                gesehen = self.status_nr;
                folge = self.null + winkel_bei(p, uhr(self.status_zeit)) - self.mpos;
                let f: f64 = folge;
                self.lauf(|l| {
                    l.zeit = jetzt;
                    l.folge_max = l.folge_max.max(f.abs());
                });
                if self.widerspruch(self.null, KORREKTUR_AB) {
                    self.halte_an()?;
                    self.stellung_unbekannt();
                    return Err(fehler("Der Endschalter passt nicht zum Winkel: J1 hat vermutlich Schritte verloren. Programm abgebrochen.",
                        "Bereich prüfen, neu referenzieren und langsamer fahren."));
                }
                if folge.abs() > FOLGE_MAX {
                    return Err(fehler(format!("J1 kommt dem Programm nicht nach ({}° Abstand). Programm abgebrochen.", zahl(folge, 1)), "Tempo kleiner wählen."));
                }
            }
            if self.offen > 0 {
                continue;
            }
            if bis < ende {
                let naechste = (bis + TAKT).min(ende);
                let z = self.null + winkel_bei(p, naechste);
                let weg = z - gesendet;
                // Tempo am schnelleren Ende des Stücks: GRBL braucht einen Teil davon zum Beschleunigen
                let steigung = |t: f64| (winkel_bei(p, t + 0.01) - winkel_bei(p, t - 0.01)).abs() / 0.02;
                let v = (weg.abs() / (naechste - bis)).max(steigung(bis)).max(steigung(naechste)) * takt(bis);
                // Aus dem Stand erst zur richtigen Zeit losfahren, in Fahrt mit genug Vorlauf für den Bremsweg
                let vorlauf = if ruht { 0.0 } else { 0.25 + 0.65 * v / BESCHLEUNIGUNG };
                if jetzt < bis - vorlauf {
                    continue;
                }
                bis = naechste;
                if weg.abs() < RUHE {
                    ruht = true;
                    continue;
                }
                ruht = false;
                // Rückstand auf die Uhr etwa in einer Sekunde aufholen
                let v = v * (1.0 + folge * weg.signum() / v.max(2.0)).clamp(0.8, 1.25);
                gesendet = z;
                self.roh(format!("$J=G90G21{ACHSE}{z:.3}F{:.1}\n", (v * 60.0).max(6.0)).as_bytes())?;
                self.offen += 1;
                nr = self.status_nr;
            } else if jetzt >= ende && self.zustand == "Idle" && self.status_nr >= nr + 3 {
                return self.strecke(self.null + winkel_bei(p, ende), V_MITTEL, None, false).map(|_| ());
            }
        }
    }

    // ---------- Leitung ----------

    fn roh(&mut self, daten: &[u8]) -> Erg<()> {
        self.leitung.schreibe(daten).map_err(|e| Stopp::Leitung(e.to_string()))
    }

    /// Einstellzeile senden und auf «ok» warten.
    fn sende(&mut self, zeile: &str) -> Erg<()> {
        (self.protokoll)(&format!("> {zeile}"));
        let vorher = std::mem::replace(&mut self.ruhig, true);
        self.fehlercode = None;
        self.offen += 1;
        let bis = self.leitung.jetzt() + ANTWORT_MS;
        let e = self.roh(format!("{zeile}\n").as_bytes()).and_then(|_| {
            while self.offen > 0 {
                self.pumpe()?;
                if self.leitung.jetzt() > bis {
                    return Err(Stopp::Stumm);
                }
            }
            Ok(())
        });
        self.ruhig = vorher;
        self.status_zeit = self.leitung.jetzt();
        e?;
        match self.fehlercode.take() {
            Some(f) => Err(fehler(format!("Der Arduino lehnt «{zeile}» ab ({f})."), "Trennen und neu verbinden.")),
            None => Ok(()),
        }
    }

    fn warte_status(&mut self, n: u64) -> Erg<()> {
        let ziel = self.status_nr + n;
        while self.status_nr < ziel {
            self.pumpe()?;
        }
        Ok(())
    }

    fn pumpe(&mut self) -> Erg<()> {
        let daten = self.leitung.lies().map_err(|e| Stopp::Leitung(e.to_string()))?;
        // sofort ablegen: Bricht ein Befehl unten ab, darf keine Antwort («ok») verloren gehen
        self.puffer.extend_from_slice(&daten);
        // Zuerst alle Befehle ansehen: Not-Halt hat Vorrang vor allem anderen
        let mut stopp = None;
        loop {
            match self.befehle.try_recv() {
                Ok(Befehl::Lebt { halten }) => {
                    self.lebt = self.leitung.jetzt();
                    if halten { self.gehalten = self.lebt }
                }
                Ok(Befehl::NotHalt) => stopp = Some(Stopp::NotHalt),
                Ok(Befehl::Trennen) | Err(TryRecvError::Disconnected) => {
                    stopp = Some(Stopp::Trennen);
                    break;
                }
                Ok(Befehl::Halt) => {
                    self.auftrag = None;
                    if self.faehrt { stopp.get_or_insert(Stopp::Halt(None)); }
                }
                // Während einer Fahrt gelten nur Halt und Not-Halt, nichts wird aufgespart
                Ok(b) => if !self.faehrt { self.auftrag = Some(b) },
                Err(TryRecvError::Empty) => break,
            }
        }
        if let Some(s) = stopp {
            return Err(s);
        }

        while let Some(i) = self.puffer.iter().position(|b| *b == b'\n') {
            let z: Vec<u8> = self.puffer.drain(..=i).collect();
            self.zeile(String::from_utf8_lossy(&z).trim())?;
        }

        let jetzt = self.leitung.jetzt();
        if !self.ruhig {
            if jetzt - self.gefragt >= STATUS_MS {
                self.gefragt = jetzt;
                self.roh(b"?")?;
            }
            if jetzt - self.status_zeit > STUMM_MS {
                self.status_zeit = jetzt;
                return Err(Stopp::Stumm);
            }
        }
        if self.faehrt && !self.ruhig && jetzt - self.lebt > LEBT_MS {
            return Err(Stopp::Halt(Some(meldung("warnung", "Die Oberfläche hat nicht mehr geantwortet, J1 wurde angehalten.", "Fahrt neu starten."))));
        }
        Ok(())
    }

    fn zeile(&mut self, z: &str) -> Erg<()> {
        if z.is_empty() {
            return Ok(());
        }
        if let Some(s) = z.strip_prefix('<') {
            self.lies_status(s.trim_end_matches('>'));
            return Ok(());
        }
        if z == "ok" {
            self.offen = self.offen.saturating_sub(1);
            return Ok(());
        }
        (self.protokoll)(z);
        if z.starts_with("error") {
            self.offen = self.offen.saturating_sub(1);
            self.fehlercode = Some(z.into());
        } else if z.starts_with("Grbl 1.1") {
            self.offen = 0;
            self.puffer.clear();
            self.ruhig = true;
            return Err(Stopp::Neustart);
        } else if let Some(n) = z.strip_prefix("$N0=") {
            if let Some((h, u, s)) = decodiere(n) {
                (self.status.halbmond, self.status.umgekehrt, self.status.stift) = (h, u, s);
            }
        } else if let Some((k, v)) = z.strip_prefix('$').and_then(|r| r.split_once('=')) {
            if let (Ok(k), Ok(v)) = (k.parse(), v.split(' ').next().unwrap_or("").parse()) {
                self.einstellungen.insert(k, v);
            }
        }
        Ok(())
    }

    fn lies_status(&mut self, s: &str) {
        let mut teile = s.split('|');
        let zustand = teile.next().unwrap_or("").split(':').next().unwrap_or("").to_string();
        let mut pos = None;
        let mut pins = "";
        for t in teile {
            if let Some(p) = t.strip_prefix("MPos:") {
                pos = p.split(',').nth(ACHSE_INDEX).and_then(|x| x.parse::<f64>().ok());
            } else if let Some(p) = t.strip_prefix("Pn:") {
                pins = p;
            }
        }
        // Verstümmelte Zeile verwerfen statt mit alter Stellung zu rechnen
        let Some(pos) = pos.filter(|p| p.is_finite()) else { return };
        self.zustand = zustand;
        let bewegt = pos - self.mpos;
        self.mpos = pos;
        let vorher = std::mem::replace(&mut self.status.schalter, pins.contains(self.status.stift));
        // nur in Fahrt: Im Stand kann jemand die Rolle von Hand drücken
        if self.wache && self.status.referenziert && !matches!(self.status.taetigkeit, Some("pruefung" | "programm")) && self.status.schalter != vorher {
            self.korrigiere(bewegt);
        }
        self.status_nr += 1;
        self.status_zeit = self.leitung.jetzt();
        if self.status.phase == "bereit" {
            self.status.winkel = Some(pos - self.null);
            self.zeige();
        }
    }

    fn sage(&mut self, m: Meldung) {
        (self.protokoll)(&format!("{}: {} {}", m.art, m.was, m.tun));
        self.status.meldung = Some(m);
        self.zeige();
    }

    fn zeige(&self) {
        (self.melde)(&self.status);
    }
}

#[cfg(test)]
#[path = "kern_test.rs"]
mod tests;
