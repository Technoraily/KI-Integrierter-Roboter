"""Erzeugt die Bauanleitung der Basis mit J1 als eine PDF-Datei.

Aufruf:  python docs/bauanleitung/quellen/basis_j1/pdf_erzeugen.py
Ergebnis: docs/bauanleitung/Bauanleitung_Basis_J1.pdf
Bilder: bilder/*.png, erzeugt in Fusion mit cad/skripte/anleitung_basis_bilder.py (grau = schon verbaut, orange = neu).
Text, Reihenfolge, Mengen: docs/basis-j1.md (Abschnitt «Montage», mit montage_basis.py geprüft),
docs/stuecklisten/basis-j1.md, cad/export/stl/Basis_J1/Druckeinstellungen.md.
Braucht: pip install reportlab pillow
"""

from pathlib import Path

from PIL import Image as PILImage
from reportlab import rl_config
from reportlab.lib import colors
from reportlab.lib.enums import TA_CENTER
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.platypus import (Image, KeepTogether, ListFlowable, ListItem, PageBreak, Paragraph,
                                SimpleDocTemplate, Spacer, Table, TableStyle)

rl_config.useA85 = 0   # Bilder binär statt als ASCII-Text einbetten (kleiner, schneller)
HIER = Path(__file__).parent
BILDER = HIER / "bilder"
ZIEL = HIER.parents[1] / "Bauanleitung_Basis_J1.pdf"
STAND = "30.11.2026"

pdfmetrics.registerFont(TTFont("Arial", "arial.ttf"))
pdfmetrics.registerFont(TTFont("Arial-Bold", "arialbd.ttf"))
pdfmetrics.registerFont(TTFont("Arial-Italic", "ariali.ttf"))
pdfmetrics.registerFont(TTFont("Arial-BoldItalic", "arialbi.ttf"))
pdfmetrics.registerFontFamily("Arial", normal="Arial", bold="Arial-Bold", italic="Arial-Italic",
                              boldItalic="Arial-BoldItalic")

BLAU = colors.HexColor("#2a5d8f")
GRAU = colors.HexColor("#e8ecf1")
WARN = colors.HexColor("#fff1e0")
ORANGE = colors.HexColor("#ff7000")

TEXT = ParagraphStyle("Text", fontName="Arial", fontSize=10.5, leading=14.5, spaceAfter=5)
KLEIN = ParagraphStyle("Klein", parent=TEXT, fontSize=9, leading=12, textColor=colors.HexColor("#555555"))
TITEL = ParagraphStyle("Titel", parent=TEXT, fontName="Arial-Bold", fontSize=24, leading=29,
                       textColor=BLAU, spaceAfter=6)
UNTERTITEL = ParagraphStyle("Untertitel", parent=TEXT, fontSize=13, leading=17, spaceAfter=14)
H1 = ParagraphStyle("H1", parent=TEXT, fontName="Arial-Bold", fontSize=15, leading=19, textColor=BLAU,
                    spaceBefore=4, spaceAfter=6)
ZELLE = ParagraphStyle("Zelle", parent=TEXT, fontSize=9.5, leading=12.5, spaceAfter=0)
ZELLE_FETT = ParagraphStyle("ZelleFett", parent=ZELLE, fontName="Arial-Bold")
BILDTEXT = ParagraphStyle("Bildtext", parent=KLEIN, alignment=TA_CENTER, spaceAfter=6)
BREITE = A4[0] - 40 * mm


JPG = HIER / "jpg"   # Zwischenablage (nicht im Repo): Fusion-PNGs sind RGBA, als PNG mit Maske macht das
JPG.mkdir(exist_ok=True)  # Acrobat extrem träge -> vorher in RGB-JPEG (weisser Grund, 1400 px) umwandeln


