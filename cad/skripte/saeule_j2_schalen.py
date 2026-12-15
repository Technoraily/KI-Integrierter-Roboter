"""Echte Schalen der Säule J2 (05.12.2026), aussen genau die freigegebene Form Schulter V6.

15.12.2026: RÜCKEN UND FUSS SIND HIER ÜBERHOLT. Neu gebaut in saeule_j2_ruecken_fuss.py (gerade Seiten, Fase oben,
gleichmässige Wand, eigener Export). Gültig aus diesem Skript sind nur noch die Wangenschalen.

Ausführen im Fusion-Python direkt nach saeule_j2.py (gleicher Namensraum: Helfer, Masse, Komponente G).

Teile (PLA weiss, Wand 2 mm, Magnete 6 x 3):
- Schale_Wange_R / _L: Hülle der Wange, innen offen; der Rand sitzt auf dem dunklen Rand der Platte (Platte hat
  an der Innenseite y ±35..37 einen 2-mm-Kragen bis zur Kontur V6 + 1,5, das ist der dunkle Streifen der V6).
  Abnehmen: seitlich (±y). Magnete: Laschen innen über der Plattenaussenseite.
- Schale_Fuss: vorne/unten; hinten und unten offen, wird nach vorne abgezogen. Magnete auf dem Boden.
  Trägt das untere Ende des Riemenschutzes (Magnet).
- Schale_Ruecken: hinten/oben; unten und vorne (hinter dem Fuss) offen. Magnete auf dem Querjoch.
  Wird vor dem Oberarm aufgesetzt (Motor liegt darin).
Die Kerbe zwischen Rücken und Fuss (|y| 29..35, nur von oben in die Tiefe sichtbar) bleibt offen (14.12.2026,
die frühere Füllung war nach den Freischnitten nur noch ein Gerippe aus dünnen Stäben).
"""
import math, sys

# hohl() und _normale() kommen aus saeule_j2.py (dort für den Kanaldeckel gebraucht)

NAME_SCHALEN = "Saeule_J2_Schalen"
T_SCH = 2.0                                  # Wandstärke
for i in range(root.occurrences.count - 1, -1, -1):
    if root.occurrences.item(i).component.name == NAME_SCHALEN:
        root.occurrences.item(i).deleteMe()
KS = komponente(root, NAME_SCHALEN)
INTER = adsk.fusion.BooleanTypes.IntersectionBooleanType

_v6 = [o for o in root.allOccurrences if o.component.name == "Schulter_V6"][0]
V6 = {b.name: b for b in _v6.bRepBodies}


def schale(env, t, offen):
    k = tbm.copy(env)
    tbm.booleanOperation(k, hohl(env, t, offen), DIFF)
    return k


# ---------------------------------------------------------------- Wangen
WANGEN = {}
for sgn, s_ in ((1, "R"), (-1, "L")):
    env = V6["Wange_Schale_" + s_]
    k = schale(env, T_SCH, lambda n, sg=sgn: n[1] * sg < -0.99)
    # 14.12.2026 (JLC3DP «thin walls», Prüfung druckpruefung.py): die Hülle endet bei z ~103,5, der Schnitt über dem
    # J1-Teller (z 104) liess vom 2-mm-Boden nur 0,4..0,7 mm übrig. Boden über dem Schnitt wieder voll T_SCH.
    bo = quader(-300, 300, -200, 200, Z_TELLER + 0.5, Z_TELLER + 0.5 + T_SCH)
    tbm.booleanOperation(bo, tbm.copy(env), INTER)
    tbm.booleanOperation(k, bo, UNION)
    WANGEN[s_] = k

# ---------------------------------------------------------------- Säule: Fuss und Rücken (+ Füllung der Kerbe)
env_f = V6["Saeule_Fuss"]
env_r = V6["Saeule_Ruecken"]
fuss = schale(env_f, T_SCH, lambda n: n[2] < -0.99 or n[0] < -0.99)
# 14.12.2026: Kerbenfüllung entfernt. Nach den Freischnitten (Platten, Boden, Kabeldurchgang, Fuge zum Fuss) blieb von
# ihr nur ein Gerippe aus dünnen Stäben (584 mm³), das nichts abdeckte. Die Kerbe bleibt ein offener Schlitz ~6 mm.
# 14.12.2026 Fehler behoben: r_env ist ab hier die SCHALE (wird ausgehöhlt). Überall, wo die Hülle gemeint ist
# (Wandzone, Fenster, Seitenwand, Abschlusswand, Boden-Magnetzapfen), steht jetzt env_r. Vorher fehlten dadurch
# Seitenwand, Abschlusswand und die beiden Boden-Magnetzapfen des Rückens.
r_env = tbm.copy(env_r)
r_inner = hohl(env_r, T_SCH, lambda n: n[2] < -0.99 or n[0] > 0.99)
ruecken = r_env
tbm.booleanOperation(ruecken, r_inner, DIFF)

