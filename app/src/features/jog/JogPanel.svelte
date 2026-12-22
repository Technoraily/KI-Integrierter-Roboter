<script lang="ts">
  // Jog-Panel (Planung 6.5): Gelenke oder kartesisch, Bezug, Schrittweite, Tempo.
  import Grenzbalken from '../../ui/Grenzbalken.svelte'
  import HalteTaste from '../../ui/HalteTaste.svelte'
  import Umschalter from '../../ui/Umschalter.svelte'
  import Begriff from '../../ui/Begriff.svelte'
  import { einstellungen } from '../../ui/einstellungen.svelte'
  import { profil, grenzzustand } from '../../core/robot/profil'
  import { vorwaerts } from '../../core/kinematics/kinematik'
  import { KARTESISCH, type Bezug, type Jog, type JogModus } from '../../core/jog/jog'
  import { t } from '../../i18n/de-CH'

  let { jog, q, onstellung, onaenderung, hervor = null, onhervor }: {
    jog: Jog
    q: number[]
    onstellung: (q: number[]) => void
    onaenderung: () => void
    hervor?: number | null
    onhervor?: (i: number | null) => void
  } = $props()

  // Anfangswerte wie in der Klasse Jog (gelenk, Basis, stufenlos, 50 %)
  let modus = $state<JogModus>('gelenk')
  let bezug = $state<Bezug>('basis')
  let schritt = $state<number | null>(null)
  let tempo = $state(50)

  // Werte aus dem Jog übernehmen, wenn er selbst umschaltet (z. B. 3D-Griff → kartesisch)
  $effect(() => {
    q
    modus = jog.modus
  })

  const fmt = (v: number) => v.toFixed(1).replace('.', ',').replace('-', '−')

  /** Lage des TCP: x, y, z in mm und Drehungen rx, ry, rz in Grad (R = Rz·Ry·Rx, Planung 10.2a). */
  const tcp = $derived.by(() => {
    const m = vorwaerts(q)
    const ry = Math.asin(Math.max(-1, Math.min(1, -m[2][0])))
    const rx = Math.atan2(m[2][1], m[2][2])
    const rz = Math.atan2(m[1][0], m[0][0])
    const g = 180 / Math.PI
    return [m[0][3], m[1][3], m[2][3], rx * g, ry * g, rz * g]
  })

  function setzeModus(m: JogModus) {
    jog.setzeModus(m)
    modus = m
    onaenderung()
  }
  function setzeBezug(b: Bezug) {
    jog.halt(true)
    jog.bezug = b
    bezug = b
  }
  function setzeSchritt(s: number | null) {
    jog.halt(true)
    jog.schritt = s
    schritt = s
  }
  function setzeTempo(v: number) {
    tempo = v
    jog.tempo = v / 100
  }

  function druck(k: number, r: 1 | -1) {
    jog.druecke(k, r)
    onaenderung()
  }
  function los(k: number) {
    jog.loslassen(k)
  }

  const tempoText = $derived(
    modus === 'gelenk'
      ? `${fmt((profil.jog.gelenk_max_grad_s * tempo) / 100)} °/s`
      : `${fmt((profil.jog.kartesisch_max_mm_s * tempo) / 100)} mm/s`,
  )
  const schritte: (number | null)[] = [0.1, 1, 10, null]
  const einheit = (k: number) => (k < 3 ? 'mm' : '°')
</script>

