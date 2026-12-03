"""Gestaltung Schulter V5 um die echte Mechanik (Variante gefaltet_hinten), Stand 03.12.2026. NUR Form.

Regeln (docs/design-vorgabe.md, arm_gestaltung_v4.py, CLAUDE.md):
- Säule = weisse facettierte Schale, dreht mit J1; oben der Schulterkopf mit J2.
- Formsprache V4: nur edelstein_beide / edelstein_seite (senkrechte Wand, Fase, flache Deckfläche,
  schräger Grat), wenige grosse Facetten (kreis2), dunkle Kernplatte unter der weissen Wangenschale.
- Alles entwickelt sich aus dem drehenden Teil, nichts lehnt sich an den Unterbau an.
- Schalen tragen nichts (Magnete), Mechanik liegt ganz innen.

Aufbau: Säulenkörper (edelstein_beide, zwischen den Wangen, über Motor, Bremse und Ritzel Z18) und
zwei gleiche Wangen (dunkle Kernplatte + weisse edelstein_seite-Schale) um J2-Kopf, Rad Z80 und Motorritzel.
Ausführen im Fusion-Python nach basis_j1.py:  exec(open(pfad, encoding="utf-8").read())
"""
import math

VARIANTE = "gefaltet_zwei"   # V5.1: nur zwei Achsen, Motor aussen auf der Achse von Welle Z
exec(open(r"C:\Claude\KI-Integrierter Roboter\cad\skripte\saeule_j2_bauraum.py", encoding="utf-8").read())

WAND = 2.0
Y_IN = Y_WANGE + 1.0                                   # Innenfläche der Wangenschale (37)
Y_AUS = max(Y_3M[1], Y_GT2[1]) + BORD + WAND           # Aussenfläche (74)
T_KERN = 2.0                                           # Oberarm-Fuss reicht bis y 34 (Grat)


def sechseck_flach(cx, cz, r_innen):
    """kreis2-Sechseck (V4-Facetten) mit waagrechter Unter- und Oberkante, Inkreis r_innen."""
    return kreis2(cx, cz, r_innen / math.cos(math.pi / 6), 12, 0.0)


def motor_achteck():
    h = K_MOTOR / 2 + 2.0 + WAND
    k = 9.0
    z0 = max(MO[1] - h, Z_TELLER + 1.0)
    return [(MO[0] - h + k, MO[1] + h), (MO[0] + h - k, MO[1] + h), (MO[0] + h, MO[1] + h - k), (MO[0] + h, z0),
            (MO[0] - h, z0), (MO[0] - h, MO[1] + h - k)]


for i in range(root.occurrences.count - 1, -1, -1):
    if root.occurrences.item(i).component.name in ("Schulter_V5", "Schulter_Deckel", "Schulter_Kapseln"):
        root.occurrences.item(i).deleteMe()
K = komponente(root, "Schulter_V5")

# ---------------------------------------------------------------- Säulenkörper (zwischen den Wangen)
# Umriss (x, z) von hinten unten im Uhrzeigersinn. Oben bleibt er ausserhalb r 64 um J2 (Oberarm-Fuss
# schwenkt dort), vorn unter dem Fuss flach; der 5M-Riemen läuft vorn oben in den Fuss.
# netz() bildet die konvexe Hülle: darum zwei konvexe Teile (sonst füllt die Hülle die Mulde unter dem Arm).
um_hinten = [(-100.0, Z_TELLER + 0.5), (-106.0, 135.0), (-98.0, 160.0), (-70.0, 172.0),
             (-52.0, 162.0), (-40.0, 130.0), (-40.0, Z_TELLER + 0.5)]
um_vorn = [(-40.5, Z_TELLER + 0.5), (-40.5, 130.0), (30.0, 127.0), (55.0, 118.0), (60.0, Z_TELLER + 0.5)]
edelstein_beide(K, "Saeule_Ruecken", um_hinten, Y_IN, 8.0, 2.5)
edelstein_beide(K, "Saeule_Fuss", um_vorn, Y_IN, 8.0, 2.5)


