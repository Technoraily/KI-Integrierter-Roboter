"""Zentrale Parameter des Arms. Namen und Werte entsprechen docs/parameter.md.

Längen in Metern, Massen in Kilogramm, Winkel in Grad, Momente in Nm.
"""

from dataclasses import dataclass

# Geometrie
H_SCHULTER = 0.200  # Tischfläche -> Achse J2 (Entscheid 26.11.2026, vorher 0,170)
L_OBERARM = 0.200  # Achse J2 -> Achse J3
L_UNTERARM = 0.255  # Achse J3 -> Handgelenkmitte (Entscheid Nutzer 22.12.2026, vorher 0,240)
L_HAND = 0.072  # Handgelenkmitte -> Flanschfläche; davor 16,4 mm Wechsler bis zur Vorderseite der Werkzeugplatte (Hand 22.12.2026, vorher 0,060)

# Gelenkbereiche (min, max) in Grad; Nullstellung = Arm senkrecht nach oben
GELENKBEREICH = (
    (-170.0, 170.0),  # J1
    (-50.0, 90.0),  # J2, Entscheid 06.12.2026 wegen Schulter V6 (vorher ±90)
    (-105.0, 135.0),  # J3, Entscheid Nutzer 22.12.2026 (vorher -110: Schale am Unterarm oben geschlossen)
    (-180.0, 180.0),  # J4
    (-85.0, 110.0),  # J5, plus = nach unten; oben Anschlag wegen Motor J6 (Entscheid Nutzer 22.12.2026)
    (-175.0, 175.0),  # J6 (Gutachten Hand J6, 22.12.2026)
)


@dataclass(frozen=True)
class Antrieb:
    name: str
    untersetzung: float
    motormoment: float  # nutzbares Moment bei Betriebsdrehzahl, nicht Haltemoment
    wirkungsgrad: float
    motordrehzahl: float = 400.0  # U/min, bis hier gilt motormoment etwa

    @property
    def abtriebsmoment(self) -> float:
        return self.motormoment * self.untersetzung * self.wirkungsgrad

    @property
    def gelenkgeschwindigkeit(self) -> float:
        """Grad pro Sekunde bei motordrehzahl."""
        return self.motordrehzahl * 6.0 / self.untersetzung


# Motormomente sind Annahmen (ca. 70 % des Haltemoments), bis sie am
# Prüfstand gemessen sind. J1, J3, J4: vorhandene 17CS04A-170E (40 mm);
# J2: NEMA 17 60 mm; J5: NEMA 17 34 mm; J6: NEMA 14.
ANTRIEBE = (
    Antrieb("J1", 20, 0.28, 0.85),
    Antrieb("J2", 72, 0.45, 0.65),  # drei Riemenstufen 3,6 x 4 x 5
    Antrieb("J3", 72, 0.28, 0.65),  # 09.12.2026: 72:1 mit den Teilen von J2 (3,6 x 5 x 4), vorher 70:1
    Antrieb("J4", 14.4, 0.28, 0.85),  # 22.12.2026: 3,6 x 4 (GT2 20:72, 3M 16:64), vorher 20
    Antrieb("J5", 18.75, 0.18, 0.85),  # 22.12.2026: 5 x 3,75 (GT2 16:80, 3M 16:60)
    Antrieb("J6", 5, 0.098, 0.92),
)


@dataclass(frozen=True)
class Masse:
    name: str
    glied: int  # 1..6: bewegt sich mit dem Glied hinter Gelenk <glied>
    ort: tuple[float, float, float]  # im Koordinatensystem dieses Glieds
    kg: float


# Massenmodell (Schätzung vor dem CAD; wird mit Fusion-Massen nachgeführt).
# Ursprung Glied 2 = Schulterachse, Glied 3/4 = Ellbogenachse,
# Glied 5 = Handgelenkmitte, Glied 6 = Flanschfläche. z zeigt zum Werkzeug.
MASSEN = (
    Masse("Oberarm Struktur", 2, (0, 0, 0.100), 0.30),
    # 09.12.2026 Oberarm J3 (oberarm_j3_bauraum.py): Motor hinten im Oberarm, Welle Z3 und Doppelrad
    Masse("Motor J3 (Oberarm hinten)", 2, (-0.060, 0, 0.101), 0.30),
    Masse("Welle Z3, Z80, Z18, Lager", 2, (-0.014, 0, 0.120), 0.12),
    Masse("Doppelrad J3 + Riemen", 2, (0, 0, 0.200), 0.08),
    # 22.12.2026: Unterarm aus den echten Teilen (STL-Volumen, 3 Wände, 15 % Gyroid) und Kaufteilen gerechnet.
    # Die frühere Position «Ellbogen Scheibe + Lager» (0,20) steckt jetzt im Fuss J3.
    Masse("Fuss J3 (Z72, Gelenkscheibe, Lager)", 3, (0, 0, 0.010), 0.231),
    Masse("Seitenplatten Unterarm", 3, (0, 0, 0.089), 0.043),
    Masse("Motor J4", 3, (0, 0, 0.100), 0.30),
    Masse("Gehäuse J4", 3, (0, 0, 0.146), 0.111),
    Masse("Stufe J4 (Doppelrad, Lager, Stange, Schrauben)", 3, (0, 0, 0.146), 0.147),
    Masse("Rad und Zapfen J4", 4, (0, 0, 0.155), 0.042),
    Masse("Gabeln J5", 4, (0, 0, 0.208), 0.072),
    Masse("Motor J5", 4, (0, 0, 0.2023), 0.22),
    Masse("Stufe J5 (Doppelrad, Lasche, Lager, Stange)", 4, (0, 0, 0.225), 0.098),
    Masse("Rad J5, Zapfen, Lager", 5, (0, 0, 0.000), 0.078),
    Masse("Hand Druckteile", 5, (0, 0, 0.030), 0.075),  # Hand J6, 22.12.2026, geschätzt aus CAD-Volumen bei 15 % Füllung
    Masse("Motor J6 (NEMA 14, 26 mm)", 5, (0, 0, 0.035), 0.135),
    Masse("Stufe J6 (Rad, Lager, Ritzel, Schrauben)", 5, (0, 0, 0.057), 0.060),
    Masse("Kopf mit Riegel-Servo", 6, (0, 0, 0.001), 0.088),
    Masse("Werkzeugplatte", 6, (0, 0, 0.013), 0.036),
    Masse("Kamera mit Halter", 6, (0, 0, 0.010), 0.018),
    Masse("Greifer", 6, (0, 0, 0.040), 0.15),
    # 22.12.2026: Schalen aus dem CAD-Volumen (schalen_arm.py, inkl. Magnete), Kabel geschätzt
    Masse("Schalen Oberarm", 2, (0, 0, 0.158), 0.166),
    Masse("Kabel Oberarm", 2, (0, 0, 0.100), 0.060),
    Masse("Schalen Unterarm", 3, (0, 0, 0.135), 0.105),
    Masse("Kabel Unterarm", 3, (0, 0, 0.120), 0.050),
    Masse("Schalen Handgabel", 4, (0, 0, 0.232), 0.095),
    Masse("Kabel Hand", 5, (0, 0, 0.030), 0.015),
)

# Schwerpunkt der Nutzlast im Flansch-Koordinatensystem (30 mm seitlich versetzt,
# damit auch J4 und J6 belastet werden)
ORT_NUTZLAST = (0.030, 0.0, 0.080)
