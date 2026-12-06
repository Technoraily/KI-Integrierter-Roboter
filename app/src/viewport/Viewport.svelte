<script lang="ts">
  import { onMount } from 'svelte'
  import { ArmSzene, type Ansicht } from './armszene'
  import { t } from '../i18n/de-CH'

  let { winkel, punkte = [], gewaehlt = -1, onGrafik, onGriff, onBereit }: {
    winkel: number[]
    gewaehlt?: number
    /** gespeicherte Punkte als 4×4-Matrizen (mm, Welt) */
    punkte?: number[][][]
    onGriff: (p: [number, number, number] | null) => void
    onGrafik: (info: string) => void
    onBereit?: (s: ArmSzene) => void
  } = $props()

  let behaelter: HTMLDivElement
  let canvas: HTMLCanvasElement
  let szene: ArmSzene | null = $state(null)
  let fehlt = $state(false)

  onMount(() => {
    try {
      szene = new ArmSzene(behaelter, canvas)
      szene.onGriff = (p) => onGriff(p)
      onGrafik(szene.grafikInfo())
      onBereit?.(szene)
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
  $effect(() => {
    szene?.setzePunkte(punkte, gewaehlt)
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
        <button onclick={() => szene?.ansicht(a)} title={t.ansicht[a]} aria-label={t.ansicht[a]}>
          <!-- Würfel in Schrägansicht; gefüllt ist die Seite, auf die man schaut -->
          <svg viewBox="0 0 22 22" aria-hidden="true">
            <path d="M11 2.5 L18.5 6.5 L18.5 15.5 L11 19.5 L3.5 15.5 L3.5 6.5 Z" />
            <path d="M3.5 6.5 L11 10.5 L18.5 6.5 M11 10.5 V19.5" />
            {#if a === 'oben'}<path class="flaeche" d="M11 2.5 L18.5 6.5 L11 10.5 L3.5 6.5 Z" />{/if}
            {#if a === 'vorn'}<path class="flaeche" d="M11 10.5 L18.5 6.5 L18.5 15.5 L11 19.5 Z" />{/if}
            {#if a === 'seite'}<path class="flaeche" d="M3.5 6.5 L11 10.5 L11 19.5 L3.5 15.5 Z" />{/if}
            {#if a === 'iso'}<circle class="punkt" cx="11" cy="10.5" r="2" />{/if}
          </svg>
          <span>{t.ansicht[a]}</span>
        </button>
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
    border: var(--rand-stark);
    border-radius: var(--r-feld);
    background: var(--flaeche-2);
  }
  .werkzeuge button {
    display: flex;
    align-items: center;
    gap: 5px;
    border: 0;
    background: none;
    height: 28px;
    padding: 0 9px 0 6px;
    cursor: pointer;
    color: var(--text);
    font: 500 14px var(--schrift-schmal);
    transition: background var(--dauer);
  }
  .werkzeuge button + button { border-left: 1px solid var(--linie); }
  .werkzeuge button:hover { background: var(--flaeche-1); }
  svg {
    width: 20px;
    height: 20px;
    fill: none;
    stroke: currentColor;
    stroke-width: 1.3;
    stroke-linejoin: round;
  }
  .flaeche { fill: currentColor; stroke: none; }
  .punkt { fill: currentColor; stroke: none; }
  .fehlt {
    position: absolute;
    inset: auto 24px 24px 24px;
    max-width: 52ch;
    color: var(--fehler);
  }
</style>