# Kabeldurchgang zur linken Wange (in der Kerbe, hinter Platte/Wange verdeckt)
# 14.12.2026: wird als Fenster-Kasten mit den anderen geschnitten (kaesten_schneiden), damit kein Reststeg bleibt
KABEL_KASTEN = [KW_X - RA - 1.0, -37.0, -50.0, -29.0, Z_TELLER - 1, 125.0]

def dick(body, d):
    """Körper grob um d (mm) aufgedickt: Vereinigung von 6 verschobenen Kopien (Freischnitt-Werkzeug)."""
    k = tbm.copy(body)
    for v in ((d, 0, 0), (-d, 0, 0), (0, d, 0), (0, -d, 0), (0, 0, d), (0, 0, -d)):
        c = tbm.copy(body)
        m = adsk.core.Matrix3D.create()
        m.translation = V(v[0] * MM, v[1] * MM, v[2] * MM)
        tbm.transform(c, m)
        try:
            tbm.booleanOperation(k, c, UNION)
        except Exception:
            pass
    return k


def _stufe(nm, was):
    """Fehlersuche: ist STUFEN (dict Schale -> Liste) gesetzt, wird nach jedem Schritt eine Kopie abgelegt."""
    st = globals().get("STUFEN")
    if st is not None and nm in st:
        st[nm].append((was, tbm.copy(SCHALEN[nm])))


def ab(nm, werkzeug):
    """SCHALEN[nm] minus Werkzeug; bei Geometriefehler Werkzeug minimal verschieben (0,01..0,03 mm)."""
    for d in (0.0, 0.001, 0.003, -0.002):
        w = tbm.copy(werkzeug)
        if d:
            m = adsk.core.Matrix3D.create()
            m.translation = V(d, d * 0.7, d * 0.4)
            tbm.transform(w, m)
        versuch = tbm.copy(SCHALEN[nm])
        try:
            tbm.booleanOperation(versuch, w, DIFF)
        except Exception:
            continue
        ABLOG.append((nm, sys._getframe(1).f_lineno, round((SCHALEN[nm].volume - versuch.volume) * 1000, 1), versuch.lumps.count))
        SCHALEN[nm] = versuch
        _stufe(nm, "ab Z%d/%d" % (sys._getframe(1).f_lineno, sys._getframe(2).f_lineno if sys._getframe(2) else 0))
        return
    FEHL.append(nm)


def _b(occname, name):
    o = [o for o in root.allOccurrences if o.component.name == occname][0]
    return [b for b in o.bRepBodies if b.name == name][0]


# ---------------------------------------------------------------- Freischnitt um Platten (+Kragen), Boden, Joch, Teile
FREI = 0.4
FEHL = []
ABLOG = []        # (Schale, Zeile des Freischnitts, weggenommen in mm³, Anzahl Teile danach) für die Wandprüfung
SCHALEN = {"Schale_Wange_R": WANGEN["R"], "Schale_Wange_L": WANGEN["L"], "Schale_Fuss": fuss, "Schale_Ruecken": ruecken}
HUELLE_SAEULE = {"Schale_Fuss": env_f, "Schale_Ruecken": env_r}   # env_r = V6-Hülle (r_env ist nach Zeile 58 schon die Schale)
# 14.12.2026 Randleisten (Fehlersuche mit Zwischenstufen: schon Hülle minus Innenraum hatte Klingen). Wo eine Facette
# der V6-Hülle flacher als 25° auf einen OFFENEN Rand trifft, läuft die 2-mm-Wand dort als Klinge aus (0,07 mm):
#  - Rücken: schräge Front (Normale 0,936/0/0,351) trifft die offene Vorderseite x -40 bei z 130 -> Keil x -42,1..-40,
#    z 124,3..130. Leiste: Hülle in x -43,5..-39, z 124..131 voll.
#  - Fuss: Unterkanten-Fasen (Normale 0/±0,25/-0,97, z 104..106) treffen den offenen Boden -> Keil bis z ~108,2.
#    Leiste: Hülle in |y| > 27, z < 108,5 voll.
for _n, _q in (("Schale_Ruecken", quader(-43.5, -39.0, -40, 40, 124.0, 131.0)),
               ("Schale_Fuss", quader(-60, 70, 27.0, 45.0, Z_TELLER - 1, 108.5)),
               ("Schale_Fuss", quader(-60, 70, -45.0, -27.0, Z_TELLER - 1, 108.5))):
    tbm.booleanOperation(_q, tbm.copy(HUELLE_SAEULE[_n]), INTER)
    tbm.booleanOperation(SCHALEN[_n], _q, UNION)
for _n in ("Schale_Fuss", "Schale_Ruecken"):
    _stufe(_n, "Start (Hülle - Innen + Randleisten)")
