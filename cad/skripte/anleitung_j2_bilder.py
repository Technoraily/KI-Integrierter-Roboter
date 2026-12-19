# Bilder für die Bauanleitung Säule J2 (Fusion-Python, MCP-Add-in), in einem LEEREN Dokument ausführen:
#     exec(open(r"C:\Claude\KI-Integrierter Roboter\cad\skripte\anleitung_j2_bilder.py", encoding="utf-8").read())
# Baut das Modell neu (vom Oberarm nur Gelenk und Kabel-Kassette J2), legt Kopien aller Teile samt Schrauben,
# Einsätzen und Magneten in die Hilfskomponente «Anleitung_J2», rendert jeden Montageschritt als freigestelltes PNG nach
# %TEMP%\anleitung_j2 und entfernt die Hilfskomponente wieder. Danach: python cad/skripte/anleitung_j2_jpg.py
# Reihenfolge = docs/saeule-j2.md, Abschnitt «Montage». Seite: docs/bauanleitung/quellen/saeule_j2/artefakt/index.html
import math, os, tempfile

_P = r"C:\Claude\KI-Integrierter Roboter\cad\skripte"
design = adsk.fusion.Design.cast(app.activeProduct)
ns = {"adsk": adsk, "app": app, "ui": app.userInterface, "design": design, "math": math, "component": design.rootComponent}
for _f in ("basis_j1.py", "arm_gestaltung_v4.py", "saeule_j2.py", "saeule_j2_schalen.py", "saeule_j2_ruecken_fuss.py"):
    exec(open(os.path.join(_P, _f), encoding="utf-8").read(), ns)
    adsk.doEvents()
ns["W2"], ns["W3"] = 20.0, 0.0          # Arm wie beim Einsetzen des Pakets
_q = open(os.path.join(_P, "oberarm_j3.py"), encoding="utf-8").read()
exec(_q[:_q.index("# ---------------------------------------------------------------- 2. Platten")], ns)
ns["einfuegen"]()

ZIEL = os.path.join(tempfile.gettempdir(), "anleitung_j2")
os.makedirs(ZIEL, exist_ok=True)
design = adsk.fusion.Design.cast(app.activeProduct)
root = design.rootComponent
tbm = adsk.fusion.TemporaryBRepManager.get()
V = lambda x, y, z: adsk.core.Point3D.create(x / 10.0, y / 10.0, z / 10.0)


def zyl(p0, p1, r, ri=0.0):
    k = tbm.createCylinderOrCone(V(*p0), r / 10.0, V(*p1), r / 10.0)
    if ri:
        d = [b - a for a, b in zip(p0, p1)]
        l = math.sqrt(sum(c * c for c in d))
        q0 = tuple(a - c / l for a, c in zip(p0, d))
        q1 = tuple(b + c / l for b, c in zip(p1, d))
        tbm.booleanOperation(k, tbm.createCylinderOrCone(V(*q0), ri / 10.0, V(*q1), ri / 10.0), adsk.fusion.BooleanTypes.DifferenceBooleanType)
    return k


# ---------------------------------------------------------------- Quellen (Weltkoordinaten)
Q = {}
for o in root.allOccurrences:
    cn = o.component.name
    if cn in ("Saeule_J2", "Saeule_J2_Bauraum_gefaltet_mitte50", "Oberarm_J3", "Kabelkern_J2_fest", "J1_Drehteil",
              "Saeule_J2_Schalen", "Saeule_J2_Ruecken_Fuss"):
        for b in o.bRepBodies:
            n = b.name
            if cn == "Saeule_J2_Schalen" and n in ("Schale_Fuss", "Schale_Ruecken"):
                continue          # überholt, gültig sind die aus saeule_j2_ruecken_fuss.py
            if cn == "Saeule_J2_Bauraum_gefaltet_mitte50" and not n.startswith(("Motor_", "Ritzel_GT2", "Riemen_")):
                continue
            if n.endswith("_alt_vor_Trim") or n.startswith(("Pruef_", "Anschlagring")):
                continue
            Q[n] = tbm.copy(b)

