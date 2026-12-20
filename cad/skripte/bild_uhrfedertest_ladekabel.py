"""3D-Schrittbilder zum Schnelltest der Uhrfeder mit einem USB-Ladekabel (20.12.2026)."""
from bild_uhrfedertest import *

KABEL, KLEBE = (215, 55, 45), (245, 205, 60)
ZIEL = AUS + "kabel"


def bahn():
    return [[x, y, 2.3] for x, y in (p[:2] for p in spirale()[:-3])] + [[-1.5, 37.5, 2.3], [-0.5, 43, 2.3], [0, 75, 2.3]]


def klebe(r, w, z, l=9, br=9):
    t = quader(-l / 2, l / 2, -br / 2, br / 2, z, z + 0.8)
    c, s = math.cos(math.radians(w)), math.sin(math.radians(w))
    t = t @ np.array([[c, s, 0], [-s, c, 0], [0, 0, 1]])
    return verschieben(t, r * c, r * s)


def szene(nr):
    gp, dose = lade("Grundplatte_Kern"), lade("Dose_J3")
    h = float(dose[..., 2].max())
    P, D = (gp, PLATTE), (dose, DOSE)
    k = (rohr(bahn(), 1.8), KABEL)
    innen = (klebe(12.5, 205, 18.2, 12, 12), KLEBE)
    if nr == 1:
        rolle = [pol(12 + i * 0.09, i * 8, 2) for i in range(135)] + [[60, -24, 2]]
        stecker = quader(58, 74, -29, -19, 0, 6)
        teile = [(verschieben(gp, -75, 0, 4), PLATTE), (verschieben(wenden(dose, h), 45, 45), DOSE),
                 (verschieben(rohr(rolle, 1.8), 40, -55), KABEL), (verschieben(stecker, 40, -55), (200, 205, 212)),
                 (ring(14, 8, 0, 9) + np.array([105, 50, 0]), KLEBE)]
        teile += [(verschieben(t, -20, 75), c) for t, c in lager(0)]
        return rendern(teile, -90, 52, [((-75, -40, 4), (40, 700), "Grundplatte"), ((45, 45, h), (790, 110), "Dose J3"),
                                        ((-20, 75, 7), (200, 130), "Kugellager 608"),
                                        ((106, -79, 3), (820, 730), "1 Ladekabel"),
                                        ((105, 50, 9), (990, 280), "Klebe-\nband")],
                       "1  Das brauchst du")
    if nr == 2:
        teile = [(wenden(dose, h), DOSE)] + lager(42)
        teile += [(pfeil3([[16, 0, 52], [16, 0, 22]]), PFEIL), (pfeil3([[-16, 0, 52], [-16, 0, 22]]), PFEIL)]
        return rendern(teile, -90, 38, [((-9, 0, 49), (80, 220), "Kugellager"),
                                        ((0, -40, 26), (820, 700), "Dose UMGEDREHT")],
                       "2  Lager in die Dose drücken")
    ende = (rohr([pol(11, 205, 19.5), pol(17, 207, 19.5), pol(17, 207, 2.3), pol(24, 225, 2.3), pol(34, 215, 2.3),
                  pol(48, 205, 2.3), pol(100, 195, 2.3)], 1.8), KABEL)
    if nr == 3:
        teile = [P, ende, innen]
        return rendern(teile, -115, 45, [((*pol(12, 205)[:2], 19), (840, 190), "Klebeband hält\ndas Ende am Kern"),
                                         ((*pol(75, 200)[:2], 3), (60, 660), "Rest vom Kabel")],
                       "3  Kabelende am Kern festkleben")
    lang = (rohr(bahn() + [[20, 98, 2.3], [70, 100, 2.3]], 1.8), KABEL)
    marke = (rohr([[0, 39, 2.3], [0, 45, 2.3]], 3.2), KLEBE)
    if nr == 4:
        teile = [P, lang, marke, innen]
        return rendern(teile, -90, 62, [((0, 42, 3), (40, 150), "Markierung:\n59 cm ab dem Kern\n(am Kabel gemessen)"),
                                        ((60, 100, 3), (930, 90), "Rest hängt\nheraus"),
                                        ((*pol(29, 335)[:2], 3), (900, 640), "locker wickeln,\n2 bis 3 Runden")],
                       "4  Kabel locker um den Kern wickeln")
    if nr == 5:
        teile = [P, k, marke, innen, (verschieben(dose, z=48), DOSE)] + lager(48 + 19)
        teile += [(pfeil3([[-55, 0, 62], [-55, 0, 24]]), PFEIL), (pfeil3([[55, 0, 62], [55, 0, 24]]), PFEIL)]
        return rendern(teile, 32, 28, [((0, 41, 48), (60, 130), "Schlitz genau\nüber die Markierung"),
                                       ((0, 0, 24), (900, 700), "Zapfen geht\nins Lager")],
                       "5  Dose daraufsetzen")
    fertig = [P, k, D, innen] + lager(19)
    fest = (quader(-10, 5, 39.5, 47, 4.2, 6), KLEBE)
    if nr == 6:
        return rendern(fertig + [fest], 68, 40, [((-6, 45, 6), (880, 200), "Kabel an der Dose\nfestkleben"),
                                                 ((0, 68, 3), (60, 640), "Rest")],
                       "6  Kabel aussen festkleben")
    bogen = [pol(58, w, 34) for w in range(-75, 40, 5)]
    teile = fertig + [fest, (pfeil3(bogen), PFEIL), (pfeil3(bogen[::-1]), PFEIL)]
    return rendern(teile, -55, 55, [((42, 0, 27), (900, 690), "Zeiger"),
                                    ((*pol(48, 0)[:2], 0), (880, 150), "langer Strich\njeder Strich = 30°")],
                   "7  Drehen und Striche zählen",
                   "Links bis zum Stopp, dann rechts bis zum Stopp. Nicht zwingen!\n"
                   "Gut: mindestens 9 Striche (das sind 270°).")


if __name__ == "__main__":
    bilder = [szene(i) for i in range(1, 8)]
    for i, b in enumerate(bilder, 1):
        b.save(ZIEL + "%d.png" % i)
    g = Image.new("RGB", (1200, 1800), "white")
    for i, b in enumerate(bilder):
        g.paste(b.resize((600, 450)), (i % 2 * 600, i // 2 * 450))
    g.save(AUS + "ladekabel_alle.png")
