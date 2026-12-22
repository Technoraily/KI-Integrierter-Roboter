<script lang="ts">
  // Immer sichtbar, solange ein Arm verbunden ist (Planung 5.5, 7.1). Ersetzt den Not-Aus-Pilz nicht.
  import type { ArmVerbindung } from './arm.svelte'
  let { arm }: { arm: ArmVerbindung } = $props()
</script>

<div class="leiste">
  <button onpointerdown={() => arm.notHalt()} onclick={() => arm.notHalt()}>NOT-HALT</button>
  <span>Während der Fahrt auch Esc oder Leertaste. Bei Gefahr den Not-Aus-Pilz drücken: Nur er trennt den Strom.</span>
</div>

<style>
  .leiste { display: flex; align-items: center; gap: 12px; padding: 8px 12px; background: var(--flaeche-1); border-top: 1px solid var(--linie); font-size: 12px; }
  button { height: 40px; padding: 0 28px; border: 0; border-radius: var(--r-feld); background: var(--fehler); color: #fff; font: 600 18px var(--schrift-schmal); cursor: pointer; }
</style>