# ---------------------------------------------------------------- Zusätze: was im Modell kein Körper ist
J2 = ns["J2"]; ZW = ns["ZW"]; MO = ns["MO"]; LA = ns["LA"]; BOCK = ns["BOCK"]; JOCH = ns["JOCH"]
JS = ns["JOCH_S"]; JM = ns["JOCH_M"]
SEITE = (("R", 1), ("L", -1))


def neu(name, k):
    Q[name] = k
    return name


def schraube(name, sitz, richtung, laenge, d=3.0, kopf=(2.75, 3.0), scheibe=False):
    """sitz = Unterseite Kopf, richtung = Einheitsvektor ins Teil."""
    add = lambda p, t: tuple(a + b * t for a, b in zip(p, richtung))
    k = zyl(sitz, add(sitz, laenge), d / 2)
    tbm.booleanOperation(k, zyl(add(sitz, -kopf[1]), add(sitz, 0.01), kopf[0]), adsk.fusion.BooleanTypes.UnionBooleanType)
    if scheibe:
        tbm.booleanOperation(k, zyl(sitz, add(sitz, 0.6), 3.5), adsk.fusion.BooleanTypes.UnionBooleanType)
    return neu(name, k)


MOTSCHR = [schraube("S_Motor_%d" % i, (MO[0] + 15.5, 39.5, MO[1] + dz), (0, -1, 0), 8, scheibe=True) for i, dz in enumerate((-15.5, 15.5))]
FUSSSCHR = {s: [schraube("S_Fuss_%s%d" % (s, i), (xf, g * (35 + 5.5 * ym), 107.0), (0, 0, 1), 10, scheibe=True)
                for i, (xf, ym) in enumerate(ns["FUESSE"][s])] for s, g in SEITE}
JOCHSCHR = [schraube("S_Joch_%s" % s, (JS[0], g * 39.5, JS[1]), (0, -g, 0), 10) for s, g in SEITE]
M5 = [schraube("S_M5_%d" % i, (x, y, 111.5), (0, 0, -1), 20, d=5.0, kopf=(4.25, 5.0)) for i, (x, y) in enumerate(ns["M5_SAEULE"])]
SPANN = [schraube("S_Spann_%s" % s, (ZW[0], g * 48.6, BOCK[0]), (0, 0, 1), 20, kopf=(3.2, 2.2)) for s, g in SEITE]
RSSCHR = [schraube("S_Schutz", (JM[0], 0, 190.0), (0, 0, -1), 8)]
KANSCHR = [schraube("S_Kanal_%d" % i, (sx, -46.0, sz), (0, 1, 0), 10) for i, (sx, sz, _l) in enumerate(ns["KW_LA"])]

E_FUSS = [neu("E_Fuss_%s%d" % (s, i), zyl((xf, g * (35 + 5.5 * ym), 109.5), (xf, g * (35 + 5.5 * ym), 116.5), 2.6))
          for s, g in SEITE for i, (xf, ym) in enumerate(ns["FUESSE"][s])]
E_KANAL = [neu("E_Kanal_%d" % i, zyl((sx, -45.0, sz), (sx, -39.0, sz), 2.6)) for i, (sx, sz, _l) in enumerate(ns["KW_LA"])]
E_KASS = []
for i, w in enumerate(ns["W_KERN_J2"]["schrauben"]):
    px = J2[0] + 24.0 * math.cos(math.radians(w)); pz = J2[1] + 24.0 * math.sin(math.radians(w))
    E_KASS.append(neu("E_Kass_%d" % i, zyl((px, -45.0, pz), (px, -39.0, pz), 2.6)))
