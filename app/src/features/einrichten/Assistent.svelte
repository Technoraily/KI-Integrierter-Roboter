<script lang="ts">
  // Einrichtungs-Assistent (Planung 13, M8): zehn Schritte, einer nach dem andern. Er schickt nur dieselben
  // Befehle wie das Einrichten-Feld; begrenzt und überwacht wird im Rust-Kern. Heute gibt es nur J1.
  import { SIMULATION, type ArmVerbindung } from './arm.svelte'
  import { profil } from '../../core/robot/profil'
  import { zahlText } from '../../ui/zahl'

  let { arm, onweg, onfertig }: { arm: ArmVerbindung; onweg: () => void; onfertig: () => void } = $props()
  const s = $derived(arm.status)
  const frei = $derived(s.phase === 'bereit' && !arm.faehrt)

  const TITEL = ['Willkommen', 'Roboter', 'Sicherheit', 'Verbinden', 'Firmware', 'Drehrichtung', 'Referenzfahrt', 'Werkzeug', 'Prüffahrt', 'Fertig']
  let nr = $state(0)
  let echt = $state(false)
  let wahl = $state('')
  let gedreht = $state(false) // J1 hat sich für die Frage nach der Richtung bewegt
  let umgekehrt = $state(false)
  $effect(() => {
    if (!arm.anschluesse.some((a) => a.port === wahl)) wahl = (arm.anschluesse.find((a) => a.arduino) ?? arm.anschluesse[0])?.port ?? ''
  })
  // Getrennt, keine Antwort oder Not-Halt: zurück zum Verbinden
  $effect(() => {
    if (nr > 3 && nr < 9 && s.phase !== 'bereit') nr = 3
  })

  /** Ohne Referenz erlaubt der Kern nur die Richtung zur Mitte (Endschalter gedrückt = Seite des Halbmonds) */
  const zurMitte = $derived((s.halbmond === 0 ? 1 : s.schalter ? -s.halbmond : s.halbmond) > 0 ? 1 : -1)
  let richtung = $state(1)
  function probe() {
    richtung = zurMitte
    gedreht = true
    arm.befehl({ art: 'fahre_um', grad: richtung * 2, tempo: 3 })
  }
  function falsch() {
    arm.befehl({ art: 'umkehren' })
    umgekehrt = true
    gedreht = false
  }
  const abweichung = $derived(s.pruefung?.abweichung ?? null)
  let geprueft = $state(false)
</script>

