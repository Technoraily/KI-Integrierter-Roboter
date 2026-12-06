<script lang="ts">
  // Gelenkkarte: Seitenansicht des Arms in seiner eigenen Ebene (um −J1 gedreht), live.
  // Positionsnummern wie auf einer Zusammenbauzeichnung, Masse wie auf einem Werkplan.
  // Farbe nur bei Abweichung (ISA-101): Nummer gelb nahe der Grenze, rot an der Grenze.
  import { gliedlagenRad, zuRad } from '../../core/kinematics/kinematik'
  import { profil, grenzzustand } from '../../core/robot/profil'

  let { q, hervor = null, onhervor }: { q: number[]; hervor?: number | null; onhervor?: (i: number | null) => void } = $props()

  const m = profil.masse_mm
  type P = [number, number]

  const ebene = $derived.by(() => {
    const lagen = gliedlagenRad(zuRad(q))
    const c = Math.cos(zuRad([q[0]])[0])
    const s = Math.sin(zuRad([q[0]])[0])
    // In die Armebene drehen: x' = cos·x + sin·y, z bleibt
    const p = (i: number): P => [c * lagen[i][0][3] + s * lagen[i][1][3], lagen[i][2][3]]
    return { j2: p(1), j3: p(2), j5: p(4), fl: p(5) }
  })

  const plus = (a: P, b: P): P => [a[0] + b[0], a[1] + b[1]]
  const minus = (a: P, b: P): P => [a[0] - b[0], a[1] - b[1]]
  const mal = (a: P, k: number): P => [a[0] * k, a[1] * k]
  const norm = (a: P): P => {
    const l = Math.hypot(a[0], a[1]) || 1
    return [a[0] / l, a[1] / l]
  }
  /** Nach aussen zeigende Richtung an einem Knick (Gegenrichtung der Winkelhalbierenden). */
  function aussen(mitte: P, a: P, b: P): P {
    const u = norm(minus(a, mitte))
    const v = norm(minus(b, mitte))
    const w = plus(u, v)
    if (Math.hypot(w[0], w[1]) < 0.2) return [-u[1], u[0]]
    return norm(mal(w, -1))
  }

  // Positionsnummern: [Gelenkpunkt, Nummernpunkt]
  const nummern = $derived.by(() => {
    const { j2, j3, j5, fl } = ebene
    const j4 = mal(plus(j3, j5), 0.5)
    const unterarm = norm(minus(j5, j3))
    let n4: P = [-unterarm[1], unterarm[0]]
    if (n4[1] < 0) n4 = mal(n4, -1)
    const hand = norm(minus(fl, j5))
    return [
      [[0, 36], [-190, 36]],
      [j2, plus(j2, mal(aussen(j2, [0, 0], j3), 110))],
      [j3, plus(j3, mal(aussen(j3, j2, j5), 100))],
      [j4, plus(j4, mal(n4, 85))],
      [j5, plus(j5, mal(aussen(j5, j3, fl), 85))],
      [fl, plus(fl, mal(hand, 80))],
    ] as [P, P][]
  })

  const y = (p: P) => -p[1]
  const pfad = (...ps: P[]) => ps.map((p, i) => `${i ? 'L' : 'M'}${p[0].toFixed(1)} ${y(p).toFixed(1)}`).join(' ')
  const fmt = (v: number) => Math.round(v).toString().replace('-', '−')

  // Masslinien: Höhe des Flansches über dem Tisch und Abstand von der J1-Achse
  const massX = $derived(Math.max(ebene.fl[0], ebene.j5[0], ebene.j3[0], 120) + 70)
  // Bildausschnitt: fest bis 520 mm Höhe, wächst nur, wenn der Arm höher steht (ruhiges Bild)
  const oben = $derived(Math.max(520, ebene.fl[1] + 90, ebene.j3[1] + 90, ebene.j5[1] + 90))
</script>