_pa = (J2[0] + 46.0 * math.cos(math.radians(210)), J2[1] + 46.0 * math.sin(math.radians(210)))
E_M5 = [neu("E_M5_%s" % s, zyl((_pa[0], g * 45.0, _pa[1]), (_pa[0], g * 36.0, _pa[1]), 3.6, 2.4)) for s, g in SEITE]
E_SCHIEBER = [neu("E_Sch_%s" % s, zyl((ZW[0], g * 48.6, LA[0] - 2.0), (ZW[0], g * 48.6, LA[0] + 4.0), 2.6)) for s, g in SEITE]
E_JOCH = [neu("E_Joch_%s" % s, zyl((JS[0], g * 37.0, JS[1]), (JS[0], g * 30.0, JS[1]), 2.6)) for s, g in SEITE]
E_JOCH.append(neu("E_Joch_oben", zyl((JM[0], 0, 182.0), (JM[0], 0, 189.0), 2.6)))

MAGNETE = [neu("Mg_P%s%d" % (s, i), zyl((x, g * 40.5, z), (x, g * 44.0, z), 3.0)) for s, g in SEITE for i, (x, z) in enumerate(ns["MAG_WANGE"][s])]
MAGNETE += [neu("Mg_B%d" % i, zyl((x, y, 109.0), (x, y, 112.5), 3.0)) for i, (x, y) in enumerate(ns["MAG_FUSS"] + ns["MAG_RUECKEN_BODEN"])]
MAGNETE += [neu("Mg_J%d" % i, zyl((x, y, 184.5), (x, y, 188.0), 3.0)) for i, (x, y) in enumerate(ns["MAG_JOCH"])]

L608 = [neu("Lager_608_%s" % s, zyl((ZW[0], g * 35.0, ZW[1]), (ZW[0], g * 42.0, ZW[1]), 11.0, 4.0)) for s, g in SEITE]
MWELLE = neu("Motorwelle", zyl((MO[0], 35.0, MO[1]), (MO[0], 56.0, MO[1]), 2.5))


def versetzt(name, dx=0.0, dy=0.0, dz=0.0):
    nn = "%s@%d_%d_%d" % (name, dx, dy, dz)
    if nn not in Q:
        k = tbm.copy(Q[name])
        m = adsk.core.Matrix3D.create()
        m.translation = adsk.core.Vector3D.create(dx / 10.0, dy / 10.0, dz / 10.0)
        tbm.transform(k, m)
        Q[nn] = k
    return nn


V_ = lambda namen, **kw: [versetzt(n, **kw) for n in namen]

# ---------------------------------------------------------------- Teilegruppen
TELLER = ["Nabe_Drehteller"]
BODEN = ["Boden", "Zentrierring_D65"]
MOTOR = ["Motor_J2_60", "Motorwelle"]
RITZEL_M = ["Ritzel_GT2_Z20"]
SCHIEBER = ["Lagerschieber_R", "Lagerschieber_L"] + L608
PAKET = ["Z72_J2_mit_Kabeldose", "Gelenkscheibe_J2_R", "Lager_608_L_J2", "Lager_608_R_J2", "Innenrohr_J2", "Distanzring_J2",
         "Riemen_5M_410_25", "Riemenschutz"]
ANSCHL = ["Anschlagschraube_M5_R", "Anschlagschraube_M5_L", "Gummiring_R", "Gummiring_L", "Endschalter_J2_KW11", "Endschalter_J2_Rolle"]
ACHSE = ["Achse_J2_8x128"]
KLEMM_R = ["Klemmscheibe_J2"]
KASS = ["Kabelkern_J2", "Klemmscheibe_J2_L"] + sorted(n for n in Q if n.startswith("Schraube_M3x12"))
DOPPEL = ["Doppelrad_GT2Z72_3MZ16", "Gleitbuchse_SF1_0810", "Lager_688ZZ_1", "Lager_688ZZ_2"]
GT2 = ["Riemen_GT2_326_10"]
KEIL = ["Motorkeil_2_0"]
WELLE_Z = ["Welle_Z_D8x124", "Huelse_WZ_links", "Huelse_WZ_rechts", "Ritzel_5M_Z18_Kauf", "Scheibe_3M_Z80", "Klemmscheibe_WZ_links"]
BORD = ["Bordscheibe_Z80", "Blechschraube_2_2_Kopf_1", "Blechschraube_2_2_Kopf_2", "Blechschraube_2_2_Kopf_3"]
AUSSEN_J2 = ["Anlaufscheibe_8x14x0_5"] + KLEMM_R
M3R = ["Riemen_3M_318_15"]
KABEL = ["Deckel_Rinne_Boden", "Kabelkanal_Wange", "Deckel_Kabelkanal_Wange"]
BUENDEL = ["Kabelbuendel_Platzhalter", "Kabel_Platzhalter_J2_Saeule"]
SCHALEN = ["Schale_Wange_R", "Schale_Wange_L", "Schale_Fuss", "Schale_Ruecken"]
PL = ["Platte_L"]; PR = ["Platte_R"]; JO = ["Querjoch"]

