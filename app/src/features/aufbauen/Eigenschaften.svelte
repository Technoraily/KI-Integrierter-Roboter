<script lang="ts">
  // Eigenschaften des gewählten Objekts (Planung 5.2, rechts): Lage, Drehung z, Grösse, Farbe, Kollision.
  // Jede Änderung ist ein Eintrag im Rückgängig-Verlauf.
  import type { Projektsteuerung } from '../projekt/projekt.svelte'
  import Zahlfeld from '../../ui/Zahlfeld.svelte'
  import { FARBEN, STANDARDFARBE, zoneAus, zoneMitte } from '../../core/zelle/zelle'
  import { SYMBOL } from './symbole'
  import { zahlText } from '../../ui/zahl'

  let { steuerung, modus, onmodus, modellInfo }: {
    steuerung: Projektsteuerung
    modus: 'translate' | 'rotate'
    onmodus: (m: 'translate' | 'rotate') => void
    modellInfo: (datei: string) => { ausdehnung: number; dreiecke: number } | null
  } = $props()

  const objekt = $derived(steuerung.projekt.zelle.objekte.find((o) => o.id === steuerung.auswahl))
  const zone = $derived(steuerung.projekt.zelle.zonen.find((z) => z.id === steuerung.auswahl))
  const zm = $derived(zone ? zoneMitte(zone) : null)
  const info = $derived(objekt?.datei ? modellInfo(objekt.datei) : null)
  const nur = $derived(steuerung.nurLesen)

  const TYP = { tisch: 'Tisch', box: 'Box', zylinder: 'Zylinder', palette: 'Palette', modell: 'Modell (STL)' }
  const ACHSE = ['x', 'y', 'z'] as const

  function lage(i: number, v: number) {
    if (objekt) steuerung.objektAendern(objekt.id, `${ACHSE[i]} ändern`, (o) => void (o.lage.xyz[i] = v))
    if (zone && zm) {
      const xyz = [...zm.xyz]
      xyz[i] = v
      steuerung.zoneAendern(zone.id, `${ACHSE[i]} ändern`, (z) => void (z.box = zoneAus(xyz, zm.groesse)))
    }
  }
  function groesse(i: number, v: number) {
    if (objekt) steuerung.objektAendern(objekt.id, 'Grösse ändern', (o) => {
      const g = [...(o.groesse ?? [0, 0, 0])] as [number, number, number]
      g[i] = v
      if (o.typ === 'zylinder' && i === 0) g[1] = v // Ø gilt für x und y
      o.groesse = g
    })
    if (zone && zm) {
      const g = [...zm.groesse]
      g[i] = v
      steuerung.zoneAendern(zone.id, 'Grösse ändern', (z) => void (z.box = zoneAus(zm.xyz, g)))
    }
  }
</script>

