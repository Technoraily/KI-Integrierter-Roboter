<script lang="ts">
  // Rechte Seite im Schritt «Simulieren» (Planung 5.4): Werte zum Zeitpunkt des Schiebers.
  import type { Probe, Simulation } from '../../core/sim/simulation'
  import type { ProjektT } from '../../core/project/schema'
  import { alleSchritte } from '../../core/project/punkte'
  import { appGrenze, grenzzustand, profil } from '../../core/robot/profil'
  import { schrittText } from '../programmieren/texte'
  import { zahlText } from '../../ui/zahl'
  import { berechneAblauf } from '../../core/programm/ablauf'

  let { sim, probe, projekt }: { sim: Simulation | null; probe: Probe | null; projekt: ProjektT } = $props()

  const bewegungen = $derived(sim ? berechneAblauf(projekt, sim.start).bewegungen : [])
  const bewegung = $derived(probe ? bewegungen[probe.b] : undefined)
  const schritt = $derived(bewegung ? alleSchritte(projekt.aufgaben[0]?.schritte ?? []).find((s) => s.id === bewegung.schritt) : undefined)
  const anteil = (i: number, w: number) => {
    const [lo, hi] = appGrenze(profil.gelenke[i])
    return Math.min(100, Math.max(0, ((w - lo) / (hi - lo)) * 100))
  }
</script>

<div class="eigenschaften werte">
  <section>
    <h2>Bei {zahlText(probe?.t ?? 0)} s</h2>
    <p class="leise">von {zahlText(sim?.dauer ?? 0)} s</p>
    {#if schritt && bewegung}
      <p class="schritt">{schrittText(schritt, projekt)}</p>
      <p class="leise">{bewegung.text}</p>
    {/if}
  </section>

  <section>
    <h3>Gelenke</h3>
    <ul class="gelenke">
      {#each profil.gelenke as g, i}
        {@const w = probe?.q[i] ?? 0}
        {@const z = grenzzustand(g, w)}
        <li class={z}>
          <span class="nr">{i + 1}</span>
          <span class="balken" aria-hidden="true"><span class="marke" style="left: {anteil(i, w)}%"></span></span>
          <span class="wert">{zahlText(w)}°</span>
        </li>
      {/each}
    </ul>
  </section>

  <section>
    <h3>Flansch</h3>
    <dl>
      <dt>Tempo</dt><dd>{zahlText(probe?.v ?? 0, 0)} mm/s</dd>
      <dt>x · y · z</dt><dd>{probe ? probe.p.map((v) => zahlText(v, 0)).join(' · ') : '–'} mm</dd>
    </dl>
  </section>
</div>

<style>
  .werte { background: var(--flaeche-1); border-left: var(--rand-stark); overflow-y: auto; }
  section { padding: 12px; border-bottom: 1px solid var(--linie); }
  h2 { margin: 0; font: 600 22px var(--schrift-schmal); font-variant-numeric: tabular-nums; }
  h3 { margin: 0 0 8px; font: 600 14px var(--schrift-schmal); text-transform: uppercase; letter-spacing: 0.04em; color: var(--text-leise); }
  p { margin: 0; font-size: 13px; }
  .leise { color: var(--text-leise); }
  .schritt { margin-top: 8px; font: 600 15px var(--schrift-schmal); }
  ul { margin: 0; padding: 0; list-style: none; display: grid; gap: 6px; }
  li { display: grid; grid-template-columns: 18px 1fr 56px; align-items: center; gap: 8px; }
  .nr {
    width: 18px; height: 18px; border: 1px solid currentColor; border-radius: 50%;
    display: grid; place-items: center; font: 500 11px var(--schrift-schmal);
  }
  .balken { position: relative; height: 6px; background: var(--flaeche-2); border: 1px solid var(--linie); }
  .marke { position: absolute; top: -4px; width: 2px; height: 12px; margin-left: -1px; background: var(--text); }
  .wert { text-align: right; font: 500 14px var(--schrift-schmal); font-variant-numeric: tabular-nums; }
  .nahe .marke { background: var(--warnung-text); }
  .nahe .wert { color: var(--warnung-text); }
  .grenze .marke { background: var(--fehler); }
  .grenze .wert { color: var(--fehler); }
  dl { margin: 0; display: grid; grid-template-columns: auto 1fr; gap: 4px 12px; font-size: 13px; }
  dt { color: var(--text-leise); }
  dd { margin: 0; text-align: right; font-variant-numeric: tabular-nums; }
</style>
