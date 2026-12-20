"""Entwurf Frontplatte Bedienpult (20.12.2026) als Zeichnung -> docs/bilder/pult_layout.png. Normales Python."""
import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from matplotlib.patches import Circle, FancyBboxPatch, Rectangle

B, H = 220, 140
fig, ax = plt.subplots(figsize=(11, 7.4))
ax.add_patch(FancyBboxPatch((0, 0), B, H, boxstyle="round,pad=0,rounding_size=8", fc="#e9e9e6", ec="black"))


def teil(x, y, d, farbe, text):
    ax.add_patch(Circle((x, y), d / 2, fc=farbe, ec="black"))
    ax.text(x, y - d / 2 - 3, text, ha="center", va="top", fontsize=9)


teil(184, 100, 38.6, "#d22", "NOT-AUS")
ax.add_patch(Rectangle((62, 108), 27, 15, fc="#123", ec="black"))
ax.text(75.5, 104, "Anzeige", ha="center", va="top", fontsize=9)
teil(32, 72, 23, "#333", "Achse 1-7\n(Drehschalter)")
teil(78, 72, 23, "#333", "Tempo\n(Drehregler)")
teil(125, 72, 8, "#999", "−  fahren  +\n(Kipptaster)")
teil(32, 28, 18, "#bbb", "Schlüssel\nEin/Aus")
teil(68, 28, 18, "white", "Taster 1")
teil(94, 28, 18, "white", "Taster 2")
teil(120, 28, 18, "#fd3", "gelb")
teil(146, 28, 18, "#3a3", "grün")
teil(184, 38, 18, "#36c", "Quittieren")
ax.set_xlim(-8, B + 8)
ax.set_ylim(-8, H + 8)
ax.set_aspect("equal")
ax.set_title("Bedienpult, Entwurf Frontplatte %d x %d mm, ca. 20° geneigt (Sicht von oben, Bediener unten)" % (B, H))
ax.axis("off")
fig.tight_layout()
fig.savefig(r"C:\Claude\KI-Integrierter Roboter\docs\bilder\pult_layout.png", dpi=110)
