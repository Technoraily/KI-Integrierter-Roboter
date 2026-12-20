"""3D-Schrittbilder zum Testteil Uhrfeder (20.12.2026) aus den echten STL. Ausgabe docs/bilder/uhrfedertest/."""
import math
import os
import struct
import sys
from multiprocessing import Pool

import numpy as np
from PIL import Image, ImageDraw, ImageFont

STL = "cad/export/stl/Testteil_Uhrfeder/"
AUS = "docs/bilder/uhrfedertest/"
W, H, SS = 1200, 900, 2
PLATTE, DOSE, LAGER, BAND, BINDER, PFEIL, WAAGE = ((178, 182, 188), (120, 160, 225), (240, 170, 30), (215, 55, 45),
                                                   (35, 35, 35), (30, 160, 80), (245, 205, 60))


def lade(name):
    raw = open(STL + name + ".stl", "rb").read()
    n = struct.unpack("<I", raw[80:84])[0]
    a = np.frombuffer(raw, np.dtype([("n", "<3f4"), ("v", "<9f4"), ("a", "<u2")]), n, 84)
    t = a["v"].reshape(n, 3, 3).astype(float).copy()
    t[..., 0] -= 400
    return t


def quad(a, b, c, e):
    return [[a, b, c], [a, c, e]]


def pol(r, w, z=0.0):
    return [r * math.cos(math.radians(w)), r * math.sin(math.radians(w)), z]


def wand(pts, z0, z1, dick):
    """Flachband: senkrechte Wand entlang eines Linienzugs (x, y)."""
    p = np.array([q[:2] for q in pts], float)
    tang = np.gradient(p, axis=0)
    tang /= np.linalg.norm(tang, axis=1)[:, None]
    nor = np.stack([-tang[:, 1], tang[:, 0]], 1) * dick / 2
    a, b = p + nor, p - nor
    v = lambda q, z: [q[0], q[1], z]
    t = []
    for i in range(len(p) - 1):
        t += quad(v(a[i], z0), v(a[i + 1], z0), v(a[i + 1], z1), v(a[i], z1))
        t += quad(v(b[i], z0), v(b[i + 1], z0), v(b[i + 1], z1), v(b[i], z1))
        t += quad(v(a[i], z1), v(a[i + 1], z1), v(b[i + 1], z1), v(b[i], z1))
        t += quad(v(a[i], z0), v(a[i + 1], z0), v(b[i + 1], z0), v(b[i], z0))
    for i in (0, -1):
        t += quad(v(a[i], z0), v(b[i], z0), v(b[i], z1), v(a[i], z1))
    return np.array(t, float)


def rohr(pts, r):
    """Rundstab entlang eines 3D-Linienzugs (Kabelbinder, Schnur, Pfeile)."""
    p = [np.array(q, float) for q in pts]
    t = []
    for a, b in zip(p, p[1:]):
        d = b - a
        d /= np.linalg.norm(d)
        u = np.cross(d, [0, 0, 1] if abs(d[2]) < 0.9 else [1, 0, 0])
        u /= np.linalg.norm(u)
        v = np.cross(d, u)
        k = [r * (math.cos(j * math.pi / 5) * u + math.sin(j * math.pi / 5) * v) for j in range(11)]
        for j in range(10):
            t += quad(a + k[j], b + k[j], b + k[j + 1], a + k[j + 1])
    return np.array(t, float)


def pfeil3(pts, r=1.3):
    p = [np.array(q, float) for q in pts]
    a, b = p[-2], p[-1]
    d = (b - a) / np.linalg.norm(b - a)
    u = np.cross(d, [0, 0, 1] if abs(d[2]) < 0.9 else [1, 0, 0])
    u /= np.linalg.norm(u)
    v = np.cross(d, u)
    basis = b - d * 8
    k = [basis + 4 * (math.cos(j * math.pi / 8) * u + math.sin(j * math.pi / 8) * v) for j in range(17)]
    kopf = [[k[j], k[j + 1], b] for j in range(16)]
    return np.concatenate([rohr(p[:-1] + [basis], r), np.array(kopf)])


def ring(ra, ri, z0, z1, n=64):
    t = []
    for i in range(n):
        a, b = 360 * i / n, 360 * (i + 1) / n
        for z in (z0, z1):
            t += quad(pol(ri, a, z), pol(ra, a, z), pol(ra, b, z), pol(ri, b, z))
        for r in (ra, ri):
            t += quad(pol(r, a, z0), pol(r, b, z0), pol(r, b, z1), pol(r, a, z1))
    return np.array(t, float)