def als_jpeg(datei):
    ziel = JPG / (Path(datei).stem + ".jpg")
    im = PILImage.open(datei)
    if im.mode in ("RGBA", "LA", "P"):
        im = im.convert("RGBA")
        grund = PILImage.new("RGB", im.size, (255, 255, 255))
        grund.paste(im, mask=im.split()[3])
        im = grund
    else:
        im = im.convert("RGB")
    if im.width > 1400:
        im = im.resize((1400, round(im.height * 1400 / im.width)), PILImage.LANCZOS)
    im.save(ziel, "JPEG", quality=85, optimize=True)
    return ziel


def bild(datei, max_hoehe=100 * mm, text=None):
    datei = als_jpeg(datei)
    w, h = PILImage.open(datei).size
    b = BREITE
    hoehe = b * h / w
    if hoehe > max_hoehe:
        hoehe, b = max_hoehe, max_hoehe * w / h
    teile = [Image(str(datei), width=b, height=hoehe)]
    if text:
        teile.append(Paragraph(text, BILDTEXT))
    return KeepTogether(teile)


def tabelle(zeilen, spalten):
    daten = [[Paragraph(z, ZELLE_FETT if i == 0 else ZELLE) for z in zeile] for i, zeile in enumerate(zeilen)]
    t = Table(daten, colWidths=[BREITE * s for s in spalten], repeatRows=1)
    t.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, 0), GRAU),
        ("GRID", (0, 0), (-1, -1), 0.5, colors.HexColor("#b8c0cc")),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("TOPPADDING", (0, 0), (-1, -1), 4), ("BOTTOMPADDING", (0, 0), (-1, -1), 4),
    ]))
    return t


def kasten(text, farbe=WARN, rand="#e0a050"):
    t = Table([[Paragraph(text, TEXT)]], colWidths=[BREITE])
    t.setStyle(TableStyle([("BACKGROUND", (0, 0), (-1, -1), farbe),
                           ("BOX", (0, 0), (-1, -1), 0.8, colors.HexColor(rand)),
                           ("LEFTPADDING", (0, 0), (-1, -1), 8), ("RIGHTPADDING", (0, 0), (-1, -1), 8),
                           ("TOPPADDING", (0, 0), (-1, -1), 6), ("BOTTOMPADDING", (0, 0), (-1, -1), 2)]))
    return t


def brauchst(text):
    return kasten("<b>Du brauchst:</b> " + text, GRAU, "#b8c0cc")


def liste(punkte):
    return ListFlowable([ListItem(Paragraph(p, TEXT), leftIndent=14) for p in punkte],
                        bulletType="1", bulletFontName="Arial", bulletFontSize=10, leftIndent=14, start=1)


def fusszeile(canvas, doc):
    canvas.saveState()
    canvas.setFont("Arial", 8.5)
    canvas.setFillColor(colors.HexColor("#777777"))
    canvas.drawString(20 * mm, 12 * mm, f"Bauanleitung Basis J1 – Stand {STAND}")
    canvas.drawRightString(A4[0] - 20 * mm, 12 * mm, f"Seite {doc.page}")
    canvas.restoreState()


def schritt(nr, titel, datei, bildtext, du_brauchst, punkte, warnung=None):
    teile = [Paragraph(f"Schritt {nr}: {titel}", H1),
             bild(BILDER / datei, text=bildtext),
             brauchst(du_brauchst), Spacer(1, 5),
             liste(punkte)]
    if warnung:
        teile += [Spacer(1, 3), kasten("<b>Achtung:</b> " + warnung)]
    return [KeepTogether(teile), PageBreak()]


s = []

