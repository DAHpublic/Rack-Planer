"""Farbschemata der Oberfläche sowie Zeichenfarben des Schranks.

Zwei Farbschemata (Ansicht → Farbschema, gilt ab dem nächsten Start):
    fluent        Fluent-Design (Windows 11) nach DESIGN.md, hell/dunkel wie Windows (Standard)
    fluent-light  Fluent, immer hell
    fluent-dark   Fluent, immer dunkel
    classic       bisheriges dunkles Farbschema: dunkles Grau, Akzente Hellgrau/Orange

Die Wahl steht in einer kleinen INI-Datei im Benutzerprofil (%APPDATA%\\DAHpublic\\
Rack-Planer.ini). Die Konstanten unten werden beim ersten Import einmal festgelegt; deshalb
wirkt ein Wechsel erst nach einem Neustart (der Rack-Planer bietet ihn direkt an).
"""

from __future__ import annotations

import os
import sys

from PySide6.QtCore import QEvent, QObject, QSettings, Qt
from PySide6.QtGui import QColor, QFont, QPalette
from PySide6.QtWidgets import QApplication, QGroupBox, QLabel, QMenu, QWidget

# --- Gewähltes Farbschema ------------------------------------------------------------
THEME_PREFS = ("fluent", "fluent-light", "fluent-dark", "classic")
THEME_LABELS = {
    "fluent": "Fluent – wie Windows",
    "fluent-light": "Fluent – hell",
    "fluent-dark": "Fluent – dunkel",
    "classic": "Klassisch (dunkel, Orange)",
}
ORG_NAME = "DAHpublic"
SETTINGS_APP = "Rack-Planer"


def _settings() -> QSettings:
    return QSettings(QSettings.IniFormat, QSettings.UserScope, ORG_NAME, SETTINGS_APP)


def load_pref() -> str:
    """Gespeichertes Farbschema; RACKPLANER_THEME (Umgebung) hat Vorrang, z. B. für Tests."""
    env = os.environ.get("RACKPLANER_THEME", "")
    if env in THEME_PREFS:
        return env
    try:
        p = str(_settings().value("ui/theme", "fluent"))
    except Exception:  # noqa: BLE001 – Einstellungen nie zum Startproblem machen
        p = "fluent"
    return p if p in THEME_PREFS else "fluent"


def save_pref(pref: str):
    if pref in THEME_PREFS:
        s = _settings()
        s.setValue("ui/theme", pref)
        s.sync()


def _windows_dark() -> bool:
    """Windows: „Standard-App-Modus“ dunkel? Andere Systeme: hell."""
    if sys.platform != "win32":
        return False
    try:
        import winreg
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER,
                            r"Software\Microsoft\Windows\CurrentVersion\Themes\Personalize") as k:
            return winreg.QueryValueEx(k, "AppsUseLightTheme")[0] == 0
    except OSError:
        return False


def _windows_accent(dark: bool) -> str | None:
    """Akzentfarbe von Windows (wie WinUI: hell → „Dark 1“, dunkel → „Light 2“)."""
    if sys.platform != "win32":
        return None
    try:
        import winreg
        with winreg.OpenKey(winreg.HKEY_CURRENT_USER,
                            r"Software\Microsoft\Windows\CurrentVersion\Explorer\Accent") as k:
            pal = bytes(winreg.QueryValueEx(k, "AccentPalette")[0])
        i = 1 if dark else 4
        r, g, b = pal[i * 4], pal[i * 4 + 1], pal[i * 4 + 2]
        return f"#{r:02x}{g:02x}{b:02x}"
    except (OSError, IndexError, TypeError, ValueError):
        return None


THEME_PREF = load_pref()
THEME = "classic" if THEME_PREF == "classic" else "fluent"
if THEME == "classic" or THEME_PREF == "fluent-dark":
    SCHEME = "dark"
elif THEME_PREF == "fluent-light":
    SCHEME = "light"
else:
    SCHEME = "dark" if _windows_dark() else "light"
FLUENT = THEME == "fluent"

UNDO_LIMIT = 200         # so viele Schritte lassen sich rückgängig machen
CONFLICT_RED = "#e5413a"  # Tiefenkonflikte (Zeichnung)
INFO_BLUE = "#4a90d9"
# Texte über der 3D-Ansicht (dunkler Hintergrund in allen Farbschemata)
TEXT_3D = "#ececec"
MUTED_3D = "#a9adb0"

