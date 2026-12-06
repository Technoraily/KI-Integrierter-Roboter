<script lang="ts">
  import Schrittleiste from './Schrittleiste.svelte'
  import Meldungsleiste from './Meldungsleiste.svelte'
  import Viewport from '../viewport/Viewport.svelte'
  import JogPanel from '../features/jog/JogPanel.svelte'
  import { profil } from '../core/robot/profil'
  import { Jog, type Meldung } from '../core/jog/jog'
  import { t } from '../i18n/de-CH'
  import Typenschild from '../features/typenschild/Typenschild.svelte'
  import GelenkKarte from '../features/gelenkkarte/GelenkKarte.svelte'
  import { stil } from '../ui/stil'

  // Wo jeder Schritt gebaut wird (Planung 16.1)
  const meilenstein = ['M8', 'M4', 'M5', 'M6', 'M7']

  // Arbeitsstellung: J3 und J5 gebeugt, damit keine Handgelenk-Singularität (Planung 10.2a)
  const ARBEIT = [0, 30, 60, 0, 60, 0]

  // Stellung über die Adresse vorgeben, z. B. ?q=0,30,60,0,60,0 (für Screenshots und Tests)
  const ausAdresse = new URLSearchParams(location.search).get('q')?.split(',').map(Number)
  const start = ausAdresse?.length === 6 && ausAdresse.every(Number.isFinite) ? ausAdresse : [0, 0, 0, 0, 0, 0]

  const jog = new Jog(start)
  let schritt = $state(0)
  let winkel = $state([...start])
  let meldung = $state<Meldung | null>(null)
  let grafik = $state('')
  let hervor = $state<number | null>(null) // Gelenk unter der Maus, in Karte und Liste gleich

  // Bewegungstakt: läuft nur, solange sich etwas bewegt
  let takt = 0
  let zuletzt = 0
  function laufe(jetzt: number) {
    const dt = zuletzt ? (jetzt - zuletzt) / 1000 : 1 / 60
    zuletzt = jetzt
    if (jog.takt(dt)) winkel = [...jog.q]
    meldung = jog.meldung
    if (jog.aktiv()) takt = requestAnimationFrame(laufe)
    else {
      takt = 0
      zuletzt = 0
    }
  }
  function anstossen() {
    meldung = jog.meldung
    if (!takt) takt = requestAnimationFrame(laufe)
  }

  function stellung(q: number[]) {
    jog.setzeStellung(q)
    winkel = [...jog.q]
    meldung = null
  }

  function griff(p: [number, number, number] | null) {
    jog.folge(p)
    anstossen()
  }

  // Tastatur (Planung 6.5): Pfeile x/y, Bild↑/↓ z; nur im Modus «Gerade»
  const TASTEN: Record<string, [number, 1 | -1]> = {
    ArrowRight: [0, 1], ArrowLeft: [0, -1], ArrowUp: [1, 1], ArrowDown: [1, -1], PageUp: [2, 1], PageDown: [2, -1],
  }
  function taste(e: KeyboardEvent, runter: boolean) {
    const ziel = e.target as HTMLElement
    if (ziel.closest('input, textarea, [role="slider"], [contenteditable]')) return
    if (e.key === 'Escape') {
      jog.halt(true)
      anstossen()
      return
    }
    const b = TASTEN[e.key]
    if (!b || jog.modus !== 'kartesisch') return
    e.preventDefault()
    if (e.repeat) return
    if (runter) {
      jog.druecke(b[0], b[1])
      anstossen()
    } else jog.loslassen(b[0])
  }
  // Fenster verliert den Fokus: sofort halten (Planung 7.3)
  function fokusWeg() {
    jog.halt(true)
    anstossen()
  }
</script>

<svelte:window onkeydown={(e) => taste(e, true)} onkeyup={(e) => taste(e, false)} onblur={fokusWeg} />

