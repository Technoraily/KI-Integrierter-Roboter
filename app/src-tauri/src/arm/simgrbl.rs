//! Nachgebildeter Arduino mit GRBL 1.1 und J1-Mechanik (Halbmond, Endschalter, fester Anschlag).
//! Dient den Tests (virtuelle Zeit) und der Wahl «Simulation» in der App.

use std::collections::{BTreeMap, VecDeque};

/// Winkel, bei dem der Schalter auslöst (am Gerät bestimmt, docs/grbl-j1.md) und wieder frei wird.
pub const FLANKE: f64 = 3.5;
const FREI: f64 = 2.6;
const ANSCHLAG: f64 = 173.0;

const PLAN: usize = 15;

pub struct SimGrbl {
    pub pos: f64,
    /// echter Winkel der Nabe = richtung * pos + versatz
    pub versatz: f64,
    /// Halbmond auf der Plus-Seite der echten Winkel (+1) oder der Minus-Seite (−1)
    pub halbmond: f64,
    v: f64,
    /// Fahrstücke (Ziel, Tempo) wie im Planer von GRBL; höchstens PLAN, danach wartet das «ok»
    plan: VecDeque<(f64, f64)>,
    wartet: Option<(f64, f64)>,
    zustand: &'static str,
    bremst: bool,
    schalter: bool,
    /// Draht ab: ein Öffner meldet dann immer «ausgelöst»
    pub draht_ab: bool,
    pub am_anschlag: bool,
    pub v_max: f64,
    pub stumm: bool,
    pub einstellungen: BTreeMap<u32, f64>,
    pub n0: String,
    /// Anzahl Schreibzugriffe auf das EEPROM
    pub geschrieben: usize,
    eingang: String,
    ausgang: Vec<u8>,
}

impl SimGrbl {
    pub fn neu(start: f64) -> Self {
        let einstellungen = [
            (0, 10.0), (1, 25.0), (3, 0.0), (5, 0.0), (10, 1.0), (20, 0.0), (21, 0.0), (22, 0.0),
            (102, 250.0), (112, 500.0), (122, 10.0), (132, 200.0),
        ];
        let mut s = SimGrbl {
            pos: 0.0, versatz: start, halbmond: 1.0, v: 0.0, plan: VecDeque::new(), wartet: None, zustand: "Idle", bremst: false,
            schalter: false, draht_ab: false, am_anschlag: false, v_max: 0.0, stumm: false,
            einstellungen: einstellungen.into(), n0: String::new(), geschrieben: 0,
            eingang: String::new(), ausgang: vec![],
        };
        s.schalter_nachfuehren();
        s.neustart();
        s
    }

    fn richtung(&self) -> f64 {
        if self.einstellungen[&3] as i64 & 4 != 0 { -1.0 } else { 1.0 }
    }

    pub fn nabe(&self) -> f64 {
        self.richtung() * self.pos + self.versatz
    }

    /// Schalter aus der Lage neu bestimmen (nach dem Setzen von `halbmond`)
    #[cfg(test)]
    pub fn schalter_setzen(&mut self) {
        self.schalter = false;
        self.schalter_nachfuehren();
    }

    fn schalter_nachfuehren(&mut self) {
        let w = self.nabe() * self.halbmond;
        self.schalter = if self.schalter { w > FREI } else { w >= FLANKE };
    }

    fn sage(&mut self, s: &str) {
        self.ausgang.extend_from_slice(s.as_bytes());
        self.ausgang.extend_from_slice(b"\r\n");
    }

    /// Reset-Taste bzw. Einschalten: Stellung in GRBL wieder 0, die Nabe bleibt stehen.
    pub fn neustart(&mut self) {
        self.versatz = self.nabe();
        self.pos = 0.0;
        self.ruhe();
        self.zustand = "Idle";
        self.eingang.clear();
        self.sage("");
        self.sage("Grbl 1.1h ['$' for help]");
    }

    fn ruhe(&mut self) {
        self.v = 0.0;
        self.plan.clear();
        if self.wartet.take().is_some() {
            self.sage("ok");
        }
        self.bremst = false;
    }