def lager(z):
    return [(ring(11, 8.6, z, z + 7), (200, 205, 212)), (ring(8.6, 6, z + 1, z + 6), LAGER),
            (ring(6, 4, z, z + 7), (200, 205, 212))]


def quader(x0, x1, y0, y1, z0, z1):
    p = [[x, y, z] for x in (x0, x1) for y in (y0, y1) for z in (z0, z1)]
    f = [(0, 1, 3, 2), (4, 5, 7, 6), (0, 1, 5, 4), (2, 3, 7, 6), (0, 2, 6, 4), (1, 3, 7, 5)]
    return np.array(sum((quad(*[p[i] for i in q]) for q in f), []), float)


def verschieben(t, x=0.0, y=0.0, z=0.0):
    return t + np.array([x, y, z])


def wenden(t, h):
    """um die x-Achse umdrehen; Höhe h wird zum Boden."""
    u = t.copy()
    u[..., 1] *= -1
    u[..., 2] = h - u[..., 2]
    return u


# Band: inneres Ende in der Tasche (205°), 2 1/2 Windungen, Austritt bei 90°
def spirale():
    pts = [pol(11, 205), pol(15, 207)]
    for i in range(1, 241):
        t = i / 240.0
        pts.append(pol(17.5 + t * 17.5, 205 + t * (2 * 360 + 245)))
    return pts + [[-1.5, 37.5], [-0.5, 43], [0, 62]]


BAND_M = wand(spirale(), 1.0, 17.0, 3.0)
INNEN_OBEN = wand([pol(11.5, 205), pol(15.5, 205)], -3.5, 17.0, 3.0)
BUENDEL = rohr([pol(13, 205, 2), pol(13, 205, -3), pol(20, 205, -3.5), pol(78, 205, -3.5)], 2.4)


def binder_platte():
    u, n = np.array(pol(1, 205)), np.array(pol(1, 295))
    p = lambda t, z: u * 30 + n * t + [0, 0, z]
    return rohr([p(-7, 1), p(7, 1), p(7, -7.5), p(-7, -7.5), p(-7, 1)], 1.1)


def binder_oese():
    pts = [[-10, 41.0, 29], [-10, 41.0, -1], [-10, 46, 9], [4, 46, 9], [4, 42, 9], [-7, 41, 29], [-10, 41.0, 29]]
    return rohr(pts, 1.0)


