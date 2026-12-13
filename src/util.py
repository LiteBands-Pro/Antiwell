import webbrowser
import platform
import subprocess
import os
from PyQt6.QtGui import QIcon, QPixmap, QColor
from PyQt6.QtWidgets import QFileDialog, QMessageBox, QDialog, QVBoxLayout, QPushButton, QLabel, QGraphicsColorizeEffect, QTextBrowser
from pathlib import Path
from PyQt6.QtCore import Qt
from i18n import t
import html
import theme

CURRENT_VERSION = "2.1 | BETA"
BASE_DIR = Path(__file__).resolve().parent


def project():
    folder = QFileDialog.getExistingDirectory(None, t("util.venv.choose"))
    if folder:
        try:
            print(f"Folder: {folder}")
            py_bin = "python" if platform.system() == "Windows" else "python3"
            subprocess.run([py_bin, "-m", "venv", ".venv"], cwd=folder, check=True)
            QMessageBox.information(None, t("util.venv.done_title"), t("util.venv.done_body"))
        except Exception as e:
            QMessageBox.critical(None, t("common.error"), t("util.venv.err_cmd", err=e))
    else:
        QMessageBox.critical(None, t("common.error"), t("util.venv.err_dir"))


def docs():
    webbrowser.open("https://github.com/ComicalSoftwares/Antimatter/wiki/Quick-Start-Guide")


def about_window(content, is_html=False):
    dlg = QDialog()
    dlg.resize(650, 550)
    dlg.setWindowTitle(t("util.about.title"))
    dlg.setStyleSheet(theme.dialog)
    layout = QVBoxLayout(dlg)
    icon_path = str(BASE_DIR / "AppIcon.png")
    if os.path.exists(icon_path):
        dlg.setWindowIcon(QIcon(icon_path))
    logo_label = QLabel()
    if os.path.exists(icon_path):
        pixmap = QPixmap(icon_path).scaled(130, 130, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation)
        logo_label.setPixmap(pixmap)
        effect = QGraphicsColorizeEffect(logo_label)
        effect.setColor(QColor("#363636"))
        effect.setStrength(0)
        logo_label.setGraphicsEffect(effect)
    logo_label.setStyleSheet("background: transparent;")
    logo_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
    btn1 = QPushButton(t("common.close"), dlg)
    btn1.setProperty("role", "primary")
    btn2 = QPushButton(t("util.about.repo"), dlg)
    pass
    title_label = QLabel("Antiwell")
    title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
    title_label.setStyleSheet(f"color: {theme.FG_BRIGHT}; font-size: 28px; font-weight: 700; background: transparent;")
    footer_label = QLabel(f"v.{CURRENT_VERSION}")
    footer_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
    footer_label.setStyleSheet(f"color: {theme.ACCENT_BRIGHT}; font-size: 13px; font-weight: 600; background: transparent;")
    footer_label2 = QLabel(t("util.about.license"))
    footer_label2.setAlignment(Qt.AlignmentFlag.AlignCenter)
    footer_label2.setStyleSheet(f"color: {theme.FG_DIM}; font-size: 12px; background: transparent;")
    about_text = QTextBrowser(dlg)
    if is_html:
        about_text.setHtml(content)
    else:
        about_text.setPlainText(content)

    about_text.setReadOnly(True)
    about_text.setStyleSheet(f"font-size: 14px; color: {theme.FG};")
    btn1.clicked.connect(dlg.accept)
    btn2.clicked.connect(lambda: webbrowser.open("https://github.com/LiteBands-Pro/Antiwell/"))
    layout.addWidget(logo_label)
    layout.addWidget(title_label)
    layout.addWidget(footer_label)
    layout.addWidget(footer_label2)
    layout.addWidget(about_text)
    for btn in (btn2, btn1):
        btn.setFixedWidth(360)
        layout.addWidget(btn, alignment=Qt.AlignmentFlag.AlignHCenter)
    dlg.exec()


def about():
    info = str(BASE_DIR / "about.txt")
    try:
        with open(info, "r", encoding="utf-8") as f:
            content = f.read()

        formatted_lines = []
        for line in content.splitlines():
            safe_line = html.escape(line)

            if line.startswith("D"):
                formatted_lines.append(f'<font color="#4ade80"><b>{t("util.about.dev")}</b></font> {safe_line[1:]}')
            elif line.startswith("C"):
                formatted_lines.append(f'<font color="#4ade80"><b>{t("util.about.contrib")}</b></font> {safe_line[1:]}')
            elif line.startswith("T"):
                formatted_lines.append(f'<font color="#f87171"><b>{t("util.about.trans")}</b></font> {safe_line[1:]}')
            else:
                formatted_lines.append(f'<font color="#cfd2dc">{safe_line}</font>')

        html_body = f"<pre style='font-family: JetBrains Mono, Consolas, monospace;'>{'<br>'.join(formatted_lines)}</pre>"
        about_window(html_body, is_html=True)
    except Exception as e:
        about_window(str(e))