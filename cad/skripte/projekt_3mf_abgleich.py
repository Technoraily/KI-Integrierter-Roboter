"""Bambu-Projekt (.3mf) gegen die STL-Dateien abgleichen (14.12.2026).

Anlass: Bambu Studio speichert die Netze IM Projekt. Wird eine STL neu exportiert, bleibt im .3mf das alte Netz.
So druckte das Projekt «Schale_J2 Alles sortiert.3mf» die Wangen mit einer 0-mm-Wand (offene Seite), obwohl die
STL längst repariert war. Die STL-Prüfung allein reicht darum nicht: jedes .3mf, das der Nutzer bekommt, hier prüfen.

Aufruf:
    python projekt_3mf_abgleich.py <projekt.3mf> [--stl-ordner <ordner>] [--ersetzen] [--sicherung <datei>]

Ohne --ersetzen: nur Bericht (Ende mit «OK», wenn alle Teile mit Namen *.stl dem STL im Ordner entsprechen).
Mit --ersetzen: veraltete Netze durch das STL ersetzen, Lage auf dem Bett bleibt (Mitte der Box bleibt gleich).
Nur wenn das STL gleich liegt wie das alte Netz (Kantenlängen der Box gleich ± 0,5 mm); sonst «Lage anders» –
dann im Slicer neu laden und hinlegen. Vorher wird eine Sicherung geschrieben.
"""
import argparse
import os
import re
import shutil
import sys
import zipfile

import numpy as np


def stl_lesen(pfad):
    d = open(pfad, "rb").read()
    n = int.from_bytes(d[80:84], "little")
    if 84 + 50 * n != len(d):
        raise SystemExit(f"{pfad}: kein binäres STL")
    a = np.frombuffer(d[84:84 + 50 * n], dtype=np.dtype([("n", "<3f4"), ("v", "<9f4"), ("a", "<u2")]))
    P = np.round(a["v"].reshape(-1, 3).astype(float), 4)
    V, inv = np.unique(P, axis=0, return_inverse=True)
    return V, inv.ravel().reshape(-1, 3)


def netz_lesen(xml):
    V = np.array(re.findall(r'<vertex x="([^"]+)" y="([^"]+)" z="([^"]+)"', xml), float)
    T = np.array(re.findall(r'<triangle v1="(\d+)" v2="(\d+)" v3="(\d+)"', xml), int)
    return V, T


