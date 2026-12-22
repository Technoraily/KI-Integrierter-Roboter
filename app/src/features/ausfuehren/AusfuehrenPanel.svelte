<script lang="ts">
  // Ausführen (Planung 5.5, M7): das geprüfte Programm abfahren. Heute ist nur J1 gebaut: J1 fährt am Gerät,
  // J2 bis J6 und der Greifer laufen zur gleichen Zeit im 3D-Bild mit.
  import Umschalter from '../../ui/Umschalter.svelte'
  import { zahlText } from '../../ui/zahl'
  import { alleSchritte } from '../../core/project/punkte'
  import type { ProjektT } from '../../core/project/schema'
  import type { Simulation } from '../../core/sim/simulation'
  import type { Zeitplan } from '../../core/programm/zeitplan'
  import type { ArmVerbindung } from '../einrichten/arm.svelte'
  import { schrittText } from '../programmieren/texte'

  let { arm, sim, plan, projekt, freigegeben, anteil = $bindable(), onstart, onschritt }: {
    arm: ArmVerbindung
    /** laufendes oder startbereites Programm */
    sim: Simulation | null
    plan: Zeitplan | null
    projekt: ProjektT
    freigegeben: boolean
    anteil: number
    onstart: (messen: boolean) => void
    onschritt: (i: number) => void
  } = $props()

  const s = $derived(arm.status)
  const lauf = $derived(s.lauf)
  const aktiv = $derived(s.taetigkeit === 'programm')
  const bereit = $derived(s.phase === 'bereit' && s.referenziert && !arm.faehrt)
  let frage = $state(false)
  let messen = $state(true)
  const wer = $derived(s.simulation ? 'J1 (simuliert)' : 'J1')
  const schritte = $derived(alleSchritte(projekt.aufgaben[0]?.schritte ?? []))
  const PHASE = { anfahrt: 'fährt zum Start', laeuft: 'läuft', pause: 'Pause', messen: 'misst J1 nach', fertig: 'fertig', abgebrochen: 'abgebrochen' }
  const zeitSim = $derived(lauf && plan ? lauf.zeit / plan.dehnung : 0)
  $effect(() => {
    if (!bereit || !freigegeben) frage = false
  })
  const mm = (g: number) => zahlText((Math.abs(g) * 300 * Math.PI) / 180)
</script>

