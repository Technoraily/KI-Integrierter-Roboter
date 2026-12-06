<script lang="ts">
  // Meldung nach Planung 8.6: Was ist los, was tun. Farbe nie allein: Symbol und Wort dazu.
  import type { Meldung } from '../core/jog/jog'

  let { meldung, onschliessen }: { meldung: Meldung | null; onschliessen: () => void } = $props()
  const wort = { hinweis: 'Hinweis', warnung: 'Warnung', fehler: 'Fehler' }
</script>

{#if meldung}
  <div class="meldung" data-art={meldung.art} role="status">
    <svg viewBox="0 0 16 16" width="14" height="14" aria-hidden="true">
      {#if meldung.art === 'fehler'}
        <circle cx="8" cy="8" r="6.5" fill="none" stroke="currentColor" stroke-width="1.5" /><path d="M5.5 5.5l5 5M10.5 5.5l-5 5" stroke="currentColor" stroke-width="1.5" />
      {:else}
        <path d="M8 2 L14.5 13.5 H1.5 Z" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linejoin="round" /><path d="M8 6.5v3.5M8 11.6v.4" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" />
      {/if}
    </svg>
    <div class="text">
      <span class="art">{wort[meldung.art]}</span>
      <span>{meldung.was}</span>
      <span class="tun">{meldung.tun}</span>
      {#each meldung.aktionen ?? [] as a, i}
        <button class="aktion" class:erste={i === 0} onclick={a.tun}>{a.text}</button>
      {/each}
    </div>
    <button onclick={onschliessen} aria-label="Meldung schliessen" title="Schliessen">×</button>
  </div>
{/if}

<style>
  .meldung {
    display: grid;
    grid-template-columns: 16px 1fr 24px;
    gap: 8px;
    align-items: start;
    padding: 8px 12px;
    background: var(--flaeche-1);
    border-top: 1px solid var(--linie);
    font-size: 12px;
  }
  svg { margin-top: 1px; }
  .meldung[data-art='warnung'] svg, .meldung[data-art='warnung'] .art { color: var(--warnung); }
  .meldung[data-art='fehler'] svg, .meldung[data-art='fehler'] .art { color: var(--fehler); }
  .text { display: flex; flex-wrap: wrap; gap: 4px 10px; }
  .art { font-weight: 600; }
  .tun { color: var(--text-leise); }
  button {
    border: 0;
    background: none;
    color: var(--text-leise);
    font-size: 16px;
    line-height: 1;
    cursor: pointer;
  }
  button:hover { color: var(--text); }
  .text { align-items: center; }
  .aktion {
    height: 24px;
    padding: 0 10px;
    border: 1px solid var(--text-leise);
    border-radius: var(--r-feld);
    background: var(--flaeche-2);
    color: var(--text);
    font: 600 13px var(--schrift-schmal);
  }
  .aktion.erste { background: var(--aktiv); color: var(--auf-aktiv); border-color: var(--aktiv); }
</style>