_pl = {b.name: b for b in G.bRepBodies}
# 14.12.2026: Abschlusswand am Plattenausschnitt. Der Ausschnitt um die Platte schnitt die 2-mm-Hülle schräg an; übrig
# blieben nadelspitze Lippen und offene Wände (Bambu: Wände schliessen oben nicht). Darum vor dem Ausschnitt eine volle
# Wand T_SCH rund um die Plattenkontur (+FREI) einsetzen, begrenzt auf die Aussenhülle: der Schnitt endet dann in Vollmaterial.
# 14.12.2026 (druckpruefung.py: Seitenwand 0,1..1 mm): Seitenwand an der Fuge zur Wange exakt eben und T_SCH dick.
# Wangen-Innenseite |y| = Y_W (aus V6), Fuge 0,3 -> Wand |y| Y_W-0,3-T_SCH .. Y_W-0,3, nur so weit die Wange reicht (x).
_wb = V6["Wange_Schale_R"].boundingBox
Y_W, X_W = _wb.minPoint.y / MM, _wb.maxPoint.x / MM
for nm, env in (("Schale_Fuss", env_f), ("Schale_Ruecken", env_r)):
    for sgn in (1, -1):
        sw = quader(-400, X_W, *sorted((sgn * (Y_W - 0.3 - T_SCH), sgn * (Y_W - 0.3))), Z_TELLER + 0.5, 400)
        tbm.booleanOperation(sw, tbm.copy(env), INTER)
        try:
            tbm.booleanOperation(SCHALEN[nm], sw, UNION)
            _stufe(nm, "Seitenwand")
        except Exception:
            FEHL.append(nm + " Seitenwand")
for nm, env in (("Schale_Fuss", env_f), ("Schale_Ruecken", env_r)):
    for sgn in (1, -1):
        _y = sorted((sgn * (Y_PLATTE - FREI - 1.0), sgn * 120.0))
        band = prisma_xz(einziehen2(um_platte, -FREI - T_SCH), *_y)
        tbm.booleanOperation(band, prisma_xz(einziehen2(um_platte, -FREI), _y[0] - 1, _y[1] + 1), DIFF)
        tbm.booleanOperation(band, tbm.copy(env), INTER)
        try:
            tbm.booleanOperation(SCHALEN[nm], band, UNION)
            _stufe(nm, "Abschlusswand")
        except Exception:
            FEHL.append(nm + " Abschlusswand")
for nm in ("Schale_Fuss", "Schale_Ruecken"):
    for s_, sgn in (("R", 1), ("L", -1)):  # Plattenzone samt Fenster ganz frei, Platten mit Kragen frei
        ab(nm, prisma_xz(einziehen2(um_platte, -FREI), *sorted((sgn * (Y_PLATTE - FREI), sgn * 120.0))))
        ab(nm, dick(_pl["Platte_" + s_], FREI))


# 14.12.2026 Regel: Freischnitte für innere Teile dürfen die Aussenwand höchstens bis D_KERN unter die Oberfläche
# abtragen (sonst bleiben Keile von 0,1 mm, gefunden mit druckpruefung.py). Ragt das Teil SELBST durch die Wand,
# wird voll geschnitten (Fenster).
D_KERN = 1.6
# Kern an den OFFENEN Seiten offen lassen (gleiche Regel wie schale()), sonst gilt alles an der offenen Unterseite als «durch»
KERN = {"Schale_Fuss": hohl(env_f, D_KERN, lambda n: n[2] < -0.99 or n[0] < -0.99),
        "Schale_Ruecken": hohl(env_r, D_KERN, lambda n: n[2] < -0.99 or n[0] > 0.99),
        "Schale_Wange_R": hohl(V6["Wange_Schale_R"], D_KERN, lambda n: n[1] < -0.99),
        "Schale_Wange_L": hohl(V6["Wange_Schale_L"], D_KERN, lambda n: n[1] > 0.99)}
HUELLE = {"Schale_Fuss": env_f, "Schale_Ruecken": env_r, "Schale_Wange_R": V6["Wange_Schale_R"], "Schale_Wange_L": V6["Wange_Schale_L"]}
FREI_LOG = []

# 14.12.2026 (Idee 1, Nutzerentscheid): Fenster in Rücken und Fuss als gerade Kästen statt der genauen Teilform. Der
# Teilumriss schnitt die 2-mm-Wand schräg und liess Keile und Splitter stehen, die nur mit Netz-Reparatur wegzubringen
# waren. Jetzt: wo ein Teil durch die Wand ragt, wird die Wand im Umkreis (Kasten, achsparallel, +F_RAND) ganz
# entfernt. Gedruckt werden Rücken und Fuss auf der Rückseite (Lage -x, Aufbaurichtung +x). Damit die Fensterdecke
# keinen Überhang bildet, läuft der Kasten in +x als Walmdach mit 45° zu: jede Schicht liegt höchstens 45° über der
# darunter (stützfrei). Innen (tiefer als D_WAND unter der Haut) schneidet weiterhin die genaue Teilform.
D_WAND = 2.6          # Wand 2,0 + Reserve: bis hier räumt der Kasten, darunter die Teilform
F_RAND = 0.6          # Kasten um so viel grösser als die Durchdringung
AUF = {"Schale_Ruecken": "+x", "Schale_Fuss": "+x"}
KERN_TIEF = {"Schale_Fuss": hohl(env_f, D_WAND, lambda n: n[2] < -0.99 or n[0] < -0.99),
             "Schale_Ruecken": hohl(env_r, D_WAND, lambda n: n[2] < -0.99 or n[0] > 0.99)}
