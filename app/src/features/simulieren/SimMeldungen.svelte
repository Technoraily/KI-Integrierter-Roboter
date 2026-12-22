<script lang="ts">
  import Symbol from '../../ui/Symbol.svelte'
  import Begriff from '../../ui/Begriff.svelte'
  // Linke Seite im Schritt «Simulieren» (Planung 5.4): Ergebnis der Prüfung und Meldungsliste.
  // Ein Klick springt zum Zeitpunkt und wählt den Schritt.
  import type { Simulation } from '../../core/sim/simulation'
  import type { ProjektT } from '../../core/project/schema'
  import { alleSchritte } from '../../core/project/punkte'
  import { SYMBOL } from '../aufbauen/symbole'
  import { schrittText } from '../programmieren/texte'
  import { zahlText } from '../../ui/zahl'

  let { sim, projekt, start, gewaehlt, onspringen, onstart }: {
    sim: Simulation | null
    projekt: ProjektT
    start: number[]
    gewaehlt: string | null
    onspringen: (t: number, schritt: string) => void
    onstart: () => void
  } = $props()

  // Nummer wie in der Schrittliste (1, 2, 2.1 …)
  const nummern = $derived.by(() => {
    const m = new Map<string, string>()
    const lauf = (l: ProjektT['aufgaben'][number]['schritte'], vor: string) =>
      l.forEach((s, i) => {
        const n = vor ? `${vor}.${i + 1}` : String(i + 1)
        m.set(s.id, n)
        if (s.typ === 'wiederholen') lauf(s.schritte, n)
      })
    lauf(projekt.aufgaben[0]?.schritte ?? [], '')
    return m
  })
  const schritte = $derived(new Map(alleSchritte(projekt.aufgaben[0]?.schritte ?? []).map((s) => [s.id, s])))
  const leer = $derived(!(projekt.aufgaben[0]?.schritte.length))
</script>

<div class="sim">
  <section class="ergebnis" class:ok={sim && !leer && sim.fehler === 0} class:rot={sim && sim.fehler > 0}>
    <h2>Prüfung <Begriff titel="Geprüft wird" text="Gelenkgrenzen, Reichweite, Armhaltung, Gelenktempo, Singularitäten, Schutzzonen und Kollision. Die Kollision ist nur grob gerechnet." /></h2>
    {#if leer}
      <p>Kein Programm</p>
    {:else if !sim}
      <p>Rechnet …</p>
    {:else if sim.fehler === 0}
      <p class="gross"><Symbol name="haken" /> Keine Fehler{sim.warnungen ? ` · ${sim.warnungen} Warnung${sim.warnungen > 1 ? 'en' : ''}` : ''}</p>
    {:else}
      <p class="gross">{sim.fehler} Fehler{sim.warnungen ? ` · ${sim.warnungen} Warnung${sim.warnungen > 1 ? 'en' : ''}` : ''}</p>
    {/if}
    <p class="start">
      Start {start.map((w) => zahlText(w, 0)).join(' · ')}°
      <button onclick={onstart} class="ikon" title="Aktuelle Stellung als Start übernehmen" aria-label="Aktuelle Stellung als Start übernehmen"><Symbol name="neuladen" /></button>
    </p>
  </section>

  {#if sim && sim.meldungen.length}
    <ol class="meldungen" aria-label="Meldungen">
      {#each sim.meldungen as m}
        {@const s = schritte.get(m.schritt)}
        <li>
          <button class="meldung {m.art}" class:gewaehlt={gewaehlt === m.schritt} onclick={() => onspringen(m.von, m.schritt)}>
            <svg viewBox="0 0 20 20" aria-label={m.art === 'fehler' ? 'Fehler' : 'Warnung'}>
              {#if m.art === 'fehler'}<path d="M10 2.5 A7.5 7.5 0 1 0 10.01 2.5 M7 7 L13 13 M13 7 L7 13" />{:else}<path d={SYMBOL.warnung} />{/if}
            </svg>
            <span class="wo">Schritt {nummern.get(m.schritt) ?? '?'}{s ? ` · ${schrittText(s, projekt)}` : ''}</span>
            <span class="zeit">{zahlText(m.von)} s</span>
            <span class="was">{m.was}</span>
            <span class="tun">{m.tun}</span>
          </button>
        </li>
      {/each}
    </ol>
    {#if sim.meldungen.some((m) => /ingularität/.test(m.was + m.tun))}<p class="leer"><Begriff begriff="singularitaet" wort="Singularität" /></p>{/if}
  {/if}
</div>

<style>
  section { padding: 12px; border-bottom: 1px solid var(--linie); }
  h2 { margin: 0 0 6px; font: 600 16px/1.2 var(--schrift-schmal); }
  p { margin: 0 0 4px; font-size: 13px; }
  .gross { font: 600 18px var(--schrift-schmal); }
  .ergebnis { border-left: 6px solid var(--linie); }
  .ergebnis.ok { border-left-color: var(--text); }
  .ergebnis.rot { border-left-color: var(--fehler); }
  .ergebnis.rot .gross { color: var(--fehler); }
  .start { margin-top: 8px; color: var(--text-leise); font: 500 12px var(--schrift-schmal); display: flex; gap: 8px; align-items: center; }
  .start button {
    height: 22px;
    padding: 0 8px;
    border: 1px solid var(--text-leise);
    border-radius: var(--r-feld);
    background: var(--flaeche-2);
    color: var(--text);
    font: 500 12px var(--schrift-schmal);
    cursor: pointer;
  }
  ol { margin: 0; padding: 0; list-style: none; }
  .meldung {
    display: grid;
    grid-template-columns: 18px 1fr auto;
    gap: 2px 8px;
    width: 100%;
    padding: 8px 12px;
    border: 0;
    border-bottom: 1px solid var(--linie);
    background: none;
    color: var(--text);
    text-align: left;
    cursor: pointer;
  }
  .meldung:hover { background: var(--flaeche-2); }
  .meldung.gewaehlt { box-shadow: inset 3px 0 0 var(--text); }
  svg { grid-row: span 3; width: 18px; height: 18px; fill: none; stroke-width: 1.6; stroke-linecap: round; stroke-linejoin: round; }
  .fehler svg { stroke: var(--fehler); }
  .warnung svg { stroke: var(--warnung-text); }
  .wo { font: 600 13px var(--schrift-schmal); overflow: hidden; text-overflow: ellipsis; white-space: nowrap; }
  .zeit { font: 500 12px var(--schrift-schmal); color: var(--text-leise); }
  .was { grid-column: 2 / 4; font-size: 13px; }
  .tun { grid-column: 2 / 4; font-size: 12px; color: var(--text-leise); }
  .leer { padding: 12px; color: var(--text-leise); }
</style>
