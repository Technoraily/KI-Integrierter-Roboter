<script lang="ts">
  // Grenzbalken (Planung 8.4): Gelenkwinkel zwischen Min und Max, mit 2°-Reserve.
  // Ziehen oder Pfeiltasten (Umschalt = 10°), Zahl rechts mit fester Breite.
  import { appGrenze, grenzzustand, type Gelenk } from '../core/robot/profil'

  let { gelenk, wert, onwert }: { gelenk: Gelenk; wert: number; onwert: (w: number) => void } = $props()

  const [lo, hi] = $derived(appGrenze(gelenk))
  const zustand = $derived(grenzzustand(gelenk, wert))
  const anteil = $derived((wert - gelenk.min) / (gelenk.max - gelenk.min))
  const nullAnteil = $derived((0 - gelenk.min) / (gelenk.max - gelenk.min))
  const res = $derived(((lo - gelenk.min) / (gelenk.max - gelenk.min)) * 100)

  const fmt = (v: number) => v.toFixed(1).replace('.', ',').replace('-', '−')

  let balken: HTMLDivElement

  function setzen(v: number) {
    onwert(Math.round(Math.min(hi, Math.max(lo, v)) * 10) / 10)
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
</div>

<style>
  /* Skala wie ein Zeigerinstrument (ISA-101): Linie mit Teilstrichen alle 10 %, Zeiger als Dreieck,
     Reserve vor der Firmware-Grenze schraffiert, Nullpunkt als langer Strich */
  .zeile {
    display: block;
    flex: 1;
  }
  .balken {
    position: relative;
    height: 18px;
    cursor: ew-resize;
    touch-action: none;
    background:
      repeating-linear-gradient(90deg, var(--text-leise) 0 1px, transparent 1px 10%) 0 100% / calc(100% + 1px) 6px no-repeat,
      linear-gradient(var(--text), var(--text)) 0 calc(100% - 6px) / 100% 1.5px no-repeat;
  }
  .reserve {
    position: absolute;
    bottom: 0;
    height: 6px;
    width: var(--res);
    background: repeating-linear-gradient(135deg, var(--text) 0 1.5px, transparent 1.5px 4px);
  }
  .reserve.links { left: 0; }
  .reserve.rechts { right: 0; }
  .null {
    position: absolute;
    left: calc(var(--n) * 100%);
    bottom: 0;
    height: 12px;
    width: 1.5px;
    background: var(--text);
  }
  .marke {
    position: absolute;
    left: calc(var(--a) * 100%);
    bottom: 7px;
    width: 0;
    height: 0;
    margin-left: -6px;
    border-left: 6px solid transparent;
    border-right: 6px solid transparent;
    border-top: 10px solid var(--text);
  }
  .zeile[data-zustand='nahe'] .marke { border-top-color: var(--warnung-text); }
  .zeile[data-zustand='grenze'] .marke { border-top-color: var(--fehler); }
</style>