<aside class="eigenschaften" aria-label="Eigenschaften">
  {#if objekt}
    <div class="kopf">
      <svg viewBox="0 0 20 20" aria-hidden="true"><path d={SYMBOL[objekt.typ]} /></svg>
      <span class="typ leise">{TYP[objekt.typ]}</span>
    </div>
    <label class="namefeld">
      <span class="leise">Name</span>
      <input value={objekt.name ?? ''} disabled={nur}
        onchange={(e) => { const n = e.currentTarget.value.trim(); if (n) steuerung.objektAendern(objekt.id, 'Umbenennen', (o) => void (o.name = n)) }}
        onkeydown={(e) => { if (e.key === 'Enter') e.currentTarget.blur() }} />
    </label>

    <h3>Lage <span class="leise">Mitte der Grundfläche</span></h3>
    <div class="reihe drei">
      {#each [0, 1, 2] as i}
        <Zahlfeld beschriftung={ACHSE[i]} wert={objekt.lage.xyz[i]} onwert={(v) => lage(i, v)} />
      {/each}
    </div>
    {#if objekt.typ !== 'tisch'}
      <div class="reihe">
        <Zahlfeld beschriftung="Drehung z" einheit="°" wert={objekt.lage.rpy[2]} onwert={(v) => steuerung.objektAendern(objekt.id, 'Drehen', (o) => void (o.lage.rpy[2] = ((v + 180) % 360 + 360) % 360 - 180))} />
      </div>
    {/if}

    <h3>Grösse</h3>
    {#if objekt.typ === 'box' && objekt.groesse}
      <div class="reihe drei">
        <Zahlfeld beschriftung="L" wert={objekt.groesse[0]} min={1} onwert={(v) => groesse(0, v)} />
        <Zahlfeld beschriftung="B" wert={objekt.groesse[1]} min={1} onwert={(v) => groesse(1, v)} />
        <Zahlfeld beschriftung="H" wert={objekt.groesse[2]} min={1} onwert={(v) => groesse(2, v)} />
      </div>
    {:else if objekt.typ === 'zylinder' && objekt.groesse}
      <div class="reihe zwei">
        <Zahlfeld beschriftung="Ø" wert={objekt.groesse[0]} min={1} onwert={(v) => groesse(0, v)} />
        <Zahlfeld beschriftung="H" wert={objekt.groesse[2]} min={1} onwert={(v) => groesse(2, v)} />
      </div>
    {:else if objekt.typ === 'tisch' && objekt.groesse}
      <div class="reihe zwei">
        <Zahlfeld beschriftung="L" wert={objekt.groesse[0]} min={50} onwert={(v) => groesse(0, v)} />
        <Zahlfeld beschriftung="B" wert={objekt.groesse[1]} min={50} onwert={(v) => groesse(1, v)} />
      </div>
      <p class="leise klein">Die Tischoberfläche liegt auf z = 0, dem Fuss des Arms.</p>
    {:else if objekt.typ === 'modell'}
      <div class="einheiten" role="group" aria-label="Einheit der Datei">
        {#each [[1, 'mm'], [10, 'cm'], [1000, 'm']] as [s, e]}
          <button class:aktiv={(objekt.skala ?? 1) === s} disabled={nur} onclick={() => steuerung.objektAendern(objekt.id, 'Einheit des Modells', (o) => void (o.skala = s as number))}>{e}</button>
        {/each}
      </div>
      {#if info}
        <p class="leise klein">Grösste Ausdehnung {zahlText(info.ausdehnung * (objekt.skala ?? 1))} mm · {zahlText(info.dreiecke, 0)} Dreiecke</p>
      {:else}
        <p class="warnung-text klein">Die Datei {objekt.datei} fehlt. Gestrichelt ist ein Platzhalter.</p>
      {/if}
    {/if}

    {#if objekt.typ !== 'tisch'}
      <label class="haken">
        <input type="checkbox" checked={objekt.kollision !== false} disabled={nur}
          onchange={(e) => steuerung.objektAendern(objekt.id, 'Kollision ein/aus', (o) => void (o.kollision = e.currentTarget.checked))} />
        zählt für Kollision
      </label>
    {/if}

    <h3>Farbe</h3>
    <div class="farben" role="radiogroup" aria-label="Farbe">
      {#each FARBEN as f}
        {@const aktiv = (objekt.farbe ?? STANDARDFARBE[objekt.typ]) === f.wert}
        <button class="farbe" class:aktiv style:background={f.wert} title={f.name} aria-label={f.name} role="radio" aria-checked={aktiv} disabled={nur}
          onclick={() => steuerung.objektAendern(objekt.id, 'Farbe ändern', (o) => void (o.farbe = f.wert))}></button>
      {/each}
    </div>
  {:else if zone && zm}
    <div class="kopf">
      <svg viewBox="0 0 20 20" aria-hidden="true"><path d={SYMBOL.zone} /></svg>
      <span class="typ leise">Schutzzone</span>
    </div>
    <div class="einheiten" role="group" aria-label="Art der Zone">
      <button class:aktiv={zone.art === 'verboten'} disabled={nur} onclick={() => steuerung.zoneAendern(zone.id, 'Art der Zone', (z) => void (z.art = 'verboten'))}>verboten</button>
      <button class:aktiv={zone.art === 'langsam'} disabled={nur} onclick={() => steuerung.zoneAendern(zone.id, 'Art der Zone', (z) => void (z.art = 'langsam'))}>nur langsam</button>
    </div>
    <p class="leise klein">{zone.art === 'verboten' ? 'Ragt ein Teil des Arms hinein, meldet die Simulation einen Fehler.' : 'Dort gilt auch im Automatikbetrieb das Einlern-Tempo.'}</p>
    <h3>Lage <span class="leise">Mitte der Grundfläche</span></h3>
    <div class="reihe drei">
      {#each [0, 1, 2] as i}
        <Zahlfeld beschriftung={ACHSE[i]} wert={zm.xyz[i]} onwert={(v) => lage(i, v)} />
      {/each}
    </div>
    <h3>Grösse</h3>
    <div class="reihe drei">
      <Zahlfeld beschriftung="L" wert={zm.groesse[0]} min={1} onwert={(v) => groesse(0, v)} />
      <Zahlfeld beschriftung="B" wert={zm.groesse[1]} min={1} onwert={(v) => groesse(1, v)} />
      <Zahlfeld beschriftung="H" wert={zm.groesse[2]} min={1} onwert={(v) => groesse(2, v)} />
    </div>
  {:else}
    <p class="leise leer">Nichts gewählt. Ein Objekt in der Liste oder in der 3D-Ansicht anklicken.</p>
  {/if}

  {#if (objekt || zone) && !nur}
    <div class="aktionen">
      {#if objekt?.typ !== 'tisch'}
        <div class="einheiten" role="group" aria-label="Griff">
          <button class:aktiv={modus === 'translate'} onclick={() => onmodus('translate')} title="Verschieben (V)">
            <svg viewBox="0 0 20 20" aria-hidden="true"><path d={SYMBOL.verschieben} /></svg> Verschieben
          </button>
          <button class:aktiv={modus === 'rotate'} onclick={() => onmodus('rotate')} title="Drehen um z (D)" disabled={!!zone}>
            <svg viewBox="0 0 20 20" aria-hidden="true"><path d={SYMBOL.drehen} /></svg> Drehen
          </button>
        </div>
        <button class="knopf" onclick={() => (objekt ? steuerung.objektAendern(objekt.id, 'Auf Tisch legen', (o) => void (o.lage.xyz[2] = 0)) : zone && zm && lage(2, 0))}>
          <svg viewBox="0 0 20 20" aria-hidden="true"><path d={SYMBOL.tischlegen} /></svg> Auf Tisch legen
        </button>
      {/if}
      <button class="knopf" onclick={() => steuerung.duplizieren(steuerung.auswahl!)}>
        <svg viewBox="0 0 20 20" aria-hidden="true"><path d={SYMBOL.duplizieren} /></svg> Duplizieren
      </button>
      <button class="knopf" onclick={() => steuerung.entfernen(steuerung.auswahl!)} title="Löschen (Entf), rückgängig mit Strg+Z">
        <svg viewBox="0 0 20 20" aria-hidden="true"><path d={SYMBOL.loeschen} /></svg> Löschen
      </button>
    </div>
  {/if}
</aside>

<style>
  .eigenschaften {
    display: flex;
    flex-direction: column;
    gap: 8px;
    padding: 12px;
    overflow-y: auto;
    border-left: var(--rand-stark);
    background: var(--flaeche-1);
  }
  .kopf { display: flex; align-items: center; gap: 6px; }
  .typ { font: 500 13px var(--schrift-schmal); text-transform: uppercase; letter-spacing: 0.04em; }
  h3 { margin: 8px 0 0; font: 600 14px var(--schrift-schmal); }
  h3 .leise { font-weight: 400; font-size: 12px; }
  .namefeld { display: grid; gap: 2px; font-size: 12px; }
  .namefeld input {
    height: 28px;
    padding: 0 6px;
    border: 1px solid var(--text-leise);
    border-radius: var(--r-feld);
    background: var(--flaeche-2);
    color: var(--text);
    font: 600 15px var(--schrift);
  }
  .namefeld input:focus { border-color: var(--text); outline: 1px solid var(--text); }
  .reihe { display: grid; gap: 4px; }
  .drei { grid-template-columns: repeat(3, 1fr); }
  .zwei { grid-template-columns: repeat(2, 1fr); }
  .klein { margin: 0; font-size: 12px; }
  .warnung-text { color: var(--warnung-text); }
  .haken { display: flex; align-items: center; gap: 6px; margin-top: 6px; font-size: 14px; }
  .haken input { width: 16px; height: 16px; accent-color: var(--aktiv); }
  .farben { display: flex; gap: 6px; }
  .farbe {
    width: 26px;
    height: 26px;
    padding: 0;
    border: 1px solid var(--text-leise);
    border-radius: 50%;
    cursor: pointer;
  }
  .farbe.aktiv { outline: 2px solid var(--text); outline-offset: 2px; }
  .einheiten { display: flex; border: 1px solid var(--text-leise); border-radius: var(--r-feld); overflow: hidden; }
  .einheiten button {
    flex: 1;
    display: flex;
    align-items: center;
    justify-content: center;
    gap: 4px;
    height: 28px;
    border: 0;
    background: var(--flaeche-2);
    color: var(--text);
    font: 500 14px var(--schrift-schmal);
    cursor: pointer;
  }
  .einheiten button + button { border-left: 1px solid var(--linie); }
  .einheiten button.aktiv { background: var(--aktiv); color: var(--auf-aktiv); }
  .einheiten button:disabled { opacity: 0.4; cursor: default; }
  .aktionen { display: grid; gap: 6px; margin-top: auto; padding-top: 12px; border-top: 1px solid var(--linie); }
  .knopf {
    display: flex;
    align-items: center;
    gap: 6px;
    height: 28px;
    padding: 0 8px;
    border: 1px solid var(--text-leise);
    border-radius: var(--r-feld);
    background: var(--flaeche-2);
    color: var(--text);
    font: 500 14px var(--schrift-schmal);
    cursor: pointer;
  }
  .knopf:hover { border-color: var(--text); }
  .leer { margin: 0; font-size: 13px; }
  svg { width: 16px; height: 16px; fill: none; stroke: currentColor; stroke-width: 1.5; stroke-linecap: round; stroke-linejoin: round; }
  .kopf svg { width: 20px; height: 20px; }
</style>
