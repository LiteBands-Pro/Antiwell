# i worked hard on this, pls accept pr
from string import Template
from pathlib import Path

from PyQt6.QtGui import QFont

ASSETS = (Path(__file__).resolve().parent / "assets").as_posix()

BG_DEEP = "#0f0f13"
BG_ALT = "#131318"
BG = "#17171c"
BG_TERM = "#121217"
BG_RAISED = "#1d1d24"
BG_HOVER = "#262630"
BG_PRESSED = "#2e2e3a"
BG_CHROME = BG_DEEP
BG_PANEL = BG_RAISED
BG_MENU = BG_RAISED

BORDER = "#25252f"
BORDER_STRONG = "#34343f"

FG = "#cfd2dc"
FG_BRIGHT = "#f1f2f7"
FG_DIM = "#8d90a0"
FG_MUTED = "#5b5e6e"
GUTTER = FG_MUTED

ACCENT = "#7c3aed"
ACCENT_HOVER = "#8b4df0"
ACCENT_PRESSED = "#6b2fd4"
ACCENT_BRIGHT = "#b79cff"
ACCENT_TINT = "#2a2045"
ACCENT_SOFT = "#9d8cc4"

SELECTION = "#3a2d63"
CURRENT_LINE = "#1c1c23"
BRACKET = "#40386b"
FIND_HIT = "#4d3d80"
GUTTER_NUM = "#4a4c5a"

ERROR = "#f87171"
WARN = "#fbbf24"
OK = "#4ade80"
INFO = "#7aa2f7"

SYNTAX = {
    "kw": "#c678dd", "const": "#d19a66", "builtin": "#e5c07b", "func": "#61afef",
    "defn": "#61afef", "cls": "#e5c07b", "str": "#98c379", "comment": "#667085",
    "num": "#d19a66", "deco": "#56b6c2", "self": "#e06c75",
}

MONO_FAMILIES = ["JetBrains Mono", "Cascadia Mono", "Consolas", "DejaVu Sans Mono", "Menlo", "Monospace"]
UI_FAMILIES = ["Inter", "Segoe UI Variable Text", "Segoe UI", "SF Pro Text", "Cantarell", "Ubuntu", "Noto Sans", "Sans Serif"]

def mono_font(size=13):
    f = QFont()
    f.setFamilies(MONO_FAMILIES)
    f.setPointSize(size)
    f.setStyleHint(QFont.StyleHint.Monospace)
    f.setFixedPitch(True)
    return f

def ui_font(size=10):
    f = QFont()
    f.setFamilies(UI_FAMILIES)
    f.setPointSize(size)
    f.setStyleHint(QFont.StyleHint.SansSerif)
    return f

_TOKENS = {k: v for k, v in dict(globals()).items() if k.isupper() and isinstance(v, str)}

def _q(qss):
    return Template(qss).safe_substitute(_TOKENS)