# ---------------------------------------------------------------- Schritte: (Datei, grau, neu, Kamera, durchsichtig)
R = (0.75, 1.0, 0.55); Lk = (0.75, -1.0, 0.55); H = (-0.9, 1.0, 0.6); SR = (0.12, 1.0, 0.22); SL = (0.12, -1.0, 0.22)
S = []
s = lambda datei, grau, neu_, cam=R, glas=(): S.append((datei, grau, neu_, cam, glas))

alles = (TELLER + BODEN + PR + PL + MOTOR + RITZEL_M + JO + SCHIEBER + PAKET + ANSCHL + ACHSE + KASS + DOPPEL + GT2 + KEIL
         + WELLE_Z + BORD + AUSSEN_J2 + M3R + KABEL)
s("00_alles", alles, [], R)
_efr = [n for n in E_FUSS if "_R" in n]; _efl = [n for n in E_FUSS if "_L" in n]
s("01a_einsaetze_platten", PR + V_(PL, dx=190), _efr + E_M5[:1] + V_(_efl + E_KANAL + E_KASS + E_M5[1:], dx=190), (0.18, -1.0, -0.22), tuple(PR + V_(PL, dx=190)))
_sch = ["Lagerschieber_R", "Lagerschieber_L"]
s("01b_einsaetze_schieber", _sch + JO, E_SCHIEBER + E_JOCH, (0.9, -0.75, 0.45), tuple(_sch + JO))
_mr = [n for n in MAGNETE if n.startswith("Mg_PR")]; _ml = [n for n in MAGNETE if n.startswith("Mg_PL")]
_mb = [n for n in MAGNETE if n.startswith("Mg_B")]; _mj = [n for n in MAGNETE if n.startswith("Mg_J")]
_pl1 = V_(PL, dx=190)
s("01c_magnete", PR + _pl1 + V_(["Boden"], dz=-55) + V_(JO, dz=80), _mr + V_(_ml, dx=190) + V_(_mb, dz=-55) + V_(_mj, dz=80),
  (0.25, -1.0, 0.45), tuple(PR + _pl1 + V_(["Boden"], dz=-55) + V_(JO, dz=80)))
# Lager & Co: ausgelegt neben ihrem Sitz
s("01d_lager", _sch + ["Doppelrad_GT2Z72_3MZ16", "Boden"],
  [versetzt("Lager_608_R", dy=-28), versetzt("Lager_608_L", dy=28), versetzt("Lager_688ZZ_1", dy=-30),
   versetzt("Lager_688ZZ_2", dy=-18), versetzt("Gleitbuchse_SF1_0810", dy=28), versetzt("Zentrierring_D65", dz=-35)], (1.0, 0.45, 0.25))