<figure class="karte">
  <svg viewBox="-300 {-oben} 880 {oben + 90}" role="img" aria-label="Seitenansicht des Arms mit Positionsnummern J1 bis J6">
    <defs>
      <pattern id="schraffur" width="14" height="14" patternUnits="userSpaceOnUse" patternTransform="rotate(45)">
        <line x1="0" y1="0" x2="0" y2="14" class="schraffurlinie" />
      </pattern>
      <marker id="pfeil" viewBox="0 0 10 10" refX="10" refY="5" markerWidth="16" markerHeight="16" markerUnits="userSpaceOnUse" orient="auto-start-reverse">
        <path d="M0 1.5 L10 5 L0 8.5 Z" class="pfeilspitze" />
      </marker>
    </defs>

    <!-- Tisch mit Schraffur, Mittellinie J1 -->
    <rect x="-300" y="0" width="880" height="16" fill="url(#schraffur)" />
    <line x1="-300" y1="0" x2="580" y2="0" class="kontur" />
    <line x1="0" y1="30" x2="0" y2={-(m.h_schulter + 90)} class="mittellinie" />

    <!-- Fuss und Säule -->
    <path d="M-98 0 L98 0 L98 -62 L90 -72 L-90 -72 L-98 -62 Z" class="dunkel" />
    <path d="M-72 -72 L72 -72 L60 -{m.h_schulter - 10} L-50 -{m.h_schulter - 10} Z" class="schale" />

    <!-- Glieder als umrandete Balken -->
    <path d={pfad(ebene.j2, ebene.j3)} class="glied rand" style="stroke-width:62" />
    <path d={pfad(ebene.j2, ebene.j3)} class="glied" style="stroke-width:56" />
    <path d={pfad(ebene.j3, ebene.j5)} class="glied rand" style="stroke-width:48" />
    <path d={pfad(ebene.j3, ebene.j5)} class="glied" style="stroke-width:42" />
    <path d={pfad(ebene.j5, ebene.fl)} class="glied rand" style="stroke-width:34" />
    <path d={pfad(ebene.j5, ebene.fl)} class="glied" style="stroke-width:28" />

    <!-- Drehachsen quer (J2, J3, J5) mit Mittelkreuz -->
    {#each [[ebene.j2, 34], [ebene.j3, 27], [ebene.j5, 19]] as [p, r]}
      {@const pp = p as P}
      <circle cx={pp[0]} cy={y(pp)} r={r as number} class="nabe" />
      <path d="M{pp[0] - (r as number) - 8} {y(pp)} h{2 * (r as number) + 16} M{pp[0]} {y(pp) - (r as number) - 8} v{2 * (r as number) + 16}" class="mittellinie fein" />
    {/each}
    <!-- Flansch -->
    <path d={pfad(ebene.fl, [ebene.fl[0] + 1, ebene.fl[1]])} class="unsichtbar" />

    <!-- Masse -->
    <g class="mass">
      {#if ebene.fl[1] > 90}
      <line x1={ebene.fl[0] + 12} y1={y(ebene.fl)} x2={massX + 12} y2={y(ebene.fl)} class="hilfslinie" />
      <line x1={massX} y1="0" x2={massX} y2={y(ebene.fl)} marker-start="url(#pfeil)" marker-end="url(#pfeil)" />
      <text x={massX + 14} y={y(ebene.fl) / 2} transform="rotate(-90 {massX + 14} {y(ebene.fl) / 2})" text-anchor="middle">{fmt(ebene.fl[1])}</text>
      {/if}
      <line x1={ebene.fl[0]} y1={y(ebene.fl) + 12} x2={ebene.fl[0]} y2="62" class="hilfslinie" />
      <line x1="0" y1="52" x2={ebene.fl[0]} y2="52" marker-start="url(#pfeil)" marker-end="url(#pfeil)" />
      <text x={ebene.fl[0] / 2} y="44" text-anchor="middle">{fmt(ebene.fl[0])}</text>
    </g>

    <!-- Positionsnummern -->
    {#each nummern as [an, bei], i}
      <g class="nummer" data-zustand={grenzzustand(profil.gelenke[i], q[i])} class:hervor={hervor === i}
        role="button" tabindex="-1" aria-label={profil.gelenke[i].name}
        onpointerenter={() => onhervor?.(i)} onpointerleave={() => onhervor?.(null)}>
        <line x1={an[0]} y1={y(an)} x2={bei[0]} y2={y(bei)} class="bezug" />
        <circle cx={an[0]} cy={y(an)} r="5" class="punkt" />
        <circle cx={bei[0]} cy={y(bei)} r="27" class="ballon" />
        <text x={bei[0]} y={y(bei) + 11} text-anchor="middle">{i + 1}</text>
      </g>
    {/each}
  </svg>
  <figcaption>Seitenansicht in der Armebene · Masse in mm (Flansch über Tisch, Abstand J1)</figcaption>
</figure>

<style>
  .karte {
    margin: 0;
    padding: 10px 12px 8px;
    border-bottom: 1px solid var(--linie);
  }
  svg {
    display: block;
    width: 100%;
    height: auto;
    overflow: visible;
  }
  figcaption {
    margin-top: 2px;
    font-size: 10px;
    color: var(--text-leise);
  }
  .kontur { stroke: var(--text); stroke-width: 3; }
  .schraffurlinie { stroke: var(--text-leise); stroke-width: 2; }
  .mittellinie { stroke: var(--text-leise); stroke-width: 2.5; stroke-dasharray: 34 8 4 8; fill: none; }
  .mittellinie.fein { stroke-width: 2; stroke-dasharray: 14 5 3 5; }
  .dunkel { fill: oklch(0.3 0.004 250); stroke: var(--text); stroke-width: 3; }
  .schale { fill: var(--flaeche-2); stroke: var(--text); stroke-width: 3; }
  .glied { fill: none; stroke: var(--flaeche-2); stroke-linecap: butt; }
  .glied.rand { stroke: var(--text); }
  .nabe { fill: var(--flaeche-2); stroke: var(--text); stroke-width: 3; }
  .unsichtbar { display: none; }
  .mass line { stroke: var(--text); stroke-width: 2; }
  .mass .hilfslinie { stroke-width: 1.5; stroke: var(--text-leise); }
  .pfeilspitze { fill: var(--text); }
  .mass text {
    font: italic 500 30px var(--schrift);
    fill: var(--text);
  }
  .nummer { cursor: default; }
  .bezug { stroke: var(--text); stroke-width: 2; }
  .punkt { fill: var(--text); }
  .ballon { fill: var(--flaeche-2); stroke: var(--text); stroke-width: 3; }
  .nummer text {
    font: 600 32px var(--schrift-schmal);
    fill: var(--text);
  }
  .nummer.hervor .ballon { stroke-width: 6; }
  .nummer[data-zustand='nahe'] .ballon { fill: var(--warnung); }
  .nummer[data-zustand='grenze'] .ballon { fill: var(--fehler); stroke: var(--fehler); }
  .nummer[data-zustand='grenze'] text { fill: white; }
</style>
