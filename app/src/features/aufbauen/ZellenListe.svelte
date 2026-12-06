<script lang="ts">
  // Objektliste der Zelle (Planung 5.2, links). Klick wählt, die Eigenschaften stehen rechts.
  import type { Projektsteuerung } from '../projekt/projekt.svelte'
  import { zoneMitte } from '../../core/zelle/zelle'
  import { SYMBOL } from './symbole'
  import { zahlText } from '../../ui/zahl'

  let { steuerung }: { steuerung: Projektsteuerung } = $props()
  const mm = (v: number) => zahlText(v, 0)
  const zelle = $derived(steuerung.projekt.zelle)
</script>

<section class="zelle">
  <h2>Zelle</h2>
  <p class="leise erkl">Alles, was um den Arm herum steht. Die Simulation prüft später, ob der Arm etwas davon berührt.</p>

  <ul aria-label="Objekte der Zelle">
    {#each zelle.objekte as o (o.id)}
      <li>
        <button class="eintrag" class:gewaehlt={steuerung.auswahl === o.id} onclick={() => (steuerung.auswahl = o.id)} aria-pressed={steuerung.auswahl === o.id}>
          <svg viewBox="0 0 20 20" aria-hidden="true"><path d={SYMBOL[o.typ]} /></svg>
          <span class="name">{o.name ?? o.id}</span>
          <span class="mass leise">
            {#if o.typ === 'modell'}
              {o.datei?.replace('modelle/', '')}
            {:else if o.typ === 'zylinder' && o.groesse}
              Ø {mm(o.groesse[0])} × {mm(o.groesse[2])}
            {:else if o.typ === 'tisch' && o.groesse}
              {mm(o.groesse[0])} × {mm(o.groesse[1])}
            {:else if o.groesse}
              {mm(o.groesse[0])} × {mm(o.groesse[1])} × {mm(o.groesse[2])}
            {/if}
          </span>
          {#if o.kollision === false}<span class="marke leise" title="zählt nicht für Kollision">ohne</span>{/if}
        </button>
      </li>
    {/each}
    {#each zelle.zonen as z, i (z.id)}
      {@const m = zoneMitte(z)}
      <li>
        <button class="eintrag" class:gewaehlt={steuerung.auswahl === z.id} onclick={() => (steuerung.auswahl = z.id)} aria-pressed={steuerung.auswahl === z.id}>
          <svg viewBox="0 0 20 20" aria-hidden="true" class={z.art}><path d={SYMBOL.zone} /></svg>
          <span class="name">Schutzzone {i + 1}</span>
          <span class="mass leise">{z.art === 'verboten' ? 'verboten' : 'nur langsam'} · {mm(m.groesse[0])} × {mm(m.groesse[1])} × {mm(m.groesse[2])}</span>
        </button>
      </li>
    {/each}
  </ul>
  {#if zelle.objekte.length + zelle.zonen.length === 0}
    <p class="leise">Die Zelle ist leer. Oben links in der 3D-Ansicht Box, Zylinder, Tisch, Modell oder Schutzzone wählen.</p>
  {/if}
  <p class="leise tipp">Objekt in 3D anklicken oder hier wählen. Ziehen an den Pfeilen verschiebt (Fangen 1 mm), <kbd>D</kbd> schaltet aufs Drehen, <kbd>Entf</kbd> löscht. STL-Dateien kann man auch in die 3D-Ansicht ziehen.</p>
</section>

<style>
  .zelle { padding: 12px; }
  h2 { margin: 0 0 4px; font: 600 16px/1.2 var(--schrift-schmal); }
  .erkl { margin: 0 0 10px; font-size: 12px; }
  ul { margin: 0; padding: 0; list-style: none; border-top: 1px solid var(--linie); }
  li { border-bottom: 1px solid var(--linie); }
  .eintrag {
    display: grid;
    grid-template-columns: 20px 1fr auto auto;
    align-items: center;
    gap: 8px;
    width: 100%;
    height: 34px;
    padding: 0 6px;
    border: 0;
    background: none;
    color: var(--text);
    text-align: left;
    cursor: pointer;
  }
  .eintrag:hover { background: var(--flaeche-1); }
  .eintrag.gewaehlt { background: var(--aktiv); color: var(--auf-aktiv); }
  .eintrag.gewaehlt .leise { color: inherit; opacity: 0.75; }
  .name { overflow: hidden; text-overflow: ellipsis; white-space: nowrap; font: 500 14px var(--schrift); }
  .mass { font: 500 13px var(--schrift-schmal); white-space: nowrap; }
  .marke { font-size: 11px; }
  svg { width: 18px; height: 18px; fill: none; stroke: currentColor; stroke-width: 1.5; stroke-linecap: round; stroke-linejoin: round; }
  svg.verboten { color: var(--fehler); }
  .gewaehlt svg.verboten { color: inherit; }
  .tipp { margin: 12px 0 0; font-size: 12px; }
  kbd { padding: 0 4px; border: 1px solid var(--linie); border-radius: 2px; font: 500 11px var(--schrift-schmal); }
</style>
