<script lang="ts">
  // Punkte des Projekts (M3): aktuelle Flanschlage speichern, umbenennen, neu setzen, anfahren, löschen.
  // Jede Änderung ist rückgängig zu machen (Strg+Z).
  import type { Projektsteuerung } from './projekt.svelte'
  import { weltLage } from '../../core/project/punkte'
  import { SYMBOL } from '../aufbauen/symbole'

  let { steuerung, q, anfahren }: { steuerung: Projektsteuerung; q: number[]; anfahren: (id: string) => void } = $props()

  let bearbeitet = $state<string | null>(null)
  const fmt = (v: number) => Math.round(v).toString().replace('-', '−')

  function fertig(id: string, e: Event) {
    steuerung.punktUmbenennen(id, (e.currentTarget as HTMLInputElement).value)
    bearbeitet = null
  }
</script>

<section class="punkte">
  <div class="kopf">
    <h2>Punkte</h2>
    <button class="haupt" onclick={() => steuerung.punktSpeichern(q)} disabled={steuerung.nurLesen} title="Aktuelle Flanschlage als Punkt speichern (P)">
      <svg viewBox="0 0 20 20" aria-hidden="true"><circle cx="10" cy="10" r="5" /><path d="M10 1.5 V6 M10 14 V18.5 M1.5 10 H6 M14 10 H18.5" /></svg>
      Punkt hier speichern
    </button>
  </div>
  {#if steuerung.projekt.punkte.length === 0}
    <p class="leise leer">Noch keine Punkte. Arm hinfahren und «Punkt hier speichern» drücken. Der Punkt merkt sich Lage und Armhaltung (Lösungszweig).</p>
  {:else}
    <ul>
      {#each steuerung.projekt.punkte as p (p.id)}
        {@const w = weltLage(steuerung.projekt, p)}
        <li>
          <svg class="kreuz" viewBox="0 0 20 20" aria-hidden="true"><circle cx="10" cy="10" r="4" /><path d="M10 3 V17 M3 10 H17" /></svg>
          {#if bearbeitet === p.id}
            <!-- svelte-ignore a11y_autofocus -->
            <input value={p.name} autofocus onblur={(e) => fertig(p.id, e)}
              onkeydown={(e) => { if (e.key === 'Enter') fertig(p.id, e); if (e.key === 'Escape') { e.stopPropagation(); bearbeitet = null } }} />
          {:else}
            <button class="name" class:gewaehlt={steuerung.auswahl === p.id} onclick={() => (steuerung.auswahl = p.id)} ondblclick={() => (bearbeitet = p.id)}
              title="Klick wählt, Doppelklick benennt um{p.bezug ? ' · wandert mit dem Objekt' : ''}">{#if p.bezug}<svg class="bezug" viewBox="0 0 20 20" aria-label="an Objekt gebunden"><path d={SYMBOL.bezug} /></svg>{/if}{p.name}</button>
          {/if}
          <span class="lage zahl leise" title="x, y, z in mm (Welt) · Schulter {p.zweig.schulter}, Ellbogen {p.zweig.ellbogen}, Hand {p.zweig.hand}">
            {#if w}{fmt(w.xyz[0])} · {fmt(w.xyz[1])} · {fmt(w.xyz[2])}{:else}Objekt fehlt{/if}
          </span>
          <button class="klein" onclick={() => anfahren(p.id)} title="Anfahren (Gelenkfahrt)" aria-label="{p.name} anfahren">
            <svg viewBox="0 0 20 20" aria-hidden="true"><path class="voll" d="M6 4 L15 10 L6 16 Z" /></svg>
          </button>
          <button class="klein" onclick={() => steuerung.punktErsetzen(p.id, q)} disabled={steuerung.nurLesen} title="Auf aktuelle Lage neu setzen" aria-label="{p.name} neu setzen">
            <svg viewBox="0 0 20 20" aria-hidden="true"><circle cx="10" cy="10" r="4" /><path d="M10 2 V6 M10 14 V18 M2 10 H6 M14 10 H18" /><circle class="voll" cx="10" cy="10" r="1.5" /></svg>
          </button>
          <button class="klein" onclick={() => steuerung.punktLoeschen(p.id)} disabled={steuerung.nurLesen} title="Löschen (rückgängig mit Strg+Z)" aria-label="{p.name} löschen">
            <svg viewBox="0 0 20 20" aria-hidden="true"><path d="M5 5 L15 15 M15 5 L5 15" /></svg>
          </button>
        </li>
      {/each}
    </ul>
  {/if}
</section>

<style>
  .punkte {
    padding: 12px;
    border-bottom: 1px solid var(--linie);
  }
  .kopf {
    display: flex;
    align-items: center;
    justify-content: space-between;
    margin-bottom: 8px;
  }
  h2 { margin: 0; font: 600 16px/1.2 var(--schrift-schmal); }
  svg {
    width: 16px;
    height: 16px;
    fill: none;
    stroke: currentColor;
    stroke-width: 1.5;
    stroke-linecap: round;
    stroke-linejoin: round;
  }
  .voll { fill: currentColor; stroke: none; }
  .haupt {
    display: flex;
    align-items: center;
    gap: 6px;
    height: 26px;
    padding: 0 10px 0 8px;
    border: 0;
    border-radius: var(--r-feld);
    background: var(--aktiv);
    color: var(--auf-aktiv);
    font: 600 14px var(--schrift-schmal);
    cursor: pointer;
  }
  .haupt:disabled { opacity: 0.4; cursor: default; }
  .leer { margin: 0; font-size: 12px; }
  ul { margin: 0; padding: 0; list-style: none; }
  li {
    display: grid;
    grid-template-columns: 18px 1fr auto 24px 24px 24px;
    align-items: center;
    gap: 4px;
    height: 30px;
    border-bottom: 1px solid var(--linie);
  }
  li:last-child { border-bottom: 0; }
  .kreuz { color: var(--text-leise); }
  .bezug { width: 13px; height: 13px; margin-right: 3px; vertical-align: -2px; }
  .name.gewaehlt { text-decoration: underline; text-decoration-thickness: 2px; text-underline-offset: 3px; }
  .name {
    overflow: hidden;
    padding: 0;
    border: 0;
    background: none;
    text-align: left;
    text-overflow: ellipsis;
    white-space: nowrap;
    font: 500 14px var(--schrift);
    cursor: pointer;
  }
  input {
    min-width: 0;
    height: 24px;
    padding: 0 4px;
    border: 1px solid var(--text);
    border-radius: var(--r-feld);
    background: var(--flaeche-2);
    color: var(--text);
    font: 500 14px var(--schrift);
  }
  .lage { font: 500 13px var(--schrift-schmal); white-space: nowrap; }
  .klein {
    display: grid;
    place-items: center;
    width: 24px;
    height: 22px;
    padding: 0;
    border: 1px solid var(--text-leise);
    border-radius: var(--r-feld);
    background: var(--flaeche-2);
    cursor: pointer;
  }
  .klein:hover { border-color: var(--text); }
  .klein:disabled { opacity: 0.4; cursor: default; }
</style>