if not FLUENT:
    # Klassisch: Hauptfarbe dunkles Grau, Akzente helles Grau und Orange
    UI_BG = "#2f2f2f"        # Fenster / Hauptfläche
    UI_SUNKEN = "#262626"    # Eingabefelder, Listen
    UI_CANVAS = UI_SUNKEN    # Arbeitsfläche hinter der Zeichnung
    UI_RAISED = "#3a3a3a"    # Schaltflächen, Banner, Tooltips
    UI_LINE = "#474747"      # Trennlinien, Rahmen
    UI_TEXT = "#ececec"
    UI_MUTED = "#a9adb0"     # Akzent helles Grau: Überschriften, Hinweise
    UI_DISABLED = "#77797b"
    UI_ACCENT = "#e8800c"    # Akzent Orange: Auswahl, Fokus, Hinweise
    UI_ACCENT_HOVER = "#f39327"
    UI_ON_ACCENT = "#1c1c1c"
    UI_WARNING = UI_ACCENT   # nicht rackfähig, blockiert
    UI_ERROR = "#d9534f"     # ungültige oder doppelte Eingaben
    UI_CRITICAL = CONFLICT_RED
    IP_BAD_CSS = f"background:#4a2522; border: 1px solid {UI_ERROR};"   # ungültige IP
    IP_DUP_CSS = f"background:#4a3a1c; border: 1px solid {UI_ACCENT};"  # doppelte IP
elif SCHEME == "light":
    # Fluent hell (WinUI-Standardwerte, auf den Fensterhintergrund #f3f3f3 gerechnet)
    UI_BG = "#f3f3f3"
    UI_SUNKEN = "#fbfbfb"    # Karten, Listen
    UI_CANVAS = "#f9f9f9"
    UI_RAISED = "#fdfdfd"    # Schaltflächen, Eingabefelder
    UI_LINE = "#e5e5e5"
    UI_TEXT = "#1b1b1b"
    UI_MUTED = "#616161"     # sekundärer Text
    UI_DISABLED = "#a0a0a0"
    UI_ACCENT = _windows_accent(False) or "#0067c0"
    UI_ACCENT_HOVER = QColor(UI_ACCENT).lighter(112).name()
    UI_ON_ACCENT = "#ffffff"
    UI_WARNING = "#c77c02"
    UI_ERROR = "#c42b1c"
    UI_CRITICAL = "#c42b1c"
    IP_BAD_CSS = f"background:#fde7e9; border: 1px solid {UI_ERROR};"
    IP_DUP_CSS = f"background:#fff4ce; border: 1px solid {UI_WARNING};"
else:
    # Fluent dunkel
    UI_BG = "#202020"
    UI_SUNKEN = "#2b2b2b"
    UI_CANVAS = "#1c1c1c"
    UI_RAISED = "#2d2d2d"
    UI_LINE = "#3a3a3a"
    UI_TEXT = "#ffffff"
    UI_MUTED = "#c5c5c5"
    UI_DISABLED = "#6e6e6e"
    UI_ACCENT = _windows_accent(True) or "#4cc2ff"
    UI_ACCENT_HOVER = QColor(UI_ACCENT).darker(110).name()
    UI_ON_ACCENT = "#000000"
    UI_WARNING = "#c77c02"
    UI_ERROR = "#ff99a4"
    UI_CRITICAL = "#ff99a4"
    IP_BAD_CSS = f"background:#442726; border: 1px solid {UI_ERROR};"
    IP_DUP_CSS = f"background:#433519; border: 1px solid {UI_WARNING};"

