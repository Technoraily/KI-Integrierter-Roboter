//! Der Fahrkern gegen den nachgebildeten Arduino, in virtueller Zeit.

use std::cell::RefCell;
use std::rc::Rc;
use std::sync::mpsc::{channel, Sender};

use super::super::simgrbl::SimGrbl;
use super::*;

type Eingriff = Box<dyn FnMut(&mut SimGrbl)>;

struct Probe {
    sim: Rc<RefCell<SimGrbl>>,
    zeit: u64,
    tx: Option<Sender<Befehl>>,
    plan: Vec<(u64, Befehl)>,
    eingriffe: Vec<(u64, Eingriff)>,
    /// Oberfläche lebt bis zu diesem Zeitpunkt; Fahrtaste gedrückt bis …
    lebt_bis: u64,
    haelt_bis: u64,
    ende: u64,
    abgezogen: Rc<RefCell<bool>>,
}

impl Leitung for Probe {
    fn schreibe(&mut self, d: &[u8]) -> io::Result<()> {
        if *self.abgezogen.borrow() { return Err(io::ErrorKind::BrokenPipe.into()) }
        self.sim.borrow_mut().empfange(d);
        Ok(())
    }
    fn lies(&mut self) -> io::Result<Vec<u8>> {
        if *self.abgezogen.borrow() { return Err(io::ErrorKind::BrokenPipe.into()) }
        for _ in 0..5 {
            self.zeit += 1;
            self.sim.borrow_mut().schritt(0.001);
        }
        let t = self.zeit;
        for (wann, f) in &mut self.eingriffe {
            if *wann <= t { f(&mut self.sim.borrow_mut()); *wann = u64::MAX }
        }
        if let Some(tx) = &self.tx {
            while self.plan.first().is_some_and(|p| p.0 <= t) {
                tx.send(self.plan.remove(0).1).unwrap();
            }
            if t % 50 == 0 && t < self.lebt_bis {
                tx.send(Befehl::Lebt { halten: t < self.haelt_bis }).unwrap();
            }
        }
        if t >= self.ende { self.tx = None }
        Ok(self.sim.borrow_mut().hole())
    }
    fn jetzt(&self) -> u64 { self.zeit }
}

struct Lauf {
    sim: SimGrbl,
    status: ArmStatus,
    verlauf: Vec<ArmStatus>,
    ergebnis: Option<Meldung>,
}

struct Aufbau {
    sim: SimGrbl,
    plan: Vec<(u64, Befehl)>,
    eingriffe: Vec<(u64, Eingriff)>,
    lebt_bis: u64,
    haelt_bis: u64,
    ende: u64,
}

fn aufbau(start: f64, ende: u64, plan: Vec<(u64, Befehl)>) -> Aufbau {
    Aufbau { sim: SimGrbl::neu(start), plan, eingriffe: vec![], lebt_bis: u64::MAX, haelt_bis: 0, ende }
}

impl Aufbau {
    fn los(self) -> Lauf {
        let (tx, rx) = channel();
        let sim = Rc::new(RefCell::new(self.sim));
        let probe = Probe {
            sim: sim.clone(), zeit: 0, tx: Some(tx), plan: self.plan, eingriffe: self.eingriffe,
            lebt_bis: self.lebt_bis, haelt_bis: self.haelt_bis, ende: self.ende, abgezogen: Rc::default(),
        };
        let verlauf = std::sync::Arc::new(std::sync::Mutex::new(Vec::<ArmStatus>::new()));
        let v = verlauf.clone();
        let mut kern = Kern::neu(probe, rx, true, "Test".into(), Box::new(move |s| v.lock().unwrap().push(s.clone())), Box::new(|_| {}));
        let ergebnis = kern.laufe();
        let status = kern.status.clone();
        drop(kern);
        let verlauf = std::mem::take(&mut *verlauf.lock().unwrap());
        Lauf { sim: Rc::try_unwrap(sim).ok().unwrap().into_inner(), status, verlauf, ergebnis }
    }
}

fn nah(a: f64, b: f64, tol: f64) {
    assert!((a - b).abs() <= tol, "{a} statt {b} (± {tol})");
}