# ---------------------------------------------------------------- Titel
s += [Paragraph("Bauanleitung Basis J1", TITEL),
      Paragraph("Drehgelenk J1 des Roboterarms: Grundplatte, zwei Dünnringlager, Riemenantrieb 20:1, "
                "Endschalter und Schalen", UNTERTITEL),
      bild(BILDER / "00_alles.png", max_hoehe=95 * mm, text="So sieht die fertige Basis aus. Oben auf den Teller "
           "kommt später die Säule mit der Schulter (4 × M5, Lochbild siehe Schritt 1)."),
      Paragraph("<b>So liest du die Bilder:</b> Grau ist schon eingebaut, "
                "<font color='#ff7000'><b>orange</b></font> ist das, was in diesem Schritt neu dazukommt. "
                "Riemen sind schwarz. Wo etwas im Weg wäre, ist es durchsichtig gezeichnet. "
                "Vorne ist +x (Endschalter), hinten der Motorkasten.", TEXT),
      kasten("<b>Reihenfolge einhalten.</b> Die beiden Riemen sind geschlossen (ohne Ende). Sie lassen sich nur "
             "einlegen, solange die Teile darüber noch nicht montiert sind. Wer einen Schritt überspringt, muss "
             "wieder auseinanderbauen. Die Reihenfolge ist im CAD mit der Montageprüfung "
             "(<b>montage_basis.py</b>) nachgefahren."),
      Spacer(1, 6),
      tabelle([
          ["Stufe", "Riemen", "Übersetzung", "Wo"],
          ["1", "GT2, 10 mm breit, 240 mm geschlossen", "Ritzel 20 Z → Scheibe 80 Z (4:1)", "Motor → Zwischenwelle"],
          ["2", "HTD-3M, 15 mm breit, 318 mm geschlossen", "Ritzel 16 Z → Nabe 80 Z (5:1)", "Zwischenwelle → Nabe"],
      ], (0.10, 0.34, 0.30, 0.26)),
      PageBreak()]

# ---------------------------------------------------------------- Überblick
s += [Paragraph("Bevor du anfängst", H1),
      kasten("<b>Noch nicht alle Druckteile gibt es schon.</b> Grundplatte, Nabe und Spannring folgen erst nach der "
             "<b>Passprobe 6810</b> (Lager in den Probering und auf den Probezapfen, Ergebnis an Claude melden). "
             "Der Schalterhalter folgt, wenn der gekaufte Endschalter KW11 ausgemessen ist. Bis dahin kannst du "
             "Schritt 1 an den vorhandenen Teilen schon machen."),
      Spacer(1, 6),
      tabelle([
          ["Gruppe", "Teil", "Menge"],
          ["Druckteile", "Grundplatte, Nabe_Drehteller, Spannring, Bock_unten, Bock_Deckel, Distanzring unten/oben, "
                         "Scheibe_GT2_80Z, Motorplatte (PETG), Motorkasten, Schalterhalter, Sockelgehäuse L/R, "
                         "Farbring L/R (rot), Kastenkappe (weiss). STL und Einstellungen: "
                         "<b>cad/export/stl/Basis_J1/</b>", "16"],
          ["Lager", "Dünnringlager 6810 (50 × 65 × 7) · Kugellager 608 (8 × 22 × 7)", "2 · 2"],
          ["Antrieb", "Welle Ø 8 auf 72 mm · Ritzel HTD-3M 16 Z (Bohrung 8) · Ritzel GT2 20 Z (Bohrung 5) · "
                      "Riemen 3M 318 × 15 · Riemen GT2 240 × 10 · Motor 17CS04A-170E", "je 1"],
          ["O-Ring", "NBR, OD 52 × 1,5 mm", "1"],
          ["Schrauben", "Holzschraube 4 × 16 (11) · M3 × 10 Zylinder (16) · M3 × 16 Senkkopf (2) · "
                        "M3 × 16 Zylinder (1) · Madenschraube M3 × 6 (2) · M2 × 12 (2)", "34"],
          ["Muttern, Scheiben", "Mutter M3 (4), M2 (2), M5 (4) · Scheibe M3 DIN 125 (7), gross DIN 9021 (8)",
           "10 + 15"],
          ["Einsätze, Stifte", "Einschmelzgewinde M3 × 5, Aussen Ø 5 (13) · Zylinderstift 3 × 12 (4)", "13 · 4"],
          ["Magnete", "Neodym 6 × 3 mm", "28"],
          ["Sonstiges", "Endschalter KW11 mit Rolle · Kabelverschraubung M16 · 2 Kabelbinder 2,5 mm · "
                        "Sekundenkleber · Holzplatte ≥ 300 × 250 × 18 mm · 2 Schraubzwingen", "–"],
      ], (0.18, 0.70, 0.12)),
      Spacer(1, 6),
      Paragraph("<b>Werkzeug:</b> Lötkolben mit Einsatzspitze, Inbusschlüssel 1,5 / 2 / 2,5 mm (dazu ein kurzer "
                "Winkelschlüssel 2,5 für die Spannschraube), Kreuzschraubendreher, Metallsäge und Flachfeile, "
                "Messschieber, Seitenschneider, Spitzzange, Handy mit einer App zum Messen der Riemenspannung "
                "(«belt tension» oder Gitarrenstimmer).", TEXT),
      Paragraph("Vollständige Liste mit Preisen und Status: <b>docs/stuecklisten/basis-j1.md</b>. "
                "Hintergrund und Rechnungen: <b>docs/basis-j1.md</b>.", KLEIN),
      PageBreak()]

