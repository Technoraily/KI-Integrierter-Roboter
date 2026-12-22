<script lang="ts">
  import Schrittleiste from './Schrittleiste.svelte'
  import Meldungsleiste from './Meldungsleiste.svelte'
  import Viewport from '../viewport/Viewport.svelte'
  import JogPanel from '../features/jog/JogPanel.svelte'
  import { profil } from '../core/robot/profil'
  import { Jog, type Meldung } from '../core/jog/jog'
  import { t } from '../i18n/de-CH'
  import Typenschild from '../features/typenschild/Typenschild.svelte'
  import GelenkKarte from '../features/gelenkkarte/GelenkKarte.svelte'
  import PunktePanel from '../features/projekt/PunktePanel.svelte'
  import Projektkopf from '../features/projekt/Projektkopf.svelte'
  import KiAnzeige from '../features/ki/KiAnzeige.svelte'
  import { KiSchnittstelle } from '../features/ki/ki.svelte'
  import { WERKZEUGPROFILE, werkzeugStart, werkzeugVon } from '../core/robot/werkzeuge'
  import Befehlspalette from '../features/palette/Befehlspalette.svelte'
  import { Projektsteuerung } from '../features/projekt/projekt.svelte'
  import { befehle, kombination } from '../features/palette/befehle.svelte'
  import { matrixAusLage, weltLage } from '../core/project/punkte'
  import { zoneAus, zoneMitte } from '../core/zelle/zelle'
  import type { ArmSzene, Ansicht } from '../viewport/armszene'
  import { onMount } from 'svelte'
  import ZellenListe from '../features/aufbauen/ZellenListe.svelte'
  import Eigenschaften from '../features/aufbauen/Eigenschaften.svelte'
  import Werkzeugleiste from '../features/aufbauen/Werkzeugleiste.svelte'
  import ProgrammPanel from '../features/programmieren/ProgrammPanel.svelte'
  import ProgrammEigenschaften from '../features/programmieren/ProgrammEigenschaften.svelte'
  import { berechneAblauf, flanschPunkt } from '../core/programm/ablauf'
  import { SCHRITT_NAME } from '../features/programmieren/texte'
  import { probeBei, pruefwert, simuliere, type Simulation } from '../core/sim/simulation'
  import SimMeldungen from '../features/simulieren/SimMeldungen.svelte'
  import SimWerte from '../features/simulieren/SimWerte.svelte'
  import SimZeitleiste from '../features/simulieren/SimZeitleiste.svelte'
  import { untrack } from 'svelte'
  import { ArmVerbindung } from '../features/einrichten/arm.svelte'
  import ArmPanel from '../features/einrichten/ArmPanel.svelte'
  import AusfuehrenPanel from '../features/ausfuehren/AusfuehrenPanel.svelte'
  import { zeitplan } from '../core/programm/zeitplan'
  import Assistent from '../features/einrichten/Assistent.svelte'
  import ErsteAufgabe from '../features/einstieg/ErsteAufgabe.svelte'
  import Tastenhilfe from '../features/einstieg/Tastenhilfe.svelte'
  import Umschalter from '../ui/Umschalter.svelte'
  import { einstellungen, type Darstellung, type Stufe } from '../ui/einstellungen.svelte'
  import NotHalt from '../features/einrichten/NotHalt.svelte'

  // Arbeitsstellung: J3 und J5 gebeugt, damit keine Handgelenk-Singularität (Planung 10.2a)
  const ARBEIT = [0, 30, 60, 0, 60, 0]

  // Stellung über die Adresse vorgeben, z. B. ?q=0,30,60,0,60,0 (für Screenshots und Tests)
  const ausAdresse = new URLSearchParams(location.search).get('q')?.split(',').map(Number)
  const start = ausAdresse?.length === 6 && ausAdresse.every(Number.isFinite) ? ausAdresse : [0, 0, 0, 0, 0, 0]

  const jog = new Jog(start)
  let schritt = $state(0)
  let winkel = $state([...start])
  let jogMeldung = $state<Meldung | null>(null)
  const projekt = new Projektsteuerung()
  // Echter Arm (Achstest J1): eigene Stellung, getrennt vom simulierten Arm der übrigen Schritte
  const arm = new ArmVerbindung()
  const armAnsicht = $derived(schritt === 0 && arm.verbunden)
  const armBetrieb = $derived(!arm.verbunden ? null : arm.status.simulation ? 'J1 simuliert' : 'J1 verbunden')
  // Schritt gewechselt: der Arm fährt nie unbeobachtet weiter (ein Programm macht Pause)
  $effect(() => {
    void schritt
    untrack(() => arm.halt())
  })
  // KI-Schnittstelle (Planung 12.5): wirkt nur auf Projekt und simulierten Arm
  const ki = new KiSchnittstelle(projekt, {
    q: () => [...winkel],
    setzen: (q) => stellung(q),
    beschaeftigt: () => jog.aktiv(),
    nurLesen: () => schritt === 4 || (arm.verbunden && !arm.status.simulation),
    masse: (d) => projekt.modellInfo.get(d)?.masse,
  })
  // Bewegungsmeldungen haben Vorrang vor Projektmeldungen
  const meldung = $derived(arm.meldung ?? jogMeldung ?? projekt.meldung)
  let paletteOffen = $state(false)
  let tastenOffen = $state(false)
  let assistent = $state(false)
  // Erste Aufgabe (M8): beim ersten Start da, nach «Ausblenden» nur noch über die Befehle
  let aufgabeDa = $state(localStorage.getItem('erste-aufgabe') !== 'weg')
  function aufgabeZeigen(da: boolean) {
    aufgabeDa = da
    localStorage.setItem('erste-aufgabe', da ? 'da' : 'weg')
  }
  const beispiel = () => projekt.beispiel(() => {
    stellung([...ARBEIT])
    aufgabeZeigen(true)
  })
  let szene = $state.raw<ArmSzene | null>(null)
  let griffModus = $state<'translate' | 'rotate'>('translate')
  const aufbauen = $derived(schritt === 1)
  const programmieren = $derived(schritt === 2)
  let reiter = $state<'schritte' | 'punkte'>('schritte')
  let punktSetzen = $state(false)

  // Simulation (M6, Planung 5.4): rechnet nach jeder Änderung neu (kurz verzögert), auch ausserhalb
  // des Schritts, damit die Schrittleiste den Stand zeigt und «Ausführen» gesperrt bleibt.
  const simulieren = $derived(schritt === 3)
  let simStart = $state([...start])
  let sim = $state.raw<Simulation | null>(null)
  let simZeit = $state(0)
  let simSpielt = $state(false)
  $effect(() => {
    // pruefwert liest das ganze Projekt: so rechnet der Effekt auch nach Änderungen an Ort und Stelle neu
    pruefwert(projekt.projekt, simStart)
    const p = $state.snapshot(projekt.projekt) as typeof projekt.projekt
    const s = [...simStart]
    const masse = (d: string) => projekt.modellInfo.get(d)?.masse
    const h = setTimeout(() => (sim = simuliere(p, s, masse)), untrack(() => sim) ? 150 : 0)
    return () => clearTimeout(h)
  })
  // Freigabe nur für genau diesen Stand (Prüfwert) und ohne Fehler
  const freigegeben = $derived(!!sim && sim.proben.length > 0 && sim.fehler === 0 && sim.pruefwert === pruefwert(projekt.projekt, simStart))
  // Ausführen (M7): J1 fährt am Gerät nach dem Zeitplan, die übrigen Achsen laufen im Bild zur selben Zeit mit
  const ausfuehren = $derived(schritt === 4)
  let anteil = $state(1)
  let laufSim = $state.raw<Simulation | null>(null) // Stand beim Start, gilt bis zum nächsten Start
  let laufAnteil = $state(1)
  const laeuft = $derived(arm.status.taetigkeit === 'programm')
  // Ergebnis nur zeigen, solange das Programm noch dasselbe ist
  const zeigtLauf = $derived(!!arm.status.lauf && !!laufSim && (laeuft || laufSim === sim))
  const runSim = $derived(zeigtLauf ? laufSim : sim)
  const runAnteil = $derived(zeigtLauf ? laufAnteil : anteil)
  const plan = $derived(runSim ? zeitplan(runSim, runAnteil) : null)
  const startPlan = $derived(sim ? zeitplan(sim, anteil) : null)
  function programmStarten(messen: boolean) {
    if (!freigegeben || !sim || !startPlan) return
    laufSim = sim
    laufAnteil = anteil
    arm.befehl({ art: 'programm', punkte: startPlan.punkte, messen })
  }
  const probe = $derived(
    sim && simulieren ? probeBei(sim, simZeit)
      : ausfuehren && runSim ? probeBei(runSim, zeigtLauf && plan ? arm.status.lauf!.zeit / plan.dehnung : 0)
      : null,
  )
  const j1 = $derived(arm.verbunden ? arm.status.winkel : null)
  // Beim Betreten: Start = Stellung des Arms, Schieber an den Anfang
  $effect(() => {
    if (!simulieren) return void (simSpielt = false)
    untrack(() => {
      if (winkel.some((w, i) => Math.abs(w - simStart[i]) > 1e-6)) simStart = [...winkel]
      simZeit = 0
    })
  })
  // Abspielen in Echtzeit
  $effect(() => {
    if (!simSpielt || !sim) return
    let vorher = 0
    let id = requestAnimationFrame(function schritt(jetzt) {
      if (vorher) simZeit = Math.min(sim!.dauer, simZeit + (jetzt - vorher) / 1000)
      vorher = jetzt
      if (simZeit >= sim!.dauer) simSpielt = false
      else id = requestAnimationFrame(schritt)
    })
    return () => cancelAnimationFrame(id)
  })
  const merk = $derived([
    null,
    null,
    null,
    !sim || !(projekt.projekt.aufgaben[0]?.schritte.length)
      ? null
      : sim.fehler
        ? { text: `✕ ${sim.fehler}`, art: 'fehler' as const, titel: `${sim.fehler} Fehler in der Simulation` }
        : sim.warnungen
          ? { text: `⚠ ${sim.warnungen}`, art: 'warnung' as const, titel: `${sim.warnungen} Warnungen, keine Fehler` }
          : { text: '✓', art: 'ok' as const, titel: 'Simulation ohne Meldungen' },
    freigegeben ? null : { text: 'gesperrt', art: 'gesperrt' as const, titel: 'Erst ein fehlerfreies Programm simulieren' },
  ])
  function springen(t: number, schrittId: string) {
    simSpielt = false
    simZeit = t
    projekt.auswahl = schrittId
  }

  const einstieg = $derived({
    projekt: projekt.projekt,
    bewegt: winkel.some((w, i) => Math.abs(w - start[i]) > 0.5) && winkel.some((w, i) => Math.abs(w - ARBEIT[i]) > 0.5),
    simuliert: simulieren && freigegeben,
    ausgefuehrt: arm.status.lauf?.phase === 'fertig',
  })

  // Programm: Bewegungen, Dauer und Kurzprüfung ab der aktuellen Stellung (Planung 6.4)
  const ablauf = $derived(berechneAblauf(projekt.projekt, winkel))
  $effect(() => {
    if (!szene) return
    if (simulieren || ausfuehren) {
      const s = simulieren ? sim : runSim
      szene.setzeSimBahn(s ? s.proben.map((x) => x.p) : [], s ? s.proben.map((x) => x.zustand) : [])
      return
    }
    szene.setzeBahn(
      programmieren
        ? ablauf.bewegungen.flatMap((b) => (b.art === 'ptp' || b.art === 'linear' ? [{ a: flanschPunkt(b.von), b: flanschPunkt(b.q), art: b.art, gewaehlt: b.schritt === projekt.auswahl }] : []))
        : [],
    )
  })
  $effect(() => {
    szene?.setzeFlaechenModus(programmieren && punktSetzen)
  })
  // Punkte in Weltlage (wandern mit ihrem Objekt), der gewählte grösser
  const punktLagen = $derived(projekt.projekt.punkte.flatMap((x) => {
    const w = weltLage(projekt.projekt, x)
    return w ? [{ id: x.id, m: matrixAusLage(w) }] : []
  }))

  $effect(() => {
    szene?.setzeTeilLagen(probe ? probe.teile : [])
  })
  // Zelle in 3D nachführen (M4); im Schritt «Aufbauen» mit Auswahl und Griffen
  $effect(() => {
    szene?.setzeZelle(projekt.projekt.zelle, projekt.dateien, projekt.auswahl, aufbauen && !projekt.nurLesen)
    szene?.setzeArmGriff(!simulieren && !ausfuehren && !armAnsicht)
  })
  // Werkzeug: in der Simulation laut Probe (am Flansch oder im Ständer), sonst Zustand beim Programmstart
  $effect(() => {
    if (probe) {
      const w = probe.werkzeug
      void szene?.setzeWerkzeug(w ? (WERKZEUGPROFILE[w.profil] ?? null) : null, w?.lage ?? null)
      return
    }
    const s = werkzeugStart(projekt.projekt)
    void szene?.setzeWerkzeug(s?.profil ?? null, s?.lage ? matrixAusLage(s.lage) : null)
  })
  $effect(() => {
    szene?.setzeGriffModus(griffModus)
  })
  $effect(() => {
    szene?.setzeDunkel(einstellungen.dunkel)
  })
  function szeneBereit(s: ArmSzene) {
    szene = s
    s.onAuswahl = (id) => (projekt.auswahl = id)
    s.onFlaeche = (id, punkt, normale) => {
      projekt.punktAufFlaeche(id, punkt, normale, winkel)
      punktSetzen = false
    }
    s.onObjektGezogen = (id, xyz, rz) => {
      const z = projekt.projekt.zelle.zonen.find((x) => x.id === id)
      if (z) {
        const m = zoneMitte(z)
        projekt.zoneAendern(id, 'Schutzzone verschieben', (x) => void (x.box = zoneAus(xyz, m.groesse)))
      } else projekt.objektAendern(id, griffModus === 'rotate' ? 'Drehen' : 'Verschieben', (o) => {
        o.lage.xyz = xyz
        if (griffModus === 'rotate') o.lage.rpy[2] = rz
      })
    }
  }
  function modellDrop(e: DragEvent) {
    if (!aufbauen) return
    e.preventDefault()
    for (const f of e.dataTransfer?.files ?? []) void projekt.modellImportieren(f)
  }
  let grafik = $state('')
  let hervor = $state<number | null>(null) // Gelenk unter der Maus, in Karte und Liste gleich

  // Bewegungstakt: läuft nur, solange sich etwas bewegt
  let takt = 0
  let zuletzt = 0
  function laufe(jetzt: number) {
    const dt = zuletzt ? (jetzt - zuletzt) / 1000 : 1 / 60
    zuletzt = jetzt
    if (jog.takt(dt)) winkel = [...jog.q]
    jogMeldung = jog.meldung
    if (jog.aktiv()) takt = requestAnimationFrame(laufe)
    else {
      takt = 0
      zuletzt = 0
    }
  }
  function anstossen() {
    jogMeldung = jog.meldung
    if (!takt) takt = requestAnimationFrame(laufe)
  }

  function stellung(q: number[]) {
    jog.setzeStellung(q)
    winkel = [...jog.q]
    jogMeldung = null
  }

  function griff(p: [number, number, number] | null) {
    jog.folge(p)
    anstossen()
  }

  // Tastatur (Planung 6.5): Pfeile x/y, Bild↑/↓ z; nur im Modus «Gerade»
  const TASTEN: Record<string, [number, 1 | -1]> = {
    ArrowRight: [0, 1], ArrowLeft: [0, -1], ArrowUp: [1, 1], ArrowDown: [1, -1], PageUp: [2, 1], PageDown: [2, -1],
  }
  /** Fährt der echte Arm, halten Esc und Leertaste ihn an, vor allen anderen Kürzeln (Planung 7.1). */
  function notHaltTaste(e: KeyboardEvent) {
    if (!arm.faehrt || e.repeat || (e.key !== 'Escape' && e.key !== ' ')) return
    e.preventDefault()
    e.stopImmediatePropagation()
    arm.notHalt()
  }
  function taste(e: KeyboardEvent, runter: boolean) {
    if (runter && !e.repeat && kuerzel(e)) return
    const ziel = e.target as HTMLElement
    if (runter && tastenOffen) return // Loslassen muss immer ankommen
    // Simulieren: Leertaste spielt, ← → springen (auch wenn der Zeitschieber den Fokus hat)
    if (simulieren && runter && sim && !ziel.closest('textarea, [contenteditable], input:not([type="range"])')) {
      const sprung = e.shiftKey ? 1 : 0.1
      if (e.key === ' ') {
        e.preventDefault()
        if (simZeit >= sim.dauer) simZeit = 0
        simSpielt = !simSpielt
        return
      }
      if (e.key === 'ArrowLeft' || e.key === 'ArrowRight') {
        e.preventDefault()
        simSpielt = false
        simZeit = Math.min(sim.dauer, Math.max(0, simZeit + (e.key === 'ArrowLeft' ? -sprung : sprung)))
        return
      }
      if (e.key === 'Home' || e.key === 'End') {
        e.preventDefault()
        simSpielt = false
        simZeit = e.key === 'Home' ? 0 : sim.dauer
        return
      }
      if (e.key === 'Escape') {
        simSpielt = false
        return
      }
    }
    if (ziel.closest('input, textarea, [role="slider"], [contenteditable]')) return
    if (e.key === 'Escape') {
      if (runter && (aufbauen || programmieren) && !jog.aktiv()) {
        if (punktSetzen) punktSetzen = false
        else projekt.auswahl = null
      }
      jog.halt(true)
      anstossen()
      return
    }
    // Programmieren: Entf löscht Schritt oder Punkt, Alt+↑/↓ verschiebt den Schritt
    if (runter && programmieren && projekt.auswahl && !projekt.nurLesen) {
      if ((e.key === 'Delete' || e.key === 'Backspace') && !e.ctrlKey) {
        e.preventDefault()
        projekt.entfernen(projekt.auswahl)
        return
      }
      if (e.altKey && (e.key === 'ArrowUp' || e.key === 'ArrowDown') && projekt.auswahl.startsWith('s_')) {
        e.preventDefault()
        projekt.schrittVerschieben(projekt.auswahl, e.key === 'ArrowUp' ? -1 : 1)
        return
      }
    }
    // Aufbauen: Entf löscht, V verschiebt, D dreht (nur ohne Strg/Alt)
    if (runter && aufbauen && !e.ctrlKey && !e.altKey && !e.metaKey) {
      if ((e.key === 'Delete' || e.key === 'Backspace') && projekt.auswahl && !projekt.nurLesen) {
        e.preventDefault()
        projekt.entfernen(projekt.auswahl)
        return
      }
      if (e.key === 'v' || e.key === 'V') return void (griffModus = 'translate')
      if (e.key === 'd' || e.key === 'D') return void (griffModus = 'rotate')
    }
    const b = TASTEN[e.key]
    if (!b || jog.modus !== 'kartesisch' || simulieren || ausfuehren || armAnsicht) return
    e.preventDefault()
    if (e.repeat) return
    if (runter) {
      jog.druecke(b[0], b[1])
      anstossen()
    } else jog.loslassen(b[0])
  }
  function anfahren(id: string) {
    const q = projekt.stellungVon(id)
    if (!q) return
    jog.fahreZu(q)
    anstossen()
  }

  // Alle Befehle für Palette und Kürzel (Planung 6.6)
  const ansichtBefehl = (a: Ansicht) => ({ id: `ansicht-${a}`, titel: `Ansicht ${t.ansicht[a]}`, gruppe: 'Ansicht', ausfuehren: () => szene?.ansicht(a) })
  onMount(() => {
    const ab = befehle.anmelden([
      { id: 'neu', titel: 'Neues Projekt', gruppe: 'Projekt', kuerzel: 'Strg+N', ausfuehren: () => projekt.neu() },
      { id: 'oeffnen', titel: 'Projekt öffnen …', gruppe: 'Projekt', kuerzel: 'Strg+O', ausfuehren: () => projekt.oeffnen() },
      { id: 'speichern', titel: 'Speichern', gruppe: 'Projekt', kuerzel: 'Strg+S', ausfuehren: () => void projekt.speichern(), moeglich: () => !projekt.nurLesen },
      { id: 'speichern-unter', titel: 'Speichern unter …', gruppe: 'Projekt', kuerzel: 'Strg+Umschalt+S', ausfuehren: () => void projekt.speichernUnter() },
      { id: 'rueckgaengig', titel: 'Rückgängig', gruppe: 'Bearbeiten', kuerzel: 'Strg+Z', ausfuehren: () => projekt.rueckgaengig(), moeglich: () => projekt.verlauf.kannZurueck },
      { id: 'wiederholen', titel: 'Wiederholen', gruppe: 'Bearbeiten', kuerzel: 'Strg+Umschalt+Z', ausfuehren: () => projekt.wiederholen(), moeglich: () => projekt.verlauf.kannVor },
      { id: 'wiederholen-y', titel: 'Wiederholen', gruppe: 'Bearbeiten', kuerzel: 'Strg+Y', ausfuehren: () => projekt.wiederholen(), moeglich: () => projekt.verlauf.kannVor },
      { id: 'verdoppeln', titel: 'Schritt verdoppeln', gruppe: 'Programm', kuerzel: 'Strg+D', ausfuehren: () => projekt.schrittVerdoppeln(projekt.auswahl!), moeglich: () => programmieren && !!projekt.auswahl?.startsWith('s_') && !projekt.nurLesen },
      ...(['fahren', 'pickplace', 'greifer', 'warten', 'wiederholen'] as const).map((a) => ({ id: `schritt-neu-${a}`, titel: `Schritt hinzufügen: ${SCHRITT_NAME[a]}`, gruppe: 'Programm', ausfuehren: () => { schritt = 2; reiter = 'schritte'; projekt.schrittHinzu(a) }, moeglich: () => !projekt.nurLesen })),
      { id: 'punkt-flaeche', titel: 'Punkt auf Objekt setzen', gruppe: 'Punkte', ausfuehren: () => { schritt = 2; reiter = 'punkte'; punktSetzen = true }, moeglich: () => !projekt.nurLesen },
      { id: 'punkt', titel: 'Punkt hier speichern', gruppe: 'Punkte', kuerzel: 'P', ausfuehren: () => projekt.punktSpeichern(winkel), moeglich: () => !projekt.nurLesen },
      { id: 'null', titel: t.nullstellung, gruppe: 'Arm', ausfuehren: () => stellung([0, 0, 0, 0, 0, 0]) },
      { id: 'arbeit', titel: t.arbeitsstellung, gruppe: 'Arm', ausfuehren: () => stellung([...ARBEIT]) },
      { id: 'halt', titel: 'Anhalten', gruppe: 'Arm', kuerzel: 'Esc', ausfuehren: () => { jog.halt(true); anstossen() } },
      ...t.schritte.map((s, i) => ({ id: `schritt-${i + 1}`, titel: `Schritt ${i + 1}: ${s}`, gruppe: 'Ablauf', kuerzel: String(i + 1), ausfuehren: () => (schritt = i) })),
      ...(['iso', 'vorn', 'seite', 'oben'] as Ansicht[]).map(ansichtBefehl),
      { id: 'palette', titel: 'Befehlspalette', gruppe: 'Hilfe', kuerzel: 'Strg+K', ausfuehren: () => (paletteOffen = true) },
      { id: 'tasten', titel: 'Tasten zeigen', gruppe: 'Hilfe', kuerzel: '?', ausfuehren: () => (tastenOffen = true) },
      { id: 'erste-aufgabe', titel: 'Erste Aufgabe zeigen', gruppe: 'Hilfe', ausfuehren: () => aufgabeZeigen(true) },
      { id: 'beispiel', titel: 'Beispiel «Erste Schritte» öffnen', gruppe: 'Hilfe', ausfuehren: beispiel },
      { id: 'assistent', titel: 'Einrichtungs-Assistent starten', gruppe: 'Hilfe', ausfuehren: () => { schritt = 0; assistent = true } },
      { id: 'werkzeug-gabel', titel: 'Werkzeug montieren: Gabelgreifer', gruppe: 'Werkzeug', ausfuehren: () => projekt.werkzeugSetzen('gabelgreifer'), moeglich: () => !projekt.nurLesen && werkzeugVon(projekt.projekt)?.id !== 'gabelgreifer' },
      { id: 'werkzeug-ab', titel: 'Werkzeug abnehmen (blanker Flansch)', gruppe: 'Werkzeug', ausfuehren: () => projekt.werkzeugSetzen(null), moeglich: () => !projekt.nurLesen && !!werkzeugVon(projekt.projekt) },
      { id: 'ki-an', titel: 'KI-Schnittstelle einschalten', gruppe: 'KI', ausfuehren: () => void ki.schalten(true), moeglich: () => ki.verfuegbar && !ki.status.an },
      { id: 'ki-aus', titel: 'KI-Schnittstelle ausschalten und trennen', gruppe: 'KI', ausfuehren: () => void ki.schalten(false), moeglich: () => ki.status.an },
      { id: 'ki-schluessel', titel: 'KI-Schnittstelle: neuer Schlüssel', gruppe: 'KI', ausfuehren: () => void ki.neuerSchluessel(), moeglich: () => ki.status.an },
    ])
    let kiWeg = () => {}
    let armWeg = () => {}
    void arm.starten().then((w) => (armWeg = w))
    void ki.starten().then((w) => (kiWeg = w))
    void projekt.starteAutospeichern()
    // Beim Schliessen ungesicherte Änderungen noch in die Wiederherstellung schreiben
    const weg = () => {
      projekt.merkeFuerNeuladen()
      void projekt.sichern()
    }
    window.addEventListener('beforeunload', weg)
    return () => {
      ab()
      kiWeg()
      armWeg()
      projekt.stoppeAutospeichern()
      window.removeEventListener('beforeunload', weg)
    }
  })

  // Fenstertitel mit Projektname, • = ungespeichert
  $effect(() => {
    document.title = `${projekt.projekt.name}${projekt.verlauf.geaendert ? ' •' : ''} – ${t.app}`
  })

  /** Kürzel mit Strg (und «P») laufen über die Befehlsliste; Ziffern und Pfeile wie bisher. */
  function kuerzel(e: KeyboardEvent): boolean {
    const ziel = e.target as HTMLElement
    const imFeld = !!ziel.closest('input, textarea, [contenteditable]')
    const k = kombination(e)
    if (imFeld && !k.startsWith('Strg+')) return false
    if (k === 'Strg+Z' && imFeld) return false // Rückgängig im Textfeld bleibt beim Feld
    const b = befehle.liste.find((x) => x.kuerzel === k && (k.startsWith('Strg+') || k === 'P' || k === '?'))
    if (!b) return false
    e.preventDefault()
    if (b.moeglich?.() !== false) b.ausfuehren()
    return true
  }

  // Fenster verliert den Fokus: sofort halten (Planung 7.3)
  function fokusWeg() {
    arm.halt()
    jog.halt(true)
    anstossen()
  }