app = _q("""
* { outline: 0; }

QMainWindow, QDialog { background: $BG_DEEP; }
QWidget { color: $FG; }
QLabel { background: transparent; }
QToolTip {
    background: $BG_RAISED; color: $FG_BRIGHT; border: 1px solid $BORDER_STRONG;
    border-radius: 6px; padding: 5px 8px;
}

QMenuBar { background: $BG_DEEP; color: $FG_DIM; padding: 3px 8px; border: none; }
QMenuBar::item { padding: 5px 10px; margin: 0 1px; border-radius: 6px; background: transparent; }
QMenuBar::item:selected { background: $BG_HOVER; color: $FG_BRIGHT; }
QMenuBar::item:pressed { background: $BG_PRESSED; }

QMenu {
    background: $BG_RAISED; color: $FG; border: 1px solid $BORDER_STRONG;
    border-radius: 10px; padding: 6px;
}
QMenu::item { padding: 7px 28px 7px 14px; border-radius: 6px; margin: 1px 0; background: transparent; min-width: 150px; }
QMenu::item:selected { background: $ACCENT_TINT; color: $FG_BRIGHT; }
QMenu::item:disabled { color: $FG_MUTED; background: transparent; }
QMenu::separator { height: 1px; background: $BORDER; margin: 5px 8px; }
QMenu::indicator { width: 14px; height: 14px; margin-left: 6px; }

QScrollBar:vertical { background: transparent; width: 12px; margin: 0; border: none; }
QScrollBar:horizontal { background: transparent; height: 12px; margin: 0; border: none; }
QScrollBar::handle:vertical { background: #2c2c37; border-radius: 4px; min-height: 32px; margin: 2px 2px; }
QScrollBar::handle:horizontal { background: #2c2c37; border-radius: 4px; min-width: 32px; margin: 2px 2px; }
QScrollBar::handle:vertical:hover, QScrollBar::handle:horizontal:hover { background: #42424f; }
QScrollBar::handle:vertical:pressed, QScrollBar::handle:horizontal:pressed { background: $ACCENT; }
QScrollBar::add-line, QScrollBar::sub-line, QScrollBar::add-page, QScrollBar::sub-page {
    background: none; border: none; width: 0; height: 0;
}

QMainWindow::separator { background: $BG_DEEP; width: 4px; height: 4px; }
QMainWindow::separator:hover { background: $ACCENT; }
QSplitter::handle { background: $BG_DEEP; }
QSplitter::handle:vertical { height: 4px; }
QSplitter::handle:horizontal { width: 4px; }
QSplitter::handle:hover { background: $ACCENT; }

QPushButton {
    background: $BG_RAISED; color: $FG; border: 1px solid $BORDER_STRONG;
    border-radius: 8px; padding: 6px 14px; min-height: 18px;
}
QPushButton:hover { background: $BG_HOVER; color: $FG_BRIGHT; }
QPushButton:pressed { background: $BG_PRESSED; }
QPushButton:disabled { color: $FG_MUTED; background: $BG_ALT; }
QPushButton:default, QPushButton[role="primary"] {
    background: $ACCENT; border: 1px solid $ACCENT; color: #ffffff; font-weight: 600;
}
QPushButton:default:hover, QPushButton[role="primary"]:hover { background: $ACCENT_HOVER; border-color: $ACCENT_HOVER; }
QPushButton:default:pressed, QPushButton[role="primary"]:pressed { background: $ACCENT_PRESSED; }
QPushButton[role="ghost"] { background: transparent; border: 1px solid transparent; color: $FG; }
QPushButton[role="ghost"]:hover { background: $BG_HOVER; border-color: $BORDER; color: $FG_BRIGHT; }
QPushButton[role="ghost"]:pressed { background: $BG_PRESSED; }
QPushButton[role="ghost"]:checked { background: $ACCENT_TINT; border-color: #4a3a7a; color: $ACCENT_BRIGHT; }
QPushButton[role="danger"] { background: transparent; color: $ERROR; border: 1px solid $BORDER_STRONG; }
QPushButton[role="danger"]:hover { background: #3a1d24; border-color: $ERROR; }

QToolButton {
    background: transparent; color: $FG; border: none; border-radius: 8px; padding: 6px;
}
QToolButton:hover { background: $BG_HOVER; }
QToolButton:pressed { background: $BG_PRESSED; }
QToolButton:checked { background: $ACCENT_TINT; color: $ACCENT_BRIGHT; }

QLineEdit, QSpinBox, QComboBox, QFontComboBox {
    background: $BG; color: $FG_BRIGHT; border: 1px solid $BORDER_STRONG; border-radius: 8px;
    padding: 6px 10px; min-height: 18px; selection-background-color: $SELECTION;
}
QLineEdit:hover, QSpinBox:hover, QComboBox:hover { border-color: #46465a; }
QLineEdit:focus, QSpinBox:focus, QComboBox:focus, QFontComboBox:focus { border-color: $ACCENT; }
QLineEdit:disabled { color: $FG_MUTED; }
QTextBrowser { background: $BG; color: $FG; border: 1px solid $BORDER; border-radius: 10px; padding: 8px;
    selection-background-color: $SELECTION; }

QCheckBox { spacing: 9px; color: $FG; background: transparent; }
QCheckBox::indicator { width: 16px; height: 16px; border: 1px solid #46465a; border-radius: 5px; background: $BG; }
QCheckBox::indicator:hover { border-color: $ACCENT_BRIGHT; }
QCheckBox::indicator:checked { background: $ACCENT; border-color: $ACCENT; image: url($ASSETS_DIR/check.svg); }

QComboBox::drop-down, QFontComboBox::drop-down { subcontrol-origin: padding; subcontrol-position: center right; width: 26px; border: none; }
QComboBox::down-arrow, QFontComboBox::down-arrow { image: url($ASSETS_DIR/chevron-down.svg); width: 10px; height: 6px; }
QComboBox QAbstractItemView, QFontComboBox QAbstractItemView {
    background: $BG_RAISED; color: $FG; border: 1px solid $BORDER_STRONG; border-radius: 8px;
    selection-background-color: $ACCENT_TINT; selection-color: $FG_BRIGHT; padding: 4px; outline: 0;
}
QSpinBox::up-button, QSpinBox::down-button { subcontrol-origin: border; width: 20px; border: none; background: transparent; }
QSpinBox::up-button { subcontrol-position: top right; }
QSpinBox::down-button { subcontrol-position: bottom right; }
QSpinBox::up-arrow { image: url($ASSETS_DIR/chevron-up.svg); width: 10px; height: 6px; }
QSpinBox::down-arrow { image: url($ASSETS_DIR/chevron-down.svg); width: 10px; height: 6px; }

QMessageBox, QInputDialog { background: $BG_ALT; }
QMessageBox QLabel, QInputDialog QLabel { color: $FG; font-size: 13px; }
QMessageBox QPushButton, QInputDialog QPushButton { min-width: 76px; }
QGroupBox {
    color: $ACCENT_BRIGHT; border: 1px solid $BORDER; border-radius: 10px;
    margin-top: 14px; padding: 16px 12px 10px 12px; font-weight: 600; background: $BG_ALT;
}
QGroupBox::title { subcontrol-origin: margin; left: 14px; padding: 0 6px; }

QTableWidget {
    background: $BG; color: $FG; gridline-color: $BORDER; border: 1px solid $BORDER;
    border-radius: 10px; selection-background-color: $ACCENT_TINT; selection-color: $FG_BRIGHT;
}
QTableWidget::item { padding: 4px 6px; border: none; }
QHeaderView::section {
    background: $BG_RAISED; color: $FG_DIM; padding: 7px 8px; border: none;
    border-bottom: 1px solid $BORDER; font-weight: 600;
}

QToolBar#Header { background: $BG_DEEP; border: none; border-bottom: 1px solid $BORDER; padding: 6px 12px; spacing: 6px; }
QLabel#HeaderTitle { color: $FG_BRIGHT; font-size: 15px; font-weight: 700; }
QLabel#HeaderVersion { color: $FG_DIM; font-size: 11px; }
QLabel#ProjectChip {
    background: $BG_RAISED; color: $FG; border: 1px solid $BORDER; border-radius: 8px;
    padding: 5px 12px; font-size: 12px;
}

QToolBar#Activity { background: $BG_ALT; border: none; border-right: 1px solid $BORDER; padding: 8px 4px; spacing: 4px; }
QToolButton#ActivityBtn {
    background: transparent; border: none; border-left: 2px solid transparent;
    border-radius: 0; padding: 10px 11px; margin: 0;
}
QToolButton#ActivityBtn:hover { background: $BG_HOVER; }
QToolButton#ActivityBtn:checked { background: $BG_RAISED; border-left: 2px solid $ACCENT; }

QDockWidget { border: none; }
QFrame#SidebarTitle { background: $BG_ALT; border: none; border-bottom: 1px solid $BORDER; }
QLabel#SidebarTitleText { color: $FG_DIM; font-size: 11px; font-weight: 700; letter-spacing: 1px; }
QToolButton#MiniBtn { padding: 4px; border-radius: 6px; }
QFrame#SidebarEmpty { background: $BG_ALT; }
QLabel#EmptyTitle { color: $FG; font-size: 14px; font-weight: 600; }
QLabel#EmptyText { color: $FG_DIM; font-size: 12px; }

QTreeView {
    background: $BG_ALT; color: $FG; border: none; font-size: 13px; show-decoration-selected: 1;
    padding-top: 4px; alternate-background-color: $BG_ALT;
}
QTreeView::item { padding: 4px 4px; border: none; }
QTreeView::item:hover { background: $BG_HOVER; }
QTreeView::item:selected, QTreeView::item:selected:active { background: $ACCENT_TINT; color: $FG_BRIGHT; }
QTreeView::branch { background: transparent; }
QTreeView::branch:hover { background: $BG_HOVER; }
QTreeView::branch:selected { background: $ACCENT_TINT; }
QTreeView::branch:has-children:!has-siblings:closed,
QTreeView::branch:closed:has-children:has-siblings { image: url($ASSETS_DIR/branch-closed.svg); }
QTreeView::branch:open:has-children:!has-siblings,
QTreeView::branch:open:has-children:has-siblings { image: url($ASSETS_DIR/branch-open.svg); }

QTabWidget::pane { border: none; background: $BG; top: 0; }
QTabBar { background: $BG_DEEP; qproperty-drawBase: 0; }
QTabBar::tab {
    background: transparent; color: $FG_DIM; padding: 9px 12px 9px 16px; border: none;
    border-right: 1px solid $BORDER; border-top: 2px solid transparent; min-width: 84px; font-size: 13px;
}
QTabBar::tab:hover { background: $BG_ALT; color: $FG; }
QTabBar::tab:selected { background: $BG; color: $FG_BRIGHT; border-top: 2px solid $ACCENT; }

QStatusBar { background: $BG_DEEP; color: $FG_DIM; border-top: 1px solid $BORDER; font-size: 12px; }
QStatusBar::item { border: none; }
QStatusBar QLabel { color: $FG_DIM; padding: 0 9px; font-size: 12px; }
QLabel#StatusAccent { color: $ACCENT_BRIGHT; }

QFrame#TerminalPanel { background: $BG_TERM; border: none; }
QFrame#PanelTitle { background: $BG_ALT; border-bottom: 1px solid $BORDER; }
QLabel#PanelTitleText { color: $FG_DIM; font-size: 11px; font-weight: 700; letter-spacing: 1px; }

QLabel#WelcomeTitle { color: $FG_BRIGHT; font-size: 34px; font-weight: 700; }
QLabel#WelcomeSub { color: $FG_DIM; font-size: 14px; }
QLabel#WelcomeFoot { color: $FG_MUTED; font-size: 12px; }
QLabel#WelcomeVersion { color: $ACCENT_BRIGHT; font-size: 12px; font-weight: 600; }
QPushButton#ActionCard {
    background: $BG_RAISED; border: 1px solid $BORDER; border-radius: 12px; text-align: left; padding: 0; min-height: 68px;
}
QPushButton#ActionCard:hover { background: $BG_HOVER; border-color: $ACCENT; }
QPushButton#ActionCard:pressed { background: $BG_PRESSED; }
QLabel#CardIcon { background: $ACCENT_TINT; border-radius: 9px; }
QLabel#CardTitle { color: $FG_BRIGHT; font-size: 14px; font-weight: 600; }
QLabel#CardKey {
    color: $FG_DIM; background: $BG_ALT; border: 1px solid $BORDER; border-radius: 6px;
    padding: 2px 7px; font-size: 11px;
}
""".replace("$ASSETS_DIR", ASSETS))