# ---------------------------------------------------------------- Schritte
s += schritt(
    1, "Vorbereiten: Einsätze, Muttern, Lager, Welle", "01_einsaetze.png",
    "Orange: die Stellen für die Einschmelzgewinde M3 (Zapfen der Grundplatte, Bock, Motorauflagen im Kasten, "
    "GT2-Scheibe radial).",
    "Lötkolben, 13 Einschmelzgewinde M3, 4 Muttern M3, 4 Muttern M5, 2 Kugellager 608, Welle Ø 8, Säge, Feile, "
    "Sekundenkleber, 28 Magnete.",
    ["<b>Einschmelzgewinde</b> mit dem Lötkolben setzen (Bohrung Ø 4,0 mm, senkrecht ansetzen, nicht drücken, "
     "einsinken lassen): Zapfen der Grundplatte 3, Bock_unten 3 (2 oben im Rücken, 1 hinten für die Spannschraube), "
     "Motorkasten 4 (in den beiden Auflagen), Scheibe_GT2_80Z 2 (radial), Absatz vorne an der Grundplatte "
     "1 (waagrecht, für den Schalterhalter).",
     "<b>4 Muttern M3</b> von unten in die Lasche der Grundplatte stecken, je einen Tropfen Sekundenkleber.",
     "<b>4 Muttern M5</b> von unten in den Teller der Nabe stecken und mit je einem Tropfen Sekundenkleber sichern "
     "(dort wird später die Säule angeschraubt). "
     "Die 4 Löcher liegen nicht auf einem Kreis (2 vorne, 2 hinten versetzt), so passt die Säule nur in einer Richtung.",
     "<b>608 einpressen:</b> eines unten in Bock_unten, eines in Bock_Deckel.",
     "<b>Welle</b> auf 72 mm kürzen, Kanten entgraten. Für GT2-Scheibe (Mitte 42,5 mm vom unteren Ende) und 3M-Ritzel (Nabe 28 bis 39 mm, durch das Gewindeloch anzeichnen) je eine "
     "<b>D-Fläche 0,5 mm tief</b> anfeilen (dort drücken die Madenschrauben).",
     "<b>Magnete</b> in Grundplatte, Gehäusehälften, Farbring, Kasten und Kappe einkleben. Vorher immer mit dem "
     "Gegenstück die <b>Polung</b> prüfen: Die Magnete müssen sich anziehen."],
    "Einsätze erst setzen, wenn das Teil ganz abgekühlt ist, und gerade halten. Ein schiefer Einsatz im Zapfen "
    "drückt später den Spannring schräg auf das Lager.")

