from PyQt6.QtCore import Qt, QPointF
from PyQt6.QtGui import QPixmap, QPainter, QRadialGradient, QColor
from PyQt6.QtWidgets import (
    QWidget, QVBoxLayout, QHBoxLayout, QGridLayout, QLabel, QPushButton, QFrame,
    QToolButton, QSizePolicy,
)

import icons
import theme


def _passthrough(label):
    label.setAttribute(Qt.WidgetAttribute.WA_TransparentForMouseEvents, True)
    return label


class ActionCard(QPushButton):
    def __init__(self, icon_name, title, shortcut="", parent=None):
        super().__init__(parent)
        self.setObjectName("ActionCard")
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setMinimumSize(350, 68)
        self.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Fixed)

        row = QHBoxLayout(self)
        row.setContentsMargins(14, 12, 14, 12)
        row.setSpacing(12)

        tile = _passthrough(QLabel())
        tile.setObjectName("CardIcon")
        tile.setFixedSize(40, 40)
        tile.setAlignment(Qt.AlignmentFlag.AlignCenter)
        tile.setPixmap(icons.pixmap(icon_name, theme.ACCENT_BRIGHT, 20))
        self.tile = tile

        self.title = _passthrough(QLabel(title))
        self.title.setObjectName("CardTitle")

        row.addWidget(tile)
        row.addWidget(self.title, 1)
        self.key = None
        if shortcut:
            self.key = _passthrough(QLabel(shortcut))
            self.key.setObjectName("CardKey")
            self.key.setFixedHeight(24)
            self.key.setSizePolicy(QSizePolicy.Policy.Maximum, QSizePolicy.Policy.Fixed)
            self.key.setAlignment(Qt.AlignmentFlag.AlignCenter)
            row.addWidget(self.key, 0, Qt.AlignmentFlag.AlignVCenter)

    def set_title(self, text):
        self.title.setText(text)


# spent way too long on that glow
class WelcomeWidget(QWidget):
    def __init__(self, logo_path, title, subtitle, version, footer, parent=None):
        super().__init__(parent)
        self.setObjectName("Welcome")

        outer = QVBoxLayout(self)
        outer.setContentsMargins(40, 24, 40, 18)
        outer.addStretch(3)

        self.logo = QLabel()
        self.logo.setAlignment(Qt.AlignmentFlag.AlignCenter)
        if logo_path:
            self.logo.setPixmap(QPixmap(logo_path).scaled(
                112, 112, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation))
        outer.addWidget(self.logo)
        outer.addSpacing(14)

        self.title = QLabel(title)
        self.title.setObjectName("WelcomeTitle")
        self.title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.version = QLabel(version)
        self.version.setObjectName("WelcomeVersion")
        self.version.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.subtitle = QLabel(subtitle)
        self.subtitle.setObjectName("WelcomeSub")
        self.subtitle.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.subtitle.setWordWrap(True)
        for w in (self.title, self.version, self.subtitle):
            outer.addWidget(w)
        outer.addSpacing(26)

        holder = QWidget()
        holder.setMaximumWidth(780)
        self.grid = QGridLayout(holder)
        self.grid.setContentsMargins(0, 0, 0, 0)
        self.grid.setHorizontalSpacing(12)
        self.grid.setVerticalSpacing(12)
        outer.addWidget(holder, 0, Qt.AlignmentFlag.AlignHCenter)

        outer.addStretch(4)
        self.footer = QLabel(footer)
        self.footer.setObjectName("WelcomeFoot")
        self.footer.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.footer.setWordWrap(True)
        outer.addWidget(self.footer)

        self.cards = []

    def add_card(self, card):
        i = len(self.cards)
        self.grid.addWidget(card, i // 2, i % 2)
        self.cards.append(card)
        return card

    def paintEvent(self, event):
        p = QPainter(self)
        p.fillRect(self.rect(), QColor(theme.BG))
        c = self.logo.geometry().center()
        g = QRadialGradient(QPointF(c.x(), c.y()), 260)
        glow = QColor(theme.ACCENT)
        glow.setAlpha(36)
        g.setColorAt(0.0, glow)
        glow.setAlpha(0)
        g.setColorAt(1.0, glow)
        p.fillRect(self.rect(), g)
        p.end()


def panel_title(text, on_close=None, extra_buttons=()):
    frame = QFrame()
    frame.setObjectName("PanelTitle")
    frame.setFixedHeight(36)
    row = QHBoxLayout(frame)
    row.setContentsMargins(14, 0, 6, 0)
    row.setSpacing(2)
    label = QLabel(text.upper())
    label.setObjectName("PanelTitleText")
    row.addWidget(label, 1)
    for b in extra_buttons:
        row.addWidget(b)
    if on_close:
        btn = mini_button("x", on_close)
        row.addWidget(btn)
    return frame, label


def mini_button(icon_name, slot, tooltip=""):
    btn = QToolButton()
    btn.setObjectName("MiniBtn")
    btn.setIcon(icons.icon(icon_name, theme.FG_DIM, 16, hover=theme.FG_BRIGHT))
    btn.setCursor(Qt.CursorShape.PointingHandCursor)
    btn.setToolTip(tooltip)
    btn.clicked.connect(lambda *_: slot())
    return btn


class StatusItem(QWidget):
    def __init__(self, icon_name=None, text="", accent=False, parent=None):
        super().__init__(parent)
        row = QHBoxLayout(self)
        row.setContentsMargins(6, 0, 6, 0)
        row.setSpacing(4)
        self.icon = QLabel()
        self.icon.setFixedSize(14, 14)
        if icon_name:
            self.icon.setPixmap(icons.pixmap(icon_name, theme.ACCENT_BRIGHT if accent else theme.FG_DIM, 14, 2.0))
        else:
            self.icon.hide()
        self.text = QLabel(text)
        if accent:
            self.text.setObjectName("StatusAccent")
        row.addWidget(self.icon)
        row.addWidget(self.text)

    def set_text(self, text):
        self.text.setText(text)
