<script lang="ts">
  // Linke Seite im Schritt «Programmieren» (Planung 5.3, 6.4): Reiter Schritte | Punkte.
  import type { Projektsteuerung } from '../projekt/projekt.svelte'
  import type { Ablauf } from '../../core/programm/ablauf'
  import type { SchrittT } from '../../core/project/schema'
  import PunktePanel from '../projekt/PunktePanel.svelte'
  import { SYMBOL } from '../aufbauen/symbole'
  import { SCHRITT_NAME, schrittText, sekunden, symbolVon } from './texte'

  let { steuerung, ablauf, q, anfahren, reiter = $bindable(), punktSetzen = $bindable() }: {
    steuerung: Projektsteuerung
    ablauf: Ablauf
    q: number[]
    anfahren: (id: string) => void
    reiter: 'schritte' | 'punkte'
    punktSetzen: boolean
  } = $props()

  const prog = $derived(steuerung.projekt.aufgaben[0]?.schritte ?? [])
  let offen = $state<Record<string, boolean>>({})
  const ARTEN: SchrittT['typ'][] = ['fahren', 'pickplace', 'werkzeug', 'greifer', 'warten', 'wiederholen']
  /** Teilschritte = erster zusammenhängender Lauf der Bewegungen dieses Schritts (ohne Wiederholungen) */
  function teile(id: string) {
    const start = ablauf.bewegungen.findIndex((b) => b.schritt === id)
    if (start < 0) return []
    let ende = start
    while (ende < ablauf.bewegungen.length && ablauf.bewegungen[ende].schritt === id) ende++
    return ablauf.bewegungen.slice(start, ende)
  }
  const anteil = (id: string) => (ablauf.gesamt > 0 ? ((ablauf.dauer.get(id) ?? 0) / ablauf.gesamt) * 100 : 0)
  const anzahlProbleme = $derived([...ablauf.probleme.values()].reduce((a, l) => a + l.length, 0))
</script>

