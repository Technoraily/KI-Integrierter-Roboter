<script lang="ts">
  // Rechte Seite im Schritt «Programmieren»: Eigenschaften des gewählten Schritts oder Punkts (Planung 5.3).
  import type { Projektsteuerung } from '../projekt/projekt.svelte'
  import type { Ablauf } from '../../core/programm/ablauf'
  import type { SchrittT, Tempo } from '../../core/project/schema'
  import { alleSchritte, stellungVonPunkt, weltLage } from '../../core/project/punkte'
  import Zahlfeld from '../../ui/Zahlfeld.svelte'
  import Begriff from '../../ui/Begriff.svelte'
  import { einstellungen } from '../../ui/einstellungen.svelte'
  import { WERKZEUGPROFILE } from '../../core/robot/werkzeuge'
  import { SYMBOL } from '../aufbauen/symbole'
  import { SCHRITT_NAME, sekunden, symbolVon } from './texte'

  let { steuerung, ablauf, q, anfahren }: {
    steuerung: Projektsteuerung
    ablauf: Ablauf
    q: number[]
    anfahren: (id: string) => void
  } = $props()

  const p = $derived(steuerung.projekt)
  const schritt = $derived(alleSchritte(p.aufgaben[0]?.schritte ?? []).find((s) => s.id === steuerung.auswahl))
  const punkt = $derived(p.punkte.find((x) => x.id === steuerung.auswahl))
  const nur = $derived(steuerung.nurLesen)
  // Einfache Ansicht (Planung 4.4): verborgene Werte bleiben, wie sie sind
  const mehr = $derived(einstellungen.erweitert)
  const objekte = $derived(p.zelle.objekte.filter((o) => o.typ !== 'tisch'))
  const TEMPI: Tempo[] = ['langsam', 'normal', 'schnell']
  const ACHSE = ['x', 'y', 'z'] as const

  const aendern = (was: string, fn: (s: SchrittT) => void) => schritt && steuerung.schrittAendern(schritt.id, was, fn)
  type Mit<T extends SchrittT['typ']> = Extract<SchrittT, { typ: T }>

  function punktLage(art: 'xyz' | 'rpy', i: number, v: number) {
    if (!punkt) return
    const l = { xyz: [...punkt.lage.xyz] as [number, number, number], rpy: [...punkt.lage.rpy] as [number, number, number] }
    l[art][i] = v
    steuerung.punktLageSetzen(punkt.id, l)
  }
  const erreichbar = $derived(punkt ? stellungVonPunkt(p, punkt) : null)
</script>