FENSTER_LOG = []


def fenster_kasten(x0, x1, y0, y1, z0, z1, dicke="x"):
    """Kasten mit Dach in Aufbaurichtung +x: bei x1+t ist der Querschnitt um t je Seite kleiner (45°, stützfrei).
    dicke = Achse quer zur Wand: in dieser Richtung läuft das Dach NICHT zu (sonst schräge Decke über die Wanddicke,
    die in den ersten Schichten frei überbrückt)."""
    hz, hy = (z1 - z0) / 2, (y1 - y0) / 2
    a = prisma_xz([(x0, z0), (x1, z0), (x1 + hz, (z0 + z1) / 2), (x1, z1), (x0, z1)], y0, y1)   # läuft in z zu
    b = prisma_xy([(x0, y0), (x1, y0), (x1 + hy, (y0 + y1) / 2), (x1, y1), (x0, y1)], z0, z1)   # läuft in y zu
    if dicke == "z":
        return b
    if dicke == "y":
        return a
    tbm.booleanOperation(a, b, INTER)
    return a


# Stege vermeiden: Fenster, die näher als STEG_MIN beieinander liegen, werden ein Fenster; reicht ein Fenster näher als
# STEG_MIN an den Rand der Hülle (Umriss-Kasten), geht es durch den Rand (sonst bleibt ein Steg ohne Halt).
STEG_MIN = 5.0
KAESTEN = {}
# offene Seiten je Schale: Index in (x0, x1, y0, y1, z0, z1) -> Lage der Kante
OFFEN = {"Schale_Ruecken": {4: Z_TELLER + 0.5, 1: env_r.boundingBox.maxPoint.x / MM},
         "Schale_Fuss": {4: Z_TELLER + 0.5, 0: env_f.boundingBox.minPoint.x / MM}}


def _boden_flach(env):
    """Umriss-Kasten der ebenen Bodenfläche (Normale -z) der Hülle: dort ist die Schale unten offen, ausserhalb liegt
    die schräge Fase der Seitenwand."""
    zmin = env.boundingBox.minPoint.z
    for f in env.faces:
        n, p = _normale(f)
        if n[2] < -0.99 and abs(f.boundingBox.minPoint.z - zmin) < 1e-4:
            q = f.boundingBox
            return [q.minPoint.x / MM, q.maxPoint.x / MM, q.minPoint.y / MM, q.maxPoint.y / MM]
    return None


def kaesten_schneiden(nm):
    if nm == "Schale_Ruecken":
        KAESTEN.setdefault(nm, []).append([list(KABEL_KASTEN), "y", "Kabeldurchgang"])
    ks = KAESTEN.get(nm, [])
    zus = True
    while zus:
        zus = False
        for i in range(len(ks)):
            for j in range(i + 1, len(ks)):
                a, b = ks[i][0], ks[j][0]
                if all(a[2 * e] - STEG_MIN < b[2 * e + 1] and b[2 * e] - STEG_MIN < a[2 * e + 1] for e in range(3)):
                    va = (a[1] - a[0]) * (a[3] - a[2]) * (a[5] - a[4]); vb = (b[1] - b[0]) * (b[3] - b[2]) * (b[5] - b[4])
                    k = [min(a[0], b[0]), max(a[1], b[1]), min(a[2], b[2]), max(a[3], b[3]), min(a[4], b[4]), max(a[5], b[5])]
                    if (k[1] - k[0]) * (k[3] - k[2]) * (k[5] - k[4]) > 1.5 * (va + vb):
                        continue                 # Zusammenfassen würde viel Wand dazwischen wegnehmen -> getrennt lassen
                    ks[i] = [k, ks[i][1] if va >= vb else ks[j][1], ks[i][2] + "+" + ks[j][2]]
                    del ks[j]
                    zus = True
                    break
            if zus:
                break
    fl = _boden_flach(HUELLE[nm])
    hb = HUELLE[nm].boundingBox
    h = [hb.minPoint.x / MM, hb.maxPoint.x / MM, hb.minPoint.y / MM, hb.maxPoint.y / MM]
    for k, dicke, tn in ks:
        for i_, grenze in OFFEN[nm].items():      # nur an den OFFENEN Seiten durchgehen (Rückwand bleibt zu)
            if i_ % 2 == 0 and k[i_] < grenze + STEG_MIN:
                k[i_] = grenze - 10.0
            if i_ % 2 == 1 and k[i_] > grenze - STEG_MIN:
                k[i_] = grenze + 10.0
        # reicht der Kasten durch den offenen Boden, darf seine Seitenfläche nicht in der Bodenfase enden (dort bliebe
        # ein dreieckiger Stab der Fase stehen): Fläche bis an die ebene Bodenfläche heranziehen.
        if fl and k[4] < Z_TELLER and k[5] > Z_TELLER + 0.5:
            for e in (0, 1):                       # x, y
                lo, hi = fl[2 * e] + 6.0, fl[2 * e + 1] - 6.0      # 6 mm innerhalb der Fase: sicher in der Luft
                if h[2 * e] - 1 < k[2 * e + 1] < lo and k[2 * e] < lo:     # Kasten auf der Minus-Seite
                    k[2 * e + 1] = lo
                if hi < k[2 * e] < h[2 * e + 1] + 1 and k[2 * e + 1] > hi:  # Kasten auf der Plus-Seite
                    k[2 * e] = hi
        # endet eine Kastenfläche knapp (< STEG_MIN) vor der Innenseite einer geschlossenen, ebenen Aussenwand (z. B.
        # Motor 0,3 mm vor der Rückwand), bliebe dort ein Haarsteg: Fläche bis in die Wand (0,05 mm) verlängern.
        hz = [hb.minPoint.x / MM, hb.maxPoint.x / MM, hb.minPoint.y / MM, hb.maxPoint.y / MM, hb.minPoint.z / MM, hb.maxPoint.z / MM]
        for i_ in range(6):
            if i_ in OFFEN[nm]:
                continue
            innen = hz[i_] + (T_SCH if i_ % 2 == 0 else -T_SCH)
            if i_ % 2 == 0 and innen < k[i_] < innen + STEG_MIN:
                k[i_] = innen - 0.05
            if i_ % 2 == 1 and innen - STEG_MIN < k[i_] < innen:
                k[i_] = innen + 0.05
        FENSTER_LOG.append((nm, tn, dicke, [round(v, 1) for v in k]))
        ab(nm, fenster_kasten(*k, dicke=dicke))


