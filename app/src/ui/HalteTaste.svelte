<script lang="ts">
  // Taste für «Halten zum Fahren»: fährt, solange Maus, Finger oder Leertaste gedrückt ist.
  let { richtung, titel, ondruck, onlos }: {
    richtung: 1 | -1
    titel: string
    ondruck: () => void
    onlos: () => void
  } = $props()

  let gedrueckt = $state(false)

  function an(e: PointerEvent) {
    ;(e.currentTarget as HTMLElement).setPointerCapture(e.pointerId)
    gedrueckt = true
    ondruck()
  }
  function aus() {
    if (!gedrueckt) return
    gedrueckt = false
    onlos()
  }
  function taste(e: KeyboardEvent) {
    if ((e.key === ' ' || e.key === 'Enter') && !e.repeat) {
      e.preventDefault()
      if (e.type === 'keydown') {
        gedrueckt = true
        ondruck()
      } else aus()
    }
  }
</script>

<button
  class:gedrueckt
  title={titel}
  aria-label={titel}
  onpointerdown={an}
  onpointerup={aus}
  onpointercancel={aus}
  onlostpointercapture={aus}
  onkeydown={taste}
  onkeyup={taste}
  onblur={aus}
>
  <svg viewBox="0 0 16 16" width="12" height="12" aria-hidden="true">
    <path d={richtung < 0 ? 'M10 3 L5 8 L10 13' : 'M6 3 L11 8 L6 13'} fill="none" stroke="currentColor" stroke-width="1.5" stroke-linecap="round" stroke-linejoin="round" />
  </svg>
</button>

<style>
  button {
    width: 24px;
    height: 22px;
    display: grid;
    place-items: center;
    border: 1px solid var(--linie);
    border-radius: var(--r-feld);
    background: var(--flaeche-2);
    color: var(--text-leise);
    cursor: pointer;
    touch-action: none;
    user-select: none;
    transition: color var(--dauer), border-color var(--dauer);
  }
  button:hover { color: var(--text); border-color: var(--text-leise); }
  button.gedrueckt { color: var(--akzent); border-color: var(--akzent); }
</style>
