<script lang="ts">
  import Symbol from '../../ui/Symbol.svelte'
  // Kürzel-Übersicht (Taste «?», Planung 13a): was im aktuellen Schritt gilt, dazu alle Befehle mit Kürzel.
  import { t } from '../../i18n/de-CH'
  import { befehle } from '../palette/befehle.svelte'

  let { offen = $bindable(), schritt }: { offen: boolean; schritt: number } = $props()
  let dialog = $state<HTMLDialogElement>()
  $effect(() => {
    if (offen && !dialog?.open) dialog?.showModal()
    if (!offen && dialog?.open) dialog.close()
  })

  const GERADE: [string, string][] = [['← → ↑ ↓', 'in x und y fahren (bei «Gerade»)'], ['Bild↑ Bild↓', 'in z fahren (bei «Gerade»)']]
  const NOTHALT: [string, string][] = [['Leertaste, Esc', 'Not-Halt, solange der Arm fährt']]
  const HIER: [string, string][][] = [
    [...NOTHALT, ...GERADE],
    [['V', 'Verschieben'], ['D', 'Drehen'], ['Entf', 'Auswahl löschen'], ['Esc', 'Auswahl aufheben']],
    [['Entf', 'Schritt oder Punkt löschen'], ['Alt+↑ Alt+↓', 'Schritt verschieben'], ['Esc', 'Auswahl aufheben'], ...GERADE],
    [['Leertaste', 'Abspielen und anhalten'], ['← →', '0,1 s zurück oder vor'], ['Umschalt+← →', '1 s zurück oder vor'], ['Pos1 Ende', 'Anfang oder Ende']],
    NOTHALT,
  ]
  const alle = $derived(befehle.liste.filter((b) => b.kuerzel && b.id !== 'wiederholen-y'))
</script>

<dialog bind:this={dialog} onclose={() => (offen = false)} aria-labelledby="tasten-titel">
  <div class="kopf"><h2 id="tasten-titel">Tasten</h2><button class="ikon" onclick={() => (offen = false)} title="Schliessen" aria-label="Schliessen"><Symbol name="schliessen" /></button></div>
  <h3>Im Schritt «{t.schritte[schritt]}»</h3>
  <dl>{#each HIER[schritt] as [k, was]}<dt><kbd>{k}</kbd></dt><dd>{was}</dd>{/each}</dl>
  <h3>Überall</h3>
  <dl>{#each alle as b (b.id)}<dt><kbd>{b.kuerzel}</kbd></dt><dd>{b.titel}</dd>{/each}</dl>
</dialog>

<style>
  dialog { width: min(520px, 90vw); max-height: 80vh; padding: 16px; border: var(--rand-stark); border-radius: 6px; background: var(--flaeche-2); color: var(--text); }
  dialog::backdrop { background: oklch(0.2 0 0 / 0.25); }
  .kopf { display: flex; justify-content: space-between; align-items: center; }
  h2 { margin: 0; font: 600 20px/1.2 var(--schrift-schmal); }
  h3 { margin: 14px 0 6px; font: 600 15px/1.2 var(--schrift-schmal); }
  dl { display: grid; grid-template-columns: 150px 1fr; gap: 4px 12px; margin: 0; }
  dd { margin: 0; }
  kbd { font: 500 13px var(--schrift-schmal); }
  button { height: 28px; padding: 0 10px; border: 1px solid var(--text-leise); border-radius: var(--r-feld); background: var(--flaeche-1); font: 500 13px var(--schrift-schmal); cursor: pointer; }
</style>