def teil_frei(nm, teil, d):
    w = dick(teil, d)
    haut = tbm.copy(HUELLE[nm])
    tbm.booleanOperation(haut, tbm.copy(KERN[nm]), DIFF)
    t2 = tbm.copy(teil)
    try:
        tbm.booleanOperation(t2, haut, INTER)
        durch = t2.volume * 1000 > 0.5
    except Exception:
        durch = False
    if durch and nm in AUF:
        # Wandbereich: je Durchdringung ein Kasten mit Walmdach; Innenbereich: Teilform nur tiefer als D_WAND
        wand = tbm.copy(HUELLE[nm])
        tbm.booleanOperation(wand, tbm.copy(KERN_TIEF[nm]), DIFF)
        dw = tbm.copy(teil)                      # Durchdringung des Teils selbst (nicht des Freiraums d)
        tbm.booleanOperation(dw, wand, INTER)
        for l in dw.lumps:
            if l.volume * 1000 < 0.05:
                continue
            q = l.boundingBox
            k = [v / MM for v in (q.minPoint.x, q.maxPoint.x, q.minPoint.y, q.maxPoint.y, q.minPoint.z, q.maxPoint.z)]
            ext = {"x": k[1] - k[0], "y": k[3] - k[2], "z": k[5] - k[4]}
            dicke = min(ext, key=ext.get)
            r_ = d + F_RAND
            k = [k[0] - r_, k[1] + r_, k[2] - r_, k[3] + r_, k[4] - r_, k[5] + r_]
            KAESTEN.setdefault(nm, []).append([k, dicke, teil.name])
        innen = tbm.copy(w)
        try:
            tbm.booleanOperation(innen, tbm.copy(KERN_TIEF[nm]), INTER)
            ab(nm, innen)
        except Exception:
            pass
        FREI_LOG.append((nm, teil.name, "Fenster-Kasten"))
        return
    if not durch:
        try:
            tbm.booleanOperation(w, tbm.copy(KERN[nm]), INTER)
        except Exception:
            FREI_LOG.append((nm, teil.name, "Kern-Schnitt leer"))
            return
    FREI_LOG.append((nm, teil.name, "Fenster" if durch else "innen"))
    ab(nm, w)

_bau = NAME_SAEULE
# Wangen: Rand nicht in die Platte (einziehen2 ist kein exakter Versatz), unten nicht in den J1-Teller (z 103,5)
# 14.12.2026 (druckpruefung.py: Splitter 17 mm an der Spitze, Rand 0,33..1,15 mm): einziehen2 zieht radial ein, an
# schrägen Kanten liegt die Platte näher an der Haut. Schnitt darum nur im Kern (D_RAND unter der Haut); wo die Platte
# dann noch in die Schale ragt, wird unten die PLATTE zurückgeschnitten (nicht die Schale).
D_RAND = 1.3
KERN_W = {s_: hohl(V6["Wange_Schale_" + s_], D_RAND, (lambda n, sg=sgn: n[1] * sg < -0.99)) for s_, sgn in (("R", 1), ("L", -1))}
for s_, sgn in (("R", 1), ("L", -1)):
    _w = prisma_xz(einziehen2(um_platte, -0.5), *sorted((sgn * (Y_PLATTE - 1), sgn * (Y_PLATTE + T_PLATTE + 0.5))))
    tbm.booleanOperation(_w, tbm.copy(KERN_W[s_]), INTER)
    ab("Schale_Wange_" + s_, _w)
    ab("Schale_Wange_" + s_, quader(-200, 200, -150, 150, Z_TELLER - 20, Z_TELLER + 0.5))