<section class="jog">
  <div class="kopf">
    <h2>{t.jog.titel}</h2>
    <Umschalter name={t.jog.modus} werte={['gelenk', 'kartesisch'] as JogModus[]} wert={modus} onwahl={setzeModus}
      beschriftung={(m) => (m === 'gelenk' ? t.jog.gelenke : t.jog.kartesisch)} />
  </div>

  <div class="optionen">
    <span class="leise">{t.jog.schritt}</span>
    <Umschalter name={t.jog.schritt} werte={schritte} wert={schritt} onwahl={setzeSchritt}
      beschriftung={(s) => (s === null ? '∞' : String(s).replace('.', ','))} />
    {#if modus === 'kartesisch' && (einstellungen.erweitert || bezug !== 'basis')}
      <span class="leise">{t.jog.bezug}</span>
      <Umschalter name={t.jog.bezug} werte={['basis', 'werkzeug'] as Bezug[]} wert={bezug} onwahl={setzeBezug}
        beschriftung={(b) => (b === 'basis' ? t.jog.basis : t.jog.werkzeug)} />
    {/if}
  </div>

  {#if modus === 'gelenk'}
    {#each profil.gelenke as g, i}
      <div class="zeile gelenk" class:hervor={hervor === i} data-zustand={grenzzustand(g, q[i])}
        role="group" aria-label={g.name} onpointerenter={() => onhervor?.(i)} onpointerleave={() => onhervor?.(null)}>
        <span class="ballon" title={g.name}>{i + 1}</span>
        <!-- Eigene Symbole nach ISO-7000-Logik: Drehen um die Längsachse bzw. Schwenken um eine Querachse -->
        <svg class="dreh" viewBox="0 0 20 20" aria-hidden="true">
          {#if g.achse === 'z'}
            <path d="M10 2 V18" class="achse" />
            <path d="M3.5 10.5 A6.5 2.6 0 1 0 6 8.2" />
            <path d="M6.6 5.9 L6 8.2 L8.3 8.9" />
          {:else}
            <circle cx="10" cy="14" r="1.8" class="voll" />
            <path d="M10 14 L15 5" class="achse" />
            <path d="M3.5 12 A7 7 0 0 1 8.5 6.2" />
            <path d="M6.3 5.6 L8.5 6.2 L7.8 8.4" />
          {/if}
        </svg>
        <HalteTaste richtung={-1} titel="{g.name} minus" ondruck={() => druck(i, -1)} onlos={() => los(i)} />
        <Grenzbalken gelenk={g} wert={q[i]} onwert={(w) => { const n = [...q]; n[i] = w; onstellung(n) }} />
        <HalteTaste richtung={1} titel="{g.name} plus" ondruck={() => druck(i, 1)} onlos={() => los(i)} />
        <span class="zahl wert">{fmt(q[i])}<span class="leise">°</span></span>
      </div>
    {/each}
  {:else}
    {#each KARTESISCH as achse, k}
      <div class="zeile">
        <span class="name">{achse}</span>
        <HalteTaste richtung={-1} titel="{achse} minus" ondruck={() => druck(k, -1)} onlos={() => los(k)} />
        <span class="zahl wert breit">{fmt(tcp[k])}<span class="leise">&nbsp;{einheit(k)}</span></span>
        <HalteTaste richtung={1} titel="{achse} plus" ondruck={() => druck(k, 1)} onlos={() => los(k)} />
        <span></span>
      </div>
    {/each}
    <p class="leise klein">{t.jog.tastatur}</p>
  {/if}

  <label class="tempo">
    <span class="leise">{t.jog.tempo}</span>
    <input type="range" min="5" max="100" step="5" value={tempo} oninput={(e) => setzeTempo(Number(e.currentTarget.value))} />
    <span class="zahl">{tempo} %</span>
    <span class="zahl leise">{tempoText}</span>
  </label>

  {#if modus === 'gelenk'}
    <dl class="lage">
      <dt class="leise">Flansch (<Begriff begriff="tcp" wort="TCP" /> ohne Werkzeug)</dt>
      <dd class="zahl">
        {#each ['x', 'y', 'z'] as achse, i}
          <span><span class="leise">{achse}</span> {fmt(tcp[i])}<span class="leise">&nbsp;mm</span></span>
        {/each}
      </dd>
    </dl>
  {/if}
</section>

<style>
  .jog {
    padding: 12px;
    border-bottom: 1px solid var(--linie);
  }
  .kopf {
    display: flex;
    align-items: center;
    justify-content: space-between;
    margin-bottom: 8px;
  }
  h2 {
    margin: 0;
    font: 600 16px/1.2 var(--schrift-schmal);
  }
  .optionen {
    display: flex;
    align-items: center;
    gap: 6px;
    margin-bottom: 8px;
    font-size: 12px;
  }
  .zeile {
    display: grid;
    grid-template-columns: 22px 24px 1fr 24px 56px;
    align-items: center;
    gap: 6px;
    height: 32px;
  }
  .zeile.gelenk { grid-template-columns: 22px 20px 24px 1fr 24px 54px; height: 34px; }
  .name { font: 600 14px var(--schrift-schmal); }
  .wert { font: 600 16px var(--schrift-schmal); }
  .breit { text-align: center; }
  .gelenk.hervor .ballon { border-width: 2.5px; }
  .gelenk[data-zustand='nahe'] .ballon { background: var(--warnung); color: oklch(0.21 0.004 250); border-color: oklch(0.21 0.004 250); }
  .gelenk[data-zustand='grenze'] .ballon { background: var(--fehler); border-color: var(--fehler); color: white; }
  .gelenk[data-zustand='grenze'] .wert { color: var(--fehler); }
  /* Eigene Symbole: Drehen um die Längsachse bzw. Schwenken um eine Querachse (Logik nach ISO 7000) */
  .dreh {
    width: 20px;
    height: 20px;
    fill: none;
    stroke: var(--text);
    stroke-width: 1.5;
    stroke-linecap: round;
    stroke-linejoin: round;
  }
  .dreh .achse { stroke-dasharray: 3 2; stroke-width: 1.2; }
  .dreh .voll { fill: var(--text); stroke: none; }
  .tempo {
    display: grid;
    grid-template-columns: 44px 1fr 40px 64px;
    align-items: center;
    gap: 6px;
    margin-top: 10px;
    font-size: 12px;
  }
  .tempo input { accent-color: var(--text); }
  .klein {
    margin: 6px 0 0;
    font-size: 12px;
  }
  .lage {
    margin: 12px 0 0;
    padding-top: 10px;
    border-top: 1px solid var(--linie);
  }
  .lage dt { font-size: 12px; margin-bottom: 2px; }
  .lage dd {
    margin: 0;
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    font: 500 15px var(--schrift-schmal);
  }
</style>