#[test]
fn startblock_wie_testseite() {
    assert_eq!(codiere(0, false, 'X'), "G4P0.001");
    assert_eq!(codiere(-1, true, 'Z'), "G4P0.018");
    for h in [-1, 0, 1] { for u in [false, true] { for s in ['X', 'Y', 'Z'] {
        assert_eq!(decodiere(&codiere(h, u, s)), Some((h, u, s)));
    } } }
    assert_eq!(decodiere("G4P0.500"), None);
    assert_eq!(decodiere(""), None);
}

#[test]
fn verbinden_schreibt_nur_abweichungen() {
    let l = aufbau(0.0, 1500, vec![]).los();
    assert_eq!(l.status.phase, "bereit");
    assert_eq!(l.sim.einstellungen[&102], SCHRITTE_PRO_GRAD);
    assert_eq!(l.sim.einstellungen[&122], 20.0);
    let erstes = l.sim.geschrieben;
    assert!(erstes > 0);
    let mut a = aufbau(0.0, 1500, vec![]);
    a.sim.einstellungen = l.sim.einstellungen.clone();
    assert_eq!(a.los().sim.geschrieben, 0);
}

#[test]
fn ohne_referenz_hoechstens_10_grad_und_langsam() {
    let l = aufbau(0.0, 9000, vec![(1000, Befehl::FahreUm { grad: 90.0, tempo: 12.0 })]).los();
    nah(l.sim.nabe(), 10.0, 0.01);
    nah(l.sim.v_max, 3.0, 0.05);
    assert!(l.status.meldung.unwrap().was.contains("Grenze"));
}

#[test]
fn halten_faehrt_und_loslassen_bremst() {
    let mut a = aufbau(0.0, 4000, vec![(1000, Befehl::Halten { richtung: 1.0, tempo: 3.0 }), (2000, Befehl::Halt)]);
    a.haelt_bis = 2000;
    let l = a.los();
    // 1 s mit 3 °/s, dazu höchstens der Bremsweg
    assert!(l.sim.nabe() > 2.4 && l.sim.nabe() < 3.4, "{}", l.sim.nabe());
    assert_eq!(l.status.taetigkeit, None);
}

#[test]
fn halten_ohne_lebenszeichen_haelt_nach_150_ms() {
    let mut a = aufbau(0.0, 5000, vec![(1000, Befehl::Halten { richtung: 1.0, tempo: 3.0 })]);
    a.haelt_bis = 1500; // Taste klemmt nicht: ab hier fehlt das Lebenszeichen, ein Halt kommt nie an
    let l = a.los();
    assert!(l.sim.nabe() < 3.0 * 0.75 + 0.3, "{}", l.sim.nabe());
}

#[test]
fn eingefrorene_oberflaeche_haelt_auch_andere_fahrten() {
    let mut a = aufbau(0.0, 9000, vec![(1000, Befehl::FahreUm { grad: 10.0, tempo: 1.0 })]);
    a.lebt_bis = 2000;
    let l = a.los();
    assert!(l.sim.nabe() < 2.4, "{}", l.sim.nabe());
    assert!(l.status.meldung.unwrap().was.contains("Oberfläche"));
}

#[test]
fn absturz_der_app_laesst_nur_den_vorrat_auslaufen() {
    // Der Faden endet mitten in der Fahrt ohne Halt: danach fährt GRBL allein weiter
    let (tx, rx) = channel();
    let sim = Rc::new(RefCell::new(SimGrbl::neu(0.0)));
    let abgezogen = Rc::new(RefCell::new(false));
    let probe = Probe {
        sim: sim.clone(), zeit: 0, tx: Some(tx), plan: vec![(1000, Befehl::Referenz)], eingriffe: vec![],
        lebt_bis: u64::MAX, haelt_bis: 0, ende: u64::MAX, abgezogen: abgezogen.clone(),
    };
    let ab = abgezogen.clone();
    let mut kern = Kern::neu(probe, rx, true, "Test".into(), Box::new(|_| {}), Box::new(|_| {}));
    kern.leitung.plan.push((60_000, Befehl::FahreZu { winkel: GRENZE_REF, tempo: 6.0 }));
    kern.leitung.eingriffe.push((70_000, Box::new(move |_| *ab.borrow_mut() = true)));
    let m = kern.laufe().unwrap();
    assert!(m.was.contains("Verbindung verloren"));
    let vorher = sim.borrow().nabe();
    assert!(vorher > 40.0, "{vorher}");
    for _ in 0..20_000 { sim.borrow_mut().schritt(0.001) }
    let nachlauf = sim.borrow().nabe() - vorher;
    assert!(nachlauf > 0.0 && nachlauf < 2.8, "{nachlauf}");
}

