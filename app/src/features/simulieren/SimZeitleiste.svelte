<script lang="ts">
  // Zeitleiste unten im Schritt «Simulieren» (Planung 5.4): Abspielen, Schieber, Abschnitte je Schritt,
  // rote/gelbe Marken an den Meldungen. Leertaste spielt ab, ← → springen um 0,1 s (mit Umschalt 1 s).
  import type { Simulation } from '../../core/sim/simulation'
  import { zahlText } from '../../ui/zahl'

  let { sim, zeit = $bindable(), spielt = $bindable(), gewaehlt, onschritt }: {
    sim: Simulation | null
    zeit: number
    spielt: boolean
    gewaehlt: string | null
    onschritt: (id: string, von: number) => void
  } = $props()

  const dauer = $derived(sim?.dauer ?? 0)
  const pos = (t: number) => (dauer > 0 ? (t / dauer) * 100 : 0)
</script>

<div class="zeitleiste" role="group" aria-label="Zeitleiste">
  <button class="spielen" onclick={() => { if (zeit >= dauer) zeit = 0; spielt = !spielt }} aria-label={spielt ? 'Anhalten' : 'Abspielen'} title="{spielt ? 'Anhalten' : 'Abspielen'} (Leertaste)" disabled={!dauer}>
    <svg viewBox="0 0 20 20" aria-hidden="true">
      {#if spielt}<path d="M6 4 V16 M14 4 V16" />{:else}<path d="M6 4 L16 10 L6 16 Z" />{/if}
    </svg>
  </button>
  <div class="spur">
    <input
      type="range"
      min="0"
      max={dauer || 1}
      step="0.02"
      bind:value={zeit}
      oninput={() => (spielt = false)}
      aria-label="Zeitpunkt in Sekunden"
      aria-valuetext="{zahlText(zeit)} von {zahlText(dauer)} Sekunden"
      disabled={!dauer}
    />
    <div class="abschnitte">
      {#each sim?.abschnitte ?? [] as a, i}
        <button
          class="abschnitt"
          class:gewaehlt={gewaehlt === a.schritt}
          style="left: {pos(a.von)}%; width: {pos(a.bis) - pos(a.von)}%"
          onclick={() => onschritt(a.schritt, a.von)}
          title="Schritt {i + 1}">{i + 1}</button
        >
      {/each}
      {#each sim?.meldungen ?? [] as m}
        <span class="marke {m.art}" style="left: {pos(m.von)}%; width: max(3px, {pos(m.bis) - pos(m.von)}%)"></span>
      {/each}
    </div>
  </div>
  <span class="zeit"><strong>{zahlText(zeit)}</strong> / {zahlText(dauer)} s</span>
</div>

<style>
  .zeitleiste {
    display: grid;
    grid-template-columns: 40px 1fr auto;
    align-items: center;
    gap: 12px;
    padding: 8px 12px;
    background: var(--flaeche-1);
    border-top: var(--rand-stark);
  }
  .spielen {
    width: 40px; height: 40px;
    border: 0; border-radius: 50%;
    background: var(--aktiv); color: var(--auf-aktiv);
    display: grid; place-items: center; cursor: pointer;
  }
  .spielen:disabled { opacity: 0.4; cursor: default; }
  .spielen svg { width: 18px; height: 18px; fill: currentColor; stroke: currentColor; stroke-width: 2.4; stroke-linecap: round; stroke-linejoin: round; }
  .spur { display: grid; gap: 4px; }
  input[type='range'] { width: 100%; margin: 0; accent-color: var(--text); }
  .abschnitte { position: relative; height: 22px; }
  .abschnitt {
    position: absolute; top: 0; height: 16px; min-width: 2px;
    padding: 0; overflow: hidden;
    border: 1px solid var(--text-leise); border-radius: 2px;
    background: var(--flaeche-2); color: var(--text);
    font: 500 11px/14px var(--schrift-schmal);
    cursor: pointer;
  }
  .abschnitt.gewaehlt { background: var(--aktiv); color: var(--auf-aktiv); border-color: var(--aktiv); }
  .marke { position: absolute; top: 17px; height: 5px; pointer-events: none; }
  .marke.fehler { background: var(--fehler); }
  .marke.warnung { background: var(--warnung); }
  .zeit { font: 500 14px var(--schrift-schmal); font-variant-numeric: tabular-nums; min-width: 110px; text-align: right; }
  .zeit strong { font-size: 18px; }
</style>