for nm in ("Scheibe_3M_Z80", "Doppelrad_GT2Z72_3MZ16", "Bordscheibe_Z80") + tuple("Blechschraube_2_2_Kopf_%d" % i for i in (1, 2, 3)):
    teil_frei("Schale_Wange_R", _b(NAME_GERUEST, nm), 1.0)
# R3 (05.12.): Bordscheibe und Schraubenköpfe drehen mit der Z80 -> ganzer Drehbereich 1 mm frei (Ring r 19..26, Scheibe r 40,3)
_y1 = _yb + BS["t"]
_rg = tbm.createCylinderOrCone(P(ZW[0], _y1 - 0.1, ZW[1]), (BS["r_s"] + 3.5) * MM, P(ZW[0], _y1 + 1.6 + 1.0, ZW[1]), (BS["r_s"] + 3.5) * MM)
tbm.booleanOperation(_rg, tbm.createCylinderOrCone(P(ZW[0], _y1 - 1, ZW[1]), (BS["r_s"] - 3.5) * MM, P(ZW[0], _y1 + 4, ZW[1]), (BS["r_s"] - 3.5) * MM), DIFF)
ab("Schale_Wange_R", _rg)
ab("Schale_Wange_R", tbm.createCylinderOrCone(P(ZW[0], _yb - 0.5, ZW[1]), (BS["r"] + 1.0) * MM, P(ZW[0], _y1 + 1.0, ZW[1]), (BS["r"] + 1.0) * MM))
# Gutachten R2 W-neu 6: Tasche Ø 18 innen für Klemmscheibe und Ende der J2-Achse (Achse 1,5 mm länger)
ab("Schale_Wange_R", tbm.createCylinderOrCone(P(J2[0], Y_DR[1], J2[1]), 9.0 * MM, P(J2[0], _aj[1] + 0.2, J2[1]), 9.0 * MM))
teil_frei("Schale_Wange_R", _b(_bau, "Riemen_3M_318_15"), 0.5)
# Fuss: hinten unter z 126 offen (dort liegt die Kerbenfüllung des Rückens davor), Boden frei
# 14.12.2026: Kante der Öffnung 45° schräg statt senkrecht (x = -30 war im Druck, Aufbau +x, eine waagrechte Decke über
# den Seitenwänden: Bambu «floating regions»). Oben bei z 126 wie bisher x -30, nach unten weiter nach vorn.
ab("Schale_Fuss", prisma_xz([(-60, Z_TELLER - 1), (-30 + 126.0 - (Z_TELLER - 1), Z_TELLER - 1), (-30, 126.0), (-60, 126.0)], -50, 50))
teil_frei("Schale_Fuss", _b(NAME_GERUEST, "Boden"), 0.4)
teil_frei("Schale_Fuss", _b(NAME_GERUEST, "Zentrierring_D65"), 0.4)
# Rücken: Riemenschutz-Leiste, 5M-Ritzel und -Riemen (läuft), Boden, Motor, Bremse frei
teil_frei("Schale_Ruecken", _b(NAME_GERUEST, "Riemenschutz"), 0.6)
teil_frei("Schale_Ruecken", _b(NAME_GERUEST, "Ritzel_5M_Z18_Kauf"), 1.5)
teil_frei("Schale_Ruecken", _b(_bau, "Riemen_5M_410_25"), 1.5)
teil_frei("Schale_Ruecken", _b(NAME_GERUEST, "Boden"), 0.4)
teil_frei("Schale_Ruecken", _b(_bau, "Motor_J2_60"), 3.0)              # Gutachten R1 W7: 3 mm Luft um den warmen Motor
teil_frei("Schale_Ruecken", _b(_bau, "Bremse_Annahme_D40x30"), 3.0)
kaesten_schneiden("Schale_Fuss")
kaesten_schneiden("Schale_Ruecken")
# 05.12. (Prüfung Motorweg +1 .. -2): Bremse in allen Lagen 0,5 mm frei von der Wangenschale L
for _dp in (-2.0, -1.5, -1.0, -0.5, 0.0, 0.5, 1.0):
    _k = dick(_b(_bau, "Bremse_Annahme_D40x30"), 0.5)
    _m = adsk.core.Matrix3D.create(); _m.translation = V(U_MO[0] * _dp * MM, 0, U_MO[1] * _dp * MM)
    tbm.transform(_k, _m)
    tbm.booleanOperation(_k, tbm.copy(KERN_W["L"]), INTER)     # 14.12.: Wand bleibt >= D_RAND (vorher 0,87 mm)
    ab("Schale_Wange_L", _k)