def rendern(teile, az, el, marken=(), titel="", hinweis="", rand=(150, 130)):
    """teile: [(Dreiecke, Farbe)]; marken: [(3D-Punkt, (x, y) Textlage, Text)]."""
    a, e = math.radians(az), math.radians(el)
    vor = np.array([math.cos(e) * math.cos(a), math.cos(e) * math.sin(a), math.sin(e)])   # zum Betrachter
    re = np.array([-math.sin(a), math.cos(a), 0.0])
    ob = np.cross(vor, re)
    M = np.stack([re, ob, vor])
    proj = [(t @ M.T, c) for t, c in teile]
    alle = np.concatenate([p.reshape(-1, 3) for p, _ in proj])
    lo, hi = alle.min(0), alle.max(0)
    bw, bh = W * SS, H * SS
    s = min((W - 2 * rand[0] - 120) * SS / (hi[0] - lo[0]), (H - 2 * rand[1]) * SS / (hi[1] - lo[1]))
    mx, my = (lo[0] + hi[0]) / 2, (lo[1] + hi[1]) / 2
    xy = lambda p: (bw / 2 + (p[..., 0] - mx) * s, bh / 2 + 25 * SS - (p[..., 1] - my) * s)
    img = np.full((bh, bw, 3), 255, np.uint8)
    zb = np.full((bh, bw), -1e18)
    idn = np.zeros((bh, bw), np.int32)
    licht = np.array([0.35, 0.55, 0.76])
    nr = 0
    for p, farbe in proj:
        nr += 1
        px, py = xy(p)
        nrm = np.cross(p[:, 1] - p[:, 0], p[:, 2] - p[:, 0])
        ln = np.linalg.norm(nrm, axis=1)
        for i in range(len(p)):
            if ln[i] < 1e-9:
                continue
            x, y, z = px[i], py[i], p[i, :, 2]
            x0, x1 = max(int(x.min()), 0), min(int(x.max()) + 2, bw)
            y0, y1 = max(int(y.min()), 0), min(int(y.max()) + 2, bh)
            det = (y[1] - y[2]) * (x[0] - x[2]) + (x[2] - x[1]) * (y[0] - y[2])
            if x1 <= x0 or y1 <= y0 or abs(det) < 1e-9:
                continue
            gx, gy = np.meshgrid(np.arange(x0, x1) + 0.5, np.arange(y0, y1) + 0.5)
            l0 = ((y[1] - y[2]) * (gx - x[2]) + (x[2] - x[1]) * (gy - y[2])) / det
            l1 = ((y[2] - y[0]) * (gx - x[2]) + (x[0] - x[2]) * (gy - y[2])) / det
            l2 = 1 - l0 - l1
            tief = l0 * z[0] + l1 * z[1] + l2 * z[2]
            m = (l0 >= -1e-6) & (l1 >= -1e-6) & (l2 >= -1e-6) & (tief > zb[y0:y1, x0:x1])
            if not m.any():
                continue
            n = nrm[i] / ln[i]
            if n[2] < 0:
                n = -n
            hell = 0.42 + 0.62 * max(float(n @ licht), 0)
            zb[y0:y1, x0:x1][m] = tief[m]
            idn[y0:y1, x0:x1][m] = nr
            img[y0:y1, x0:x1][m] = np.clip(np.array(farbe) * hell, 0, 255)
    # Umrisse: Teilegrenzen und Tiefensprünge
    z0 = np.where(zb < -1e17, -1e4, zb)
    kante = np.zeros_like(idn, bool)
    for ax in (0, 1):
        kante |= (idn != np.roll(idn, 1, ax))
        kante |= np.abs(z0 - (np.roll(z0, 1, ax) + np.roll(z0, -1, ax)) / 2) > 1.2
    img[kante] = (45, 45, 50)
    bild = Image.fromarray(img).resize((W, H), Image.LANCZOS)
    d = ImageDraw.Draw(bild)
    fett = lambda g: ImageFont.truetype("arialbd.ttf", g)
    for punkt, (tx, ty), text in marken:
        px, py = xy(np.array(punkt, float) @ M.T)
        px, py = float(px) / SS, float(py) / SS
        box = d.multiline_textbbox((tx, ty), text, font=fett(28), spacing=6)
        ax = min(max(px, box[0]), box[2])
        ay = min(max(py, box[1]), box[3])
        d.line([(ax, ay), (px, py)], fill=(20, 20, 20), width=3)
        d.ellipse([px - 7, py - 7, px + 7, py + 7], fill=(20, 20, 20))
        d.rounded_rectangle([box[0] - 10, box[1] - 8, box[2] + 10, box[3] + 8], 8, fill="white", outline=(20, 20, 20), width=2)
        d.multiline_text((tx, ty), text, font=fett(28), fill=(20, 20, 20), spacing=6)
    d.text((30, 22), titel, font=fett(40), fill=(20, 20, 20))
    d.multiline_text((30, H - 92), hinweis, font=ImageFont.truetype("arial.ttf", 28), fill=(40, 40, 40), spacing=8)
    return bild