<div class="programm">
  <div class="reiter" role="tablist">
    <button role="tab" aria-selected={reiter === 'schritte'} class:aktiv={reiter === 'schritte'} onclick={() => (reiter = 'schritte')}>Schritte</button>
    <button role="tab" aria-selected={reiter === 'punkte'} class:aktiv={reiter === 'punkte'} onclick={() => (reiter = 'punkte')}>Punkte <span class="zahl">{steuerung.projekt.punkte.length}</span></button>
  </div>

  {#if reiter === 'schritte'}
    <section class="schritte">
      {#if prog.length}
        <!-- Zeitleiste: jeder Schritt ein Abschnitt mit der Länge seiner Dauer (Planung 6.4) -->
        <div class="zeitleiste" aria-label="Zeitleiste">
          {#each prog as s, i (s.id)}
            <button class="abschnitt" class:gewaehlt={steuerung.auswahl === s.id} class:problem={ablauf.probleme.has(s.id)}
              style:flex-grow={Math.max(anteil(s.id), 2)} title="{i + 1} {schrittText(s, steuerung.projekt)} · {sekunden(ablauf.dauer.get(s.id))}"
              onclick={() => (steuerung.auswahl = s.id)}>{i + 1}</button>
          {/each}
        </div>
      {/if}

      <ol class="liste" aria-label="Programm">
        {#snippet zeilen(liste: SchrittT[], tiefe: number, vorsatz: string)}
          {#each liste as s, i (s.id)}
            {@const nr = `${vorsatz}${i + 1}`}
            {@const probleme = ablauf.probleme.get(s.id)}
            <li>
              <button class="zeile" class:gewaehlt={steuerung.auswahl === s.id} style:padding-left="{6 + tiefe * 18}px"
                onclick={() => (steuerung.auswahl = s.id)} aria-pressed={steuerung.auswahl === s.id}>
                <span class="nr">{nr}</span>
                <svg viewBox="0 0 20 20" aria-hidden="true"><path d={SYMBOL[symbolVon(s)]} /></svg>
                <span class="text">{schrittText(s, steuerung.projekt)}</span>
                {#if probleme}
                  <svg class="warn" viewBox="0 0 20 20" role="img" aria-label="Problem: {probleme.join(' ')}"><title>{probleme.join('\n')}</title><path d={SYMBOL.warnung} /></svg>
                {/if}
                <span class="dauer">{sekunden(ablauf.dauer.get(s.id))}</span>
              </button>
              {#if s.typ === 'pickplace'}
                <button class="auf" style:margin-left="{30 + tiefe * 18}px" onclick={() => (offen[s.id] = !offen[s.id])} aria-expanded={!!offen[s.id]}>
                  {offen[s.id] ? '▾' : '▸'} {teile(s.id).length} Teilschritte
                </button>
                {#if offen[s.id]}
                  <ol class="teile" style:margin-left="{46 + tiefe * 18}px">
                    {#each teile(s.id) as b}
                      <li><span>{b.text}</span><span class="dauer">{sekunden(Math.round(b.dauer * 10) / 10)}</span></li>
                    {/each}
                  </ol>
                {/if}
              {/if}
              {#if s.typ === 'wiederholen'}
                <ol class="block">
                  {@render zeilen(s.schritte, tiefe + 1, `${nr}.`)}
                  {#if !s.schritte.length}<li class="leise leerblock" style:padding-left="{30 + (tiefe + 1) * 18}px">Block leer: Block wählen und unten einen Schritt hinzufügen.</li>{/if}
                </ol>
              {/if}
            </li>
          {/each}
        {/snippet}
        {@render zeilen(prog, 0, '')}
      </ol>
      {#if !prog.length}
        <p class="leise leer">Noch keine Schritte. Zuerst unter «Punkte» Orte speichern, dann hier z. B. «Pick&Place» hinzufügen.</p>
      {/if}

      <div class="neu" role="toolbar" aria-label="Schritt hinzufügen">
        {#each ARTEN as a}
          <button onclick={() => steuerung.schrittHinzu(a)} disabled={steuerung.nurLesen} aria-label="{SCHRITT_NAME[a]} hinzufügen" title="{SCHRITT_NAME[a]} nach dem gewählten Schritt einfügen">
            <svg viewBox="0 0 20 20" aria-hidden="true"><path d={SYMBOL[a]} /></svg>{SCHRITT_NAME[a]}
          </button>
        {/each}
      </div>
      <p class="summe">
        <span>Dauer gesamt, geschätzt</span><strong class="zahl">{sekunden(ablauf.gesamt)}</strong>
      </p>
      {#if anzahlProbleme}<p class="warnung-text klein">{anzahlProbleme} {anzahlProbleme === 1 ? 'Problem' : 'Probleme'}: Schritte mit ⚠ anklicken.</p>{/if}
    </section>
  {:else}
    <div class="punkte-kopf">
      <button class="flaeche" class:aktiv={punktSetzen} onclick={() => (punktSetzen = !punktSetzen)} aria-pressed={punktSetzen} disabled={steuerung.nurLesen}
        title="Danach in 3D auf ein Objekt klicken: Der Punkt sitzt auf der Fläche, das Werkzeug zeigt senkrecht hinein, und er wandert mit dem Objekt.">
        <svg viewBox="0 0 20 20" aria-hidden="true"><path d={SYMBOL.punktsetzen} /></svg>
        {punktSetzen ? 'Jetzt in 3D auf ein Objekt klicken …' : 'Punkt auf Objekt setzen'}
      </button>
    </div>
    <PunktePanel {steuerung} {q} {anfahren} />
  {/if}
</div>

<style>
  .reiter { display: flex; border-bottom: var(--rand-stark); }
  .reiter button {
    flex: 1;
    height: 36px;
    border: 0;
    background: none;
    color: var(--text-leise);
    font: 600 16px var(--schrift-schmal);
    cursor: pointer;
  }
  .reiter button.aktiv { color: var(--text); box-shadow: inset 0 -3px 0 var(--text); }
  .reiter .zahl { font-weight: 500; font-size: 13px; }
  .schritte { padding: 10px 12px 12px; }
  .zeitleiste { display: flex; gap: 2px; height: 22px; margin-bottom: 10px; }
  .abschnitt {
    flex-basis: 0;
    min-width: 14px;
    padding: 0;
    border: 1px solid var(--text-leise);
    border-radius: 2px;
    background: var(--flaeche-2);
    color: var(--text);
    font: 500 11px var(--schrift-schmal);
    cursor: pointer;
    overflow: hidden;
  }
  .abschnitt.gewaehlt { background: var(--aktiv); color: var(--auf-aktiv); border-color: var(--aktiv); }
  .abschnitt.problem { border-color: var(--warnung); box-shadow: inset 0 -3px 0 var(--warnung); }
  ol { margin: 0; padding: 0; list-style: none; }
  .liste { border-top: 1px solid var(--linie); }
  .zeile {
    display: grid;
    grid-template-columns: 26px 18px 1fr auto auto;
    align-items: center;
    gap: 6px;
    width: 100%;
    height: 32px;
    padding-right: 6px;
    border: 0;
    border-bottom: 1px solid var(--linie);
    background: none;
    color: var(--text);
    text-align: left;
    cursor: pointer;
  }
  .zeile:hover { background: var(--flaeche-1); }
  .zeile.gewaehlt { background: var(--aktiv); color: var(--auf-aktiv); }
  .nr { font: 500 13px var(--schrift-schmal); color: inherit; opacity: 0.7; }
  .text { overflow: hidden; text-overflow: ellipsis; white-space: nowrap; font: 500 14px var(--schrift); }
  .dauer { font: 500 13px var(--schrift-schmal); opacity: 0.75; white-space: nowrap; }
  svg { width: 16px; height: 16px; fill: none; stroke: currentColor; stroke-width: 1.5; stroke-linecap: round; stroke-linejoin: round; }
  .warn { color: var(--warnung-text); }
  .gewaehlt .warn { color: var(--warnung); }
  .auf {
    display: block;
    padding: 2px 0;
    border: 0;
    background: none;
    color: var(--text-leise);
    font: 500 12px var(--schrift-schmal);
    cursor: pointer;
  }
  .teile li { display: flex; justify-content: space-between; padding: 1px 6px 1px 0; font-size: 12px; color: var(--text-leise); }
  .leerblock { padding: 4px 0; font-size: 12px; }
  .leer { font-size: 13px; }
  .neu { display: flex; flex-wrap: wrap; gap: 4px; margin-top: 10px; }
  .neu button {
    display: flex;
    align-items: center;
    gap: 4px;
    height: 28px;
    padding: 0 8px 0 6px;
    border: 1px solid var(--text-leise);
    border-radius: var(--r-feld);
    background: var(--flaeche-2);
    color: var(--text);
    font: 500 14px var(--schrift-schmal);
    cursor: pointer;
  }
  .neu button:hover { border-color: var(--text); }
  .neu button:disabled { opacity: 0.4; cursor: default; }
  .neu button::before { content: '+'; font-weight: 600; margin-right: 1px; }
  .summe { display: flex; justify-content: space-between; align-items: baseline; margin: 12px 0 0; padding-top: 8px; border-top: 1px solid var(--linie); font-size: 13px; color: var(--text-leise); }
  .summe strong { font: 600 18px var(--schrift-schmal); color: var(--text); }
  .klein { margin: 4px 0 0; font-size: 12px; }
  .warnung-text { color: var(--warnung-text); }
  .punkte-kopf { padding: 10px 12px 0; }
  .flaeche {
    display: flex;
    align-items: center;
    gap: 6px;
    width: 100%;
    height: 30px;
    padding: 0 8px;
    border: 1px solid var(--text-leise);
    border-radius: var(--r-feld);
    background: var(--flaeche-2);
    color: var(--text);
    font: 500 14px var(--schrift-schmal);
    cursor: pointer;
  }
  .flaeche.aktiv { background: var(--aktiv); color: var(--auf-aktiv); border-color: var(--aktiv); }
</style>
