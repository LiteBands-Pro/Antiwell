from PyQt6.QtCore import Qt, QByteArray, QSize
from PyQt6.QtGui import QIcon, QPixmap, QPainter, QColor
from PyQt6.QtSvg import QSvgRenderer
from PyQt6.QtWidgets import QFileIconProvider
from PyQt6.QtCore import QFileInfo

import theme

_PATHS = {
    "files": '<path d="M20 20a2 2 0 0 0 2-2V8a2 2 0 0 0-2-2h-7.9a2 2 0 0 1-1.69-.9L9.6 3.9A2 2 0 0 0 7.93 3H4a2 2 0 0 0-2 2v13a2 2 0 0 0 2 2Z"/>',
    "search": '<circle cx="11" cy="11" r="7"/><path d="m21 21-4.3-4.3"/>',
    "git": '<circle cx="6" cy="6" r="2.5"/><circle cx="6" cy="18" r="2.5"/><circle cx="18" cy="8" r="2.5"/><path d="M6 8.5v7"/><path d="M18 10.5c0 4-6 3-11.2 5.6"/>',
    "branch": '<line x1="6" y1="3" x2="6" y2="15"/><circle cx="18" cy="6" r="3"/><circle cx="6" cy="18" r="3"/><path d="M18 9a9 9 0 0 1-9 9"/>',
    "play": '<path d="M7 4.5v15a1 1 0 0 0 1.5.86l12.4-7.5a1 1 0 0 0 0-1.72L8.5 3.64A1 1 0 0 0 7 4.5Z" fill="currentColor"/>',
    "bug": '<path d="m8 2 1.9 1.9"/><path d="M14.1 3.9 16 2"/><path d="M9 7.1V6a3 3 0 0 1 6 0v1.1"/><path d="M12 20c-3.3 0-6-2.7-6-6v-3a4 4 0 0 1 4-4h4a4 4 0 0 1 4 4v3c0 3.3-2.7 6-6 6"/><path d="M12 20v-9"/><path d="M6.5 13H2"/><path d="M22 13h-4.5"/><path d="M6 8 3.5 6.5"/><path d="m18 8 2.5-1.5"/><path d="M6 18 3.5 19.5"/><path d="m18 18 2.5 1.5"/>',
    "hammer": '<path d="m15 12-8.4 8.4a2.1 2.1 0 0 1-3-3L12 9"/><path d="M17.6 15 22 10.6l-3.6-3.6L14 11.4"/><path d="m16 7 2-2 4 4-2 2"/><path d="m9 4 5-2 3 3-1 .6"/>',
    "terminal": '<polyline points="4 17 10 11 4 5"/><line x1="12" y1="19" x2="20" y2="19"/>',
    "settings": '<path d="M12.2 2h-.4a2 2 0 0 0-2 2v.2a2 2 0 0 1-1 1.7l-.4.3a2 2 0 0 1-2 0l-.2-.1a2 2 0 0 0-2.7.7l-.2.4a2 2 0 0 0 .7 2.7l.2.1a2 2 0 0 1 1 1.7v.5a2 2 0 0 1-1 1.8l-.2.1a2 2 0 0 0-.7 2.7l.2.4a2 2 0 0 0 2.7.7l.2-.1a2 2 0 0 1 2 0l.4.3a2 2 0 0 1 1 1.7v.2a2 2 0 0 0 2 2h.4a2 2 0 0 0 2-2v-.2a2 2 0 0 1 1-1.7l.4-.3a2 2 0 0 1 2 0l.2.1a2 2 0 0 0 2.7-.7l.2-.4a2 2 0 0 0-.7-2.7l-.2-.1a2 2 0 0 1-1-1.8v-.5a2 2 0 0 1 1-1.7l.2-.1a2 2 0 0 0 .7-2.7l-.2-.4a2 2 0 0 0-2.7-.7l-.2.1a2 2 0 0 1-2 0l-.4-.3a2 2 0 0 1-1-1.7V4a2 2 0 0 0-2-2Z"/><circle cx="12" cy="12" r="3"/>',
    "info": '<circle cx="12" cy="12" r="10"/><path d="M12 16v-4"/><path d="M12 8h.01"/>',
    "folder-open": '<path d="m6 14 1.5-2.9A2 2 0 0 1 9.24 10H20a2 2 0 0 1 1.94 2.5l-1.54 6a2 2 0 0 1-1.95 1.5H4a2 2 0 0 1-2-2V5a2 2 0 0 1 2-2h3.9a2 2 0 0 1 1.69.9l.81 1.2a2 2 0 0 0 1.67.9H18a2 2 0 0 1 2 2v2"/>',
    "folder": '<path d="M20 20a2 2 0 0 0 2-2V8a2 2 0 0 0-2-2h-7.9a2 2 0 0 1-1.69-.9L9.6 3.9A2 2 0 0 0 7.93 3H4a2 2 0 0 0-2 2v13a2 2 0 0 0 2 2Z"/>',
    "file": '<path d="M15 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V7Z"/><path d="M14 2v4a2 2 0 0 0 2 2h4"/>',
    "file-plus": '<path d="M15 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V7Z"/><path d="M14 2v4a2 2 0 0 0 2 2h4"/><path d="M12 18v-6"/><path d="M9 15h6"/>',
    "folder-plus": '<path d="M12 10v6"/><path d="M9 13h6"/><path d="M20 20a2 2 0 0 0 2-2V8a2 2 0 0 0-2-2h-7.9a2 2 0 0 1-1.69-.9L9.6 3.9A2 2 0 0 0 7.93 3H4a2 2 0 0 0-2 2v13a2 2 0 0 0 2 2Z"/>',
    "refresh": '<path d="M3 12a9 9 0 0 1 9-9 9.75 9.75 0 0 1 6.74 2.74L21 8"/><path d="M21 3v5h-5"/><path d="M21 12a9 9 0 0 1-9 9 9.75 9.75 0 0 1-6.74-2.74L3 16"/><path d="M8 16H3v5"/>',
    "x": '<path d="M18 6 6 18"/><path d="m6 6 12 12"/>',
    "code": '<polyline points="16 18 22 12 16 6"/><polyline points="8 6 2 12 8 18"/>',
    "markdown": '<rect x="2" y="5" width="20" height="14" rx="2"/><path d="M6 15V9l3 3 3-3v6"/><path d="m17 12-2 0"/><path d="m17 15 2-3h-4"/>',
    "image": '<rect x="3" y="3" width="18" height="18" rx="2"/><circle cx="9" cy="9" r="2"/><path d="m21 15-3.1-3.1a2 2 0 0 0-2.8 0L6 21"/>',
    "braces": '<path d="M8 3H7a2 2 0 0 0-2 2v5a2 2 0 0 1-2 2 2 2 0 0 1 2 2v5c0 1.1.9 2 2 2h1"/><path d="M16 21h1a2 2 0 0 0 2-2v-5c0-1.1.9-2 2-2a2 2 0 0 1-2-2V5a2 2 0 0 0-2-2h-1"/>',
    "text": '<path d="M17 6.1H3"/><path d="M21 12.1H3"/><path d="M15.1 18H3"/>',
    "bug-play": '<path d="m8 2 1.9 1.9"/><path d="M14.1 3.9 16 2"/><path d="M9 7.1V6a3 3 0 0 1 6 0v1.1"/><path d="M12 20c-3.3 0-6-2.7-6-6v-3a4 4 0 0 1 4-4h4a4 4 0 0 1 4 4v3c0 3.3-2.7 6-6 6"/><path d="M12 20v-9"/><path d="M6.5 13H2"/><path d="M22 13h-4.5"/>',
    "clone": '<path d="M12 15V3"/><path d="M21 15v4a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2v-4"/><path d="m7 10 5 5 5-5"/>',
}


