<script lang="ts">
  import Symbol from '../../ui/Symbol.svelte'
  // Projektname (Doppelklick zum Umbenennen), Speicherstand, Rückgängig/Wiederholen, Befehlspalette.
  import type { Projektsteuerung } from './projekt.svelte'

  let { steuerung, onpalette }: { steuerung: Projektsteuerung; onpalette: () => void } = $props()
  let bearbeiten = $state(false)

  function fertig(e: Event) {
    steuerung.umbenennenProjekt((e.currentTarget as HTMLInputElement).value)
    bearbeiten = false
  }
</script>

<div class="kopf">
  <div class="projekt" title={steuerung.ort ? `Ordner: ${steuerung.ort.name}` : 'Noch nicht gespeichert'}>
    {#if bearbeiten}
      <!-- svelte-ignore a11y_autofocus -->
      <input value={steuerung.projekt.name} autofocus onblur={fertig}
        onkeydown={(e) => { if (e.key === 'Enter') fertig(e); if (e.key === 'Escape') { e.stopPropagation(); bearbeiten = false } }} />
    {:else}
      <button class="name" ondblclick={() => !steuerung.nurLesen && (bearbeiten = true)} title="Doppelklick zum Umbenennen">{steuerung.projekt.name}</button>
    {/if}
    <span class="stand" class:offen={steuerung.verlauf.geaendert}>
      {steuerung.nurLesen ? 'nur lesend' : steuerung.verlauf.geaendert ? 'nicht gespeichert' : steuerung.ort ? 'gespeichert' : 'neu'}
    </span>
  </div>
  <div class="knoepfe">
    <button onclick={() => steuerung.rueckgaengig()} disabled={!steuerung.verlauf.kannZurueck}
      title={steuerung.verlauf.naechstesZurueck ? `Rückgängig: ${steuerung.verlauf.naechstesZurueck} (Strg+Z)` : 'Rückgängig (Strg+Z)'} aria-label="Rückgängig">
      <svg viewBox="0 0 20 20" aria-hidden="true"><path d="M7 4 L3 8 L7 12" /><path d="M3 8 H12 A5 5 0 0 1 12 18 H8" /></svg>
    </button>
    <button onclick={() => steuerung.wiederholen()} disabled={!steuerung.verlauf.kannVor}
      title={steuerung.verlauf.naechstesVor ? `Wiederholen: ${steuerung.verlauf.naechstesVor} (Strg+Umschalt+Z)` : 'Wiederholen (Strg+Umschalt+Z)'} aria-label="Wiederholen">
      <svg viewBox="0 0 20 20" aria-hidden="true"><path d="M13 4 L17 8 L13 12" /><path d="M17 8 H8 A5 5 0 0 0 8 18 H12" /></svg>
    </button>
    <button class="palette" onclick={onpalette} title="Alle Befehle suchen (Strg+K)" aria-label="Befehle"><Symbol name="suchen" /><kbd>Strg+K</kbd></button>
  </div>
</div>

<style>
  .kopf {
    display: flex;
    align-items: center;
    gap: 14px;
    margin-left: auto;
  }
  .projekt {
    display: flex;
    flex-direction: column;
    align-items: flex-end;
    line-height: 1.1;
    white-space: nowrap;
  }
  .name {
    max-width: 260px;
    overflow: hidden;
    padding: 0;
    border: 0;
    background: none;
    text-overflow: ellipsis;
    white-space: nowrap;
    font: 600 15px var(--schrift-schmal);
    cursor: text;
  }
  input {
    width: 220px;
    height: 22px;
    padding: 0 4px;
    border: 1px solid var(--text);
    border-radius: var(--r-feld);
    background: var(--flaeche-2);
    color: var(--text);
    font: 600 14px var(--schrift-schmal);
  }
  .stand { font-size: 11px; color: var(--text-leise); }
  .stand.offen::before { content: '● '; color: var(--text); }
  .knoepfe { display: flex; gap: 4px; }
  .knoepfe button {
    display: grid;
    place-items: center;
    height: 26px;
    min-width: 28px;
    padding: 0 6px;
    border: 1px solid var(--text-leise);
    border-radius: var(--r-feld);
    background: var(--flaeche-2);
    cursor: pointer;
  }
  .knoepfe button:hover:not(:disabled) { border-color: var(--text); }
  .knoepfe button:disabled { opacity: 0.35; cursor: default; }
  .palette { display: flex !important; gap: 6px; align-items: center; font: 500 14px var(--schrift-schmal); }
  kbd {
    padding: 0 4px;
    border: 1px solid var(--linie);
    border-radius: 2px;
    font: 500 11px var(--schrift-schmal);
    color: var(--text-leise);
  }
  svg {
    width: 16px;
    height: 16px;
    fill: none;
    stroke: currentColor;
    stroke-width: 1.6;
    stroke-linecap: round;
    stroke-linejoin: round;
  }
</style>