# Zeichenfarben des Schranks: am Bildschirm dunkel (klassisch, Fluent dunkel) oder hell
# (Fluent hell); im PDF/Bild-Export immer hell und druckfreundlich
RACK_INK = {
    "screen": {
        "title": "#ececec", "frame": "#3d3d3d", "frame_edge": "#1a1a1a", "inner": "#212121",
        "rail": "#a9adb0", "grid": "#2d2d2d", "rail_line": "#7b7f82", "hole": "#4b4e51",
        "number": "#1c1c1c", "feet": "#1a1a1a", "plate": "#8c9093", "plate_edge": "#55585b",
        "slot": "#6d7073", "bracket": "#6d7073", "shelf_text": "#c9ccce",
        "select": "#e8800c", "subtitle": "#a9adb0", "ghost": "#9aa0a6", "profile_bg": "#1b1b1b",
    },
    "print": {
        "title": "#222222", "frame": "#2b2f36", "frame_edge": "#1c1f24", "inner": "#f4f5f7",
        "rail": "#9aa0a8", "grid": "#d9dce1", "rail_line": "#6f757d", "hole": "#555b63",
        "number": "#1d1f22", "feet": "#1c1f24", "plate": "#aab3b5", "plate_edge": "#5f6a6a",
        "slot": "#7f8c8d", "bracket": "#7f8c8d", "shelf_text": "#2c3e50",
        "select": "#e8800c", "subtitle": "#555b63", "ghost": "#6f757d", "profile_bg": "#ffffff",
    },
}
if FLUENT and SCHEME == "light":
    INK = dict(RACK_INK["print"], profile_bg="#fbfbfb")
else:
    INK = dict(RACK_INK["screen"])
INK["select"] = UI_ACCENT


def ink(key: str) -> QColor:
    return QColor(INK[key])


def text_color(bg: QColor) -> QColor:
    lum = 0.299 * bg.red() + 0.587 * bg.green() + 0.114 * bg.blue()
    return QColor("#1b1b1b") if lum > 150 else QColor("#ffffff")


# --- Anwenden ------------------------------------------------------------------------
def apply_theme(app: QApplication):
    app.setStyle("Fusion")
    try:   # Titelleiste passend hell/dunkel (Qt ≥ 6.8)
        app.styleHints().setColorScheme(Qt.ColorScheme.Dark if SCHEME == "dark" else Qt.ColorScheme.Light)
    except AttributeError:
        pass
    if FLUENT:
        _apply_fluent(app)
    else:
        _apply_classic(app)


apply_dark_theme = apply_theme   # alter Name


def _palette(roles: dict) -> QPalette:
    pal = QPalette()
    for role, c in roles.items():
        pal.setColor(role, QColor(c))
    for role in (QPalette.Text, QPalette.WindowText, QPalette.ButtonText):
        pal.setColor(QPalette.Disabled, role, QColor(UI_DISABLED))
    return pal


def _apply_classic(app: QApplication):
    pal = _palette({
        QPalette.Window: UI_BG, QPalette.WindowText: UI_TEXT,
        QPalette.Base: UI_SUNKEN, QPalette.AlternateBase: "#2b2b2b",
        QPalette.ToolTipBase: UI_RAISED, QPalette.ToolTipText: UI_TEXT,
        QPalette.PlaceholderText: "#8e9295",
        QPalette.Text: UI_TEXT, QPalette.Button: UI_RAISED, QPalette.ButtonText: UI_TEXT,
        QPalette.BrightText: "#ff6b5e", QPalette.Link: UI_ACCENT,
        QPalette.Highlight: UI_ACCENT, QPalette.HighlightedText: UI_ON_ACCENT,
        QPalette.Light: "#4a4a4a", QPalette.Midlight: "#424242", QPalette.Mid: "#383838",
        QPalette.Dark: "#1f1f1f", QPalette.Shadow: "#141414",
    })
    pal.setColor(QPalette.Disabled, QPalette.Highlight, QColor("#555555"))
    pal.setColor(QPalette.Disabled, QPalette.Button, QColor("#333333"))
    app.setPalette(pal)
    # Häkchen für die Checkboxen: als PNG im Programm eingebettet (rack_resources.py),
    # damit keine Datei im Temp-Ordner entsteht (portabel).
    check_css = "image: url(:/check.png);"
    app.setStyleSheet(f"""
        QToolTip {{ color: {UI_TEXT}; background: {UI_RAISED}; border: 1px solid {UI_LINE};
                    padding: 4px 6px; }}
        QGroupBox {{ border: 1px solid {UI_LINE}; border-radius: 6px; margin-top: 14px;
                     padding: 10px 6px 6px 6px; }}
        QGroupBox::title {{ subcontrol-origin: margin; subcontrol-position: top left;
                            left: 10px; padding: 0 4px; color: {UI_MUTED}; font-weight: 600; }}
        QToolBar {{ background: #292929; border: none; border-bottom: 1px solid {UI_LINE};
                    spacing: 2px; padding: 3px; }}
        QMenuBar {{ background: #292929; }}
        QMenuBar::item:selected {{ background: {UI_RAISED}; }}
        QSplitter::handle {{ background: {UI_BG}; }}
        QCheckBox::indicator {{ width: 14px; height: 14px; border: 1px solid #8e9295;
                                border-radius: 3px; background: {UI_SUNKEN}; }}
        QCheckBox::indicator:hover {{ border-color: {UI_ACCENT}; }}
        QCheckBox::indicator:checked {{ background: {UI_ACCENT}; border-color: {UI_ACCENT};
                                        {check_css} }}
        QCheckBox::indicator:disabled {{ border-color: #555555; background: #2a2a2a; }}
    """)