s += schritt(
    2, "Grundplatte und Motorkasten auf die Holzplatte", "02_grundplatte_kasten.png",
    "Grundplatte mit dem festen Lagerzapfen (Mitte) und Motorkasten (hinten) auf der Holzplatte. Die kleinen "
    "Zylinder sind die Köpfe der Holzschrauben.",
    "Holzplatte (mind. 300 × 250 × 18 mm), 11 Holzschrauben 4 × 16, 2 Schraubzwingen, Kreuzschraubendreher.",
    ["Grundplatte auf die Holzplatte legen, das Kabelfenster im Zapfen zeigt zur Seite (+y).",
     "Mit <b>8 Holzschrauben</b> festschrauben: 4 aussen (Radius 70 mm) und 4 innen (Radius 40 mm). "
     "Die inneren liegen später unter der Nabe. Sie müssen <b>jetzt</b> hinein, später kommt man nicht mehr hin.",
     "Motorkasten hinten an die Grundplatte schieben, die Lasche der Grundplatte liegt in der Aussparung im "
     "Kastenboden. Mit <b>3 Holzschrauben</b> festschrauben.",
     "Holzplatte mit <b>2 Schraubzwingen</b> am Regal festmachen."],
    "Ohne Schraubzwingen kippt der Arm später. Ausgestreckt mit 1 kg Last drückt er mit ca. 7,8 Nm über die "
    "Vorderkante, die Basis allein hält nur 3 bis 4 Nm dagegen.")

s += schritt(
    3, "Unteren Bock aufsetzen", "03_bock_unten.png",
    "Bock_unten (orange) mit dem unteren 608 steht auf der Lasche zwischen Zapfen und Kasten.",
    "Bock_unten mit 608, 4 × M3 × 10 mit grossen Scheiben DIN 9021, Spannschraube M3 × 16 mit 4 Scheiben "
    "DIN 125, Inbus 2,5.",
    ["Bock_unten auf die Lasche stellen, die Langlöcher liegen über den 4 Muttern aus Schritt 1.",
     "4 × M3 × 10 mit grosser Scheibe eindrehen, aber <b>nur locker</b>. Den Bock <b>2–3 mm nach vorne</b> schieben, "
     "damit der Riemen später leicht aufgeht. Er muss sich noch nach hinten schieben lassen.",
     "Spannschraube M3 × 16 mit <b>4 Scheiben DIN 125</b> unter dem Kopf (oder M3 × 14 mit 1 Scheibe) von hinten durch das Loch im festen Klotz (kein Gewinde) in den Rücken des Bocks drehen "
     "(Einschmelzgewinde). Noch nicht spannen."])

s += schritt(
    4, "Unteres Dünnringlager in die Nabe", "04_lager_unten_in_nabe.png",
    "Nabe von unten gesehen: Das untere 6810 (orange) wird von unten in die Bohrung gedrückt.",
    "Nabe_Drehteller, 1 Lager 6810.",
    ["Nabe umdrehen (Teller nach unten).",
     "Das 6810 gerade ansetzen und <b>nur am Aussenring</b> gleichmässig bis zur Schulter eindrücken "
     "(Daumen rundum oder ein flaches Brett darauf)."],
    "Nie auf den Innenring drücken, sonst werden die Kugeln beschädigt. Den Lagersitz nicht nacharbeiten: Er ist "
    "nach der Passprobe auf das Lager abgestimmt.")

s += schritt(
    5, "3M-Riemen einlegen und Nabe aufsetzen", "05_nabe_riemen_3m.png",
    "Nabe (orange) auf dem Zapfen, der 3M-Riemen liegt um die Zahnscheibe unten an der Nabe und führt nach hinten "
    "zum Bock.",
    "Nabe mit unterem 6810, Riemen HTD-3M 318 × 15.",
    ["Den 3M-Riemen um die Zahnscheibe unten an der Nabe legen.",
     "Die Nabe so drehen, dass der <b>Mitnehmer zur Seite (−y)</b> zeigt, nicht genau nach hinten: Dort bleiben bei "
     "vorgeschobenem Bock nur 0,25 mm zur GT2-Scheibe.",
     "Nabe von oben über den Zapfen schieben, bis das Lager aufsitzt. Den Riemen dabei nach hinten zum Bock führen, "
     "er darf nicht unter der Nabe eingeklemmt werden."],
    "Das ist der wichtigste Schritt der Reihenfolge: Der 3M-Riemen umschliesst den Zapfen. Ist die Nabe ohne "
    "Riemen drauf, muss sie wieder herunter.")