    pub fn schritt(&mut self, dt: f64) {
        if self.zustand != "Jog" {
            return;
        }
        let a = self.einstellungen[&122];
        let Some(&(ziel, feed)) = self.plan.front() else {
            self.ruhe();
            self.zustand = "Idle";
            return;
        };
        let richtung = (ziel - self.pos).signum();
        if self.bremst {
            self.v = (self.v - a * dt).max(0.0);
        } else {
            // Vorausschau: vor langsameren Stücken, vor der Umkehr und am Ende des Vorrats rechtzeitig bremsen
            let (mut v, mut d, mut p) = (feed, (ziel - self.pos).abs(), ziel);
            for &(z, f) in self.plan.iter().skip(1) {
                if (z - p) * richtung < 0.0 { break }
                v = v.min((f * f + 2.0 * a * d).sqrt());
                d += (z - p).abs();
                p = z;
            }
            self.v = (self.v + a * dt).min(v).min((2.0 * a * d).sqrt());
        }
        self.v_max = self.v_max.max(self.v);
        let mut weg = self.v * dt;
        while let Some(&(z, _)) = self.plan.front() {
            let rest = z - self.pos;
            if rest * richtung < 0.0 {
                self.v = 0.0; // Umkehr
                break;
            }
            if rest.abs() > weg.max(1e-3) {
                self.pos += richtung * weg;
                break;
            }
            weg = (weg - rest.abs()).max(0.0);
            self.pos = z;
            self.plan.pop_front();
            if let Some(w) = self.wartet.take() {
                self.plan.push_back(w);
                self.sage("ok");
            }
        }
        if (self.bremst && self.v == 0.0) || self.plan.is_empty() {
            self.ruhe();
            self.zustand = "Idle";
        }
        if self.nabe().abs() > ANSCHLAG {
            self.am_anschlag = true;
        }
        self.schalter_nachfuehren();
    }

    pub fn empfange(&mut self, daten: &[u8]) {
        if self.stumm {
            return;
        }
        for &b in daten {
            match b {
                b'?' => {
                    // GRBL: $5 kehrt alle Eingänge um; offene Eingänge (Y, Z) melden dann «ausgelöst»
                    let umgekehrt = self.einstellungen[&5] != 0.0;
                    let mut pn = String::new();
                    if (self.schalter || self.draht_ab) == umgekehrt { pn.push('X') }
                    if umgekehrt { pn.push_str("YZ") }
                    let pn = if pn.is_empty() { pn } else { format!("|Pn:{pn}") };
                    let z = format!("<{}|MPos:0.000,0.000,{:.3}|FS:0,0{}>", self.zustand, self.pos, pn);
                    self.sage(&z);
                }
                0x85 => {
                    if self.zustand == "Jog" {
                        self.bremst = true;
                    }
                }
                0x18 => {
                    let alarm = self.zustand != "Idle";
                    self.ruhe();
                    self.eingang.clear();
                    if self.zustand == "Jog" {
                        self.sage("ALARM:3");
                    }
                    self.zustand = if alarm { "Alarm" } else { "Idle" };
                    self.sage("");
                    self.sage("Grbl 1.1h ['$' for help]");
                    if alarm {
                        self.sage("[MSG:'$H'|'$X' to unlock]");
                    }
                }
                b'\n' => {
                    let z = std::mem::take(&mut self.eingang);
                    self.zeile(z.trim());
                }
                _ => self.eingang.push(b as char),
            }
        }
    }

    fn zeile(&mut self, z: &str) {
        if let Some(j) = z.strip_prefix("$J=G90G21Z") {
            if self.zustand == "Alarm" {
                return self.sage("error:9");
            }
            let (ziel, f) = j.split_once('F').expect("Jog mit Vorschub");
            if !self.bremst {
                let stueck = (ziel.parse().unwrap(), f.parse::<f64>().unwrap().min(self.einstellungen[&112]) / 60.0);
                self.zustand = "Jog";
                if self.plan.len() >= PLAN {
                    self.wartet = Some(stueck);
                    return;
                }
                self.plan.push_back(stueck);
            }
        } else if z == "$$" {
            for (k, v) in self.einstellungen.clone() {
                self.sage(&format!("${k}={v:.3}"));
            }
        } else if z == "$N" {
            let n0 = format!("$N0={}", self.n0);
            self.sage(&n0);
            self.sage("$N1=");
        } else if let Some(n) = z.strip_prefix("$N0=") {
            self.n0 = n.into();
            self.geschrieben += 1;
        } else if z == "$X" {
            self.zustand = "Idle";
        } else if let Some((k, v)) = z.strip_prefix('$').and_then(|r| r.split_once('=')) {
            let k: u32 = k.parse().unwrap();
            let mut v: f64 = v.parse().unwrap();
            if k == 5 && v != 0.0 {
                v = 1.0; // GRBL 1.1 kennt hier nur ja/nein
            }
            let nabe = self.nabe();
            self.einstellungen.insert(k, v);
            self.versatz = nabe - self.richtung() * self.pos;
            self.geschrieben += 1;
        } else if !z.is_empty() {
            return self.sage("error:20");
        }
        self.sage("ok");
    }

    pub fn hole(&mut self) -> Vec<u8> {
        if self.stumm {
            self.ausgang.clear();
        }
        std::mem::take(&mut self.ausgang)
    }
}