context_menu = _q("""
QMenu { background: $BG_RAISED; color: $FG; border: 1px solid $BORDER_STRONG; border-radius: 10px; padding: 6px; }
QMenu::item { padding: 7px 28px 7px 14px; border-radius: 6px; margin: 1px 0; background: transparent; min-width: 150px; }
QMenu::item:selected { background: $ACCENT_TINT; color: $FG_BRIGHT; }
QMenu::item:disabled { color: $FG_MUTED; }
QMenu::separator { height: 1px; background: $BORDER; margin: 5px 8px; }
""")

close = _q("""
QPushButton {
    background: transparent; color: $FG_MUTED; border: none; border-radius: 5px;
    font-size: 15px; font-weight: 600; padding: 0; min-height: 0;
}
QPushButton:hover { background: $BG_PRESSED; color: $FG_BRIGHT; }
""")

code = _q("""
QPlainTextEdit {
    background-color: $BG; color: $FG; border: none; border-radius: 0;
    padding-top: 6px; selection-background-color: $SELECTION; selection-color: $FG_BRIGHT;
}
""")

findbar = _q("""
FindBar { background: $BG_RAISED; border-bottom: 1px solid $BORDER; }
FindBar QLineEdit { background: $BG; color: $FG_BRIGHT; border: 1px solid $BORDER_STRONG; border-radius: 7px; padding: 4px 10px; }
FindBar QLineEdit:focus { border-color: $ACCENT; }
FindBar QLabel { color: $FG_DIM; font-size: 12px; }
""")