fn referenz_ab(start: f64, halbmond: f64, umgekehrt: bool, bekannt: bool) -> Lauf {
    let mut a = aufbau(start, 90_000, vec![(1000, Befehl::Referenz)]);
    a.sim.halbmond = halbmond;
    a.sim.schalter_setzen();
    if bekannt {
        let rf = halbmond * if umgekehrt { -1.0 } else { 1.0 };
        a.sim.n0 = codiere(rf as i8, umgekehrt, 'X');
    }
    a.los()
}

#[test]
fn referenz_aus_allen_lagen() {
    for halbmond in [1.0, -1.0] {
        for (start, bekannt) in [(0.0, false), (-30.0, false), (25.0, false), (3.0, false), (3.6, false),
            (0.0, true), (170.0, true), (-170.0, true), (90.0, true), (-100.0, true)] {
            for umgekehrt in [false, true] {
                if umgekehrt && !bekannt { continue }
                let l = referenz_ab(start, halbmond, umgekehrt, bekannt);
                let was = format!("Start {start}, Halbmond {halbmond}, umgekehrt {umgekehrt}: {:?}", l.status.meldung);
                assert!(l.status.referenziert, "{was}");
                assert!(l.sim.nabe().abs() < 0.06, "{was} Nabe {}", l.sim.nabe());
                assert!(!l.sim.am_anschlag, "{was}");
            }
        }
    }
}

#[test]
fn nach_der_referenz_nie_ueber_die_grenze() {
    for w in [500.0, -500.0] {
        let l = aufbau(0.0, 90_000, vec![(1000, Befehl::Referenz), (50_000, Befehl::FahreZu { winkel: w, tempo: 99.0 })]).los();
        nah(l.sim.nabe(), GRENZE_REF * w.signum(), 0.1);
        nah(l.sim.v_max, 12.0, 0.1);
        assert!(!l.sim.am_anschlag);
    }
}

#[test]
fn defekter_schalter_bricht_die_suche_nahe_der_mitte_ab() {
    let mut a = aufbau(0.0, 90_000, vec![(1000, Befehl::Referenz)]);
    a.sim.draht_ab = true;
    let l = a.los();
    assert!(!l.status.referenziert);
    assert!(l.status.meldung.unwrap().was.contains("nicht frei"));
    assert!(!l.sim.am_anschlag);
}

#[test]
fn halt_in_der_referenzfahrt_behaelt_nichts_halbes() {
    let l = aufbau(-30.0, 9000, vec![(1000, Befehl::Referenz), (3000, Befehl::Halt)]).los();
    assert!(!l.status.referenziert);
    assert_eq!((l.status.phase, l.status.taetigkeit), ("bereit", None));
    assert!(l.sim.nabe() < 0.0);
}

#[test]
fn not_halt_steht_sofort_und_verlangt_quittieren_und_referenz() {
    let plan = vec![
        (1000, Befehl::Referenz),
        (50_000, Befehl::FahreZu { winkel: 100.0, tempo: 6.0 }),
        (55_000, Befehl::NotHalt),
        (56_000, Befehl::FahreUm { grad: 5.0, tempo: 3.0 }),
    ];
    let l = aufbau(0.0, 60_000, plan.clone()).los();
    assert_eq!(l.status.phase, "nothalt");
    assert!(!l.status.referenziert && l.status.winkel.is_none());
    assert!(l.sim.nabe() > 25.0 && l.sim.nabe() < 30.2, "{}", l.sim.nabe());

    let mut plan = plan;
    plan.push((57_000, Befehl::Quittieren));
    plan.push((59_000, Befehl::FahreUm { grad: -5.0, tempo: 3.0 }));
    let m = aufbau(0.0, 65_000, plan).los();
    assert_eq!(m.status.phase, "bereit");
    assert!(!m.status.referenziert);
    nah(m.sim.nabe() - l.sim.nabe(), -5.0, 0.05);
}