def volumen(V, T):
    c = np.cross(V[T[:, 1]] - V[T[:, 0]], V[T[:, 2]] - V[T[:, 0]])
    return float(np.einsum("ij,ij->i", V[T[:, 0]], c).sum() / 6)


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument("projekt")
    ap.add_argument("--stl-ordner")
    ap.add_argument("--ersetzen", action="store_true")
    ap.add_argument("--sicherung")
    a = ap.parse_args()
    ordner = a.stl_ordner or os.path.dirname(os.path.abspath(a.projekt))
    z = zipfile.ZipFile(a.projekt)
    dateien = {n: z.read(n) for n in z.namelist()}
    z.close()
    haupt = dateien["3D/3dmodel.model"].decode()
    einst = dateien["Metadata/model_settings.config"].decode()

    # Objekt-ID -> Name (aus model_settings) und -> Pfad + Unterobjekt (aus 3dmodel)
    namen = {m.group(1): re.search(r'key="name" value="([^"]*)"', m.group(2)).group(1)
             for m in re.finditer(r'<object id="(\d+)">(.*?)</object>', einst, re.S)}
    befunde, ersetzt = 0, []
    for oid, name in sorted(namen.items(), key=lambda x: x[1]):
        stl = os.path.join(ordner, name)
        if not name.lower().endswith(".stl") or not os.path.exists(stl):
            print(f"  {name:34s} kein STL im Ordner – nicht geprüft")
            continue
        obj = re.search(r'<object id="%s".*?</object>' % oid, haupt, re.S).group(0)
        komp = re.findall(r'p:path="([^"]+)" objectid="(\d+)"', obj)
        if not komp and "<mesh>" in obj:        # 20.12.2026: Netz direkt in 3dmodel.model (Trommel_J2.3mf)
            komp = [("3D/3dmodel.model", oid)]
        if len(komp) != 1:
            print(f"  {name:34s} {len(komp)} Teile im Objekt – von Hand prüfen")
            befunde += 1
            continue
        pfad, sub = komp[0][0].lstrip("/"), komp[0][1]
        xml = dateien[pfad].decode()
        sm = re.search(r'(<object id="%s".*?<mesh>)(.*?)(</mesh>)' % sub, xml, re.S)
        V0, T0 = netz_lesen(sm.group(2))
        V1, T1 = stl_lesen(stl)
        v0, v1 = volumen(V0, T0), volumen(V1, T1)
        b0, b1 = np.ptp(V0, 0), np.ptp(V1, 0)
        gleich = len(T0) == len(T1) and abs(v0 - v1) <= 0.002 * abs(v1) + 1
        # 16.12.2026: kleine Änderungen (Nase 0,2 mm) bleiben unter der Volumentoleranz -> auch die Punkte vergleichen
        if gleich:
            # drehungsunabhängig (im Slicer gedrehte Teile): Abstände der Punkte zum Punkt-Schwerpunkt, sortiert
            # 22.12.2026: alle Dreiecksecken statt gerundeter Einzelpunkte (Rundung ergab 2104 statt 2105 Punkte = Fehlalarm)
            def _abst(V, T):
                U = np.asarray(V)[np.asarray(T)].reshape(-1, 3)
                return np.sort(np.linalg.norm(U - U.mean(0), axis=1))
            d0, d1 = _abst(V0, T0), _abst(V1, T1)
            gleich = d0.shape == d1.shape and float(np.abs(d0 - d1).max()) <= 0.05
        if gleich:
            print(f"  {name:34s} aktuell ({len(T1)} Dreiecke, {v1 / 1000:.1f} cm³)")
            continue
        befunde += 1
        lage = bool(np.all(np.abs(b0 - b1) <= 0.5))
        print(f"  {name:34s} VERALTET: Projekt {len(T0)} Dreiecke {v0 / 1000:.1f} cm³, STL {len(T1)} Dreiecke "
              f"{v1 / 1000:.1f} cm³" + ("" if lage else f" – Lage anders (Box {b0.round(1)} statt {b1.round(1)})"))
        if a.ersetzen and lage:
            mitte0 = (V0.min(0) + V0.max(0)) / 2
            V = V1 - (V1.min(0) + V1.max(0)) / 2 + mitte0
            vx = "".join(f'     <vertex x="{x:.7g}" y="{y:.7g}" z="{w:.7g}"/>\n' for x, y, w in V)
            tx = "".join(f'     <triangle v1="{i}" v2="{j}" v3="{k}"/>\n' for i, j, k in T1)
            neu = f"\n    <vertices>\n{vx}    </vertices>\n    <triangles>\n{tx}    </triangles>\n   "
            xml = xml[:sm.start(2)] + neu + xml[sm.end(2):]
            dateien[pfad] = xml.encode()
            # Dreieckzahl in den Einstellungen nachführen
            m = re.search(r'<object id="%s">.*?</object>' % oid, einst, re.S)
            blk = re.sub(r'face_count="\d+"', f'face_count="{len(T1)}"', m.group(0))
            einst = einst[:m.start()] + blk + einst[m.end():]
            ersetzt.append(name)
    if ersetzt:
        dateien["Metadata/model_settings.config"] = einst.encode()
        sich = a.sicherung or a.projekt[:-4] + "_vorher.3mf"
        shutil.copy2(a.projekt, sich)
        tmp = a.projekt + ".tmp"
        with zipfile.ZipFile(tmp, "w", zipfile.ZIP_DEFLATED) as zo:
            for n, d in dateien.items():
                zo.writestr(n, d)
        os.replace(tmp, a.projekt)
        print(f"Ersetzt: {', '.join(ersetzt)} (Sicherung: {sich})")
        print("Projekt in Bambu Studio neu öffnen (nicht das offene Fenster speichern, sonst ist es wieder alt).")
        befunde -= len(ersetzt)
    print("OK" if befunde == 0 else f"-> {befunde} Teil(e) nicht aktuell")
    sys.exit(0 if befunde == 0 else 1)


if __name__ == "__main__":
    main()
