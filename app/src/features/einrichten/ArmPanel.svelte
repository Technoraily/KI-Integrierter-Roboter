<script lang="ts">
  // Einrichten (Planung 5.1, 13): Arm verbinden und J1 prüfen. Schritt für Schritt führt Assistent.svelte.
  import HalteTaste from '../../ui/HalteTaste.svelte'
  import Umschalter from '../../ui/Umschalter.svelte'
  import Zahlfeld from '../../ui/Zahlfeld.svelte'
  import { zahlText } from '../../ui/zahl'
  import { SIMULATION, type ArmVerbindung } from './arm.svelte'

  let { arm, onassistent }: { arm: ArmVerbindung; onassistent: () => void } = $props()
  const s = $derived(arm.status)

  let wahl = $state('')
  $effect(() => {
    const da = arm.anschluesse
    if (wahl !== SIMULATION && !da.some((a) => a.port === wahl)) wahl = (da.find((a) => a.arduino) ?? da[0])?.port ?? SIMULATION
  })

  let tempoWahl = $state(3)
  const tempo = $derived(Math.min(tempoWahl, s.tempo_max))
  const tempi = $derived([1, 3, 6, 12].filter((t) => t <= s.tempo_max))
  let schritt = $state<number | null>(1)
  let ziel = $state(0)
  let refFrage = $state(false)
  let grad = $state(90)
  let runden = $state(3)

  const bereit = $derived(s.phase === 'bereit')
  const frei = $derived(bereit && !arm.faehrt)
  // Die Wahl bleibt gespeichert und gilt nach jedem Verbinden wieder
  let schutz = $state(localStorage.getItem('arm-anschlagschutz-168') !== 'aus')
  const schutzFalsch = $derived(frei && s.schutz !== schutz)
  $effect(() => {
    if (schutzFalsch) arm.befehl({ art: 'schutz', an: schutz })
  })
  function schutzWahl(an: boolean) {
    schutz = an
    localStorage.setItem('arm-anschlagschutz-168', an ? 'an' : 'aus')
  }
  /** Weg in mm bei 300 mm Abstand von der J1-Achse (Planung 13) */
  const weg = (g: number) => zahlText((Math.abs(g) * 300 * Math.PI) / 180)
  const w1 = (g: number) => (g < 0 ? '−' : '') + Math.abs(g).toFixed(1).replace('.', ',')
  const TUT = { halten: 'fährt', fahren: 'fährt', referenz: 'Referenzfahrt', pruefung: 'Schrittprüfung', programm: 'Programm' }
  const PHASE = { getrennt: 'getrennt', verbindet: 'verbindet …', bereit: 'bereit', stumm: 'keine Antwort', nothalt: 'Not-Halt' }

  function druck(r: 1 | -1) {
    if (schritt === null) arm.halten(r, tempo)
    else arm.befehl({ art: 'fahre_um', grad: r * schritt, tempo })
  }
  function los() {
    if (schritt === null) arm.halt()
  }
  $effect(() => {
    if (!frei) refFrage = false
  })
</script>