popup = _q("""
QListWidget {
    background: $BG_RAISED; color: $FG; border: 1px solid $BORDER_STRONG; border-radius: 10px;
    padding: 4px; outline: 0; font-family: 'JetBrains Mono', 'Cascadia Mono', Consolas, 'DejaVu Sans Mono', monospace; font-size: 12px;
}
QListWidget::item { padding: 5px 10px; border-radius: 6px; margin: 1px 0; }
QListWidget::item:hover { background: $BG_HOVER; }
QListWidget::item:selected { background: $ACCENT_TINT; color: $FG_BRIGHT; }
""")

git_tab = _q("""
QTabWidget::pane { border: 1px solid $BORDER; background: $BG; border-radius: 10px; top: -1px; }
QTabBar { background: transparent; }
QTabBar::tab {
    background: transparent; color: $FG_DIM; padding: 8px 16px; margin-right: 4px;
    border: none; border-bottom: 2px solid transparent; border-top: none; min-width: 0;
}
QTabBar::tab:hover { color: $FG; background: transparent; }
QTabBar::tab:selected { color: $FG_BRIGHT; background: transparent; border-bottom: 2px solid $ACCENT; border-top: none; }
""")

diff_browser = _q("""
background-color: $BG_TERM; color: $FG; border: 1px solid $BORDER; font-family: 'JetBrains Mono', Consolas, 'DejaVu Sans Mono', monospace;
font-size: 12px; border-radius: 10px;""")

log_browser = _q("""
background-color: $BG_TERM; color: $FG; border: 1px solid $BORDER; font-family: 'JetBrains Mono', Consolas, 'DejaVu Sans Mono', monospace;
font-size: 12px; border-radius: 10px;""")

dialog = _q("QDialog { background: $BG_ALT; color: $FG; }")
hint = _q("color: $FG_MUTED; font-size: 12px;")

flat_button_style = _q("""
QToolButton { background: transparent; color: $FG_DIM; border: none; padding: 5px 8px; border-radius: 7px; font-size: 13px; }
QToolButton:hover { background: $BG_HOVER; color: $FG_BRIGHT; }
QToolButton:pressed { background: $BG_PRESSED; }
QToolButton:checked { background: $ACCENT_TINT; color: $ACCENT_BRIGHT; }
""")
