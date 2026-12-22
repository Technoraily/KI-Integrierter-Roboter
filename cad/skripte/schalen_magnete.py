"""Magnettaschen fuer die Schalen von Oberarm und Unterarm: EINE Quelle fuer Geruest und Schalen (schalen_arm.py).

Magnet 6 x 3 im Geruest: Tasche D 6,2, 4 mm tief von aussen, Magnet am Grund. Der Schalenmagnet steht 1 mm vor und
zentriert in der Tasche. Plaetze (x, z) am 22.12.2026 gesucht: ringsum mindestens 3,5 mm volles Material, Zapfen frei
von Riemen und Raedern. Schon gedruckte Platten: Tasche mit Bohrer 6,2 nachbohren, 4 mm tief am vollen Durchmesser.
"""
# Halter: (Seite s, Aussenflaeche |y|, Plaetze)
MAG_SCHALEN = {
    "Platte_R": (1, 43.0, [(32.6, 296.8), (-42.4, 275.8), (-15.0, 370.0), (-60.4, 335.8)]),
    "Platte_L": (-1, 43.0, [(-7.8, 416.8), (19.2, 293.8), (-25.8, 347.8)]),
    "Seitenplatte_R": (1, 33.0, [(-5.0, 494.0), (-5.0, 530.0), (21.0, 516.0)]),
    "Seitenplatte_L": (-1, 33.0, [(5.0, 496.0), (5.0, 522.0), (25.0, 506.0)]),
    "Gabel_J5_R": (1, 33.0, [(-21.4, 625.6), (-24.4, 592.6)]),
    "Lasche_J5": (1, 76.5, [(30.0, 604.0)]),
    "Gabel_J5_L": (-1, 33.0, [(25.0, 613.0), (-24.4, 640.6), (-21.4, 598.6)]),
}
MAG_D, MAG_GERUEST, MAG_ZAPFEN, MAG_LUFT = 6.2, 4.0, 2.0, 0.3


def magnettaschen(name, k):
    s, y, pkt = MAG_SCHALEN[name]
    for x, z in pkt:
        tbm.booleanOperation(k, zyl_y(x, z, *sorted((s * (y - MAG_GERUEST), s * (y + 1.0))), MAG_D / 2), DIFF)