#[test]
fn neustart_des_arduino_verwirft_die_stellung() {
    // Not-Aus Block 2 setzt den Arduino zurück
    let mut a = aufbau(0.0, 60_000, vec![(1000, Befehl::Referenz), (50_000, Befehl::FahreZu { winkel: 100.0, tempo: 6.0 })]);
    a.eingriffe.push((53_000, Box::new(|s| s.neustart())));
    let l = a.los();
    assert_eq!(l.status.phase, "bereit");
    assert!(!l.status.referenziert);
    assert!(l.status.meldung.unwrap().was.contains("neu gestartet"));
    assert!(l.sim.nabe() < 20.0);
}

#[test]
fn stummer_arduino_und_erholung() {
    let mut a = aufbau(0.0, 20_000, vec![(1000, Befehl::FahreUm { grad: 5.0, tempo: 1.0 })]);
    a.eingriffe.push((2000, Box::new(|s| s.stumm = true)));
    a.eingriffe.push((10_000, Box::new(|s| { s.stumm = false; s.neustart() })));
    let l = a.los();
    assert!(l.verlauf.iter().any(|s| s.phase == "stumm" && s.winkel.is_none()));
    assert_eq!(l.status.phase, "bereit");
    assert!(!l.status.referenziert);
}

#[test]
fn kein_grbl_am_anschluss() {
    let mut a = aufbau(0.0, 20_000, vec![]);
    a.sim.stumm = true;
    let l = a.los();
    assert!(l.ergebnis.unwrap().was.contains("antwortet kein GRBL"));
}

#[test]
fn pruefung_findet_verlorene_schritte() {
    let plan = || vec![(1000, Befehl::Referenz), (50_000, Befehl::Pruefung { grad: 20.0, runden: 2, tempo: 12.0 })];
    let gut = aufbau(0.0, 120_000, plan()).los();
    nah(gut.status.pruefung.unwrap().abweichung.unwrap(), 0.0, 0.05);

    let mut a = aufbau(0.0, 120_000, plan());
    // vier Vollschritte am Motor = 4 × 1,8° / 20 = 0,36° an J1
    a.eingriffe.push((56_000, Box::new(|s| s.versatz -= 0.36)));
    let schlecht = a.los();
    nah(schlecht.status.pruefung.unwrap().abweichung.unwrap(), 0.36, 0.05);
    assert!(schlecht.sim.nabe().abs() < 0.06, "Mitte ist danach korrigiert");
}

#[test]
fn umkehren_dreht_richtung_und_verwirft_referenz() {
    let l = aufbau(0.0, 70_000, vec![(1000, Befehl::Referenz), (50_000, Befehl::Umkehren), (52_000, Befehl::FahreUm { grad: -2.0, tempo: 3.0 })]).los();
    assert!(!l.status.referenziert && l.status.umgekehrt);
    assert_eq!(l.status.halbmond, -1);
    nah(l.sim.nabe(), 2.0, 0.1);
}

#[test]
fn halt_zu_jedem_zeitpunkt_verliert_keine_antwort() {
    for t in (2000..2200).step_by(5) {
        let mut a = aufbau(0.0, 5000, vec![(1000, Befehl::Halten { richtung: 1.0, tempo: 3.0 }), (t, Befehl::Halt)]);
        a.haelt_bis = t;
        let l = a.los();
        assert_eq!((l.status.phase, l.status.taetigkeit), ("bereit", None), "Halt bei {t} ms");
        assert!(l.verlauf.iter().all(|s| s.phase != "nothalt"), "Halt bei {t} ms");
        nah(l.status.winkel.unwrap(), l.sim.nabe(), 0.002);
    }
}

/// Ohne Referenz, Seite des Halbmonds aber im Arduino gespeichert: nie zum nahen Anschlag hin.
#[test]
fn ohne_referenz_nie_in_den_anschlag() {
    for halbmond in [1.0, -1.0] {
        for umgekehrt in [false, true] {
            for start in [168.0, -168.0] {
                for grad in [10.0, -10.0] {
                    // immer wieder «Hier ist 0°»: so liess sich der kleine Bereich bis zum Anschlag verschieben
                    let mut plan = vec![];
                    for i in 0..4 {
                        plan.push((1000 + i * 6000, Befehl::HierNull));
                        plan.push((1500 + i * 6000, Befehl::FahreUm { grad, tempo: 3.0 }));
                    }
                    let mut a = aufbau(start, 26_000, plan);
                    a.sim.halbmond = halbmond;
                    a.sim.schalter_setzen();
                    let r = if umgekehrt { -1.0 } else { 1.0 };
                    a.sim.n0 = codiere((halbmond * r) as i8, umgekehrt, 'X');
                    let l = a.los();
                    let was = format!("Start {start}, {grad}°, Halbmond {halbmond}, umgekehrt {umgekehrt}: Nabe {}", l.sim.nabe());
                    assert!(!l.sim.am_anschlag, "{was}");
                    if grad * r * start > 0.0 {
                        nah(l.sim.nabe(), start, 0.01);
                        assert!(l.status.meldung.unwrap().was.contains("Anschlag"), "{was}");
                    } else {
                        assert!(l.sim.nabe().abs() < 130.0, "Zur Mitte muss es gehen. {was}");
                    }
                }
            }
        }
    }
}