s("01e_wellen", PR + PL + _sch, ["Welle_Z_D8x124", "Achse_J2_8x128"], (0.7, 0.75, 0.55), tuple(PR + PL + _sch))
s("02_motor", ["Motor_J2_60", "Motorwelle"], V_(RITZEL_M, dy=26), (1.0, 0.55, 0.35))
s("03_platte_r", BODEN, V_(PR, dz=55) + V_(MOTOR + RITZEL_M, dy=-35, dz=55) + V_(MOTSCHR, dy=35, dz=55) + V_(FUSSSCHR["R"], dz=-35), (-1.0, 0.6, 0.5))
_b3 = BODEN + PR + MOTOR + RITZEL_M + MOTSCHR + FUSSSCHR["R"]
s("04_platte_l", _b3, V_(PL, dy=-65) + V_(FUSSSCHR["L"], dy=-65, dz=-35), (0.7, -1.0, 0.5))
_b4 = _b3 + PL + FUSSSCHR["L"]
s("05_querjoch", _b4, V_(JO, dz=75) + V_(JOCHSCHR[:1], dy=28) + V_(JOCHSCHR[1:], dy=-28), (-0.55, 1.0, 0.7))
_b5 = _b4 + JO + JOCHSCHR
s("06_teller", TELLER + _b5, V_(M5, dz=70), (0.9, 0.7, 0.8), tuple(PR + PL + JO + MOTOR + RITZEL_M))
_b6 = TELLER + _b5 + M5
s("07_schieber", _b6, V_(["Lagerschieber_R", "Lager_608_R", SPANN[0]], dy=45) + V_(["Lagerschieber_L", "Lager_608_L", SPANN[1]], dy=-45), (1.0, 0.36, 0.42))
_b7 = _b6 + SCHIEBER + SPANN
s("08_paket", _b7, V_(PAKET, dz=150) + ANSCHL, (0.95, 0.75, 0.35))
_b8 = _b7 + PAKET + ANSCHL
_g = ("Z72_J2_mit_Kabeldose", "Gelenkscheibe_J2_R")
s("09_achse", _b8, V_(ACHSE, dy=-125) + KLEMM_R, (1.0, 0.55, 0.45))
_b9 = _b8 + ACHSE + KLEMM_R
s("09a_kassette", _b8 + ACHSE, V_(KASS, dy=-60), (0.65, -1.0, 0.4))
_b9a = _b8 + ACHSE + KASS
s("10_doppelrad", _b9a, V_(DOPPEL, dy=48), (0.95, 0.9, 0.4))
_b10 = _b9a + DOPPEL
s("11_gt2_keil", _b10, KEIL + GT2, (0.3, 1.0, 0.25), _g)
_b11 = _b10 + KEIL + GT2
s("12_welle_z", V_(["Lagerschieber_L", "Lager_608_L"], dy=-35) + V_(["Lagerschieber_R", "Lager_608_R"], dy=35) + ["Riemen_5M_410_25"],
  V_(["Klemmscheibe_WZ_links"], dy=-58) + V_(["Huelse_WZ_links"], dy=-17) + ["Ritzel_5M_Z18_Kauf"] + V_(["Huelse_WZ_rechts"], dy=17)
  + V_(["Scheibe_3M_Z80"], dy=48) + V_(["Welle_Z_D8x124"], dy=185), (1.0, 0.3, 0.3))
_b12 = _b11 + WELLE_Z
s("13_3m", _b12 + M3R, BORD + AUSSEN_J2, (0.4, 1.0, 0.3), _g)
_b13 = _b12 + M3R + BORD + AUSSEN_J2
_p14 = PR + PL + ["Lagerschieber_R", "Lagerschieber_L", "Lager_608_R", "Lager_608_L", "Welle_Z_D8x124", "Ritzel_5M_Z18_Kauf"]
s("14_spannen", _p14 + BODEN, SPANN, (1.0, 0.42, 0.12), tuple(PR + PL + BODEN))
s("15_schutz_kabel", [n for n in _b13 if n != "Riemenschutz"] + BUENDEL, ["Riemenschutz"] + RSSCHR + KABEL + KANSCHR, (0.75, -1.0, 0.55), ("Gelenkscheibe_J2_R",))
_b15 = _b13 + KABEL + RSSCHR + KANSCHR
s("16_schalen", _b15, V_(["Schale_Wange_R"], dy=80) + V_(["Schale_Wange_L"], dy=-80) + V_(["Schale_Fuss"], dx=70) + V_(["Schale_Ruecken"], dz=90), (1.0, 0.75, 0.45))

