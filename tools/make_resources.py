"""Erzeugt rack_resources.py (eingebettete Bilder für die Oberfläche).

Nur nötig, wenn sich ein Bild ändert. Aufruf aus dem Projektordner:
    python tools/make_resources.py

Hintergrund: Bis Version 1.00 wurde das Häkchen der Checkboxen beim Start als PNG in den
Temp-Ordner von Windows geschrieben. Seit 1.01 steckt es als Qt-Ressource im Programm,
damit die portable EXE keine Dateien außerhalb ihres Ordners anlegt.
"""
import os
import subprocess
import sys
import tempfile
from pathlib import Path

os.environ.setdefault("QT_QPA_PLATFORM", "offscreen")
from PySide6.QtCore import QPointF, Qt  # noqa: E402
from PySide6.QtGui import QColor, QGuiApplication, QPainter, QPen, QPixmap  # noqa: E402

ROOT = Path(__file__).resolve().parent.parent
ON_ACCENT = "#1c1c1c"        # = UI_ON_ACCENT in planer2d/theme.py


def check_png(path: Path, color: str = ON_ACCENT):
    pm = QPixmap(28, 28)
    pm.fill(Qt.transparent)
    p = QPainter(pm)
    p.setRenderHint(QPainter.Antialiasing)
    p.setPen(QPen(QColor(color), 3.6, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin))
    p.drawPolyline([QPointF(6.5, 14.5), QPointF(11.5, 19.5), QPointF(21.5, 8.5)])
    p.end()
    if not pm.save(str(path), "PNG"):
        sys.exit(f"{path} konnte nicht geschrieben werden")


def chevron_png(path: Path, color: str, up: bool):
    """Pfeile der Zahlenfelder im Fluent-Farbschema (Qt zeichnet sie mit Stylesheet nicht selbst)."""
    pm = QPixmap(20, 20)
    pm.fill(Qt.transparent)
    p = QPainter(pm)
    p.setRenderHint(QPainter.Antialiasing)
    p.setPen(QPen(QColor(color), 2.2, Qt.SolidLine, Qt.RoundCap, Qt.RoundJoin))
    pts = [QPointF(5, 12.5), QPointF(10, 7.5), QPointF(15, 12.5)] if up else \
        [QPointF(5, 7.5), QPointF(10, 12.5), QPointF(15, 7.5)]
    p.drawPolyline(pts)
    p.end()
    if not pm.save(str(path), "PNG"):
        sys.exit(f"{path} konnte nicht geschrieben werden")


def main():
    app = QGuiApplication(sys.argv)  # noqa: F841
    with tempfile.TemporaryDirectory() as tmp:
        tmp = Path(tmp)
        check_png(tmp / "check.png")
        check_png(tmp / "check_light.png", "#ffffff")   # Fluent hell: weiß auf Akzentblau
        names = ["check.png", "check_light.png"]
        for scheme, color in (("light", "#5f5f5f"), ("dark", "#c5c5c5")):
            for up in (True, False):
                n = f"{'up' if up else 'down'}_{scheme}.png"
                chevron_png(tmp / n, color, up)
                names.append(n)
        (tmp / "rack.qrc").write_text(
            '<RCC><qresource prefix="/">' + "".join(f"<file>{n}</file>" for n in names)
            + '</qresource></RCC>',
            encoding="utf-8")
        out = ROOT / "rack_resources.py"
        subprocess.run(["pyside6-rcc", str(tmp / "rack.qrc"), "-o", str(out)], check=True)
    print(f"Fertig: {out}")


if __name__ == "__main__":
    main()
