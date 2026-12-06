<script lang="ts">
  // Typenschild des Arms als Kopf der App (Richtung «Typenschild», docs/app/gestaltung-recherche.md).
  // Echte Daten: Masse aus dem Roboterprofil, Nutzlast aus docs/konzept.md (1 kg im ganzen Arbeitsraum).
  import { profil } from '../../core/robot/profil'

  let { betrieb }: { betrieb: string } = $props()
  const m = profil.masse_mm
  const reichweite = m.l_oberarm + m.l_unterarm + m.l_hand
</script>

<div class="schild" aria-label="Typenschild">
  <div class="typ">
    <span class="klein">Typ</span>
    <strong>{profil.id}</strong>
  </div>
  <dl>
    <div><dt>Achsen</dt><dd>{profil.gelenke.length}</dd></div>
    <div><dt>Reichweite</dt><dd>{reichweite} mm</dd></div>
    <div><dt>Nutzlast</dt><dd>1 kg</dd></div>
    <div><dt>Betrieb</dt><dd>{betrieb}</dd></div>
  </dl>
</div>

<style>
  .schild {
    display: flex;
    align-self: center;
    height: 32px;
    border: 1.5px solid var(--text);
    border-radius: 2px;
    background: var(--flaeche-2);
    font-family: var(--schrift-schmal);
    line-height: 1;
  }
  .typ {
    display: flex;
    flex-direction: column;
    justify-content: center;
    padding: 0 10px;
    background: var(--aktiv);
    color: var(--auf-aktiv);
  }
  .typ strong {
    font-size: 18px;
    font-weight: 600;
    letter-spacing: 0.02em;
  }
  .klein, dt {
    font-size: 9px;
    font-weight: 500;
    color: var(--text-leise);
  }
  .typ .klein { color: inherit; opacity: 0.7; }
  dl {
    display: flex;
    margin: 0;
  }
  dl div {
    display: flex;
    flex-direction: column;
    justify-content: center;
    gap: 2px;
    padding: 0 9px;
    border-left: 1px solid var(--linie);
  }
  dl div:first-child { border-left: 0; }
  dd {
    margin: 0;
    font-size: 13px;
    font-weight: 600;
    font-variant-numeric: tabular-nums;
    white-space: nowrap;
  }
</style>