def ring(cx, cz, r_in, n=8):
    """Vieleck mit flacher Unterseite und Inkreis r_in (n=8: Facetten wie die Hand)."""
    r = r_in / math.cos(math.pi / n)
    return [(cx + r * math.cos(math.pi / n + 2 * math.pi * i / n), cz + r * math.sin(math.pi / n + 2 * math.pi * i / n))
            for i in range(n)]


# ---------------------------------------------------------------- Wangen: Kern dunkel + Schale weiss
# Grundumriss beider Wangen: Schulterkopf (kreis2 wie V4) und Hüfte um Welle Z (Rad Z80) - wie ein V4-Glied.
um_w = kreis2(*J2, 42.0, 12, 0.0) + ring(*ZW, R3G + 1.0 + 1.3 + WAND)
for sgn, s_ in ((1, "R"), (-1, "L")):
    kern = [(x, sgn * (Y_IN - T_KERN), z) for x, z in einziehen2(um_w, -1.5)]
    kern += [(x, sgn * Y_IN, z) for x, z in einziehen2(um_w, -1.5)]
    netz(K, "Wange_Kern_" + s_, kern, "Anthrazit")
edelstein_seite(K, "Wange_Schale_L", um_w, -Y_IN, Y_AUS - Y_IN, -1, 2.5)

# Rechte Wange (Motorseite): EIN Körper, der vom schlanken Kopf zur Hüfte hin anschwillt und Motor
# und Bremse aufnimmt - wie ein Muskel. Aussenfläche fällt schräg vom Kopf zur Hüfte ab, kein Absatz.
R_MOT = 21.15 * math.sqrt(2) + 2.0 + WAND + 1.0      # Ecken des Motors 42,3 + Luft + Wand
R_BR = R_BREMSE + 1.5 + WAND
pts = [(x, Y_IN, z) for x, z in um_w]
pts += [(x, Y_IN + 0.4 * (Y_AUS - Y_IN), z) for x, z in um_w]                 # senkrechte Wand (wie V4)
pts += [(x, Y_AUS, z) for x, z in einziehen2(kreis2(*J2, 42.0, 12, 0.0), 0.5 * (Y_AUS - Y_IN))]   # Kopf flach
pts += [(x, Y_AUS, z) for x, z in ring(*ZW, R3G + 4.3)]                        # Hüfte, Übergang ohne Stufe
pts += [(x, Y_MOTOR[0] + 30.0, z) for x, z in ring(*ZW, R_MOT + 3.0)]          # Bauch über dem Motor
pts += [(x, Y_MOTOR[1] + 2.0, z) for x, z in ring(*ZW, R_MOT)]
pts += [(x, Y_BREMSE[1] + WAND, z) for x, z in ring(*ZW, R_BR + 2.0)]          # Ende über der Bremse
pts += [(x, Y_BREMSE[1] + WAND + 3.0, z) for x, z in ring(*ZW, R_BR - 4.0)]    # Fase der Endfläche
netz(K, "Wange_Schale_R", pts)
einfuegen()

# V4-Platzhalter und Bauraum ausblenden
for o in root.allOccurrences:
    if o.component.name == "Drehteil_J1":
        for b in o.bRepBodies:
            b.isLightBulbOn = b.name not in ("Schulterhaube", "Wange_L", "Wange_R")
    if o.component.name == "Wangen_Form":
        o.isLightBulbOn = False
for o in root.occurrences:
    if o.component.name.startswith("Saeule_J2"):
        o.isLightBulbOn = False
    if False:
        o.isLightBulbOn = False
print("Wange L y -%.1f, Wange R bis y %.1f, Rücken bis x %.1f" % (Y_AUS + 2.5, Y_BREMSE[1] + WAND + 3.0, ZW[0] - R3G - 4.3))
