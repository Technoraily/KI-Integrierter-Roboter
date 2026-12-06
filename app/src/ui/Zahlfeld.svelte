<script lang="ts">
  // Zahleneingabe in mm oder Grad; nimmt auch Rechnungen wie «120/2+5» (Planung 6.1).
  // Übernimmt bei Enter oder beim Verlassen; Esc stellt den alten Wert her.
  import { rechne } from '../core/zelle/zelle'
  import { zahlText } from './zahl'

  let { wert, einheit = 'mm', beschriftung, min, onwert, stellen = 1 }: {
    wert: number
    einheit?: string
    beschriftung: string
    min?: number
    stellen?: number
    onwert: (v: number) => void
  } = $props()

  const zeige = (v: number) => zahlText(v, stellen, false)
  let text = $state('')
  let fokus = $state(false)
  let falsch = $state(false)
  $effect(() => {
    if (!fokus) text = zeige(wert)
  })

  function uebernehmen() {
    const v = rechne(text.replace(/[’']/g, ''))
    if (v === null || (min !== undefined && v < min)) {
      falsch = true
      return false
    }
    falsch = false
    const r = Math.round(v * 1000) / 1000
    if (r !== wert) onwert(r)
    text = zeige(r)
    return true
  }
</script>

<label class="feld" class:falsch>
  <span class="name">{beschriftung}</span>
  <input
    type="text"
    inputmode="decimal"
    bind:value={text}
    onfocus={(e) => { fokus = true; (e.currentTarget as HTMLInputElement).select() }}
    onblur={() => { if (!uebernehmen()) { text = zeige(wert); falsch = false } fokus = false }}
    onkeydown={(e) => {
      if (e.key === 'Enter') { if (uebernehmen()) (e.currentTarget as HTMLInputElement).select() }
      if (e.key === 'Escape') { e.stopPropagation(); text = zeige(wert); falsch = false; (e.currentTarget as HTMLInputElement).blur() }
    }}
    aria-label="{beschriftung} in {einheit}"
    aria-invalid={falsch}
  />
  <span class="einheit">{einheit}</span>
</label>

<style>
  .feld {
    display: grid;
    grid-template-columns: auto 1fr auto;
    align-items: center;
    height: 28px;
    padding: 0 6px;
    border: 1px solid var(--text-leise);
    border-radius: var(--r-feld);
    background: var(--flaeche-2);
    cursor: text;
  }
  .feld:focus-within { border-color: var(--text); outline: 1px solid var(--text); }
  .feld.falsch { border-color: var(--fehler); outline: 1px solid var(--fehler); }
  .name { font: 500 13px var(--schrift-schmal); color: var(--text-leise); }
  input {
    min-width: 0;
    width: 100%;
    padding: 0 4px;
    border: 0;
    background: none;
    color: var(--text);
    text-align: right;
    font: 500 15px var(--schrift-schmal);
    font-variant-numeric: tabular-nums;
    outline: none;
  }
  .einheit { font: 500 12px var(--schrift-schmal); color: var(--text-leise); }
</style>