def _rgba(c: str, a: float) -> str:
    q = QColor(c)
    return f"rgba({q.red()}, {q.green()}, {q.blue()}, {round(a * 255)})"


def _apply_fluent(app: QApplication):
    """Fluent-Design nach DESIGN.md. Qt kann keinen Hintergrund-Blur im Fenster; die
    „Glas“-Ebenen (Leiste, Menüs, Hinweise, Tooltips) bekommen deshalb – wie in DESIGN.md 4.5
    für WPF beschrieben – halbtransparente Flächen mit Lichtverlauf und Lichtkante."""
    light = SCHEME == "light"
    font = QFont()
    font.setFamilies(["Segoe UI Variable Text", "Segoe UI"])
    font.setPointSizeF(9.75)                    # 13 px bei 100 %
    app.setFont(font)
    sub2 = "rgba(0, 0, 0, 9)" if light else "rgba(255, 255, 255, 15)"
    sub3 = "rgba(0, 0, 0, 6)" if light else "rgba(255, 255, 255, 10)"
    text3 = "#8a8a8a" if light else "#9a9a9a"
    stroke = "#e5e5e5" if light else "#1d1d1d"           # Kartenrahmen
    ctl_stroke = "#e5e5e5" if light else "#303030"
    ctl_bottom = "#c8c8c8" if light else "#454545"
    hover = "#f6f6f6" if light else "#323232"
    press = "#f0f0f0" if light else "#272727"
    edge_hi = "rgba(255, 255, 255, 140)" if light else "rgba(255, 255, 255, 40)"
    glass_std = "rgba(255, 255, 255, 150)" if light else "rgba(44, 44, 44, 215)"
    glass_dense = "#fbfbfb" if light else "#2c2c2c"
    sheen = "rgba(255, 255, 255, 46)" if light else "rgba(255, 255, 255, 14)"
    sel = _rgba(UI_ACCENT, 0.10 if light else 0.16)
    check = ":/check_light.png" if light else ":/check.png"
    pal = _palette({
        QPalette.Window: UI_BG, QPalette.WindowText: UI_TEXT,
        QPalette.Base: UI_SUNKEN, QPalette.AlternateBase: UI_BG,
        QPalette.ToolTipBase: glass_dense, QPalette.ToolTipText: UI_TEXT,
        QPalette.PlaceholderText: text3,
        QPalette.Text: UI_TEXT, QPalette.Button: UI_RAISED, QPalette.ButtonText: UI_TEXT,
        QPalette.BrightText: UI_CRITICAL, QPalette.Link: UI_ACCENT,
        QPalette.Highlight: UI_ACCENT, QPalette.HighlightedText: UI_ON_ACCENT,
        QPalette.Light: "#ffffff" if light else "#3a3a3a", QPalette.Midlight: ctl_stroke,
        QPalette.Mid: ctl_bottom, QPalette.Dark: "#a0a0a0" if light else "#151515",
        QPalette.Shadow: "#8a8a8a" if light else "#0a0a0a",
    })
    pal.setColor(QPalette.Disabled, QPalette.Highlight, QColor(ctl_bottom))
    try:
        pal.setColor(QPalette.Accent, QColor(UI_ACCENT))
    except AttributeError:
        pass
    app.setPalette(pal)
    app.installEventFilter(_GLASS_FILTER)
    app.setStyleSheet(f"""
        QMainWindow {{ background: {UI_BG}; }}
        QToolTip {{ color: {UI_TEXT}; background: {glass_dense}; border: 1px solid {ctl_stroke};
                    padding: 6px 8px; }}
        /* Leiste oben: Glas – Standard, Radius 14 */
        QToolBar {{ background: qlineargradient(x1:0, y1:0, x2:0, y2:1, stop:0 {sheen},
                        stop:0.35 {glass_std}, stop:1 {glass_std});
                    border: 1px solid {ctl_stroke}; border-top-color: {edge_hi};
                    border-radius: 14px; margin: 10px 12px 4px 12px; padding: 6px; spacing: 2px; }}
        QToolBar::separator {{ background: {ctl_stroke}; width: 1px; margin: 6px 6px; }}
        QToolBar QToolButton {{ color: {UI_TEXT}; background: transparent; border: none;
                    border-radius: 6px; padding: 6px 10px; }}
        QToolBar QToolButton:hover {{ background: {sub2}; }}
        QToolBar QToolButton:pressed {{ background: {sub3}; }}
        QToolBar QToolButton:checked {{ background: {sub2}; color: {UI_ACCENT};
                    border-bottom: 3px solid {UI_ACCENT}; border-bottom-left-radius: 2px;
                    border-bottom-right-radius: 2px; padding-bottom: 3px; }}
        QToolBar QToolButton:disabled {{ color: {UI_DISABLED}; }}
        QToolBar QToolButton[popupMode="1"] {{ padding-right: 22px; }}
        QToolBar QToolButton[popupMode="2"] {{ padding-right: 24px; }}
        QToolBar QToolButton::menu-indicator {{ image: url(:/down_{SCHEME}.png); width: 10px; height: 10px;
            subcontrol-origin: padding; subcontrol-position: center right; right: 8px; }}
        QToolBar QToolButton::menu-arrow {{ image: url(:/down_{SCHEME}.png); width: 10px; height: 10px; }}
        QToolBar QToolButton::menu-button {{ border: none; width: 18px; border-radius: 6px; }}
        QToolBar QToolButton::menu-button:hover {{ background: {sub2}; }}
        QToolBar QCheckBox {{ padding: 0 4px; }}
        QMenuBar {{ background: {UI_BG}; }}
        QMenuBar::item:selected {{ background: {sub2}; border-radius: 6px; }}
        /* Menüs: Glas – Dicht, Radius 12 */
        QMenu {{ background: {glass_dense}; border: 1px solid {ctl_stroke}; border-radius: 12px;
                 padding: 6px; color: {UI_TEXT}; }}
        QMenu::item {{ padding: 7px 28px 7px 12px; border-radius: 6px; background: transparent; }}
        QMenu::item:selected {{ background: {sub2}; color: {UI_TEXT}; }}
        QMenu::item:disabled {{ color: {UI_DISABLED}; }}
        QMenu::separator {{ height: 1px; background: {ctl_stroke}; margin: 4px 6px; }}
        QMenu::indicator {{ width: 16px; height: 16px; left: 6px; }}
        QMenu::indicator:checked {{ image: url({":/check.png" if light else ":/check_light.png"}); }}
        QMenu::icon {{ left: 6px; }}
        QStatusBar {{ background: {UI_BG}; color: {UI_MUTED}; }}
        QStatusBar QLabel {{ color: {UI_MUTED}; }}
        QSplitter::handle {{ background: transparent; }}
        /* Karten: Radius 10, Überschrift als Caption (GROSSBUCHSTABEN, SemiBold, tertiär) */
        QGroupBox {{ background: {UI_SUNKEN}; border: 1px solid {stroke}; border-radius: 10px;
                     margin-top: 0; padding: 8px 8px 8px 8px; }}
        QLabel#caption {{ color: {text3}; font-size: 8.25pt; font-weight: 600; letter-spacing: 0.4px;
                          padding: 2px 0 4px 2px; }}
        QLabel {{ background: transparent; }}
        /* Eingabefelder: Fluent TextBox (Unterkante wird beim Fokus zur Akzentlinie) */
        QLineEdit, QSpinBox, QDoubleSpinBox, QDateEdit, QComboBox {{
            background: {UI_RAISED}; color: {UI_TEXT}; border: 1px solid {ctl_stroke};
            border-bottom: 1px solid {ctl_bottom}; border-radius: 4px; padding: 4px 8px;
            min-height: 20px; selection-background-color: {UI_ACCENT}; selection-color: {UI_ON_ACCENT}; }}
        QLineEdit:hover, QSpinBox:hover, QDoubleSpinBox:hover, QDateEdit:hover, QComboBox:hover {{
            background: {hover}; }}
        QLineEdit:focus, QSpinBox:focus, QDoubleSpinBox:focus, QDateEdit:focus, QComboBox:focus {{
            background: {"#ffffff" if light else "#1f1f1f"}; border-bottom: 2px solid {UI_ACCENT};
            padding-bottom: 3px; }}
        QLineEdit:disabled, QSpinBox:disabled, QDoubleSpinBox:disabled, QDateEdit:disabled,
        QComboBox:disabled {{ color: {UI_DISABLED}; background: {sub3}; border-bottom-color: {ctl_stroke}; }}
        QSpinBox::up-button, QDoubleSpinBox::up-button, QDateEdit::up-button,
        QSpinBox::down-button, QDoubleSpinBox::down-button, QDateEdit::down-button {{
            width: 18px; border: none; background: transparent; }}
        QSpinBox::up-button:hover, QDoubleSpinBox::up-button:hover, QDateEdit::up-button:hover,
        QSpinBox::down-button:hover, QDoubleSpinBox::down-button:hover,
        QDateEdit::down-button:hover {{ background: {sub2}; border-radius: 3px; }}
        QSpinBox::up-arrow, QDoubleSpinBox::up-arrow, QDateEdit::up-arrow {{
            image: url(:/up_{SCHEME}.png); width: 10px; height: 10px; }}
        QSpinBox::down-arrow, QDoubleSpinBox::down-arrow, QDateEdit::down-arrow,
        QComboBox::down-arrow {{ image: url(:/down_{SCHEME}.png); width: 10px; height: 10px; }}
        QSpinBox::up-arrow:disabled, QDoubleSpinBox::up-arrow:disabled, QSpinBox::down-arrow:disabled,
        QDoubleSpinBox::down-arrow:disabled {{ image: none; }}
        QComboBox::drop-down, QDateEdit::drop-down {{ border: none; width: 24px; background: transparent; }}
        QComboBox QAbstractItemView {{ background: {glass_dense}; border: 1px solid {ctl_stroke};
            selection-background-color: {sel}; selection-color: {UI_TEXT}; outline: 0; padding: 4px; }}
        /* Schaltflächen */
        QPushButton {{ background: {UI_RAISED}; color: {UI_TEXT}; border: 1px solid {ctl_stroke};
                       border-bottom: 1px solid {ctl_bottom}; border-radius: 4px; padding: 5px 12px;
                       min-height: 20px; }}
        QPushButton[preset="true"] {{ padding: 5px 0; }}
        QPushButton:hover {{ background: {hover}; }}
        QPushButton:pressed {{ background: {press}; color: {UI_MUTED}; }}
        QPushButton:disabled {{ color: {UI_DISABLED}; background: {sub3}; border-color: {ctl_stroke}; }}
        QPushButton:default {{ background: {UI_ACCENT}; color: {UI_ON_ACCENT}; border: 1px solid {UI_ACCENT};
                               font-weight: 600; padding: 5px 16px; }}
        QPushButton:default:hover {{ background: {UI_ACCENT_HOVER}; }}
        QPushButton:default:disabled {{ background: {sub2}; color: {UI_DISABLED}; border-color: {ctl_stroke}; }}
        QToolButton {{ color: {UI_TEXT}; }}
        /* Häkchen */
        QCheckBox {{ spacing: 8px; background: transparent; }}
        QCheckBox::indicator {{ width: 16px; height: 16px; border: 1px solid {"#8a8a8a" if light else "#9a9a9a"};
                                border-radius: 4px; background: {UI_RAISED}; }}
        QCheckBox::indicator:hover {{ background: {hover}; }}
        QCheckBox::indicator:checked {{ background: {UI_ACCENT}; border-color: {UI_ACCENT};
                                        image: url({check}); }}
        QCheckBox::indicator:disabled {{ border-color: {UI_DISABLED}; background: {sub3}; }}
        /* Reiter: Text mit Akzentstrich unter dem gewählten Reiter */
        QTabWidget::pane {{ border: 1px solid {stroke}; border-radius: 10px; background: {UI_SUNKEN};
                            top: -1px; }}
        QTabBar {{ background: transparent; }}
        QTabBar::tab {{ background: transparent; color: {UI_MUTED}; border: none; padding: 8px 14px 9px 14px;
                        margin-right: 2px; border-bottom: 3px solid transparent; }}
        QTabBar::tab:hover {{ color: {UI_TEXT}; background: {sub2}; border-top-left-radius: 6px;
                              border-top-right-radius: 6px; }}
        QTabBar::tab:selected {{ color: {UI_TEXT}; font-weight: 600; border-bottom: 3px solid {UI_ACCENT}; }}
        /* Listen und Bäume: Zeilen mit Radius 6, Auswahl dezent + Akzentmarker */
        QTreeView, QTreeWidget, QTableView, QTableWidget, QListView, QListWidget {{
            background: transparent; color: {UI_TEXT}; border: none; outline: 0;
            selection-background-color: {sel}; selection-color: {UI_TEXT}; }}
        QTreeView::item, QListView::item {{ padding: 4px 4px; border-radius: 6px; margin: 1px 0; }}
        QTreeView::item:hover, QListView::item:hover {{ background: {sub2}; }}
        QTreeView::item:selected, QListView::item:selected {{ background: {sel}; color: {UI_TEXT}; }}
        QTreeView::item:selected:first, QListView::item:selected {{ border-left: 3px solid {UI_ACCENT}; }}
        QTableView::item {{ padding: 4px 6px; border: none; }}
        QTableView::item:hover {{ background: {sub2}; }}
        QTableView::item:selected {{ background: {sel}; color: {UI_TEXT}; }}
        QHeaderView {{ background: transparent; }}
        QHeaderView::section {{ background: transparent; color: {text3}; border: none;
                                border-bottom: 1px solid {ctl_stroke}; padding: 6px 6px; font-size: 8.25pt;
                                font-weight: 600; }}
        QTableCornerButton::section {{ background: transparent; border: none; }}
        /* Bildlaufleisten: schmal wie in Windows 11 */
        QScrollBar:vertical {{ background: transparent; width: 10px; margin: 2px; }}
        QScrollBar:horizontal {{ background: transparent; height: 10px; margin: 2px; }}
        QScrollBar::handle {{ background: {"rgba(0,0,0,90)" if light else "rgba(255,255,255,90)"};
                              border-radius: 3px; min-height: 24px; min-width: 24px; }}
        QScrollBar::handle:hover {{ background: {"rgba(0,0,0,140)" if light else "rgba(255,255,255,140)"}; }}
        QScrollBar::add-line, QScrollBar::sub-line {{ width: 0; height: 0; }}
        QScrollBar::add-page, QScrollBar::sub-page {{ background: transparent; }}
        QGraphicsView {{ background: {UI_CANVAS}; border: 1px solid {stroke}; border-radius: 10px; }}
        QDialog, QMessageBox {{ background: {UI_BG}; }}
    """)


