<script lang="ts">
  import { onMount } from 'svelte'
  import { ArmSzene, type Ansicht } from './armszene'
  import { t } from '../i18n/de-CH'
  import { stil } from '../ui/stil'

  let { winkel, onGrafik, onGriff }: {
    winkel: number[]
    onGriff: (p: [number, number, number] | null) => void
    onGrafik: (info: string) => void
  } = $props()

  let behaelter: HTMLDivElement
  let canvas: HTMLCanvasElement
  let szene: ArmSzene | null = $state(null)
  let fehlt = $state(false)

  onMount(() => {
    try {
      szene = new ArmSzene(behaelter, canvas, stil)
      szene.onGriff = (p) => onGriff(p)
      onGrafik(szene.grafikInfo())
    } catch {
      fehlt = true
      onGrafik('WebGL2 fehlt')
    }
    return () => szene?.aufraeumen()
  })

  $effect(() => {
    if (!szene) return
    szene.setzeWinkel(winkel)
  })

  const ansichten: Ansicht[] = ['iso', 'vorn', 'seite', 'oben']
</script>

<div class="ansicht" bind:this={behaelter}>
  <canvas bind:this={canvas}></canvas>
  {#if fehlt}
    <p class="fehlt">{t.webgl2Fehlt}</p>
  {:else}
    <div class="werkzeuge" role="toolbar" aria-label="Ansicht">
      {#each ansichten as a}
        <button onclick={() => szene?.ansicht(a)}>{t.ansicht[a]}</button>
      {/each}
    </div>
  {/if}
</div>

<style>
  .ansicht {
    position: relative;
    min-width: 0;
    min-height: 0;
    background: var(--grund);
  }
  canvas {
    position: absolute;
    inset: 0;
    width: 100%;
    height: 100%;
    display: block;
  }
  .werkzeuge {
    position: absolute;
    top: 8px;
    right: 8px;
    display: flex;
    border: 1px solid var(--linie);
    border-radius: var(--r-feld);
    background: var(--flaeche-1);
  }
  .werkzeuge button {
    border: 0;
    background: none;
    height: var(--zeile);
    padding: 0 10px;
    cursor: pointer;
    color: var(--text-leise);
    transition: color var(--dauer), background var(--dauer);
  }
  .werkzeuge button + button { border-left: 1px solid var(--linie); }
  .werkzeuge button:hover { color: var(--text); background: var(--flaeche-2); }
  .fehlt {
    position: absolute;
    inset: auto 24px 24px 24px;
    max-width: 52ch;
    color: var(--fehler);
  }
</style>