<section aria-label="Einrichtungs-Assistent">
  <div class="kopf"><span class="leise">Schritt {nr + 1} von {TITEL.length}</span><button onclick={onweg}>Beenden</button></div>
  <progress max={TITEL.length} value={nr + 1} aria-label="Fortschritt"></progress>
  <h2>{TITEL[nr]}</h2>

  {#if nr === 0}
    <p>Der Assistent verbindet den Arm und prüft ihn Schritt für Schritt.</p>
    <button class="haupt" onclick={() => { echt = false; nr = 1 }}>Nur Simulation</button>
    <button disabled={!arm.verfuegbar} onclick={() => { echt = true; nr = 1 }}>Echter Arm</button>
  {:else if nr === 1}
    <p><strong>{profil.name}</strong></p>
    <p>Gebaut ist bisher J1, die Drehung der Basis. J2 bis J6 bewegen sich nur im 3D-Bild.</p>
    <button class="haupt" onclick={() => (nr = 2)}>Weiter</button>
  {:else if nr === 2}
    {#if echt}
      <p>Bereich um den Arm und Kabel frei? Dann 24 V einschalten und den <strong>Not-Aus-Pilz drücken</strong>: Der Strom muss weg sein.</p>
      <p>Danach den Pilz entriegeln und die 24 V wieder einschalten. Der Pilz bleibt in Reichweite.</p>
      <button class="haupt" onclick={() => (nr = 3)}>Strom war weg</button>
      <p class="leise">Blieb der Strom an: 24 V ausstecken, nicht weitermachen und den Not-Aus prüfen.</p>
    {:else}
      <p>In der Simulation bewegt sich nichts Echtes. Beim echten Arm wird hier der Not-Aus-Pilz geprüft: Nur er trennt den Strom.</p>
      <button class="haupt" onclick={() => (nr = 3)}>Weiter</button>
    {/if}
  {:else if nr === 3}
    {#if s.phase === 'bereit'}
      <p>Verbunden: <strong>{s.port}</strong></p>
      <button class="haupt" onclick={() => (nr = 4)}>Weiter</button>
    {:else if arm.verbunden}
      <p>{s.phase === 'nothalt' ? 'Not-Halt ist aktiv.' : 'Verbindet …'}</p>
      {#if s.phase === 'nothalt'}<button class="haupt" onclick={() => arm.befehl({ art: 'quittieren' })}>Quittieren</button>{/if}
      <button onclick={() => arm.befehl({ art: 'trennen' })}>Trennen</button>
    {:else if echt}
      {#if arm.anschluesse.length}
        <select bind:value={wahl} aria-label="Anschluss im Assistenten">
          {#each arm.anschluesse as a}<option value={a.port}>{a.titel}{a.arduino ? ' · Arduino?' : ''}</option>{/each}
        </select>
        <button class="haupt" onclick={() => arm.verbinden(wahl)}>Verbinden</button>
      {:else}<p>Kein Anschluss gefunden. USB-Kabel des Arduino einstecken.</p>{/if}
      <button onclick={() => arm.suche()}>Neu suchen</button>
    {:else}
      <p>Verbindet mit einem nachgebildeten Arduino.</p>
      <button class="haupt" disabled={!arm.verfuegbar} onclick={() => arm.verbinden(SIMULATION)}>Verbinden</button>
    {/if}
  {:else if nr === 4}
    <p>Der Arduino antwortet, und die Einstellungen für J1 sind geladen.</p>
    <button class="haupt" disabled={s.phase !== 'bereit'} onclick={() => (nr = 5)}>Weiter</button>
  {:else if nr === 5}
    {#if !gedreht}
      <p>{umgekehrt ? 'Richtung umgestellt. Nochmals prüfen: ' : ''}J1 dreht sich um 2°, das sind {zahlText((2 * 300 * Math.PI) / 180)} mm in 300 mm Abstand. Schau von oben auf den Arm.</p>
      <button class="haupt" disabled={!frei} onclick={probe}>2° drehen</button>
      {#if s.referenziert}<button onclick={() => (nr = 6)}>Überspringen</button>{/if}
    {:else}
      <p>Hat sich J1 <strong>{richtung > 0 ? 'gegen den Uhrzeigersinn' : 'im Uhrzeigersinn'}</strong> gedreht?</p>
      <button class="haupt" disabled={!frei} onclick={() => (nr = 6)}>Ja</button>
      <button disabled={!frei} onclick={falsch}>Nein, falsch herum</button>
      <button disabled={!frei} onclick={() => (gedreht = false)}>Nicht gesehen, nochmals</button>
    {/if}
  {:else if nr === 6}
    {#if s.referenziert}
      <p>J1 kennt seine Stellung und steht in der Mitte.</p>
      <button class="haupt" disabled={!frei} onclick={() => (nr = 7)}>Weiter</button>
    {:else}
      <p>Der Endschalter meldet <strong>{s.schalter ? 'gedrückt' : 'frei'}</strong>. Schau auf die Rolle: Stimmt das?</p>
      {#if s.halbmond === 0}<p>Erste Referenzfahrt: Die Nabe muss ungefähr in der <strong>Mitte</strong> stehen (±30°).</p>{/if}
      <p>J1 dreht mit 6 °/s bis zur Mitte. Meldet der Schalter falsch, nicht starten, sonst fährt J1 in den Anschlag.</p>
      <button class="haupt" disabled={!frei} onclick={() => arm.befehl({ art: 'referenz' })}>Stimmt, starten</button>
      {#if arm.faehrt}<button onclick={() => arm.halt()}>Anhalten</button>{/if}
    {/if}
  {:else if nr === 7}
    <p>Am Flansch ist kein Werkzeug montiert. Ein Greifer lässt sich später unter «Programmieren» wählen.</p>
    <button class="haupt" onclick={() => (nr = 8)}>Weiter</button>
  {:else if nr === 8}
    {#if geprueft && frei && abweichung !== null}
      <p data-testid="assistent-ergebnis"><strong>{Math.abs(abweichung) < 0.2 ? 'Keine Schritte verloren.' : 'Schritte verloren.'}</strong> Abweichung {zahlText(abweichung, 2)}° ({zahlText((Math.abs(abweichung) * 300 * Math.PI) / 180)} mm in 300 mm Abstand).</p>
      {#if Math.abs(abweichung) >= 0.2}<p>Mechanik und Motorstrom prüfen, dann nochmals.</p>{/if}
      <button class="haupt" onclick={() => (nr = 9)}>Weiter</button>
      <button onclick={() => (geprueft = false)}>Nochmals</button>
    {:else}
      <p>J1 fährt einmal ±20° mit 6 °/s (±{zahlText((20 * 300 * Math.PI) / 180, 0)} mm in 300 mm Abstand) und misst am Endschalter nach.</p>
      {#if arm.faehrt}<button class="haupt" onclick={() => arm.halt()}>Anhalten</button>
      {:else}
        <button class="haupt" disabled={!frei || !s.referenziert} onclick={() => { geprueft = true; arm.befehl({ art: 'pruefung', grad: 20, runden: 1, tempo: 6 }) }}>Prüffahrt starten</button>
        <button onclick={() => (nr = 9)}>Überspringen</button>
        {#if !s.referenziert}<button onclick={() => (nr = 6)}>Zurück zur Referenzfahrt</button>{/if}
      {/if}
    {/if}
  {:else}
    <p>{s.simulation ? 'Der simulierte Arm' : 'J1'} ist bereit.</p>
    <button class="haupt" onclick={onfertig}>Weiter zu Aufbauen</button>
  {/if}
  {#if nr > 0 && nr < 9 && !arm.faehrt}<button class="zurueck" onclick={() => (nr -= 1)}>Zurück</button>{/if}
</section>

<style>
  section { padding: 12px; border-bottom: 1px solid var(--linie); }
  .kopf { display: flex; justify-content: space-between; align-items: center; }
  h2 { margin: 8px 0 6px; font: 600 22px/1.2 var(--schrift-schmal); }
  p { margin: 0 0 8px; font-size: 13px; }
  progress { width: 100%; height: 6px; accent-color: var(--text); }
  select, button { height: 30px; padding: 0 10px; border: 1px solid var(--text-leise); border-radius: var(--r-feld); background: var(--flaeche-2); color: var(--text); font: 500 14px var(--schrift-schmal); margin: 0 4px 6px 0; }
  select { width: 100%; }
  button { cursor: pointer; }
  button:hover:enabled { border-color: var(--text); }
  button:disabled { opacity: 0.45; cursor: default; }
  button.haupt { background: var(--aktiv); color: var(--auf-aktiv); border-color: var(--aktiv); font-weight: 600; }
  .zurueck { display: block; margin-top: 8px; }
</style>
