"""Gestaltung Schulter, Variante B (gefaltet, Motor aussen), Stand 03.12.2026. NUR Form.

Variante gefaltet_hinten: Motor innen hinten über dem J1-Motorkasten, flacher Riemendeckel (+y) und
Rückenschale über Motor + Bremse als eine Form (Low-Poly, weiss). Keine Kapseln (vom Nutzer abgelehnt 03.12.).
Ausführen im Fusion-Python nach basis_j1.py (baut den Bauraum B selbst neu):
    exec(open(pfad, encoding="utf-8").read())
"""
import math

VARIANTE = "gefaltet_hinten"   # Motor innen hinten über dem J1-Kasten (Entscheid 03.12.)
exec(open(r"C:\Claude\KI-Integrierter Roboter\cad\skripte\saeule_j2_bauraum.py", encoding="utf-8").read())

WAND = 1.5                 # Luft + Wand zwischen Teil und Deckel-Innenfläche
N_POLY = 8


def vieleck_um(cx, cz, r_innen, n=N_POLY):
    """Vieleck mit Inkreis r_innen, eine Kante waagrecht unten."""
    r = r_innen / math.cos(math.pi / n)
    ph = -math.pi / 2 + math.pi / n
    return [(cx + r * math.cos(ph + 2 * math.pi * i / n), cz + r * math.sin(ph + 2 * math.pi * i / n)) for i in range(n)]


R_RAD_GT2 = R2G + 1.0 + WAND          # Z72 GT2 auf der J2-Achse
R_RAD_3M = R3G + 1.0 + WAND + 1.3     # Z80 3M an Welle Z (Riemen 1,3 dick)
R_MOTOR = K_MOTOR / 2 * math.sqrt(2) + WAND   # Motor-Ecken
Y0 = Y_WANGE + 1.0
Y_DECKEL = max(Y_3M[1], Y_GT2[1]) + BORD + WAND   # Aussenfläche Riemendeckel
Y_POD = Y_BREMSE[1] + WAND            # Ende Motor-Kapsel
RING_T = 5.0

for i in range(root.occurrences.count - 1, -1, -1):
    if root.occurrences.item(i).component.name in ("Schulter_Kapseln", "Schulter_Deckel"):
        root.occurrences.item(i).deleteMe()
K = komponente(root, "Schulter_Deckel")

# Entwurf 03.12. (3. Fassung, nach Nutzer: «muss mit dem drehenden Teil fliessen, nicht mit dem Unterbau»):
# Die beiden Wangen SIND die Schale. Gleicher Umriss links und rechts: J2-Nabe, Rad Z80, Motor und Fuss
# auf dem Teller als ein Vieleck. Dazwischen hinten ein Rücken über Motor + Bremse, vorn unten eine Brücke.
R_NABE = 52.0
um_wange = (vieleck_um(*J2, R_NABE) + vieleck_um(*ZW, R_RAD_3M) + vieleck_um(*MO, K_MOTOR / 2 + WAND + 2.5)
            + [(45.0, Z_TELLER + 0.5), (-20.0, Z_TELLER + 0.5)])
for sgn, name in ((1, "Wange_Schale_R"), (-1, "Wange_Schale_L")):
    pts = [(x, sgn * Y0, z) for x, z in um_wange]
    pts += [(x, sgn * (Y_DECKEL - 6.0), z) for x, z in um_wange]
    pts += [(x, sgn * Y_DECKEL, z) for x, z in einziehen2(um_wange, 6.0)]
    netz(K, name, pts)

if HINTEN:
    # Rücken zwischen den Wangen: Umriss des Motors, quer von Wange zu Wange (nur hinten unten, dort schwenkt
    # der Arm nie hin: hinten nur bis -50°).
    um_r = vieleck_um(*MO, K_MOTOR / 2 + WAND + 2.5)
    pts = [(x, -Y0 - 0.5, z) for x, z in um_r] + [(x, Y0 + 0.5, z) for x, z in um_r]
    netz(K, "Ruecken_Saeule", pts)
    # Brücke unten vorn zwischen den Wangen: unter Ritzel Z18 / 5M-Riemen (ab z 132) und Oberarm-Fuss (ab z 138)
    zb = Z_TELLER + 22.0
    um_b = [(MO[0], Z_TELLER + 0.5), (MO[0], zb), (40.0, zb - 8.0), (45.0, Z_TELLER + 0.5)]
    pts = [(x, -Y0 + 1.0, z) for x, z in um_b] + [(x, Y0 - 1.0, z) for x, z in um_b]
    netz(K, "Bruecke_Saeule", pts)
einfuegen()

for o in root.allOccurrences:
    if o.component.name == "Drehteil_J1":
        for b in o.bRepBodies:
            b.isLightBulbOn = b.name not in ("Schulterhaube", "Wange_L", "Wange_R")   # V4-Platzhalter aus
    if o.component.name == "Wangen_Form":
        o.isLightBulbOn = False
    if o.component.name.startswith("Saeule_J2"):
        o.isLightBulbOn = o.component.name == NAME_SAEULE
    if o.component.name == NAME_SAEULE and o.assemblyContext is None:
        for b in o.bRepBodies:   # Riemen und Räder unter dem Deckel ausblenden, Motor + Bremse zeigen
            b.isLightBulbOn = False
            if b.name.startswith("Bremse"):
                b.appearance = farbe("Motor")   # Bremse schwarz wie der Motor (Gestaltung)
print("Deckel y %.1f..%.1f, Motor + Bremse bis y %.1f" % (Y0, Y_DECKEL, Y_BREMSE[1]))