<section>
  <h2>Arm verbinden</h2>
  {#if !arm.verfuegbar}
    <p class="leise">Der Arm lässt sich nur im App-Fenster verbinden (fenster-starten.cmd), nicht im Browser.</p>
  {:else if s.phase === 'getrennt'}
    <div class="reihe">
      <select bind:value={wahl} aria-label="Anschluss">
        {#each arm.anschluesse as a}<option value={a.port}>{a.titel}{a.arduino ? ' · Arduino?' : ''}</option>{/each}
        <option value={SIMULATION}>Simulation (ohne Arduino)</option>
      </select>
      <button onclick={() => arm.suche()}>Neu suchen</button>
    </div>
    <p class="leise">Vorher: Not-Aus griffbereit, Bereich um den Arm frei, 24 V ein. Der Arduino startet beim Verbinden neu.</p>
    <button class="haupt" onclick={() => arm.verbinden(wahl)}>Verbinden</button>
    <button onclick={onassistent}>Mit Assistent</button>
  {:else}
    <div class="reihe">
      <span class="wo"><strong>{s.port}</strong> · {PHASE[s.phase]}</span>
      <button onclick={() => arm.befehl({ art: 'trennen' })}>Trennen</button>
    </div>
    {#if s.phase === 'nothalt'}
      <button class="haupt" onclick={() => arm.befehl({ art: 'quittieren' })}>Quittieren</button>
    {/if}
  {/if}
</section>

{#if bereit && s.winkel !== null}
  <section aria-label="Achse J1">
    <div class="reihe">
      <h2>J1</h2>
      <span class="leise">{s.taetigkeit ? TUT[s.taetigkeit] : 'steht'}{s.pruefung && s.pruefung.abweichung === null ? ` ${s.pruefung.runde}/${s.pruefung.runden}` : ''}</span>
    </div>
    <div class="stellung"><span class="winkel" data-testid="j1-winkel">{w1(s.winkel)}°</span>
      <span class="leise">{s.referenziert ? '0° = Mitte' : 'nicht referenziert: 0° = Stellung beim Verbinden'}</span></div>
    <svg class="balken" viewBox="-175 0 350 18" preserveAspectRatio="none" aria-hidden="true">
      <rect x="-173" y="7" width="346" height="4" class="ganz" />
      <rect x={-Math.min(173, s.grenze)} y="7" width={2 * Math.min(173, s.grenze)} height="4" class="erlaubt" />
      <rect x={s.winkel - 1.5} y="1" width="3" height="16" class="zeiger" />
    </svg>
    <div class="optionen breit2">
      <span class="leise">Anschlagschutz</span>
      <Umschalter name="Anschlagschutz" werte={[true, false]} wert={schutz} onwahl={schutzWahl} beschriftung={(x) => (x ? 'an' : 'aus')} />
    </div>
    {#if !s.schutz}<p class="leise">Schutz aus: J1 fährt bis in den Anschlag (bei ca. ±173°), wenn du nicht loslässt. Davor höchstens 3 °/s wählen.</p>
    {:else}<p class="leise">Erlaubt: ±{s.grenze}°{s.referenziert ? ', das ist 5° vor dem Anschlag. Davor wird J1 langsamer.' : s.halbmond === 0 ? ' ab der Stellung beim Verbinden. Die Anschläge sind noch unbekannt: Nabe von Hand in die Mitte stellen.' : `, nur nach ${(s.schalter ? -s.halbmond : s.halbmond) > 0 ? 'Plus' : 'Minus'}, bis der Endschalter wechselt. Alles Weitere nach der Referenzfahrt.`}</p>{/if}
    <p class="schalter"><span class="lampe" class:an={s.schalter}></span>Endschalter {s.schalter ? 'gedrückt' : 'frei'}</p>

    <div class="optionen">
      <span class="leise">Schritt</span>
      <Umschalter name="Schritt" werte={[0.1, 1, 10, null]} wert={schritt} onwahl={(x) => (schritt = x)} beschriftung={(x) => (x === null ? 'halten' : `${String(x).replace('.', ',')}°`)} />
    </div>
    <div class="optionen">
      <span class="leise">Tempo</span>
      <Umschalter name="Tempo" werte={tempi} wert={tempo} onwahl={(x) => (tempoWahl = x)} beschriftung={(x) => `${x} °/s`} />
    </div>
    <div class="fahren" class:zu={!bereit}>
      <HalteTaste richtung={-1} titel="Arm J1 minus" ondruck={() => druck(-1)} onlos={los} />
      <span class="leise">{schritt === null ? `gedrückt halten · ${weg(tempo)} mm/s` : `${String(schritt).replace('.', ',')}° = ${weg(schritt)} mm`}<br />in 300 mm Abstand zur Achse</span>
      <HalteTaste richtung={1} titel="Arm J1 plus" ondruck={() => druck(1)} onlos={los} />
    </div>
    <div class="reihe">
      <Zahlfeld wert={ziel} einheit="°" beschriftung="Ziel" onwert={(v) => (ziel = v)} />
      <button disabled={!frei} onclick={() => arm.befehl({ art: 'fahre_zu', winkel: ziel, tempo })}>Hinfahren</button>
      <button disabled={!frei} onclick={() => arm.befehl({ art: 'fahre_zu', winkel: 0, tempo })}>Auf 0°</button>
    </div>
    {#if arm.faehrt}<button class="breit" onclick={() => arm.halt()}>Sanft anhalten</button>{/if}
  </section>

  <section>
    <h2>Referenzfahrt</h2>
    {#if refFrage}
      <div class="frage">
        <p>Der Endschalter meldet <strong>{s.schalter ? 'gedrückt' : 'frei'}</strong>. Schau auf die Rolle: Stimmt das?</p>
        {#if s.halbmond === 0}
          <p>Erste Referenzfahrt: Die Nabe muss ungefähr in der <strong>Mitte</strong> stehen (±30°). J1 sucht mit 6 °/s bis 40° nach beiden Seiten.</p>
        {:else}
          <p>J1 dreht mit 6 °/s nach <strong>{(s.schalter ? -s.halbmond : s.halbmond) > 0 ? 'Plus' : 'Minus'}</strong>, höchstens bis zur Mitte des Bereichs. Kabel frei?</p>
        {/if}
        <p class="leise">Meldet der Schalter falsch, fährt J1 in den Anschlag. Dann nicht starten.</p>
        <div class="reihe">
          <button class="haupt" onclick={() => { refFrage = false; arm.befehl({ art: 'referenz' }) }}>Stimmt, starten</button>
          <button onclick={() => (refFrage = false)}>Abbrechen</button>
        </div>
      </div>
    {:else}
      <p class="leise">Sucht die Flanke des Halbmonds und fährt in die Mitte.</p>
      <button class:haupt={!s.referenziert} disabled={!frei} onclick={() => (refFrage = true)}>{s.referenziert ? 'Neu referenzieren' : 'Referenzfahrt'}</button>
    {/if}
  </section>

  <section>
    <h2>Schrittprüfung</h2>
    <p class="leise">Fährt hin und her und misst danach die Flanke nochmals. So zeigt sich, ob der Motor Schritte verliert.</p>
    <div class="reihe">
      <Zahlfeld wert={grad} einheit="°" beschriftung="±" min={1} onwert={(v) => (grad = Math.min(168, v))} />
      <Zahlfeld wert={runden} einheit="mal" beschriftung="Runden" min={1} stellen={0} onwert={(v) => (runden = Math.min(100, Math.round(v)))} />
      <button disabled={!frei || !s.referenziert} onclick={() => arm.befehl({ art: 'pruefung', grad, runden, tempo })}>Starten</button>
    </div>
    {#if s.pruefung?.abweichung != null}
      {@const a = s.pruefung.abweichung}
      <!-- Verlorene Schritte kommen in Vierergruppen: 4 × 1,8° / 20 = 0,36°. Darunter ist es Messstreuung. -->
      <p class="ergebnis" class:schlecht={Math.abs(a) >= 0.2} data-testid="pruefung">
        <strong>{Math.abs(a) < 0.2 ? 'Keine Schritte verloren' : 'Schritte verloren'}</strong>
        Abweichung {zahlText(a, 2)}° = {weg(a)} mm in 300 mm Abstand
      </p>
    {/if}
  </section>

  <section>
    <details>
      <summary>Drehrichtung, Endschalter-Stift, Protokoll</summary>
      <p>Bei Plus muss sich J1 von oben gesehen gegen den Uhrzeigersinn drehen, wie im Bild rechts.</p>
      <button disabled={!frei} onclick={() => arm.befehl({ art: 'umkehren' })}>Drehrichtung umkehren</button>
      <span class="leise">jetzt {s.umgekehrt ? 'umgekehrt' : 'normal'}</span>
      <p class="reihe">Signaldraht am Shield
        <Umschalter name="Endschalter-Stift" werte={['X', 'Y', 'Z']} wert={s.stift} onwahl={(x) => frei && arm.befehl({ art: 'stift', stift: x })} beschriftung={(x) => ({ X: 'X−', Y: 'Y−', Z: 'SpnEn' })[x] ?? x} />
      </p>
      {#if !s.referenziert}<button disabled={!frei} onclick={() => arm.befehl({ art: 'hier_null' })}>Hier ist 0°</button>{/if}
      <pre>{arm.protokoll.join('\n')}</pre>
    </details>
  </section>
{/if}

<style>
  section { padding: 12px; border-bottom: 1px solid var(--linie); }
  h2 { margin: 0 0 6px; font: 600 16px/1.2 var(--schrift-schmal); }
  p { margin: 0 0 8px; font-size: 13px; }
  .reihe { display: flex; align-items: center; gap: 6px; margin-bottom: 8px; }
  .reihe h2, .reihe .wo { flex: 1; margin: 0; }
  .reihe :global(.feld) { flex: 1; min-width: 0; }
  select { flex: 1; min-width: 0; }
  select, button {
    height: 28px;
    padding: 0 10px;
    border: 1px solid var(--text-leise);
    border-radius: var(--r-feld);
    background: var(--flaeche-2);
    color: var(--text);
    font: 500 13px var(--schrift-schmal);
  }
  button { cursor: pointer; white-space: nowrap; }
  button:hover:enabled { border-color: var(--text); }
  button:disabled { opacity: 0.45; cursor: default; }
  button.haupt { background: var(--aktiv); color: var(--auf-aktiv); border-color: var(--aktiv); font-weight: 600; }
  button.breit { width: 100%; }
  .stellung { display: flex; align-items: baseline; gap: 10px; }
  .winkel { font: 600 34px/1.1 var(--schrift-schmal); font-variant-numeric: tabular-nums; min-width: 96px; }
  .balken { display: block; width: 100%; height: 18px; margin: 4px 0; }
  .ganz { fill: var(--linie); }
  .erlaubt { fill: var(--text-leise); }
  .zeiger { fill: var(--text); }
  .schalter { display: flex; align-items: center; gap: 8px; }
  .lampe { width: 12px; height: 12px; border: 1.5px solid var(--text); border-radius: 50%; }
  .lampe.an { background: var(--text); }
  .optionen { display: grid; grid-template-columns: 48px 1fr; align-items: center; margin-bottom: 8px; font-size: 12px; justify-items: start; }
  .breit2 { grid-template-columns: 96px 1fr; }
  .fahren { display: grid; grid-template-columns: 64px 1fr 64px; align-items: center; gap: 8px; margin-bottom: 8px; text-align: center; font-size: 12px; }
  .fahren :global(button) { width: 64px; height: 40px; }
  .frage, .ergebnis { border-left: 4px solid var(--text); padding-left: 10px; }
  .frage .reihe { margin-bottom: 0; }
  .ergebnis strong { display: block; }
  .ergebnis.schlecht { border-color: var(--fehler); }
  .ergebnis.schlecht strong { color: var(--fehler); }
  summary { cursor: pointer; font-size: 13px; margin-bottom: 8px; }
  pre { max-height: 180px; overflow: auto; margin: 8px 0 0; padding: 6px; background: var(--flaeche-2); font: 11px/1.4 var(--schrift-mono); white-space: pre-wrap; }
</style>