def szene(nr):
    gp, dose = lade("Grundplatte_Kern"), lade("Dose_J2")
    h = float(dose[..., 2].max())
    P, D = (gp, PLATTE), (dose, DOSE)
    if nr == 1:
        rolle = wand([pol(8 + i * 0.045, i * 6) for i in range(150)] + [[45, -15], [75, -15]], 0, 16, 3)
        teile = [(verschieben(gp, -75, 0, 4), PLATTE), (verschieben(wenden(dose, h), 45, 45), DOSE),
                 (verschieben(rolle, 45, -50), BAND),
                 (rohr([[95, 20, 1], [95, 90, 1]], 1.3), BINDER), (rohr([[105, 20, 1], [105, 90, 1]], 1.3), BINDER)]
        teile += [(verschieben(t, -20, 75), c) for t, c in lager(0)]
        return rendern(teile, -90, 52, [((-75, -40, 4), (40, 700), "Grundplatte"), ((45, 45, h), (760, 110), "Dose"),
                                        ((-20, 75, 7), (200, 130), "Kugellager 608"),
                                        ((105, -65, 14), (850, 730), "Deine Kabel\n(NICHT drucken)"),
                                        ((100, 80, 1), (990, 250), "2 Kabel-\nbinder")],
                       "1  Das brauchst du")
    if nr == 2:
        teile = [(wenden(dose, h), DOSE)] + lager(42)
        teile.append((pfeil3([[0, 0, 70], [0, 0, 52]]), PFEIL))
        teile.pop()
        teile += [(pfeil3([[16, 0, 52], [16, 0, 22]]), PFEIL), (pfeil3([[-16, 0, 52], [-16, 0, 22]]), PFEIL)]
        return rendern(teile, -90, 38, [((-9, 0, 49), (80, 220), "Kugellager"),
                                        ((0, -37, 26), (820, 700), "Dose UMGEDREHT\n(Öffnung nach oben)")],
                       "2  Lager in die Dose drücken", "Mit dem Daumen gerade hineindrücken, bis es anliegt.")
    if nr == 3:
        stueck = wand([pol(11.5, 205), pol(17, 205), pol(34, 205), pol(62, 205)], 1.0, 17.0, 3.0)
        teile = [P, (verschieben(stueck, z=30), BAND), (pfeil3([pol(30, 190, 45), pol(30, 190, 20)]), PFEIL)]
        return rendern(teile, -135, 40, [((*pol(12, 232)[:2], 18), (840, 190), "Kerbe im Kern"),
                                         ((*pol(55, 205)[:2], 47), (60, 640), "Ende vom Band")],
                       "3  Band-Ende in die Kerbe legen",
                       "Das Ende von oben in die Kerbe stecken. Die Drähte gehen durch das Loch nach unten.")
    if nr == 4:
        teile = [P, (INNEN_OBEN, BAND), (BUENDEL, BAND), (binder_platte(), BINDER)]
        return rendern(teile, -125, -38, [((*pol(72, 205)[:2], -4), (60, 190), "Drähte liegen\nin der Rille"),
                                          ((*pol(30, 205)[:2], -8), (820, 700), "Kabelbinder durch\ndie 2 Schlitze")],
                       "4  Von UNTEN festbinden", "Ansicht von unten. Den Knopf vom Kabelbinder auch unten lassen.")
    if nr == 5:
        teile = [P, (BAND_M, BAND), (BUENDEL, BAND)]
        return rendern(teile, -90, 58, [((0, 60, 17), (770, 110), "Ende nach hinten\nheraushängen lassen"),
                                        ((*pol(27, 340)[:2], 17), (900, 640), "locker wickeln,\nnicht stramm")],
                       "5  Band locker um den Kern wickeln", "Etwa 2 1/2 Runden. Zwischen den Runden bleibt Luft.")
    if nr == 6:
        teile = [P, (BAND_M, BAND), (verschieben(dose, z=48), DOSE)] + lager(48 + 19)
        teile += [(pfeil3([[-55, 0, 62], [-55, 0, 24]]), PFEIL), (pfeil3([[55, 0, 62], [55, 0, 24]]), PFEIL)]
        return rendern(teile, 32, 26, [((0, 39, 48), (60, 130), "Schlitz genau\nüber das Band"),
                                        ((0, 0, 24), (900, 700), "Zapfen geht\nins Lager")],
                       "6  Dose von oben daraufsetzen")
    fertig = [P, (BAND_M, BAND), D, (binder_oese(), BINDER)] + lager(19)
    if nr == 7:
        return rendern(fertig, 68, 34, [((-10, 41, 29), (880, 180), "Kabelbinder durch\ndie Öse und um\ndas Band"),
                                        ((0, 58, 17), (60, 640), "Ende vom Band")],
                       "7  Aussen auch festbinden")
    bogen = [pol(58, w, 34) for w in range(-75, 40, 5)]
    if nr == 8:
        teile = fertig + [(pfeil3(bogen), PFEIL), (pfeil3(bogen[::-1]), PFEIL)]
        return rendern(teile, -55, 52, [((42, 0, 27), (900, 690), "Zeiger\n(dünne Rippe)"),
                                        ((*pol(48, 0)[:2], 0), (880, 150), "langer Strich = 0°\njeder Strich = 30°")],
                       "8  Drehen: wie weit geht es?",
                       "Nach links bis es stoppt, dann nach rechts bis es stoppt. Striche zählen. Nicht zwingen!")
    schnur = rohr([[42, 0, 24], [46, 4, 24], [46, 75, 24]], 0.8)
    waage = quader(36, 56, 90, 135, 16, 32)
    haken = rohr([[46, 90, 24], [46, 80, 24], [46, 75, 24]], 1.6)
    teile = fertig + [(schnur, BINDER), (haken, BINDER), (waage, WAAGE), (pfeil3([[46, 138, 24], [46, 170, 24]], 2), PFEIL)]
    return rendern(teile, -30, 55, [((46, 112, 32), (870, 140), "Kofferwaage"),
                                    ((44, 2, 24), (840, 690), "Schnur am Zeiger")],
                   "9  Ziehen: wie schwer dreht es?", "Langsam ziehen und auf der Waage ablesen. Unter 500 g ist gut.")


def eins(nr):
    szene(nr).save(AUS + "schritt%d.png" % nr)
    return nr


if __name__ == "__main__":
    os.makedirs(AUS, exist_ok=True)
    wahl = [int(a) for a in sys.argv[1:]] or list(range(1, 10))
    with Pool(min(len(wahl), 6)) as p:
        print(p.map(eins, wahl))