def _svg(name, color, size, stroke=1.9):
    body = _PATHS.get(name, _PATHS["file"]).replace("currentColor", color)
    return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{size}" height="{size}" viewBox="0 0 24 24" '
            f'fill="none" stroke="{color}" stroke-width="{stroke}" stroke-linecap="round" '
            f'stroke-linejoin="round">{body}</svg>')


def pixmap(name, color=theme.FG_DIM, size=20, stroke=1.9):
    dpr = 2.0
    px = QPixmap(int(size * dpr), int(size * dpr))
    px.fill(Qt.GlobalColor.transparent)
    p = QPainter(px)
    p.setRenderHint(QPainter.RenderHint.Antialiasing)
    QSvgRenderer(QByteArray(_svg(name, color, size, stroke).encode())).render(p)
    p.end()
    px.setDevicePixelRatio(dpr)
    return px


def icon(name, color=theme.FG_DIM, size=20, hover=None, checked=None, stroke=1.9):
    ic = QIcon()
    ic.addPixmap(pixmap(name, color, size, stroke), QIcon.Mode.Normal, QIcon.State.Off)
    ic.addPixmap(pixmap(name, hover or color, size, stroke), QIcon.Mode.Active, QIcon.State.Off)
    on = checked or hover or color
    ic.addPixmap(pixmap(name, on, size, stroke), QIcon.Mode.Normal, QIcon.State.On)
    ic.addPixmap(pixmap(name, on, size, stroke), QIcon.Mode.Active, QIcon.State.On)
    ic.addPixmap(pixmap(name, theme.FG_MUTED, size, stroke), QIcon.Mode.Disabled, QIcon.State.Off)
    return ic


