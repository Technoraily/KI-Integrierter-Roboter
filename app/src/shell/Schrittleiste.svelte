<script lang="ts">
  import Symbol from '../ui/Symbol.svelte'
  // Feste Schrittleiste wie in Bambu Studio (Planung Kap. 5). Tasten 1 bis 5 wechseln.
  import { t } from '../i18n/de-CH'

  let { aktiv = $bindable(), merk = [] }: {
    aktiv: number
    /** Zusatz je Schritt, z. B. «✕ 2» bei Simulieren oder «gesperrt» bei Ausführen */
    merk?: ({ text: string; art: 'fehler' | 'warnung' | 'ok' | 'gesperrt'; titel: string } | null)[]
  } = $props()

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
      title="{name} (Taste {i + 1}){merk[i] ? ` – ${merk[i]!.titel}` : ''}"
      onclick={() => (aktiv = i)}
    >
      <span class="ballon">{i + 1}</span>{name}
      {#if merk[i]}<span class="merk {merk[i]!.art}">{#if merk[i]!.art === 'gesperrt'}<Symbol name="schloss" /><span class="nur-vorlesen">{merk[i]!.text}</span>{:else}{merk[i]!.text}{/if}</span>{/if}
    </button>
  {/each}
</nav>

<style>
  /* Schritte mit Positionsnummer; der aktuelle Schritt ist schwarz unterlegt */
  nav {
    display: flex;
    gap: 2px;
    height: 100%;
  }
  button {
    display: flex;
    align-items: center;
    gap: 8px;
    border: 0;
    background: none;
    padding: 0 14px 0 8px;
    font: 500 15px var(--schrift-schmal);
    color: var(--text-leise);
    cursor: pointer;
    transition: color var(--dauer);
  }
  button:hover { color: var(--text); }
  .merk { font: 600 12px var(--schrift-schmal); padding: 0 5px; border-radius: 2px; line-height: 18px; }
  .merk.fehler { background: var(--fehler); color: #fff; }
  .merk.warnung { background: var(--warnung); color: #1c1c1e; }
  .merk.ok { border: 1px solid currentColor; line-height: 16px; }
  .merk.gesperrt { padding: 0; }
  button.aktiv {
    background: var(--aktiv);
    color: var(--auf-aktiv);
  }
</style>
