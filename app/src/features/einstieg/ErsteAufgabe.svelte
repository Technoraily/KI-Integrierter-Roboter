<script lang="ts">
  import Symbol from '../../ui/Symbol.svelte'
  // Geführte erste Aufgabe (Planung 13a): Liste am Rand, hakt sich selbst ab, ausblendbar, über «Befehle» wieder holbar.
  import { AUFGABEN, type Stand } from '../../core/einstieg/einstieg'

  let { stand, onoeffnen, onzeigen, onweg }: {
    stand: Stand
    onoeffnen: () => void
    onzeigen: (schritt: number, reiter?: 'schritte' | 'punkte') => void
    onweg: () => void
  } = $props()

  // Einmal Erledigtes bleibt abgehakt, auch wenn man danach weiterarbeitet
  let fertig = $state<string[]>([])
  $effect(() => {
    const neu = AUFGABEN.filter((a) => !fertig.includes(a.id) && a.erledigt(stand)).map((a) => a.id)
    if (neu.length) fertig = [...fertig, ...neu]
  })
  const jetzt = $derived(AUFGABEN.find((a) => !fertig.includes(a.id)))
  const beispielOffen = $derived(stand.projekt.zelle.objekte.some((o) => o.name === 'Würfel'))
</script>

<section aria-label="Erste Aufgabe">
  <div class="kopf"><h2>Erste Aufgabe</h2><button class="ikon" onclick={onweg} title="Ausblenden" aria-label="Ausblenden"><Symbol name="schliessen" /></button></div>
  {#if !beispielOffen && fertig.length === 0}
    <button class="haupt" onclick={onoeffnen}>Beispiel öffnen</button>
  {:else}
    <ol>
      {#each AUFGABEN as a, i (a.id)}
        <li class:jetzt={a === jetzt}>
          <span class="ballon" class:ok={fertig.includes(a.id)}>{fertig.includes(a.id) ? '✓' : i + 1}</span>
          <div>
            <span class="was">{a.titel}</span>{#if fertig.includes(a.id)}<span class="nur-vorlesen"> erledigt</span>{/if}
            {#if a === jetzt}
              <p>{a.wie}</p>
              <button onclick={() => onzeigen(a.schritt, a.reiter)} class="ikon" title="Dorthin" aria-label="Dorthin"><Symbol name="linear" /></button>
            {/if}
          </div>
        </li>
      {/each}
    </ol>
    {#if !jetzt}<p><strong>✓ Geschafft</strong></p>{/if}
  {/if}
</section>

<style>
  section { padding: 12px; border-bottom: var(--rand-stark); background: var(--flaeche-2); }
  .kopf { display: flex; justify-content: space-between; align-items: center; margin-bottom: 6px; }
  h2 { margin: 0; font: 600 16px/1.2 var(--schrift-schmal); }
  p { margin: 2px 0 6px; font-size: 13px; }
  ol { margin: 0; padding: 0; list-style: none; }
  li { display: grid; grid-template-columns: 20px 1fr; gap: 8px; padding: 3px 0; color: var(--text-leise); }
  li.jetzt { color: var(--text); }
  li.jetzt .was { font-weight: 600; }
  .ballon.ok { background: var(--aktiv); color: var(--auf-aktiv); border-color: var(--aktiv); }
  button { height: 26px; padding: 0 10px; border: 1px solid var(--text-leise); border-radius: var(--r-feld); background: var(--flaeche-1); font: 500 13px var(--schrift-schmal); cursor: pointer; }
  button:hover { border-color: var(--text); }
  button.haupt { background: var(--aktiv); color: var(--auf-aktiv); border-color: var(--aktiv); font-weight: 600; }
  .nur-vorlesen { position: absolute; width: 1px; height: 1px; overflow: hidden; clip-path: inset(50%); }
</style>
