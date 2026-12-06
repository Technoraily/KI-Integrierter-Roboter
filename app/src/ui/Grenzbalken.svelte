<script lang="ts">
  // Grenzbalken (Planung 8.4): Gelenkwinkel zwischen Min und Max, mit 2°-Reserve.
  // Ziehen oder Pfeiltasten (Umschalt = 10°), Zahl rechts mit fester Breite.
  import { appGrenze, grenzzustand, type Gelenk } from '../core/robot/profil'

  let { gelenk, wert = $bindable() }: { gelenk: Gelenk; wert: number } = $props()

  const [lo, hi] = $derived(appGrenze(gelenk))
  const zustand = $derived(grenzzustand(gelenk, wert))
  const anteil = $derived((wert - gelenk.min) / (gelenk.max - gelenk.min))
  const nullAnteil = $derived((0 - gelenk.min) / (gelenk.max - gelenk.min))
  const res = $derived(((lo - gelenk.min) / (gelenk.max - gelenk.min)) * 100)

  const fmt = (v: number) => v.toFixed(1).replace('.', ',').replace('-', '−')

  let balken: HTMLDivElement

  function setzen(v: number) {
    wert = Math.round(Math.min(hi, Math.max(lo, v)) * 10) / 10
  }

  function ausZeiger(e: PointerEvent) {
    const r = balken.getBoundingClientRect()
    const a = (e.clientX - r.left) / r.width
    setzen(gelenk.min + a * (gelenk.max - gelenk.min))
  }

  function druck(e: PointerEvent) {
    balken.setPointerCapture(e.pointerId)
    ausZeiger(e)
  }
  function zug(e: PointerEvent) {
    if (balken.hasPointerCapture(e.pointerId)) ausZeiger(e)
  }
  function taste(e: KeyboardEvent) {
    const schritt = e.shiftKey ? 10 : 1
    if (e.key === 'ArrowRight' || e.key === 'ArrowUp') setzen(wert + schritt)
    else if (e.key === 'ArrowLeft' || e.key === 'ArrowDown') setzen(wert - schritt)
    else if (e.key === 'Home') setzen(lo)
    else if (e.key === 'End') setzen(hi)
    else return
    e.preventDefault()
  }
</script>

<div class="zeile" data-zustand={zustand}>
  <span class="name">{gelenk.name}</span>
  <div
    class="balken"
    bind:this={balken}
    role="slider"
    tabindex="0"
    aria-label={gelenk.name}
    aria-valuemin={lo}
    aria-valuemax={hi}
    aria-valuenow={wert}
    aria-valuetext="{fmt(wert)} Grad"
    onpointerdown={druck}
    onpointermove={zug}
    onkeydown={taste}
    style="--a:{anteil}; --n:{nullAnteil}; --res:{res}%"
  >
    <div class="reserve links"></div>
    <div class="reserve rechts"></div>
    <div class="null"></div>
    <div class="marke"></div>
  </div>
  <span class="zahl wert">{fmt(wert)}<span class="leise">°</span></span>
  <span class="zahl bereich leise">{String(gelenk.min).replace("-", "−")}…{gelenk.max}</span>
</div>

<style>
  .zeile {
    display: grid;
    grid-template-columns: 22px 1fr 52px 64px;
    align-items: center;
    gap: 8px;
    height: 28px;
  }
  .name { font-weight: 600; }
  .balken {
    position: relative;
    height: 14px;
    border-radius: var(--r-feld);
    background: var(--flaeche-2);
    cursor: ew-resize;
    touch-action: none;
  }
  .reserve {
    position: absolute;
    top: 0;
    bottom: 0;
    width: var(--res);
    background: repeating-linear-gradient(135deg, var(--linie) 0 2px, transparent 2px 5px);
  }
  .reserve.links { left: 0; }
  .reserve.rechts { right: 0; }
  .null {
    position: absolute;
    left: calc(var(--n) * 100%);
    top: 3px;
    bottom: 3px;
    width: 1px;
    background: var(--text-leise);
  }
  .marke {
    position: absolute;
    left: calc(var(--a) * 100%);
    top: -2px;
    bottom: -2px;
    width: 3px;
    margin-left: -1.5px;
    border-radius: 1px;
    background: var(--text);
  }
  .zeile[data-zustand='nahe'] .marke { background: var(--warnung); }
  .zeile[data-zustand='grenze'] .marke { background: var(--fehler); }
  .zeile[data-zustand='grenze'] .wert { color: var(--fehler); }
  .wert { font-size: 13px; }
  .bereich { font-size: 11px; }
</style>