#[test]
fn ohne_referenz_haelt_an_der_flanke() {
    let mut a = aufbau(0.0, 9000, vec![(1000, Befehl::FahreUm { grad: 10.0, tempo: 3.0 })]);
    a.sim.n0 = codiere(1, false, 'X');
    let l = a.los();
    assert!(l.sim.nabe() >= 3.5 && l.sim.nabe() < 4.5, "{}", l.sim.nabe());
}

/// Passt der Schalter nicht zum Winkel, stimmt die Stellung nicht mehr: anhalten statt weiterfahren.
/// Nicht erkennbar bleibt ein Versatz, solange J1 auf derselben Seite der Flanke weiterfährt.
#[test]
fn widerspruch_zum_schalter_haelt_an() {
    for (versatz, winkel) in [(40.0, 130.0), (40.0, -130.0), (-40.0, 130.0)] {
        let mut a = aufbau(0.0, 90_000, vec![(1000, Befehl::Referenz), (50_000, Befehl::FahreZu { winkel, tempo: 6.0 })]);
        a.eingriffe.push((49_000, Box::new(move |s| s.versatz += versatz)));
        let l = a.los();
        assert!(!l.sim.am_anschlag && l.sim.nabe().abs() < 60.0, "{versatz} {winkel}: {}", l.sim.nabe());
        assert!(!l.status.referenziert);
        assert!(l.status.meldung.unwrap().was.contains("passt nicht"));
    }
    // Draht fällt während der Fahrt ab
    let mut a = aufbau(0.0, 90_000, vec![(1000, Befehl::Referenz), (50_000, Befehl::FahreZu { winkel: -130.0, tempo: 6.0 })]);
    a.eingriffe.push((55_000, Box::new(|s| s.draht_ab = true)));
    let l = a.los();
    assert!(!l.status.referenziert && l.sim.nabe() > -40.0, "{}", l.sim.nabe());
}

/// Nach verlorenen Schritten korrigiert sich die Stellung an der Flanke, die Fahrt läuft weiter.
#[test]
fn verlorene_schritte_werden_an_der_flanke_korrigiert() {
    for halbmond in [1.0, -1.0] {
        for versatz in [8.0, -8.0, 5.0, -5.0, 0.0] {
            for (hin, zurueck) in [(60.0, -40.0), (-60.0, 40.0)] {
                let mut a = aufbau(0.0, 110_000, vec![(1000, Befehl::Referenz),
                    (50_000, Befehl::FahreZu { winkel: hin, tempo: 12.0 }), (70_000, Befehl::FahreZu { winkel: zurueck, tempo: 12.0 })]);
                a.sim.halbmond = halbmond;
                a.sim.schalter_setzen();
                a.eingriffe.push((65_000, Box::new(move |s| s.versatz += versatz)));
                let l = a.los();
                let was = format!("Halbmond {halbmond}, Versatz {versatz}, nach {zurueck}: Nabe {} {:?}", l.sim.nabe(), l.status.meldung);
                assert!(l.status.referenziert, "{was}");
                assert!((l.sim.nabe() - zurueck).abs() < 1.0, "{was}");
                assert_eq!(l.status.meldung.is_some(), versatz != 0.0, "{was}");
            }
        }
    }
}

/// Im Stand von Hand gedrückt: Die Stellung bleibt, wie sie ist.
#[test]
fn rolle_von_hand_verschiebt_die_stellung_nicht() {
    let mut a = aufbau(0.0, 60_000, vec![(1000, Befehl::Referenz), (50_000, Befehl::FahreZu { winkel: 2.0, tempo: 6.0 })]);
    a.eingriffe.push((54_000, Box::new(|s| s.draht_ab = true)));
    a.eingriffe.push((56_000, Box::new(|s| s.draht_ab = false)));
    let l = a.los();
    nah(l.status.winkel.unwrap(), 2.0, 0.02);
    nah(l.sim.nabe(), 2.0, 0.06);
}