class _GlassFilter(QObject):
    """Runde Ecken für Menüs und Aufklapplisten (Fenster ohne eigenen Rahmen, transparent)."""

    def eventFilter(self, obj, ev):
        if ev.type() == QEvent.Polish and isinstance(obj, QMenu) and not obj.property("_rp_glass"):
            obj.setProperty("_rp_glass", True)
            obj.setWindowFlags(obj.windowFlags() | Qt.FramelessWindowHint | Qt.NoDropShadowWindowHint)
            obj.setAttribute(Qt.WA_TranslucentBackground, True)
        return False


_GLASS_FILTER = _GlassFilter()


def polish_window(win: QWidget):
    """Nach dem Aufbau des Hauptfensters: Kartenüberschriften als Captions (11 px, SemiBold,
    GROSSBUCHSTABEN, tertiär) innerhalb der Karte statt als Rahmentitel."""
    if not FLUENT:
        return
    for g in win.findChildren(QGroupBox):
        title, lay = g.title(), g.layout()
        if not title or lay is None:
            continue
        cap = QLabel(title.upper(), g)
        cap.setObjectName("caption")
        g.setTitle("")
        g.setAccessibleName(title)
        if hasattr(lay, "insertRow"):        # QFormLayout
            lay.insertRow(0, cap)
        else:
            lay.insertWidget(0, cap)
