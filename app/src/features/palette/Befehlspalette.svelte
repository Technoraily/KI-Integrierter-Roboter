<script lang="ts">
  // Befehlspalette (Strg+K, Planung 6.6): alle Befehle per Suche, Kürzel daneben.
  // Esc hält zuerst den Arm an, wenn er fährt; schliessen tut Esc nur im Stillstand (Planung 7, Punkt 7).
  import { tick } from 'svelte'
  import { befehle, suche, type AppBefehl } from './befehle.svelte'

  let { offen = $bindable(), armFaehrt, anhalten }: { offen: boolean; armFaehrt: () => boolean; anhalten: () => void } = $props()

  let eingabe = $state('')
  let wahl = $state(0)
  let feld: HTMLInputElement | undefined = $state()

  const treffer = $derived(suche(befehle.liste, eingabe))

  $effect(() => {
    if (offen) {
      eingabe = ''
      wahl = 0
      tick().then(() => feld?.focus())
    }
  })
  $effect(() => {
    eingabe
    wahl = 0
  })

  function ausfuehren(b: AppBefehl | undefined) {
    if (!b || b.moeglich?.() === false) return
    offen = false
    b.ausfuehren()
  }

  function taste(e: KeyboardEvent) {
    e.stopPropagation()
    if (e.key === 'Escape') {
      e.preventDefault()
      if (armFaehrt()) anhalten()
      else offen = false
    } else if (e.key === 'ArrowDown') {
      e.preventDefault()
      wahl = Math.min(treffer.length - 1, wahl + 1)
    } else if (e.key === 'ArrowUp') {
      e.preventDefault()
      wahl = Math.max(0, wahl - 1)
    } else if (e.key === 'Enter') {
      e.preventDefault()
      ausfuehren(treffer[wahl])
    }
  }
</script>

{#if offen}
  <div class="schleier" role="presentation" onpointerdown={(e) => { if (e.target === e.currentTarget) offen = false }}>
    <div class="palette" role="dialog" aria-modal="true" aria-label="Befehle">
      <input bind:this={feld} bind:value={eingabe} onkeydown={taste} placeholder="Befehl suchen, z. B. «speichern» oder «punkt»"
        role="combobox" aria-expanded="true" aria-controls="befehlsliste" aria-activedescendant={treffer[wahl] ? `b-${treffer[wahl].id}` : undefined} />
      <ul id="befehlsliste" role="listbox">
        {#each treffer as b, i (b.id)}
          {@const geht = b.moeglich?.() !== false}
          <!-- Tastatur läuft über das Suchfeld (Combobox-Muster), darum hier nur Klick -->
          <!-- svelte-ignore a11y_click_events_have_key_events -->
          <li id="b-{b.id}" role="option" aria-selected={i === wahl} aria-disabled={!geht} class:wahl={i === wahl} class:aus={!geht}
            onpointerenter={() => (wahl = i)} onclick={() => ausfuehren(b)}>
            <span class="gruppe">{b.gruppe}</span>
            <span class="titel">{b.titel}</span>
            {#if b.kuerzel}<kbd>{b.kuerzel}</kbd>{/if}
          </li>
        {:else}
          <li class="leer">Kein Befehl passt zu «{eingabe}».</li>
        {/each}
      </ul>
    </div>
  </div>
{/if}

<style>
  .schleier {
    position: fixed;
    inset: 0;
    z-index: 10;
    display: grid;
    justify-items: center;
    align-items: start;
    padding-top: 72px;
    background: oklch(0.2 0 0 / 0.25);
  }
  .palette {
    width: min(560px, 90vw);
    border: var(--rand-stark);
    border-radius: 6px;
    background: var(--flaeche-2);
    box-shadow: 0 8px 24px oklch(0 0 0 / 0.25);
    overflow: hidden;
  }
  input {
    width: 100%;
    height: 42px;
    padding: 0 14px;
    border: 0;
    border-bottom: 1px solid var(--linie);
    background: none;
    color: var(--text);
    font: 500 16px var(--schrift);
    outline: none;
  }
  ul {
    max-height: 380px;
    margin: 0;
    padding: 4px 0;
    overflow-y: auto;
    list-style: none;
  }
  li {
    display: grid;
    grid-template-columns: 96px 1fr auto;
    align-items: center;
    gap: 10px;
    height: 32px;
    padding: 0 14px;
    cursor: pointer;
  }
  li.wahl { background: var(--aktiv); color: var(--auf-aktiv); }
  li.wahl .gruppe { color: inherit; opacity: 0.7; }
  li.aus { opacity: 0.45; cursor: default; }
  .gruppe { font-size: 12px; color: var(--text-leise); }
  .titel { font-size: 14px; }
  kbd {
    padding: 1px 6px;
    border: 1px solid currentColor;
    border-radius: 2px;
    font: 500 12px var(--schrift-schmal);
    opacity: 0.8;
  }
  .leer { color: var(--text-leise); cursor: default; grid-template-columns: 1fr; }
</style>