# Fugen zwischen den Schalen (0,3 mm): Säulenschalen enden an der Wange, Fuss endet vor dem Rücken
for nm, env in (("Schale_Fuss", env_f), ("Schale_Ruecken", env_r)):
    # 14.12.2026: Fuge als Ebene |y| = Y_W - 0,3 statt dick(Wange) (6 verschobene Kopien gaben schräge Splitter am Rand)
    for sgn in (1, -1):
        ab(nm, quader(-400, X_W + 0.3, sgn * (Y_W - 0.3), sgn * 200, Z_TELLER - 20, 400))
ab("Schale_Fuss", quader(-60, -39.7, -50, 50, 120.0, 200))

# ---------------------------------------------------------------- Magnet-Zapfen (Ø 10) mit Tasche Ø 6,2 x 3,2 am Ende
def zyl(p0, p1, r):
    return tbm.createCylinderOrCone(P(*p0), r * MM, P(*p1), r * MM)


def zapfen(nm, env, p0, p1, r, tasche_bis):
    """Zapfen von p0 (Kontaktfläche + 0,4) Richtung p1, innerhalb der Hülle env; Magnettasche von p0 bis tasche_bis."""
    z = zyl(p0, p1, r)
    tbm.booleanOperation(z, tbm.copy(env), INTER)
    versuch = tbm.copy(SCHALEN[nm])
    tbm.booleanOperation(versuch, z, UNION)
    tbm.booleanOperation(versuch, zyl(p0, tasche_bis, MAG_R), DIFF)
    SCHALEN[nm] = versuch
    _stufe(nm, "zapfen")


SP = 0.4                                                   # Luft Schale - Gerüst
for s_, sgn in (("R", 1), ("L", -1)):
    y0 = sgn * (Y_PLATTE + T_PLATTE + SP)
    for x, z in MAG_WANGE[s_]:
        zapfen("Schale_Wange_" + s_, V6["Wange_Schale_" + s_], (x, y0, z), (x, sgn * 95.0, z), 5.0, (x, y0 + sgn * MAG_T, z))
for x, y in MAG_FUSS:
    z0 = Z_BODEN[1] + SP
    zapfen("Schale_Fuss", env_f, (x, y, z0), (x, y, 140.0), 5.0, (x, y, z0 + MAG_T))
for x, y in MAG_RUECKEN_BODEN:
    z0 = Z_BODEN[1] + SP
    zapfen("Schale_Ruecken", env_r, (x, y, z0), (x, y, 127.0), 5.0, (x, y, z0 + MAG_T))
for x, y in MAG_JOCH:                                      # Schalenmagnet ragt 1,4 mm in die Jochtasche (zentriert)
    z0 = JOCH[3] + SP
    zapfen("Schale_Ruecken", env_r, (x, y, z0), (x, y, 200.0), 5.0, (x, y, z0 + 1.6))
# Gegenmagnet zum Riemenschutz (x 36 auf der Fuss-Oberseite): Buckel unter der Haut, Tasche bis 2 mm unter aussen
_mx = (RS_AUF[0] + RS_AUF[1]) / 2
_zo = 127.0 + (118.0 - 127.0) * (_mx - 30.0) / 25.0
zapfen("Schale_Fuss", env_f, (_mx, 0.0, _zo - 2.2 - MAG_T), (_mx, 0.0, 140.0), 4.2, (_mx, 0.0, _zo - 2.2))
# die Zapfen dürfen nichts berühren (Werkzeug-Freischnitte nochmals)
teil_frei("Schale_Ruecken", _b(NAME_GERUEST, "Querjoch"), 0.4)
# 14.12.2026: Fuge zum Fuss als Kasten (Umriss-Kasten des Fusses + 0,3) statt dick(Fuss): ebene Kante, keine Splitter
_fb = SCHALEN["Schale_Fuss"].boundingBox
ab("Schale_Ruecken", quader(_fb.minPoint.x / MM - 0.3, 200, -200, 200, Z_TELLER - 20, _fb.maxPoint.z / MM + 0.3))