s += schritt(
    6, "Oberes Lager, O-Ring und Spannring", "06_lager_oben_spannring.png",
    "Spannring (orange) oben auf dem Zapfen. Er drückt über den O-Ring auf das obere Lager. Die Nabe ist "
    "durchsichtig gezeichnet.",
    "Anschlagring (2 mm), 1 Lager 6810, O-Ring OD 53 × 1,5, Spannring, 3 × M3 × 10, Inbus 2,5.",
    ["<b>Zuerst den Anschlagring</b> (2 mm, grau) von oben in die Nabe fallen lassen, <b>breite, flache Seite nach oben</b>, schräge Kante nach unten. Er rutscht über den Zapfen hinunter und setzt sich in die Schräge unter dem Lagersitz. Mit dem Finger rundum andrücken, er muss gerade liegen.",
     "Das obere 6810 von oben gleichzeitig in die Nabe und auf den Zapfen drücken, wieder nur am Aussenring "
     "bzw. gleichmässig.",
     "<b>Messen:</b> Die Oberkante des Innenrings soll mit der Oberkante des Zapfens bündig sein (0 ± 0,1 mm, "
     "Tiefenmass am Messschieber). Steht er vor oder zurück, stimmt die Vorspannung nicht: melden.",
     "O-Ring in die Nut des Spannrings legen.",
     "Spannring auflegen und mit 3 × M3 × 10 über Kreuz <b>bis auf Block</b> anziehen (bis er satt auf dem "
     "Zapfen aufliegt).",
     "Nabe von Hand drehen: Sie soll leicht laufen, aber <b>ohne Spiel</b>, also nicht wackeln, wenn du am "
     "Tellerrand kippst."],
    "Die Vorspannung kommt allein vom O-Ring. «Bis auf Block» heisst: Die Kraft ist durch die Masse festgelegt, "
    "nicht durch Gefühl. Nicht weiterdrehen, wenn der Ring aufliegt, sonst reisst das Gewinde aus. "
    "<b>Später, beim Aufbau der Säule J2:</b> Auf den Spannring kommt der Kern der Kabel-Uhrfeder. Dann werden "
    "die 3 Schrauben durch <b>M3 × 12</b> ersetzt (2 mm länger, weil der Flansch des Kerns dazwischen liegt).")

s += schritt(
    7, "Bock-Deckel von hinten einschieben", "07_bock_deckel.png",
    "Bock_Deckel (orange) mit dem oberen 608 auf dem Bock. Der Teller (durchsichtig) liegt teilweise darüber.",
    "Bock_Deckel mit 608, 2 Zylinderstifte 3 × 12 (im Bock), 2 × M3 × 16 Senkkopf, Inbus 2.",
    ["Den Deckel etwa <b>11 mm höher</b> als seine Endlage halten und <b>von hinten</b> waagrecht über den Bock "
     "schieben. Von oben geht es nicht, weil der Teller darüber liegt.",
     "Über den 2 Stiften absenken, bis er aufliegt.",
     "Mit 2 × M3 × 16 Senkkopf festschrauben."])

s += schritt(
    8, "Welle mit Scheiben und Ritzel", "08_welle_scheiben.png",
    "Orange von oben nach unten: Distanzring oben, GT2-Scheibe 80 Z, 3M-Ritzel 16 Z, Distanzring unten, Welle. "
    "Kasten, Bock und Teller sind durchsichtig gezeichnet.",
    "Welle Ø 8 × 72 mit D-Flächen, Distanzring oben und unten, Scheibe_GT2_80Z, Ritzel 3M 16 Z, Riemen GT2 240, "
    "2 Madenschrauben M3 × 6, Inbus 1,5.",
    ["Den <b>GT2-Riemen</b> jetzt schon um die GT2-Scheibe legen (lose, er wird in Schritt 10 auf den Motor gelegt).",
     "Die Welle von oben durch das obere 608 schieben und dabei der Reihe nach aufreihen: "
     "<b>Distanzring oben (2,0 mm) → GT2-Scheibe (mit Riemen) → 3M-Ritzel mit der Nabe nach oben → Distanzring unten (1,5 mm)</b>, dann ins untere 608.",
     "Das <b>3M-Ritzel muss im 3M-Riemen</b> liegen, den du in Schritt 5 nach hinten geführt hast.",
     "Madenschrauben der GT2-Scheibe (2 × M3 × 6) und des 3M-Ritzels auf die <b>D-Flächen</b> drehen und anziehen."],
    "Die Zähne von Ritzel und Nabe müssen auf gleicher Höhe liegen. Liegt der Riemen schräg, mit den "
    "Distanzringen ausgleichen (Kaufritzel vorher messen).")