fehlt = sorted({n for _d, g, nw, _c, gl in S for n in list(g) + list(nw) if n not in Q})

# ---------------------------------------------------------------- Hilfskomponente
for i in range(root.occurrences.count - 1, -1, -1):
    if root.occurrences.item(i).component.name == "Anleitung_J2":
        root.occurrences.item(i).deleteMe()
occ = root.occurrences.addNewComponent(adsk.core.Matrix3D.create())
occ.component.name = "Anleitung_J2"
comp = occ.component
namen = [n for n in Q if not fehlt or n not in fehlt]
if design.designType == adsk.fusion.DesignTypes.ParametricDesignType:
    bf = comp.features.baseFeatures.add()
    bf.startEdit()
    for n in namen:
        comp.bRepBodies.add(Q[n], bf)
    bf.finishEdit()
else:
    for n in namen:
        comp.bRepBodies.add(Q[n])
assert comp.bRepBodies.count == len(namen), (comp.bRepBodies.count, len(namen))
K = {}
for i, n in enumerate(namen):
    b = comp.bRepBodies.item(i)
    b.name = n
    K[n] = b

for o in root.occurrences:
    o.isLightBulbOn = o.component.name == "Anleitung_J2"
for a in ("isOriginFolderLightBulbOn", "isSketchFolderLightBulbOn", "isConstructionFolderLightBulbOn", "isJointsFolderLightBulbOn"):
    try:
        setattr(root, a, False)
    except Exception:
        pass


def darstellung(name, rgb):
    a = design.appearances.itemByName(name)
    if not a:
        lib = app.materialLibraries.itemByName("Fusion Appearance Library")
        a = design.appearances.addByCopy(lib.appearances.itemByName("Plastic - Matte (White)"), name)
    for i in range(a.appearanceProperties.count):
        p = a.appearanceProperties.item(i)
        if isinstance(p, adsk.core.ColorProperty) and p.value:
            p.value = adsk.core.Color.create(rgb[0], rgb[1], rgb[2], 255)
            break
    return a


GRAU = darstellung("Anl_J2_Grau", (178, 184, 194))
NEU = darstellung("Anl_J2_Neu", (255, 112, 0))
RIEM = darstellung("Anl_J2_Riemen", (45, 45, 50))


def rendern(nur=None):
    log = []
    vp = app.activeViewport
    for datei, grau, neu_, cam, glas in S:
        if nur and datei not in nur:
            continue
        sicht = set(grau) | set(neu_)
        for n, b in K.items():
            b.isLightBulbOn = n in sicht
            if n not in sicht:
                continue
            b.opacity = 0.18 if (n in glas and n not in neu_) else 1.0
            basis = n.split("@")[0]
            b.appearance = NEU if n in neu_ else (RIEM if basis.startswith(("Riemen_", "Kabel")) else GRAU)
        c = vp.camera
        c.isSmoothTransition = False
        c.cameraType = adsk.core.CameraTypes.OrthographicCameraType
        ziel = (-20.0, 0.0, 180.0)
        l = math.sqrt(sum(v * v for v in cam))
        c.target = V(*ziel)
        c.eye = V(*(z + v / l * 900.0 for z, v in zip(ziel, cam)))
        c.upVector = adsk.core.Vector3D.create(0, 0, 1)
        vp.camera = c
        vp.fit()
        adsk.doEvents()
        vp.refresh()
        opt = adsk.core.SaveImageFileOptions.create(os.path.join(ZIEL, datei + ".png"))
        opt.width = 1600
        opt.height = 1100
        opt.isBackgroundTransparent = True
        opt.isAntiAliased = True
        ok = vp.saveAsImageFileWithOptions(opt)
        log.append("%s %s grau=%d neu=%d" % (datei, ok, len(set(grau)), len(set(neu_))))
    return log


_log = rendern()
occ.deleteMe()
for o in root.occurrences:
    o.isLightBulbOn = True
"\n".join(["fehlt: %s" % fehlt] + _log)
