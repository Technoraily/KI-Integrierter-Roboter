<script lang="ts">
  // Werkzeugleiste «Aufbauen» oben links in der 3D-Ansicht (Planung 5.2).
  import type { Projektsteuerung } from '../projekt/projekt.svelte'
  import { SYMBOL } from './symbole'

  let { steuerung }: { steuerung: Projektsteuerung } = $props()
  let datei: HTMLInputElement

  const KNOEPFE = [
    { id: 'box', text: 'Box', tun: () => steuerung.objektHinzu('box') },
    { id: 'zylinder', text: 'Zylinder', tun: () => steuerung.objektHinzu('zylinder') },
    { id: 'palette', text: 'Palette', tun: () => steuerung.objektHinzu('palette') },
    { id: 'tisch', text: 'Tisch', tun: () => steuerung.objektHinzu('tisch') },
    { id: 'modell', text: 'Modell (STL)', tun: () => datei.click() },
    { id: 'zone', text: 'Schutzzone', tun: () => steuerung.zoneHinzu() },
  ]
</script>

<div class="leiste" role="toolbar" aria-label="Objekt hinzufügen">
  {#each KNOEPFE as k}
    <button onclick={k.tun} disabled={steuerung.nurLesen} title="{k.text} hinzufügen" aria-label="{k.text} hinzufügen">
      <svg viewBox="0 0 20 20" aria-hidden="true"><path d={SYMBOL[k.id]} /></svg>
      <span>{k.text}</span>
    </button>
  {/each}
  <input bind:this={datei} type="file" accept=".stl,model/stl" hidden aria-label="STL-Datei wählen"
    onchange={(e) => { const f = e.currentTarget.files?.[0]; if (f) void steuerung.modellImportieren(f); e.currentTarget.value = '' }} />
</div>

<style>
  .leiste {
    position: absolute;
    top: 8px;
    left: 8px;
    z-index: 2;
    display: flex;
    border: var(--rand-stark);
    border-radius: var(--r-feld);
    background: var(--flaeche-2);
  }
  button {
    display: flex;
    align-items: center;
    gap: 5px;
    height: 28px;
    padding: 0 9px 0 6px;
    border: 0;
    background: none;
    color: var(--text);
    font: 500 14px var(--schrift-schmal);
    cursor: pointer;
  }
  button + button { border-left: 1px solid var(--linie); }
  button:hover { background: var(--flaeche-1); }
  button:disabled { opacity: 0.4; cursor: default; }
  svg { width: 18px; height: 18px; fill: none; stroke: currentColor; stroke-width: 1.5; stroke-linecap: round; stroke-linejoin: round; }
</style>