</script>

<svelte:window onkeydowncapture={notHaltTaste} onkeydown={(e) => taste(e, true)} onkeyup={(e) => taste(e, false)} onblur={fokusWeg} />

<Befehlspalette bind:offen={paletteOffen} armFaehrt={() => jog.aktiv()} anhalten={() => { jog.halt(true); anstossen() }} />

<Tastenhilfe bind:offen={tastenOffen} {schritt} />

<div class="fenster" class:mit-rechts={aufbauen || programmieren || simulieren}>
  <header>
    <span class="titel"><Typenschild betrieb={armBetrieb ?? 'Simulation'} /></span>
    <Schrittleiste bind:aktiv={schritt} {merk} />
    <Projektkopf steuerung={projekt} onpalette={() => (paletteOffen = true)} />
    <KiAnzeige {ki} />
    <span class="modus">{armBetrieb ?? t.modusSim}</span>
  </header>

  <aside>
    {#if aufgabeDa && !assistent}<ErsteAufgabe stand={einstieg} onoeffnen={beispiel} onzeigen={(i, r) => { schritt = i; if (r) reiter = r }} onweg={() => aufgabeZeigen(false)} />{/if}
    {#if aufbauen}
      <ZellenListe steuerung={projekt} />
    {:else if simulieren}
      <SimMeldungen {sim} projekt={projekt.projekt} start={simStart} gewaehlt={projekt.auswahl} onspringen={springen} onstart={() => (simStart = [...winkel])} />
    {:else if programmieren}
      <ProgrammPanel steuerung={projekt} {ablauf} q={winkel} {anfahren} bind:reiter bind:punktSetzen />
      <JogPanel {jog} q={winkel} onstellung={stellung} onaenderung={anstossen} {hervor} onhervor={(i) => (hervor = i)} />
    {:else if ausfuehren}
      <AusfuehrenPanel {arm} sim={laeuft ? runSim : sim} plan={laeuft ? plan : startPlan} projekt={projekt.projekt} {freigegeben} bind:anteil onstart={programmStarten} onschritt={(i) => (schritt = i)} />
    {:else}
      {#if assistent}<Assistent {arm} onweg={() => (assistent = false)} onfertig={() => { assistent = false; schritt = 1 }} />{:else}<ArmPanel {arm} onassistent={() => (assistent = true)} />{/if}

    {#if !armAnsicht}
    <GelenkKarte q={winkel} {hervor} onhervor={(i) => (hervor = i)} />
    <JogPanel {jog} q={winkel} onstellung={stellung} onaenderung={anstossen} {hervor} onhervor={(i) => (hervor = i)} />

    <PunktePanel steuerung={projekt} q={winkel} {anfahren} />

    <section class="stellungen">
      <button onclick={() => stellung([0, 0, 0, 0, 0, 0])}>{t.nullstellung}</button>
      <button onclick={() => stellung([...ARBEIT])}>{t.arbeitsstellung}</button>
    </section>
    <p class="hinweis leise">{t.griff} {t.vorschauHinweis2}</p>
    {/if}
    {/if}
  </aside>

  <main ondragover={(e) => { if (aufbauen) e.preventDefault() }} ondrop={modellDrop}>
    {#if aufbauen}<Werkzeugleiste steuerung={projekt} />{/if}
    <Viewport winkel={probe ? (ausfuehren && j1 !== null ? [j1, ...probe.q.slice(1)] : probe.q) : armAnsicht ? [arm.status.winkel ?? 0, ...winkel.slice(1)] : winkel} punkte={punktLagen.map((x) => x.m)} gewaehlt={punktLagen.findIndex((x) => x.id === projekt.auswahl)} onGrafik={(g) => (grafik = g)} onGriff={griff} onBereit={szeneBereit} />
    {#if simulieren}<SimZeitleiste {sim} bind:zeit={simZeit} bind:spielt={simSpielt} gewaehlt={projekt.auswahl} onschritt={(id, von) => springen(von, id)} />{/if}
    {#if arm.verbunden}<NotHalt {arm} />{/if}
    <Meldungsleiste {meldung} onschliessen={() => { arm.meldungWeg(); jog.meldung = null; jogMeldung = null; projekt.meldung = null }} />
  </main>

  {#if simulieren}
    <SimWerte {sim} {probe} projekt={projekt.projekt} />
  {/if}
  {#if programmieren}
    <ProgrammEigenschaften steuerung={projekt} {ablauf} q={winkel} {anfahren} />
  {/if}
  {#if aufbauen}
    <Eigenschaften steuerung={projekt} modus={griffModus} onmodus={(m) => (griffModus = m)} modellInfo={(d) => projekt.modellInfo.get(d) ?? null} />
  {/if}

  <footer>
    <span class="wahl">
      <Umschalter name="Detailstufe" werte={['einfach', 'erweitert'] as Stufe[]} wert={einstellungen.stufe} onwahl={(s) => einstellungen.setzeStufe(s)} beschriftung={(s) => (s === 'einfach' ? 'Einfach' : 'Erweitert')} />
      <Umschalter name="Darstellung" werte={['system', 'hell', 'dunkel'] as Darstellung[]} wert={einstellungen.darstellung} onwahl={(d) => einstellungen.setzeDarstellung(d)} beschriftung={(d) => ({ system: 'wie Windows', hell: 'Hell', dunkel: 'Dunkel' })[d]} />
      <span class="leise">{t.app} · {profil.name}</span>
    </span>
    <span class="leise">{grafik}</span>
  </footer>
</div>

<style>
  .fenster {
    display: grid;
    grid-template-columns: 340px 1fr;
    grid-template-rows: 40px 1fr 30px;
    grid-template-areas: 'kopf kopf' 'seite ansicht' 'fuss fuss';
    height: 100%;
    min-width: 1280px;
    min-height: 600px;
  }
  .fenster.mit-rechts {
    grid-template-columns: 340px 1fr 280px;
    grid-template-areas: 'kopf kopf kopf' 'seite ansicht rechts' 'fuss fuss fuss';
  }
  .fenster > :global(.eigenschaften) { grid-area: rechts; min-height: 0; }
  header {
    grid-area: kopf;
    display: flex;
    align-items: stretch;
    gap: 14px;
    padding: 0 12px;
    background: var(--flaeche-1);
    border-bottom: var(--rand-stark);
  }
  .titel {
    display: flex;
    align-items: center;
    gap: 8px;
    align-self: center;
  }
  .modus {
    align-self: center;
    font: 500 13px var(--schrift-schmal);
    color: var(--text-leise);
    border: 1px solid var(--text-leise);
    border-radius: var(--r-feld);
    padding: 2px 8px;
    white-space: nowrap;
  }
  aside {
    grid-area: seite;
    background: var(--flaeche-1);
    border-right: var(--rand-stark);
    overflow-y: auto;
  }
  section {
    padding: 12px;
    border-bottom: 1px solid var(--linie);
  }
  .stellungen {
    display: flex;
    gap: 6px;
  }
  .stellungen button {
    height: 24px;
    padding: 0 10px;
    border: 1px solid var(--text-leise);
    border-radius: var(--r-feld);
    background: var(--flaeche-2);
    cursor: pointer;
  }
  .stellungen button:hover { border-color: var(--text); }
  .hinweis {
    margin: 0;
    padding: 12px;
    font-size: 11px;
    max-width: 44ch;
  }
  main {
    grid-area: ansicht;
    position: relative;
    display: grid;
    grid-template-rows: 1fr;
    grid-auto-rows: auto;
    min-width: 0;
    min-height: 0;
  }
  .wahl { display: flex; align-items: center; gap: 10px; }
  footer {
    grid-area: fuss;
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: 0 12px;
    font-size: 11px;
    background: var(--flaeche-1);
    border-top: 1px solid var(--linie);
  }
</style>
