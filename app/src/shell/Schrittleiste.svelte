<script lang="ts">
  // Feste Schrittleiste wie in Bambu Studio (Planung Kap. 5). Tasten 1 bis 5 wechseln.
  import { t } from '../i18n/de-CH'

  let { aktiv = $bindable() }: { aktiv: number } = $props()

  function taste(e: KeyboardEvent) {
    const ziel = e.target as HTMLElement
    if (ziel.closest('input, textarea, [contenteditable]') || e.ctrlKey || e.altKey || e.metaKey) return
    const n = Number(e.key)
    if (n >= 1 && n <= 5) aktiv = n - 1
  }
</script>

<svelte:window onkeydown={taste} />

<nav aria-label="Ablauf">
  {#each t.schritte as name, i}
    <button
      class:aktiv={aktiv === i}
      aria-current={aktiv === i ? 'step' : undefined}
      title="{name} (Taste {i + 1})"
      onclick={() => (aktiv = i)}
    >
      <span class="nr">{i + 1}</span>{name}
    </button>
  {/each}
</nav>

<style>
  nav {
    display: flex;
    height: 100%;
  }
  button {
    display: flex;
    align-items: center;
    gap: 6px;
    border: 0;
    border-bottom: 2px solid transparent;
    background: none;
    padding: 0 14px;
    font-size: 13px;
    color: var(--text-leise);
    cursor: pointer;
    transition: color var(--dauer);
  }
  button:hover { color: var(--text); }
  button.aktiv {
    color: var(--text);
    font-weight: 600;
    border-bottom-color: var(--akzent);
  }
  .nr {
    font-size: 11px;
    font-variant-numeric: tabular-nums;
    color: var(--text-leise);
    font-weight: 400;
  }
</style>