#[test]
fn ohne_anschlagschutz_faehrt_der_nutzer_so_weit_er_will() {
    // mit Referenz über die Grenze hinaus, die Schrittprüfung bleibt trotzdem begrenzt
    for w in [171.0, -171.0] {
        let l = aufbau(0.0, 90_000, vec![(1000, Befehl::Referenz), (50_000, Befehl::Schutz { an: false }),
            (51_000, Befehl::FahreZu { winkel: w, tempo: 12.0 })]).los();
        nah(l.sim.nabe(), w, 0.1);
        assert!(l.status.referenziert && !l.status.schutz);
    }
    let l = aufbau(0.0, 100_000, vec![(1000, Befehl::Referenz), (50_000, Befehl::Schutz { an: false }),
        (51_000, Befehl::Pruefung { grad: 180.0, runden: 1, tempo: 12.0 })]).los();
    assert!(!l.sim.am_anschlag);
    // ohne Referenz in beide Richtungen
    for grad in [30.0, -30.0] {
        let mut a = aufbau(-60.0, 30_000, vec![(1000, Befehl::Schutz { an: false }), (2000, Befehl::FahreUm { grad, tempo: 3.0 })]);
        a.sim.n0 = codiere(1, false, 'X');
        nah(a.los().sim.nabe(), -60.0 + grad, 0.1);
    }
    // Schalter widerspricht: kein Halt, an der Flanke wird die Stellung korrigiert
    let mut a = aufbau(0.0, 110_000, vec![(1000, Befehl::Referenz), (50_000, Befehl::Schutz { an: false }),
        (51_000, Befehl::FahreZu { winkel: 60.0, tempo: 12.0 }), (70_000, Befehl::FahreZu { winkel: -40.0, tempo: 12.0 })]);
    a.eingriffe.push((65_000, Box::new(|s| s.versatz -= 25.0)));
    let l = a.los();
    assert!(l.status.referenziert);
    nah(l.sim.nabe(), -40.0, 1.0);
    // wieder eingeschaltet gilt die Grenze sofort
    let l = aufbau(0.0, 90_000, vec![(1000, Befehl::Referenz), (50_000, Befehl::Schutz { an: false }),
        (50_500, Befehl::Schutz { an: true }), (51_000, Befehl::FahreZu { winkel: 170.0, tempo: 12.0 })]).los();
    nah(l.sim.nabe(), GRENZE_REF, 0.1);
}

/// Vor der Grenze wird J1 nach aussen langsamer, zurück zur Mitte fährt er normal los.
#[test]
fn vor_der_grenze_langsamer() {
    let tempo_ab = |grad_ab: f64, winkel: f64| {
        let mut a = aufbau(0.0, 120_000, vec![(1000, Befehl::Referenz), (50_000, Befehl::FahreZu { winkel, tempo: 12.0 }),
            (80_000, Befehl::FahreZu { winkel: 0.0, tempo: 12.0 })]);
        // ab dem Winkel `grad_ab` nach aussen das grösste Tempo neu messen
        for t in (50_000..79_000).step_by(10) {
            a.eingriffe.push((t, Box::new(move |s| if s.nabe().abs() < grad_ab { s.v_max = 0.0 })));
        }
        let hoechst = std::rc::Rc::new(std::cell::Cell::new(0.0));
        let h = hoechst.clone();
        a.eingriffe.push((79_500, Box::new(move |s| { h.set(s.v_max); s.v_max = 0.0 })));
        let l = a.los();
        assert!(!l.sim.am_anschlag);
        nah(l.sim.nabe(), 0.0, 0.1);
        nah(l.sim.v_max, 12.0, 0.1);
        hoechst.get()
    };
    for w in [GRENZE_REF, -GRENZE_REF, 500.0] {
        let v = tempo_ab(GRENZE_REF - 5.0, w);
        assert!(v > 1.5 && v < 6.0, "{v}");
        let v = tempo_ab(GRENZE_REF - 1.0, w);
        assert!(v > 1.0 && v < 3.2, "{v}");
    }
}
