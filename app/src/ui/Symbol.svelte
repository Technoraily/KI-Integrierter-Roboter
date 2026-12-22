<script lang="ts">
  // Ein Symbol aus der gemeinsamen Liste (Gestaltung 8.3). Den Namen trägt die Schaltfläche (title, aria-label).
  import { SYMBOL } from '../features/aufbauen/symbole'
  let { name }: { name: keyof typeof SYMBOL } = $props()
</script>

<svg viewBox="0 0 20 20" aria-hidden="true"><path d={SYMBOL[name]} /></svg>

<style>
  svg { flex: none; width: 16px; height: 16px; fill: none; stroke: currentColor; stroke-width: 1.5; stroke-linecap: round; stroke-linejoin: round; vertical-align: -3px; }
</style>