<section aria-label="Programm ausführen">
  <h2>Ausführen</h2>
  {#if aktiv && lauf}
    <p class="phase" data-testid="lauf-phase">{PHASE[lauf.phase]}</p>
    <progress max={lauf.dauer} value={lauf.zeit} aria-label="Fortschritt"></progress>
    <p class="leise">{zahlText(lauf.zeit)} von {zahlText(lauf.dauer)} s · Abstand zum Zeitplan höchstens {zahlText(lauf.folge_max, 2)}°</p>
    <div class="reihe">
      {#if lauf.phase === 'pause'}
        <button class="haupt" onclick={() => arm.befehl({ art: 'weiter' })}>Weiter</button>
        <button onclick={() => arm.befehl({ art: 'abbruch' })}>Abbrechen</button>
      {:else}
        <button class="haupt breit" onclick={() => arm.halt()}>{lauf.phase === 'laeuft' ? 'Pause' : 'Anhalten'}</button>
      {/if}
    </div>
    <p class="leise">Fensterwechsel und Schrittwechsel halten {wer} ebenfalls an.</p>
  {:else}
    {#if !arm.verbunden}
      <p>Kein Arm verbunden. Auch «Simulation (ohne Arduino)» geht.</p>
      <button class="haupt" onclick={() => onschritt(0)}>Zu Einrichten</button>
    {:else if !s.referenziert}
      <p>{wer} ist noch nicht referenziert.</p>
      <button class="haupt" onclick={() => onschritt(0)}>Zur Referenzfahrt</button>
    {:else if !freigegeben || !plan}
      <p>Gesperrt: Es braucht ein Programm, das die Simulation ohne Fehler besteht.</p>
      <button class="haupt" onclick={() => onschritt(sim?.proben.length ? 3 : 2)}>{sim?.proben.length ? 'Zu Simulieren' : 'Zu Programmieren'}</button>
    {:else if frage}
      <div class="frage">
        <p><strong>{wer} fährt jetzt von selbst</strong> zwischen {zahlText(plan.min, 0)}° und {zahlText(plan.max, 0)}°, rund {zahlText(plan.dauer, 0)} s lang.</p>
        <p>Bereich und Kabel frei? Not-Aus-Pilz in Reichweite?</p>
        <div class="reihe">
          <button class="haupt" onclick={() => { frage = false; onstart(messen) }}>Ja, starten</button>
          <button onclick={() => (frage = false)}>Abbrechen</button>
        </div>
      </div>
    {:else}
      <p>{s.simulation ? 'J1 fährt am nachgebildeten Arduino' : 'J1 fährt am Gerät'}. J2 bis J6 sind noch nicht gebaut und bewegen sich nur im 3D-Bild.</p>
      <div class="optionen">
        <span class="leise">Tempo</span>
        <Umschalter name="Programmtempo" werte={[0.25, 0.5, 1]} wert={anteil} onwahl={(x) => (anteil = x)} beschriftung={(x) => `${x * 100} %`} />
      </div>
      <p class="leise">Dauer {zahlText(plan.dauer, 0)} s, J1 höchstens 12 °/s{plan.dehnung > 1.05 ? ` (${zahlText(plan.dehnung)}-mal langsamer als in der Simulation)` : ''}.</p>
      <label><input type="checkbox" bind:checked={messen} /> Danach J1 am Endschalter nachmessen</label>
      <button class="haupt breit" disabled={!bereit} onclick={() => (frage = true)}>Start</button>
    {/if}
  {/if}
</section>

{#if lauf && (lauf.phase === 'fertig' || lauf.phase === 'abgebrochen')}
  <section aria-label="Ergebnis">
    <h2>Letzter Lauf</h2>
    <div class="ergebnis" class:schlecht={lauf.phase === 'abgebrochen' || Math.abs(lauf.abweichung ?? 0) >= 0.2} data-testid="lauf-ergebnis">
      {#if lauf.phase === 'abgebrochen'}
        <strong>Abgebrochen</strong> nach {zahlText(lauf.zeit)} s.
      {:else}
        <strong>{lauf.abweichung === null ? 'Programm fertig' : Math.abs(lauf.abweichung) < 0.2 ? 'Fertig, keine Schritte verloren' : 'Fertig, aber Schritte verloren'}</strong>
        <p>Abstand zum Zeitplan: höchstens {zahlText(lauf.folge_max, 2)}° ({mm(lauf.folge_max)} mm in 300 mm Abstand)</p>
        {#if lauf.abweichung !== null}<p>Endschalter danach: {zahlText(lauf.abweichung, 2)}° ({mm(lauf.abweichung)} mm)</p>{/if}
      {/if}
    </div>
  </section>
{/if}

<section>
  <h2>Ablauf</h2>
  {#if !schritte.length}<p class="leise">Noch keine Schritte.</p>{/if}
  <ol>
    {#each sim?.abschnitte ?? [] as a (a.schritt)}
      {@const x = schritte.find((y) => y.id === a.schritt)}
      {@const jetzt = aktiv && lauf?.phase !== 'messen' && zeitSim >= a.von && zeitSim < a.bis}
      <li class:jetzt aria-current={jetzt ? 'step' : undefined}>{x ? schrittText(x, projekt) : a.schritt}{#if lauf && lauf.phase !== 'abgebrochen' && (lauf.phase === 'fertig' || lauf.phase === 'messen' || zeitSim >= a.bis)}<span class="ok" aria-label="erledigt">✓</span>{/if}</li>
    {/each}
  </ol>
</section>

<style>
  section { padding: 12px; border-bottom: 1px solid var(--linie); }
  h2 { margin: 0 0 6px; font: 600 16px/1.2 var(--schrift-schmal); }
  p { margin: 0 0 8px; font-size: 13px; }
  .phase { font: 600 26px/1.1 var(--schrift-schmal); }
  progress { width: 100%; height: 8px; accent-color: var(--text); margin-bottom: 6px; }
  .reihe { display: flex; gap: 6px; margin-bottom: 8px; }
  .optionen { display: grid; grid-template-columns: 56px 1fr; align-items: center; justify-items: start; margin-bottom: 8px; font-size: 12px; }
  label { display: flex; align-items: center; gap: 6px; margin-bottom: 10px; font-size: 13px; }
  button { height: 32px; padding: 0 12px; border: 1px solid var(--text-leise); border-radius: var(--r-feld); background: var(--flaeche-2); color: var(--text); font: 500 14px var(--schrift-schmal); cursor: pointer; white-space: nowrap; }
  button:hover:enabled { border-color: var(--text); }
  button:disabled { opacity: 0.45; cursor: default; }
  button.haupt { background: var(--aktiv); color: var(--auf-aktiv); border-color: var(--aktiv); font-weight: 600; }
  button.breit { width: 100%; }
  .frage, .ergebnis { border-left: 4px solid var(--text); padding-left: 10px; font-size: 13px; }
  .frage .reihe { margin-bottom: 0; }
  .ergebnis strong { display: block; margin-bottom: 4px; }
  .ergebnis p { margin-bottom: 4px; }
  .ergebnis.schlecht { border-color: var(--fehler); }
  .ergebnis.schlecht strong { color: var(--fehler); }
  ol { margin: 0; padding-left: 22px; font-size: 13px; }
  li { padding: 3px 6px; }
  li.jetzt { background: var(--aktiv); color: var(--auf-aktiv); font-weight: 600; }
  li.jetzt::marker { color: var(--text); }
  .ok { margin-left: 6px; }
</style>