s += schritt(
    9, "Stufe 2 spannen (3M-Riemen)", "09_stufe2_spannen.png",
    "Die Spannschraube (orange) hinten am Bock zieht den ganzen Bock nach hinten und spannt so den 3M-Riemen.",
    "Kurzer Winkelschlüssel 2,5, Handy mit Spannungs-App, Inbus 2,5.",
    ["Spannschraube langsam anziehen, der Bock wandert in den Langlöchern nach hinten.",
     "Messen: Riemen in der Mitte des freien Stücks (75 mm lang) anzupfen. Ziel ca. <b>270 Hz</b>, das entspricht "
     "ca. 70 N.",
     "Wenn die Spannung stimmt: die 4 Bockschrauben aus Schritt 3 festziehen."],
    "Weniger als ca. 50 N ist zu wenig: Dann kann der Riemen bei einem Stoss überspringen. Die Werte sind "
    "gerechnet, nicht gemessen.")

s += schritt(
    10, "Motor, Motorplatte und GT2-Riemen", "10_motor_gt2.png",
    "Motorplatte (PETG) mit Motor darunter liegt auf den beiden Auflagen im Kasten. Der GT2-Riemen geht vom "
    "20er-Ritzel zur 80er-Scheibe.",
    "Motor 17CS04A, Motorplatte, Ritzel GT2 20 Z, 4 × M3 × 10 mit grosser Scheibe DIN 9021 (Motor, "
    "Langlöcher), 4 × M3 × 10 mit Scheibe DIN 125 (Platte), Inbus 2,5 und 1,5.",
    ["Motor von unten an die Motorplatte halten und die 4 × M3 × 10 mit grosser Scheibe von oben "
     "<b>nur leicht</b> eindrehen: Der Motor muss in den Langlöchern noch gleiten.",
     "GT2-20-Ritzel auf die Motorwelle stecken, auf gleiche Höhe wie die 80er-Scheibe bringen, Madenschraube "
     "auf die flache Stelle der Motorwelle anziehen.",
     "Platte mit Motor von oben in den Kasten setzen und mit 4 × M3 × 10 mit Scheibe in die Auflagen "
     "festschrauben. Die Platte bewegt sich danach nicht mehr.",
     "Motor ganz nach vorne schieben, GT2-Riemen vom Schritt 8 auf das Ritzel legen.",
     "Motor nach hinten ziehen, bis der Riemen gespannt ist: ca. <b>300 Hz</b> auf 64,5 mm freier Länge "
     "(ca. 20 N). Dann die 4 Motorschrauben festziehen."],
    "Im Steuergerät den Motorstrom für J1 auf <b>1,0 A</b> begrenzen. Mit vollem Strom wären beide Riemen "
    "überlastet. So verliert der Motor bei einem Zusammenstoss Schritte, bevor ein Riemen Schaden nimmt.")

