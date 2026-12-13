import hashlib
import json
import os
import re
import subprocess
import sys
import tempfile
import urllib.request
import webbrowser

from PyQt6.QtCore import QThread, Qt, pyqtSignal
from PyQt6.QtWidgets import QMessageBox, QProgressDialog

import task
import util
from i18n import t

API = "https://api.github.com/repos/LiteBands-Pro/Antiwell/releases/latest"
PAGE = "https://github.com/LiteBands-Pro/Antiwell/releases/latest"
ASSET = "antiwell_setup.exe" if sys.platform == "win32" else "Antiwell"
_active = set()


class _Job(QThread):
    ok = pyqtSignal(object)
    failed = pyqtSignal(str)

    def __init__(self, fn):
        super().__init__()
        self.fn = fn

    def run(self):
        try:
            self.ok.emit(self.fn())
        except Exception as e:
            self.failed.emit(str(e))


def _start(fn, on_ok, on_fail):
    job = _Job(fn)
    _active.add(job)
    job.ok.connect(on_ok)
    job.failed.connect(on_fail)
    job.finished.connect(lambda: _active.discard(job))
    job.start()


def version_tuple(text):
    nums = [int(n) for n in re.findall(r"\d+", text)]
    while nums and nums[-1] == 0:
        nums.pop()
    return tuple(nums)


def _latest():
    with urllib.request.urlopen(API, timeout=10) as resp:
        return json.load(resp)


def _download(asset, folder):
    digest = asset.get("digest") or ""
    if not digest.startswith("sha256:"):
        raise ValueError("release asset has no SHA-256 digest")
    fd, path = tempfile.mkstemp(dir=folder, suffix="-" + asset["name"])
    try:
        sha = hashlib.sha256()
        with os.fdopen(fd, "wb") as out, urllib.request.urlopen(asset["browser_download_url"], timeout=30) as resp:
            while chunk := resp.read(1 << 16):
                sha.update(chunk)
                out.write(chunk)
        if sha.hexdigest() != digest[7:]:
            raise ValueError("checksum mismatch")
    except BaseException:
        os.unlink(path)
        raise
    return path


def check(window, quiet=False):
    def fail(err):
        if not quiet:
            QMessageBox.warning(window, t("util.update.fail_title"), t("util.update.fail_body", err=err))

    def found(data):
        tag = data.get("tag_name", "")
        if version_tuple(tag) <= version_tuple(util.CURRENT_VERSION):
            if not quiet:
                QMessageBox.information(window, t("util.update.title"), t("util.update.up_to_date"))
            return
        asset = next((a for a in data.get("assets", []) if a["name"] == ASSET), None)
        can_install = asset and getattr(sys, "frozen", False) and not task.is_sandboxed() \
            and sys.platform in ("win32", "linux")
        question = t("util.update.install_q" if can_install else "util.update.open_q", ver=tag)
        if QMessageBox.question(window, t("util.update.avail_title"), question) != QMessageBox.StandardButton.Yes:
            return
        if can_install:
            _install(window, asset)
        else:
            webbrowser.open(PAGE)

    _start(_latest, found, fail)


def _install(window, asset):
    windows = sys.platform == "win32"
    folder = None if windows else os.path.dirname(sys.executable)
    progress = QProgressDialog(t("util.update.downloading"), None, 0, 0, window)
    progress.setWindowModality(Qt.WindowModality.ApplicationModal)
    progress.show()

    def done(path):
        progress.close()
        try:
            if windows:
                if window.close():  # asks about unsaved files first
                    subprocess.Popen([path])
            else:
                os.chmod(path, 0o755)
                os.replace(path, sys.executable)
                QMessageBox.information(window, t("util.update.title"), t("util.update.restart"))
        except OSError as e:
            fail(str(e))

    def fail(err):
        progress.close()
        QMessageBox.warning(window, t("util.update.fail_title"), t("util.update.fail_body", err=err))

    _start(lambda: _download(asset, folder), done, fail)