_EXT_STYLE = {
    ".py": ("code", "#7aa2f7"), ".pyw": ("code", "#7aa2f7"), ".pyi": ("code", "#7aa2f7"),
    ".md": ("markdown", "#b79cff"), ".markdown": ("markdown", "#b79cff"),
    ".json": ("braces", "#e5c07b"), ".toml": ("braces", "#e5c07b"), ".yml": ("braces", "#e5c07b"), ".yaml": ("braces", "#e5c07b"),
    ".txt": ("text", "#8d90a0"), ".log": ("text", "#8d90a0"),
    ".png": ("image", "#56b6c2"), ".jpg": ("image", "#56b6c2"), ".jpeg": ("image", "#56b6c2"),
    ".gif": ("image", "#56b6c2"), ".svg": ("image", "#56b6c2"), ".ico": ("image", "#56b6c2"),
    ".js": ("code", "#e5c07b"), ".ts": ("code", "#61afef"), ".html": ("code", "#e06c75"), ".css": ("code", "#61afef"),
    ".c": ("code", "#61afef"), ".cpp": ("code", "#61afef"), ".h": ("code", "#61afef"), ".rs": ("code", "#d19a66"),
    ".sh": ("terminal", "#98c379"), ".bat": ("terminal", "#98c379"),
}


_RAW = {
    "folder": '<path d="M3 7a2 2 0 0 1 2-2h4.2a2 2 0 0 1 1.5.7L12 7h7a2 2 0 0 1 2 2v8a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z" fill="#7b9fd4"/>'
              '<path d="M3 10h18v7a2 2 0 0 1-2 2H5a2 2 0 0 1-2-2z" fill="#9dbbe8"/>',
    "python": '<path d="M11.8 2.5C8.4 2.5 8.6 4 8.6 4v2.2h3.3v.7H6.5S4 6.6 4 10.4s2.2 3.6 2.2 3.6h1.3v-1.7s-.1-2.2 2.2-2.2h3.2s2.1 0 2.1-2V4.7s.3-2.2-3.2-2.2zm-1.8 1.3a.8.8 0 1 1 0 1.6.8.8 0 0 1 0-1.6z" fill="#4a86c5"/>'
              '<path d="M12.2 21.5c3.4 0 3.2-1.5 3.2-1.5v-2.2h-3.3v-.7h5.4s2.5.3 2.5-3.5-2.2-3.6-2.2-3.6h-1.3v1.7s.1 2.2-2.2 2.2H11s-2.1 0-2.1 2v3.2s-.3 2.4 3.3 2.4zm1.8-1.3a.8.8 0 1 1 0-1.6.8.8 0 0 1 0 1.6z" fill="#f2c94c"/>',
    "gitignore": '<path d="M12 2.5 21.5 12 12 21.5 2.5 12z" fill="#e2563b"/><circle cx="12" cy="9" r="1.4" fill="#fff"/><circle cx="12" cy="15" r="1.4" fill="#fff"/><path d="M12 10v4" stroke="#fff" stroke-width="1.6"/>',
}


class FileIcons(QFileIconProvider):
    def __init__(self):
        super().__init__()
        self._cache = {}

    def _get(self, key, name, color):
        if key not in self._cache:
            self._cache[key] = icon(name, color, 18, stroke=1.7)
        return self._cache[key]

    def _raw(self, name):
        key = "raw:" + name
        if key not in self._cache:
            px = QPixmap(36, 36)
            px.fill(Qt.GlobalColor.transparent)
            p = QPainter(px)
            p.setRenderHint(QPainter.RenderHint.Antialiasing)
            svg = f'<svg xmlns="http://www.w3.org/2000/svg" width="18" height="18" viewBox="0 0 24 24">{_RAW[name]}</svg>'
            QSvgRenderer(QByteArray(svg.encode())).render(p)
            p.end()
            px.setDevicePixelRatio(2.0)
            self._cache[key] = QIcon(px)
        return self._cache[key]

    def icon(self, arg):
        if isinstance(arg, QFileIconProvider.IconType):
            if arg == QFileIconProvider.IconType.Folder:
                return self._raw("folder")
            return self._get("file", "file", theme.FG_DIM)
        info = arg if isinstance(arg, QFileInfo) else QFileInfo(str(arg))
        if info.isDir():
            return self._raw("folder")
        fname = info.fileName().lower()
        if fname.startswith(".git"):
            return self._raw("gitignore")
        if fname.startswith(".env") or fname.endswith((".ini", ".cfg", ".conf")):
            return self._get("env", "settings", "#e5c07b")
        if fname.endswith((".py", ".pyw", ".pyi")):
            return self._raw("python")
        if fname in ("requirements.txt", "license", "license.md"):
            return self._get("req", "text", "#8d90a0")
        ext = "." + info.suffix().lower() if info.suffix() else ""
        name, color = _EXT_STYLE.get(ext, ("file", theme.FG_DIM))
        return self._get(ext or "file", name, color)
