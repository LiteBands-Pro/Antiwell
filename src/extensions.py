"""Python extensions: <config>/extensions/<name>/main.py with an activate(api) function."""
import importlib.util
import json
import traceback

from PyQt6.QtCore import QUrl
from PyQt6.QtGui import QDesktopServices
from PyQt6.QtWidgets import QMessageBox

import settings
from i18n import t

FOLDER = settings.PATH.parent / "extensions"
STATE = settings.PATH.parent / "extensions.json"

EXAMPLE = '''# api.add_command(title, fn)  api.on_save(fn)  api.message(text)
# api.text()  api.selection()  api.insert(text)  api.path()  api.project()
def activate(api):
    def count():
        api.message(f"{len(api.text().splitlines())} lines")

    api.add_command("Count lines", count)
'''


class Api:
    def __init__(self, window):
        self._window = window
        self.commands = []
        self.save_hooks = []

    def add_command(self, title, fn):
        self.commands.append((str(title), fn))

    def on_save(self, fn):
        self.save_hooks.append(fn)

    def message(self, text):
        QMessageBox.information(self._window, "Antiwell", str(text))

    def text(self):
        ed = self._window.get_current_editor()
        return ed.get() if ed else ""

    def selection(self):
        ed = self._window.get_current_editor()
        return ed.text.textCursor().selectedText().replace("\\u2029", "\\n") if ed else ""

    def insert(self, text):
        ed = self._window.get_current_editor()
        if ed:
            ed.text.textCursor().insertText(str(text))

    def path(self):
        return self._window.get_current_path()

    def project(self):
        return self._window.project_root

    def safe(self, fn, *args):
        try:
            fn(*args)
        except Exception:
            QMessageBox.warning(self._window, t("ext.error"), traceback.format_exc(limit=3))


def installed():
    if not FOLDER.is_dir():
        return []
    return sorted(p.name for p in FOLDER.iterdir() if (p / "main.py").is_file())


def enabled():
    try:
        return set(json.loads(STATE.read_text(encoding="utf-8")))
    except (OSError, ValueError, TypeError):
        return set()


def _save_enabled(names):
    STATE.parent.mkdir(parents=True, exist_ok=True)
    STATE.write_text(json.dumps(sorted(names)), encoding="utf-8")


def load(window):
    api = Api(window)
    for name in installed():
        if name not in enabled():
            continue

        def run(name=name):
            spec = importlib.util.spec_from_file_location(f"antiwell_ext_{name}", FOLDER / name / "main.py")
            module = importlib.util.module_from_spec(spec)
            spec.loader.exec_module(module)
            module.activate(api)

        api.safe(run)
    return api


def set_enabled(window, name, on):
    if on and QMessageBox.question(window, name, t("ext.trust", name=name)) != QMessageBox.StandardButton.Yes:
        return
    names = enabled()
    names.add(name) if on else names.discard(name)
    _save_enabled(names)
    window.reload_extensions()


def open_folder():
    example = FOLDER / "line-count" / "main.py"
    if not FOLDER.exists():
        example.parent.mkdir(parents=True)
        example.write_text(EXAMPLE, encoding="utf-8")
    QDesktopServices.openUrl(QUrl.fromLocalFile(str(FOLDER)))


def fill_menu(window, menu):
    menu.clear()
    for title, fn in window.extensions.commands:
        menu.addAction(title, lambda fn=fn: window.extensions.safe(fn))
    if window.extensions.commands:
        menu.addSeparator()
    active = enabled()
    for name in installed():
        action = menu.addAction(name)
        action.setCheckable(True)
        action.setChecked(name in active)
        action.triggered.connect(lambda on, name=name: set_enabled(window, name, on))
    menu.addSeparator()
    menu.addAction(t("ext.open_folder"), open_folder)
    menu.addAction(t("ext.reload"), window.reload_extensions)