<div class="fenster">
  <header>
    {#if stil === 'typenschild'}
      <span class="titel"><Typenschild betrieb="Simulation" /></span>
    {:else}
    <span class="titel">
      <svg class="marke" viewBox="0 0 20 20" aria-hidden="true">
        <path class="m1" d="M10 1.5 L17.5 6 L17.5 14 L10 18.5 L2.5 14 L2.5 6 Z" />
        <path class="m2" d="M10 1.5 L17.5 6 L10 10.5 Z" />
        <path class="m3" d="M10 10.5 L17.5 6 L17.5 14 Z" />
        <circle class="m4" cx="10" cy="10.5" r="2.2" />
      </svg>
      {t.app}
    </span>
    {/if}
    <Schrittleiste bind:aktiv={schritt} />
    <span class="modus">{t.modusSim}</span>
  </header>

  <aside>
    <section>
      <h2>{t.schritte[schritt]}</h2>
      <p class="leise">{t.kommtIn(meilenstein[schritt])}</p>
    </section>

    {#if stil === 'typenschild'}
      <GelenkKarte q={winkel} {hervor} onhervor={(i) => (hervor = i)} />
    {/if}
    <JogPanel {jog} q={winkel} onstellung={stellung} onaenderung={anstossen} {hervor} onhervor={(i) => (hervor = i)} />

    <section class="stellungen">
      <button onclick={() => stellung([0, 0, 0, 0, 0, 0])}>{t.nullstellung}</button>
      <button onclick={() => stellung([...ARBEIT])}>{t.arbeitsstellung}</button>
    </section>
    <p class="hinweis leise">{t.griff} {t.vorschauHinweis2}</p>
  </aside>

  <main>
    <Viewport {winkel} onGrafik={(g) => (grafik = g)} onGriff={griff} />
    <table class="schriftfeld" aria-hidden="true">
      <tbody>
        <tr><td colspan="2" class="sf-titel">{t.app}</td><td>Blatt</td><td>{t.schritte[schritt]}</td></tr>
        <tr><td>Roboter</td><td>kira6</td><td>Masse</td><td>mm, °</td></tr>
        <tr><td>Reichweite</td><td>450 mm</td><td>Stand</td><td>06.12.2026</td></tr>
      </tbody>
    </table>
    <Meldungsleiste {meldung} onschliessen={() => { jog.meldung = null; meldung = null }} />
  </main>

  <footer>
    <span class="leise">{t.app} · {profil.name}</span>
    <span class="leise">{grafik}</span>
  </footer>
</div>

<style>
  .fenster {
    display: grid;
    grid-template-columns: 340px 1fr;
    grid-template-rows: 40px 1fr 24px;
    grid-template-areas: 'kopf kopf' 'seite ansicht' 'fuss fuss';
    height: 100%;
    min-width: 1280px;
    min-height: 600px;
  }
  header {
    grid-area: kopf;
    display: flex;
    align-items: stretch;
    gap: 24px;
    padding: 0 12px;
    background: var(--flaeche-1);
    border-bottom: 1px solid var(--linie);
  }
  .titel {
    display: flex;
    align-items: center;
    gap: 8px;
    align-self: center;
    font-weight: 600;
    font-size: 13px;
    width: 316px;
  }
  .modus {
    margin-left: auto;
    align-self: center;
    font-size: 11px;
    color: var(--text-leise);
    border: 1px solid var(--linie);
    border-radius: var(--r-feld);
    padding: 2px 8px;
  }
  aside {
    grid-area: seite;
    background: var(--flaeche-1);
    border-right: 1px solid var(--linie);
    overflow-y: auto;
  }
  section {
    padding: 12px;
    border-bottom: 1px solid var(--linie);
  }
  h2 {
    margin: 0 0 6px;
    font-size: 15px;
    font-weight: 600;
  }
  section p { margin: 0; }
  .stellungen {
    display: flex;
    gap: 6px;
  }
  .stellungen button {
    height: 24px;
    padding: 0 10px;
    border: 1px solid var(--linie);
    border-radius: var(--r-feld);
    background: var(--flaeche-2);
    cursor: pointer;
  }
  .stellungen button:hover { border-color: var(--text-leise); }
  .hinweis {
    margin: 0;
    padding: 12px;
    font-size: 11px;
    max-width: 44ch;
  }
  main {
    grid-area: ansicht;
    display: grid;
    grid-template-rows: 1fr auto;
    min-width: 0;
    min-height: 0;
  }
  footer {
    grid-area: fuss;
    display: flex;
    justify-content: space-between;
    align-items: center;
    padding: 0 12px;
    font-size: 11px;
    background: var(--flaeche-1);
    border-top: 1px solid var(--linie);
  }
</style>
