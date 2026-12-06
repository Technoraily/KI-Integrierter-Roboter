<script lang="ts">
  import Schrittleiste from './Schrittleiste.svelte'
  import Viewport from '../viewport/Viewport.svelte'
  import Grenzbalken from '../ui/Grenzbalken.svelte'
  import { profil } from '../core/robot/profil'
  import { t } from '../i18n/de-CH'
  import { vorwaerts } from '../core/kinematics/kinematik'

  // Wo jeder Schritt gebaut wird (Planung 16.1)
  const meilenstein = ['M8', 'M4', 'M5', 'M6', 'M7']

  let schritt = $state(0)
  // Stellung über die Adresse vorgeben, z. B. ?q=0,30,60,0,60,0 (für Screenshots und Tests)
  const ausAdresse = new URLSearchParams(location.search).get('q')?.split(',').map(Number)
  let winkel = $state(ausAdresse?.length === 6 && ausAdresse.every(Number.isFinite) ? ausAdresse : [0, 0, 0, 0, 0, 0])
  // Flanschlage aus der Kinematik (M1), nicht aus der 3D-Szene
  const flansch = $derived.by(() => {
    const m = vorwaerts(winkel)
    return [m[0][3], m[1][3], m[2][3]]
  })
  let grafik = $state('')

  // Arbeitsstellung: J3 und J5 gebeugt, damit keine Handgelenk-Singularität (Planung 10.2a)
  const ARBEIT = [0, 30, 60, 0, 60, 0]

  const fmt = (v: number) => v.toFixed(1).replace('.', ',').replace('-', '−')
</script>

<div class="fenster">
  <header>
    <span class="titel">{t.app}</span>
    <Schrittleiste bind:aktiv={schritt} />
    <span class="modus">{t.modusSim}</span>
  </header>

  <aside>
    <section>
      <h2>{t.schritte[schritt]}</h2>
      <p class="leise">{t.kommtIn(meilenstein[schritt])}</p>
    </section>

    <section>
      <div class="kopf">
        <h2>{t.gelenke}</h2>
        <div class="knoepfe">
          <button onclick={() => (winkel = [0, 0, 0, 0, 0, 0])}>{t.nullstellung}</button>
          <button onclick={() => (winkel = [...ARBEIT])}>{t.arbeitsstellung}</button>
        </div>
      </div>
      {#each profil.gelenke as g, i}
        <Grenzbalken gelenk={g} bind:wert={winkel[i]} />
      {/each}

      <dl class="lage">
        <dt class="leise">{t.flansch}</dt>
        <dd class="zahl">
          {#each ['x', 'y', 'z'] as achse, i}
            <span><span class="leise">{achse}</span> {fmt(flansch[i])}<span class="leise">&nbsp;mm</span></span>
          {/each}
        </dd>
      </dl>
      <p class="hinweis leise">{t.vorschauHinweis}</p>
    </section>
  </aside>

  <main>
    <Viewport {winkel} onGrafik={(g) => (grafik = g)} />
  </main>

  <footer>
    <span class="leise">{profil.name}</span>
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
  .kopf {
    display: flex;
    align-items: baseline;
    justify-content: space-between;
    margin-bottom: 6px;
  }
  .knoepfe { display: flex; gap: 4px; }
  .knoepfe button {
    height: 22px;
    padding: 0 8px;
    border: 1px solid var(--linie);
    border-radius: var(--r-feld);
    background: var(--flaeche-2);
    cursor: pointer;
    font-size: 11px;
  }
  .knoepfe button:hover { border-color: var(--text-leise); }
  .lage {
    margin: 12px 0 0;
    padding-top: 10px;
    border-top: 1px solid var(--linie);
  }
  .lage dt { font-size: 11px; margin-bottom: 2px; }
  .lage dd {
    margin: 0;
    display: grid;
    grid-template-columns: repeat(3, 1fr);
    font-size: 13px;
  }
  .hinweis {
    margin-top: 12px !important;
    font-size: 11px;
    max-width: 44ch;
  }
  main {
    grid-area: ansicht;
    display: grid;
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
