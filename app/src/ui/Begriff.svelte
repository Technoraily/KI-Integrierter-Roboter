<script lang="ts" module>
  // Fachbegriffe (Planung 13a): gepunktet unterstrichen, Klick zeigt einen Satz und ein kleines Bild.
  const BEGRIFFE = {
    tcp: { titel: 'TCP, der Arbeitspunkt', text: 'Der Punkt, den der Arm an einen Ort bringt. Ohne Werkzeug ist das die Mitte der Flanschfläche, mit Greifer die Mitte zwischen den Fingern.' },
    singularitaet: { titel: 'Singularität', text: 'Eine Stellung, in der zwei Achsen dasselbe tun, zum Beispiel J4 und J6 bei gerader Hand. Auf einer geraden Bahn müssten sie dort sehr schnell drehen. Abhilfe: die Hand etwas beugen.' },
    armhaltung: { titel: 'Armhaltung', text: 'Der Arm erreicht denselben Punkt oft auf mehrere Arten, zum Beispiel mit dem Ellbogen oben oder unten. Der Punkt merkt sich die Haltung.' },
  } as const
</script>

<script lang="ts">
  import Symbol from './Symbol.svelte'
  /** Mit `begriff` ein Fachwort mit Bild, sonst ein ⓘ mit eigenem Titel und Text */
  let { begriff, wort, titel = '', text = '' }: { begriff?: keyof typeof BEGRIFFE; wort?: string; titel?: string; text?: string } = $props()
  const b = $derived(begriff ? BEGRIFFE[begriff] : { titel, text })
  const id = $props.id()
  let knopf = $state<HTMLButtonElement>()
  let feld = $state<HTMLSpanElement>()
  function lage(e: ToggleEvent) {
    if (e.newState !== 'open' || !knopf || !feld) return
    const r = knopf.getBoundingClientRect()
    const h = feld.offsetHeight
    feld.style.left = `${Math.max(8, Math.min(r.left, innerWidth - feld.offsetWidth - 8))}px`
    feld.style.top = `${r.bottom + 6 + h > innerHeight ? r.top - h - 6 : r.bottom + 6}px`
  }
</script>

<button bind:this={knopf} popovertarget={id} class:info={!wort} title={wort ? 'Was heisst das?' : b.titel} aria-label={wort ? undefined : `Info: ${b.titel}`}>{#if wort}{wort}{:else}<Symbol name="info" />{/if}</button><span bind:this={feld} {id} popover ontoggle={lage}>
  <strong>{b.titel}</strong>
  {#if begriff}<svg class="bild" viewBox="0 0 200 80" aria-hidden="true">
    {#if begriff === 'tcp'}
      <path d="M20 40 H90 M90 22 V58 M90 28 H98 V52 H90 M98 32 H140 V36 M98 48 H140 V44" /><circle cx="140" cy="40" r="4" class="punkt" /><path d="M150 40 H190 M140 14 V30" class="fein" />
    {:else if begriff === 'singularitaet'}
      <path d="M20 40 H180" /><circle cx="50" cy="40" r="6" class="gelenk" /><circle cx="100" cy="40" r="6" class="gelenk" /><circle cx="150" cy="40" r="6" class="gelenk" />
      <text x="50" y="66">J4</text><text x="100" y="66">J5</text><text x="150" y="66">J6</text><path d="M40 24 A12 6 0 0 1 60 24 M140 24 A12 6 0 0 1 160 24" class="fein" />
    {:else}
      <path d="M30 60 L85 12 L160 44" /><path d="M30 60 L105 74 L160 44" stroke-dasharray="5 4" /><circle cx="30" cy="60" r="5" class="gelenk" /><circle cx="85" cy="12" r="5" class="gelenk" /><circle cx="105" cy="74" r="5" class="gelenk" /><circle cx="160" cy="44" r="4" class="punkt" />
    {/if}
  </svg>{:else}<br />{/if}
  {b.text}
</span>

<style>
  button { padding: 0; border: 0; background: none; color: inherit; font: inherit; text-decoration: underline dotted; text-underline-offset: 3px; cursor: help; }
  span[popover] { position: fixed; inset: auto; width: 260px; margin: 0; padding: 12px; border: var(--rand-stark); border-radius: 4px; background: var(--flaeche-2); color: var(--text); font: 400 13px/1.4 var(--schrift); text-transform: none; letter-spacing: 0; }
  strong { font: 600 15px/1.2 var(--schrift-schmal); }
  .info { text-decoration: none; color: var(--text-leise); cursor: pointer; }
  .info:hover { color: var(--text); }
  .bild { display: block; width: 100%; margin: 8px 0; }
  path, circle { fill: none; stroke: var(--text); stroke-width: 2; }
  .fein { stroke-width: 1; }
  .punkt { fill: var(--fehler); stroke: none; }
  .gelenk { fill: var(--flaeche-2); }
  text { fill: var(--text); font: 500 12px var(--schrift-schmal); text-anchor: middle; }
</style>