{#snippet punktWahl(wert: string, beschriftung: string, setze: (id: string) => void)}
  <label class="wahl">
    <span class="leise">{beschriftung}</span>
    <select value={wert} disabled={nur} onchange={(e) => setze(e.currentTarget.value)}>
      {#if !p.punkte.some((x) => x.id === wert)}<option value={wert}>– fehlt –</option>{/if}
      {#each p.punkte as x (x.id)}<option value={x.id}>{x.name}</option>{/each}
    </select>
  </label>
{/snippet}

{#snippet verborgen(text: string)}
  <p class="leise klein">{text}, änderbar unter «Erweitert» (unten links).</p>
{/snippet}

{#snippet tempoWahl(wert: Tempo | undefined, setze: (t: Tempo) => void)}
  <span class="leise beschr">Tempo</span>
  <div class="gruppe" role="group" aria-label="Tempo">
    {#each TEMPI as t}
      <button class:aktiv={(wert ?? 'normal') === t} disabled={nur} onclick={() => setze(t)}>{t}</button>
    {/each}
  </div>
{/snippet}

<aside class="eigenschaften" aria-label="Eigenschaften">
  {#if schritt}
    <div class="kopf">
      <svg viewBox="0 0 20 20" aria-hidden="true"><path d={SYMBOL[symbolVon(schritt)]} /></svg>
      <span class="typ leise">{SCHRITT_NAME[schritt.typ]}</span>
      <span class="dauer leise">{sekunden(ablauf.dauer.get(schritt.id))}</span>
    </div>

    {#if schritt.typ === 'fahren'}
      {@const s = schritt}
      {@render punktWahl(s.ziel, 'Ziel', (id) => aendern('Ziel ändern', (x) => void ((x as Mit<'fahren'>).ziel = id)))}
      {#if mehr}
      <span class="leise beschr">Fahrart</span>
      <div class="gruppe" role="group" aria-label="Fahrart">
        <button class:aktiv={s.art === 'ptp'} disabled={nur} onclick={() => aendern('Fahrart', (x) => void ((x as Mit<'fahren'>).art = 'ptp'))}>Gelenk</button>
        <button class:aktiv={s.art === 'linear'} disabled={nur} onclick={() => aendern('Fahrart', (x) => void ((x as Mit<'fahren'>).art = 'linear'))}>Gerade</button>
      </div>
      <p class="leise klein">{s.art === 'ptp' ? 'Gelenkfahrt: schnellster Weg für die Gelenke, der Flansch fährt dabei einen Bogen (gestrichelt).' : 'Gerade: der Flansch fährt auf einer Geraden, z. B. zum Absenken.'}</p>
      {:else}{@render verborgen(s.art === 'ptp' ? 'Fahrart Gelenk' : 'Fahrart Gerade')}{/if}
      {@render tempoWahl(s.tempo, (t) => aendern('Tempo', (x) => void ((x as Mit<'fahren'>).tempo = t)))}
    {:else if schritt.typ === 'pickplace'}
      {@const s = schritt}
      {@render punktWahl(s.aufnahme, 'Aufnahme', (id) => aendern('Aufnahme ändern', (x) => void ((x as Mit<'pickplace'>).aufnahme = id)))}
      {@render punktWahl(s.ablage, 'Ablage', (id) => aendern('Ablage ändern', (x) => void ((x as Mit<'pickplace'>).ablage = id)))}
      {#if mehr}
      <Zahlfeld beschriftung="Anfahrhöhe" wert={s.anfahrhoehe_mm} min={0} onwert={(v) => aendern('Anfahrhöhe', (x) => void ((x as Mit<'pickplace'>).anfahrhoehe_mm = v))} />
      <Zahlfeld beschriftung="Hub (Gabel)" wert={s.hub_mm ?? 0} min={0} onwert={(v) => aendern('Hub', (x) => void ((x as Mit<'pickplace'>).hub_mm = v))} />
      {:else}{@render verborgen(`Anfahrhöhe ${s.anfahrhoehe_mm} mm${s.hub_mm ? `, Hub ${s.hub_mm} mm` : ''}`)}{/if}
      <p class="leise klein">Wie bei Industrierobotern: Der Arm fährt um die Anfahrhöhe vor den Punkt (entgegen der Greiferachse, beim Greifen von oben also darüber), fährt gerade ein, greift, zieht gerade zurück, macht dasselbe an der Ablage und lässt los.</p>
      {@render tempoWahl(s.tempo, (t) => aendern('Tempo', (x) => void ((x as Mit<'pickplace'>).tempo = t)))}
    {:else if schritt.typ === 'greifer'}
      {@const s = schritt}
      <div class="gruppe" role="group" aria-label="Greifer">
        <button class:aktiv={s.aktion === 'schliessen'} disabled={nur} onclick={() => aendern('Greifer', (x) => void ((x as Mit<'greifer'>).aktion = 'schliessen'))}>schliessen</button>
        <button class:aktiv={s.aktion === 'oeffnen'} disabled={nur} onclick={() => aendern('Greifer', (x) => void ((x as Mit<'greifer'>).aktion = 'oeffnen'))}>öffnen</button>
      </div>
      <p class="leise klein">In der Simulation wird ein Objekt unter dem Greifer beim Schliessen angehängt und beim Öffnen abgelegt (M6).</p>
    {:else if schritt.typ === 'werkzeug'}
      {@const s = schritt}
      <div class="gruppe" role="group" aria-label="Werkzeug">
        <button class:aktiv={s.aktion === 'aufnehmen'} disabled={nur} onclick={() => aendern('Werkzeug', (x) => void ((x as Mit<'werkzeug'>).aktion = 'aufnehmen'))}>aufnehmen</button>
        <button class:aktiv={s.aktion === 'ablegen'} disabled={nur} onclick={() => aendern('Werkzeug', (x) => void ((x as Mit<'werkzeug'>).aktion = 'ablegen'))}>ablegen</button>
      </div>
      <label class="wahl">
        <span class="leise">Werkzeug</span>
        <select value={s.profil} disabled={nur} onchange={(e) => { const v = e.currentTarget.value; aendern('Werkzeug wählen', (x) => void ((x as Mit<'werkzeug'>).profil = v)) }}>
          {#each Object.values(WERKZEUGPROFILE) as w (w.id)}<option value={w.id}>{w.name}</option>{/each}
        </select>
      </label>
      {@render punktWahl(s.platz, 'Platz im Ständer', (id) => aendern('Platz ändern', (x) => void ((x as Mit<'werkzeug'>).platz = id)))}
      {#if mehr}
      <Zahlfeld beschriftung="Ausheben" wert={s.anfahrt_mm ?? 90} min={0} onwert={(v) => aendern('Ausheben', (x) => void ((x as Mit<'werkzeug'>).anfahrt_mm = v))} />
      {:else}{@render verborgen(`Ausheben ${s.anfahrt_mm ?? 90} mm`)}{/if}
      <p class="leise klein">Werkzeugwechsel wie im Industrieroboter: über dem Platz anfahren, gerade andocken, verriegeln und gerade heraus heben (beim Ablegen umgekehrt). Der Platz ist die Flanschlage im angedockten Zustand.</p>
    {:else if schritt.typ === 'warten'}
      {@const s = schritt}
      <Zahlfeld beschriftung="Dauer" einheit="s" wert={s.s} min={0} onwert={(v) => aendern('Wartezeit', (x) => void ((x as Mit<'warten'>).s = v))} />
    {:else if schritt.typ === 'wiederholen'}
      {@const s = schritt}
      <Zahlfeld beschriftung="Anzahl" einheit="×" stellen={0} wert={s.anzahl} min={1} onwert={(v) => aendern('Anzahl', (x) => void ((x as Mit<'wiederholen'>).anzahl = Math.max(1, Math.round(v))))} />
      <p class="leise klein">Die Schritte im Block laufen {s.anzahl}-mal. Neue Schritte kommen in den Block, solange er gewählt ist.</p>
    {/if}

    {#each ablauf.probleme.get(schritt.id) ?? [] as text}
      <p class="problem"><svg viewBox="0 0 20 20" aria-hidden="true"><path d={SYMBOL.warnung} /></svg>{text}</p>
    {/each}

    {#if !nur}
      <div class="aktionen">
        <div class="gruppe">
          <button onclick={() => steuerung.schrittVerschieben(schritt.id, -1)} title="Nach oben (Alt+↑)"><svg viewBox="0 0 20 20" aria-hidden="true"><path d={SYMBOL.hoch} /></svg> Hoch</button>
          <button onclick={() => steuerung.schrittVerschieben(schritt.id, 1)} title="Nach unten (Alt+↓)"><svg viewBox="0 0 20 20" aria-hidden="true"><path d={SYMBOL.runter} /></svg> Runter</button>
        </div>
        <button class="knopf" onclick={() => steuerung.schrittVerdoppeln(schritt.id)} title="Strg+D"><svg viewBox="0 0 20 20" aria-hidden="true"><path d={SYMBOL.duplizieren} /></svg> Verdoppeln</button>
        <button class="knopf" onclick={() => steuerung.schrittLoeschen(schritt.id)} title="Entf, rückgängig mit Strg+Z"><svg viewBox="0 0 20 20" aria-hidden="true"><path d={SYMBOL.loeschen} /></svg> Löschen</button>
      </div>
    {/if}
  {:else if punkt}
    <div class="kopf">
      <svg viewBox="0 0 20 20" aria-hidden="true"><path d={SYMBOL.punktsetzen} /></svg>
      <span class="typ leise">Punkt</span>
    </div>
    <label class="wahl">
      <span class="leise">Name</span>
      <input value={punkt.name} disabled={nur} onchange={(e) => steuerung.punktUmbenennen(punkt.id, e.currentTarget.value)} onkeydown={(e) => { if (e.key === 'Enter') e.currentTarget.blur() }} />
    </label>
    <label class="wahl">
      <span class="leise">Bezug</span>
      <select value={punkt.bezug ?? ''} disabled={nur} onchange={(e) => steuerung.punktBezug(punkt.id, e.currentTarget.value || undefined)}>
        <option value="">Welt (fest)</option>
        {#each objekte as o (o.id)}<option value={o.id}>wandert mit «{o.name}»</option>{/each}
      </select>
    </label>
    {#if mehr}
    <h3>Lage <span class="leise">{punkt.bezug ? 'im Objekt' : 'in der Welt'}, Flansch</span></h3>
    <div class="reihe drei">
      {#each [0, 1, 2] as i}<Zahlfeld beschriftung={ACHSE[i]} wert={punkt.lage.xyz[i]} onwert={(v) => punktLage('xyz', i, v)} />{/each}
    </div>
    <div class="reihe drei">
      {#each [0, 1, 2] as i}<Zahlfeld beschriftung="r{ACHSE[i]}" einheit="°" wert={punkt.lage.rpy[i]} onwert={(v) => punktLage('rpy', i, v)} />{/each}
    </div>
    {#if punkt.bezug}
      {@const w = weltLage(p, punkt)}
      {#if w}<p class="leise klein">In der Welt: x {Math.round(w.xyz[0])} · y {Math.round(w.xyz[1])} · z {Math.round(w.xyz[2])} mm</p>{/if}
    {/if}
    <p class="leise klein"><Begriff begriff="armhaltung" wort="Armhaltung" />: Schulter {punkt.zweig.schulter}, Ellbogen {punkt.zweig.ellbogen}, Hand {punkt.zweig.hand}. So fährt der Arm den Punkt immer gleich an.</p>
    {/if}
    {#if erreichbar && 'grund' in erreichbar}
      <p class="problem"><svg viewBox="0 0 20 20" aria-hidden="true"><path d={SYMBOL.warnung} /></svg>{erreichbar.grund}</p>
    {/if}
    {#if !nur}
      <div class="aktionen">
        <button class="knopf haupt" onclick={() => anfahren(punkt.id)} disabled={!!erreichbar && 'grund' in erreichbar}>Anfahren</button>
        <button class="knopf" onclick={() => steuerung.punktErsetzen(punkt.id, q)} title="Lage und Armhaltung von jetzt übernehmen">Auf aktuelle Lage setzen</button>
        <button class="knopf" onclick={() => steuerung.punktLoeschen(punkt.id)}><svg viewBox="0 0 20 20" aria-hidden="true"><path d={SYMBOL.loeschen} /></svg> Löschen</button>
      </div>
    {/if}
  {:else}
    <p class="leise leer">Einen Schritt oder Punkt anklicken, um ihn hier einzustellen.</p>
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
  .dauer { margin-left: auto; font: 500 14px var(--schrift-schmal); }
  h3 { margin: 6px 0 0; font: 600 14px var(--schrift-schmal); }
  h3 .leise { font-weight: 400; font-size: 12px; }
  .wahl { display: grid; gap: 2px; font-size: 12px; }
  select, input {
    height: 28px;
    padding: 0 6px;
    border: 1px solid var(--text-leise);
    border-radius: var(--r-feld);
    background: var(--flaeche-2);
    color: var(--text);
    font: 500 15px var(--schrift);
  }
  .beschr { font-size: 12px; margin-bottom: -4px; }
  .reihe { display: grid; gap: 4px; }
  .drei { grid-template-columns: repeat(3, 1fr); }
  .klein { margin: 0; font-size: 12px; }
  .gruppe { display: flex; border: 1px solid var(--text-leise); border-radius: var(--r-feld); overflow: hidden; }
  .gruppe button {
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
  .gruppe button + button { border-left: 1px solid var(--linie); }
  .gruppe button.aktiv { background: var(--aktiv); color: var(--auf-aktiv); }
  .gruppe button:disabled { opacity: 0.4; cursor: default; }
  .problem {
    display: flex;
    gap: 6px;
    margin: 0;
    padding: 6px 8px;
    border-left: 3px solid var(--warnung);
    background: var(--flaeche-2);
    font-size: 13px;
  }
  .problem svg { flex: none; color: var(--warnung-text); }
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
  .knopf.haupt { justify-content: center; background: var(--aktiv); color: var(--auf-aktiv); border-color: var(--aktiv); font-weight: 600; }
  .knopf:disabled { opacity: 0.4; cursor: default; }
  .leer { margin: 0; font-size: 13px; }
  svg { width: 16px; height: 16px; fill: none; stroke: currentColor; stroke-width: 1.5; stroke-linecap: round; stroke-linejoin: round; }
  .kopf svg { width: 20px; height: 20px; }
</style>
