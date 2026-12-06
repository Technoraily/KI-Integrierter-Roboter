<script lang="ts">
  // Kopf: Zustand der KI-Schnittstelle (Planung 12.5.1 Punkt 8, 12.5.5) mit kleinem Feld zum
  // Ein-/Ausschalten, Protokoll der letzten Aufrufe und Vorlage zum Verbinden.
  import type { KiSchnittstelle } from './ki.svelte'

  let { ki }: { ki: KiSchnittstelle } = $props()
  let offen = $state(false)
  const text = $derived(!ki.status.an ? 'KI aus' : ki.status.verbunden ? 'KI verbunden' : 'KI an')
  const zeit = (d: Date) => d.toLocaleTimeString('de-CH', { hour: '2-digit', minute: '2-digit', second: '2-digit' })
</script>

{#if ki.verfuegbar}
  <div class="ki">
    <button class="zustand" class:an={ki.status.an} class:verbunden={ki.status.verbunden} onclick={() => (offen = !offen)}
      aria-expanded={offen} title="KI-Schnittstelle (MCP)">
      <span class="punkt" aria-hidden="true"></span>{text}
    </button>
    {#if offen}
      <div class="feld" role="dialog" aria-label="KI-Schnittstelle">
        <p class="kopfzeile">
          <strong>KI-Schnittstelle (MCP)</strong>
          <button onclick={() => ki.schalten(!ki.status.an)}>{ki.status.an ? 'Ausschalten und trennen' : 'Einschalten'}</button>
        </p>
        <p class="leise">
          KI-Programme wie Claude Code bauen hier Zellen und Programme in der Simulation. Den echten Arm können sie nie bewegen;
          jede Änderung steht als «KI: …» im Rückgängig-Verlauf.
        </p>
        {#if ki.fehler}<p class="fehler">{ki.fehler}</p>{/if}
        {#if ki.status.an}
          <p>Adresse <code>http://127.0.0.1:{ki.status.port}/mcp</code>{#if ki.status.port_gewechselt} · <span class="fehler">Port gewechselt: Clients mit fester Adresse finden die App nicht.</span>{/if}</p>
          <p class="leise">Claude Code verbinden (einmalig, im Terminal):</p>
          <code class="vorlage">claude mcp add --scope user roboter-studio -- "&lt;Pfad&gt;\roboter-studio.exe" --mcp-stdio</code>
          <p><button onclick={() => ki.neuerSchluessel()}>Neuer Schlüssel</button> <span class="leise">beendet alle Verbindungen</span></p>
          <h3>Letzte Aufrufe</h3>
          {#if ki.protokoll.length}
            <ol>
              {#each ki.protokoll.slice(0, 12) as p}
                <li class:fehl={!p.ok}><span class="zeit">{zeit(p.zeit)}</span> {p.werkzeug} <span class="leise">{p.client}</span>{#if !p.ok}<br /><span class="fehler">{p.kurz}</span>{/if}</li>
              {/each}
            </ol>
          {:else}
            <p class="leise">Noch keine.</p>
          {/if}
        {/if}
      </div>
    {/if}
  </div>
{/if}

<style>
  .ki { position: relative; align-self: center; }
  .zustand {
    display: inline-flex; align-items: center; gap: 6px; height: 28px; padding: 0 10px;
    border: 1px solid var(--text-leise); border-radius: var(--r-feld);
    background: var(--flaeche-1); color: var(--text-leise);
    font: 500 13px var(--schrift-schmal); cursor: pointer; white-space: nowrap;
  }
  .punkt { width: 8px; height: 8px; border-radius: 50%; border: 1.5px solid currentColor; }
  .zustand.an { color: var(--text); border-color: var(--text); }
  .zustand.verbunden .punkt { background: currentColor; }
  .feld {
    position: absolute; right: 0; top: 34px; z-index: 30; width: 380px; max-height: 70vh; overflow: auto;
    padding: 12px; background: var(--flaeche-1); color: var(--text);
    border: var(--rand-stark); box-shadow: 0 6px 18px rgb(0 0 0 / 0.25);
  }
  .feld p { margin: 0 0 8px; font-size: 13px; }
  .kopfzeile { display: flex; justify-content: space-between; align-items: center; gap: 8px; }
  .feld button {
    height: 26px; padding: 0 10px; border: 1px solid var(--text-leise); border-radius: var(--r-feld);
    background: var(--flaeche-2); color: var(--text); font: 500 12px var(--schrift-schmal); cursor: pointer;
  }
  code { font-size: 12px; }
  .vorlage { display: block; margin: 0 0 8px; padding: 6px; background: var(--flaeche-2); user-select: all; word-break: break-all; }
  h3 { margin: 10px 0 4px; font: 600 12px var(--schrift-schmal); text-transform: uppercase; color: var(--text-leise); }
  ol { margin: 0; padding: 0; list-style: none; font-size: 12px; }
  li { padding: 3px 0; border-bottom: 1px solid var(--linie); }
  .zeit { font-variant-numeric: tabular-nums; color: var(--text-leise); }
  .leise { color: var(--text-leise); }
  .fehler { color: var(--fehler); }
</style>
