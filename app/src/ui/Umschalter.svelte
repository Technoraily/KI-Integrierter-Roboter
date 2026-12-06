<script lang="ts" generics="T">
  // Segment-Umschalter: eine Auswahl aus wenigen Möglichkeiten.
  let { werte, wert, onwahl, beschriftung, name }: {
    werte: T[]
    wert: T
    onwahl: (w: T) => void
    beschriftung: (w: T) => string
    name: string
  } = $props()
</script>

<div class="umschalter" role="radiogroup" aria-label={name}>
  {#each werte as w}
    <button role="radio" aria-checked={w === wert} class:an={w === wert} onclick={() => onwahl(w)}>{beschriftung(w)}</button>
  {/each}
</div>

<style>
  .umschalter {
    display: inline-flex;
    border: 1px solid var(--text-leise);
    border-radius: var(--r-feld);
    overflow: hidden;
  }
  button {
    height: 22px;
    padding: 0 8px;
    border: 0;
    background: none;
    color: var(--text-leise);
    font-size: 12px;
    font-variant-numeric: tabular-nums;
    cursor: pointer;
  }
  button + button { border-left: 1px solid var(--linie); }
  button:hover { color: var(--text); }
  button.an { background: var(--aktiv); color: var(--auf-aktiv); font-weight: 600; }
</style>