# Sichtprüfung: was die Freischnitte von der äusseren 0,3-mm-Haut wegnehmen, wäre von aussen ein Loch
SICHT = {}
for nm, env, offen in (("Schale_Wange_R", V6["Wange_Schale_R"], lambda n: n[1] < -0.99),
                       ("Schale_Wange_L", V6["Wange_Schale_L"], lambda n: n[1] > 0.99),
                       ("Schale_Fuss", env_f, lambda n: n[2] < -0.99 or n[0] < -0.99),
                       ("Schale_Ruecken", env_r, lambda n: n[2] < -0.99 or n[0] > 0.99)):
    haut = tbm.copy(env)
    tbm.booleanOperation(haut, hohl(env, 0.3, offen), DIFF)
    tbm.booleanOperation(haut, quader(-200, 200, -150, 150, Z_TELLER - 20, Z_TELLER + 1.0), DIFF)   # Unterkante egal
    try:
        tbm.booleanOperation(haut, tbm.copy(SCHALEN[nm]), DIFF)
    except Exception:
        SICHT[nm] = "Prüfung fehlgeschlagen"
        continue
    SICHT[nm] = [(round(l.volume * 1000, 1), [round(v * 10, 1) for v in (l.boundingBox.minPoint.x, l.boundingBox.maxPoint.x,
                  l.boundingBox.minPoint.y, l.boundingBox.maxPoint.y, l.boundingBox.minPoint.z, l.boundingBox.maxPoint.z)])
                 for l in haut.lumps if l.volume * 1000 > 0.5]

def groesster(k):
    """Nur den grössten Teil behalten: Splitter, die die Freischnitte am Plattenrand übrig lassen (liegen unter der Wange)."""
    if k.lumps.count <= 1:
        return k
    return tbm.copy(max(k.lumps, key=lambda l: l.volume))


for nm in list(SCHALEN):
    SCHALEN[nm] = groesster(SCHALEN[nm])

# 14.12.2026: Platten dort zurückschneiden, wo sie näher als 0,3 mm an die Wangenschale kommen (Folge von D_RAND).
# Nur oberhalb des Kragens (|y| > 37,05), damit der sichtbare Streifen unberührt bleibt.
PLATTE_TRIM = {}
for s_, sgn in (("R", 1), ("L", -1)):
    _pb = _pl["Platte_" + s_]
    _wz = dick(SCHALEN["Schale_Wange_" + s_], 0.3)
    _neu = None
    for _d in (0.0, 0.013, -0.017, 0.031):          # bei ASM-Fehler Ebene minimal verschieben
        try:
            _hi = tbm.copy(_pb)                        # Teil oberhalb des Kragens: zurückschneiden
            tbm.booleanOperation(_hi, quader(-300, 300, *sorted((sgn * (Y_W + 0.05 + _d), sgn * 150.0)), 0, 400), INTER)
            tbm.booleanOperation(_hi, _wz, DIFF)
            _lo = tbm.copy(_pb)                        # Kragen und Plattenfuss: unverändert
            tbm.booleanOperation(_lo, quader(-300, 300, *sorted((sgn * (Y_W + 0.05 + _d), -sgn * 150.0)), 0, 400), INTER)
            tbm.booleanOperation(_lo, _hi, UNION)
            _neu = _lo
            break
        except Exception:
            continue
    if _neu is None:
        FEHL.append("Platte_" + s_ + " zurückschneiden")
        continue
    _dv = (_pb.volume - _neu.volume) * 1000
    PLATTE_TRIM[s_] = (round(_dv, 1), _neu.lumps.count)
    if _dv > 0.05 and _neu.lumps.count == 1:
        PLATTE_TRIM[s_] += (_neu.volume, _neu)
# erst nach beiden Rechnungen ersetzen (Löschen macht die Verweise auf andere Körper ungültig)
for s_, w in PLATTE_TRIM.items():
    if len(w) == 4:
        ablegen(G, "Platte_" + s_, w[3], "Anthrazit")
_alt = [b for b in G.bRepBodies if b.name in ["Platte_" + s_ for s_, w in PLATTE_TRIM.items() if len(w) == 4]]
for b in _alt:                       # nicht löschen (deleteMe riss andere Körper der Basisfunktion mit): umbenennen, ausblenden
    b.name = b.name + "_alt_vor_Trim"
    b.isLightBulbOn = False
# 14.12.2026: Splitter und dünne Lippen (Wand < 1,6 mm) wegschneiden, danach Wandprüfung (siehe saeule_j2_schalen_trim.py)
TRIM_AN = False        # 14.12.: erster Versuch hat gesunde Wand abgetragen (Messung zu streng), bis zur Neuprüfung aus
TRIM = {}
if TRIM_AN:
    exec(open(r"C:\Claude\KI-Integrierter Roboter\cad\skripte\saeule_j2_schalen_trim.py", encoding="utf-8").read())
    TRIM = {nm: trimmen(nm) for nm in list(SCHALEN)}
for nm, k in SCHALEN.items():
    ablegen(KS, nm, k, "Weiss")
einfuegen()
for b, nm in zip(list(KS.bRepBodies), list(SCHALEN)):   # Namen gehen beim Einfügen teils verloren ("BodyN")
    b.name = nm
    b.appearance = farbe("Weiss")                         # geht beim Einfügen teils verloren
for b in G.bRepBodies:                                    # zurückgeschnittene Platten: Namen sichern
    for s_, w in PLATTE_TRIM.items():
        if len(w) == 4 and abs(b.volume - w[2]) < 1e-6:
            b.name = "Platte_" + s_
for o in root.allOccurrences:
    if o.component.name == "Schulter_V6":
        o.isLightBulbOn = False