s += schritt(
    11, "Endschalter", "11_endschalter.png",
    "Schalterhalter mit Endschalter KW11 (orange) vorne auf dem Absatz der Grundplatte. Die Rolle wird vom "
    "Halbmond an der Nabe gedrückt.",
    "Endschalter KW11 mit Rolle, Schalterhalter, 2 × M2 × 12 und 2 Muttern M2, 1 × M3 × 10, 1 Scheibe M3, "
    "2 Kabelbinder, Kabelverschraubung M16.",
    ["Am Tisch: Schalter auf den Halter legen, mit 2 × M2 × 12 festschrauben, die M2-Muttern liegen unten im "
     "Halter.",
     "Halter mit der <b>Rolle voran von vorne</b> auf den Absatz der Grundplatte schieben. 1 Scheibe M3 zwischen "
     "Halterlasche und Absatz legen.",
     "Mit 1 × M3 × 10 waagrecht von vorne festschrauben.",
     "Prüfen: Nabe langsam drehen. Auf der einen Seite (0° bis 180°) ist der Schalter gedrückt, auf der anderen "
     "frei. Er schaltet genau bei 0°.",
     "Kabel anstecken, mit 2 Kabelbindern durch die Ösen flach auf die Grundplatte binden und nach hinten in den "
     "Kasten führen. Das Kabel zum Steuergerät geht hinten durch die Kabelverschraubung M16."],
    "Das Kabel darf nirgends an der drehenden Nabe streifen. Schaltpunkt feinstellen: 2 Scheiben statt 1 "
    "verschieben die Rolle um 0,5 mm. <b>Nie ohne Scheibe</b>, sonst läuft der Schalthebel auf Block.")

s += schritt(
    "12a", "Gehäusehälften aufsetzen", "12a_gehaeuse.png",
    "Die beiden Sockelgehäuse-Hälften (orange) umschliessen Grundplatte und Antrieb. Der Teller schaut oben "
    "heraus.",
    "Sockelgehäuse links und rechts, je 1 Zylinderstift 3 × 12 (im Gehäuse festgeklebt).",
    ["Jede Hälfte von der Seite heranführen, 3 mm vor der Endlage und 4 mm höher.",
     "Auf die Stifte absenken, die Magnete ziehen sie fest.",
     "Die zweite Hälfte genauso. Die vordere Fuge schliesst mit Magneten."],
    "Die Zylinderstifte werden im <b>Gehäuse</b> festgeklebt, nicht in der Grundplatte.")

s += schritt(
    "12b", "Farbring aufsetzen", "12b_farbring.png",
    "Der rote Farbring (hier orange) liegt in zwei Hälften auf dem Gehäusedeckel unter dem Teller.",
    "Farbring links und rechts (PLA rot).",
    ["Beide Hälften von der Seite unter den Teller schieben und auf den Deckel legen. Die Magnete halten sie.",
     "Nabe einmal ganz drehen: Der Teller darf den Ring nicht berühren."])

s += schritt(
    "12c", "Kastenkappe aufsetzen", "12c_kastenkappe.png",
    "Die weisse Kastenkappe (hier orange) schliesst den Motorkasten oben.",
    "Kastenkappe (PLA weiss).",
    ["Kappe auf den Kasten setzen, die 4 Magnete halten sie.",
     "Fertig. Als Nächstes kommt die Säule mit der Schulter auf den Teller."])

s.pop()  # letzter Seitenumbruch
s += [PageBreak(),
      Paragraph("Wartung: Schalen abnehmen und Riemen wechseln", H1),
      liste(["Zuerst die Kastenkappe abheben, dann den Farbring.",
             "Jede Gehäusehälfte 4 mm anheben (von den Stiften), 3 mm nach vorne und seitlich wegziehen.",
             "<b>GT2-Riemen wechseln:</b> 4 Motorschrauben lösen, Motor nach vorne, Riemen tauschen, "
             "neu spannen (Schritt 10).",
             "<b>3M-Riemen wechseln:</b> Der Riemen umschliesst den Zapfen. Dafür müssen Arm, Spannring und Nabe "
             "herunter (Schritte 11 bis 5 rückwärts). Das ist bei dieser Bauart normal."])]

doc = SimpleDocTemplate(str(ZIEL), pagesize=A4, leftMargin=20 * mm, rightMargin=20 * mm, topMargin=16 * mm,
                        bottomMargin=20 * mm, title="Bauanleitung Basis J1",
                        author="Projekt KI-Integrierter Roboterarm")
doc.build(s, onFirstPage=fusszeile, onLaterPages=fusszeile)
print(ZIEL)
