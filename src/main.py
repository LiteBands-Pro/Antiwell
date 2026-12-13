import sys

if getattr(sys, "frozen", False) and sys.argv[1:3] == ["-m", "pylsp"]:
    # packaged builds: sys.executable is Antiwell itself, so serve the language server here
    if sys.stdin is None:
        sys.stdin = open(0, "r", encoding="utf-8")
    if sys.stdout is None:
        sys.stdout = open(1, "w", encoding="utf-8")
    from pylsp.__main__ import main as pylsp_main
    sys.argv = [sys.argv[0]]
    pylsp_main()
    sys.exit(0)

import os
import platform
import subprocess
import shutil
from pathlib import Path
import shlex
from PyQt6.QtCore import Qt, QDir, QUrl, QSize, QTimer
from PyQt6.QtGui import QIcon, QAction, QKeySequence, QFileSystemModel, QDesktopServices, QPixmap, QPainter, QColor
from PyQt6.QtWidgets import (
    QApplication, QMainWindow, QWidget, QVBoxLayout, QHBoxLayout, QFrame,
    QTabWidget, QFileDialog, QMessageBox, QPushButton, QTreeView,
    QDockWidget, QMenu, QInputDialog, QStackedWidget, QSplitter,
    QToolBar, QToolButton, QLabel, QSizePolicy, QAbstractItemView
)

import codeview
import task
import util
import lsp
import syntax
import updater
import agents
import extensions
import discord
from issues import IssuesDialog
from i18n import t, set_language
import theme
import settings
import preferences
import icons
from ui_parts import ActionCard, WelcomeWidget, StatusItem, panel_title, mini_button

BASE_DIR = util.BASE_DIR
icon_path = str(BASE_DIR / "AppIcon.png")


def _lab(key):
    return t(key).split("\t")[0].strip().rstrip(".").strip()


def _key(key):
    parts = t(key).split("\t")
    return parts[1].replace(" ", "") if len(parts) > 1 else ""


class AntiwellApp(QMainWindow):
    def __init__(self):
        super().__init__()
        self.settings = settings.load()
        set_language(self.settings["language"])

        self.setObjectName("Comical")
        self.resize(1550, 850)
        self.setMinimumSize(920, 580)

        self.copied_path = None
        self.project_root = None
        self.setDockNestingEnabled(True)
        self.setStyleSheet(theme.app)

        if os.path.exists(icon_path):
            self.setWindowIcon(QIcon(icon_path))

        self.tabs_data = {}
        self.agent_docks = {}
        self.extensions = extensions.load(self)
        self.sandboxed = task.is_sandboxed()
        self._terminal_sized = False
        self._version = util.CURRENT_VERSION.replace(" | ", " ")

        central_widget = QWidget(self)
        self.setCentralWidget(central_widget)
        self.central_layout = QVBoxLayout(central_widget)
        self.central_layout.setContentsMargins(0, 0, 0, 0)
        self.central_layout.setSpacing(0)

        self.splitter = QSplitter(Qt.Orientation.Vertical)
        self.splitter.setChildrenCollapsible(False)
        self.splitter.setHandleWidth(4)
        self.central_layout.addWidget(self.splitter)

        self.stack = QStackedWidget()
        self.splitter.addWidget(self.stack)

        self.welcome_widget = WelcomeWidget(
            icon_path if os.path.exists(icon_path) else None,
            t("welcome.title"), t("welcome.subtitle"), f"v{self._version}", t("welcome.footer"),
        )
        self.card_open_folder = self.welcome_widget.add_card(
            ActionCard("folder-open", _lab("menu.file.open_folder"), _key("menu.file.open_folder")))
        self.card_new_file = self.welcome_widget.add_card(
            ActionCard("file-plus", _lab("menu.file.new"), _key("menu.file.new")))
        self.card_open_file = self.welcome_widget.add_card(
            ActionCard("file", _lab("menu.file.open"), _key("menu.file.open")))
        if not self.sandboxed:
            self.card_fourth = self.welcome_widget.add_card(
                ActionCard("git", _lab("menu.git.dashboard"), _key("menu.git.dashboard")))
            self.card_fourth.clicked.connect(lambda: self.open_git())
        else:
            self.card_fourth = self.welcome_widget.add_card(
                ActionCard("settings", _lab("menu.tools.preferences"), _key("menu.tools.preferences")))
            self.card_fourth.clicked.connect(self.open_preferences)
        self.card_open_folder.clicked.connect(self.open_project_folder)
        self.card_new_file.clicked.connect(self.new_file)
        self.card_open_file.clicked.connect(self.open_file)
        self.stack.addWidget(self.welcome_widget)

        self.file_model = QFileSystemModel()
        self.file_model.setIconProvider(icons.FileIcons())
        self.tree = QTreeView()
        self.tree.setModel(None)
        self.tree.setContextMenuPolicy(Qt.ContextMenuPolicy.CustomContextMenu)
        self.tree.customContextMenuRequested.connect(self._show_tree_context_menu)
        self.tree.header().hide()
        self.tree.doubleClicked.connect(self._on_tree_double_clicked)
        self.tree.setIndentation(16)
        self.tree.setIconSize(QSize(18, 18))
        self.tree.setUniformRowHeights(True)
        self.tree.setAnimated(False)
        self.tree.setFrameShape(QFrame.Shape.NoFrame)
        self.tree.setEditTriggers(QAbstractItemView.EditTrigger.NoEditTriggers)

        for col in range(1, 4):
            self.tree.setColumnHidden(col, True)

        self.sidebar_dock = QDockWidget(t("dock.file_manager"), self)
        self.sidebar_dock.setObjectName("Sidebar")
        self.btn_new_file = mini_button("file-plus", lambda: self.project_root and self._tree_create_file(self.project_root), _lab("tree.new_file"))
        self.btn_new_folder = mini_button("folder-plus", lambda: self.project_root and self._tree_create_folder(self.project_root), _lab("tree.new_folder"))
        self.btn_refresh = mini_button("refresh", self._refresh_tree, t("ui.refresh"))
        title_frame, self.sidebar_title = panel_title(
            t("dock.file_manager"), on_close=self.sidebar_dock.hide,
            extra_buttons=(self.btn_new_file, self.btn_new_folder, self.btn_refresh))
        self.sidebar_dock.setTitleBarWidget(title_frame)

        self.sidebar_stack = QStackedWidget()
        self.sidebar_stack.addWidget(self._build_sidebar_empty())
        self.sidebar_stack.addWidget(self.tree)
        self.sidebar_dock.setWidget(self.sidebar_stack)
        self.sidebar_dock.setFeatures(QDockWidget.DockWidgetFeature.DockWidgetClosable | QDockWidget.DockWidgetFeature.DockWidgetMovable)
        self.sidebar_dock.setAllowedAreas(Qt.DockWidgetArea.LeftDockWidgetArea | Qt.DockWidgetArea.RightDockWidgetArea)
        self.sidebar_dock.setMinimumWidth(220)
        self.addDockWidget(Qt.DockWidgetArea.LeftDockWidgetArea, self.sidebar_dock)
        self.sidebar_dock.hide()

        self.tabs = QTabWidget()
        self.tabs.setTabsClosable(True)
        self.tabs.setMovable(True)
        self.tabs.setDocumentMode(True)
        self.tabs.setElideMode(Qt.TextElideMode.ElideRight)
        self.tabs.tabBar().setExpanding(False)
        self.tabs.tabBar().setDrawBase(False)
        self.tabs.tabCloseRequested.connect(self.close_tab_by_index)
        self.tabs.currentChanged.connect(self._on_tab_changed)
        self.stack.addWidget(self.tabs)

        self.terminal_container = QFrame()
        self.terminal_container.setObjectName("TerminalPanel")
        term_layout = QVBoxLayout(self.terminal_container)
        term_layout.setContentsMargins(0, 0, 0, 0)
        term_layout.setSpacing(0)
        term_header, self.terminal_title = panel_title(t("ui.terminal"), on_close=self.restore_codeview)
        term_layout.addWidget(term_header)
        term_body = QWidget()
        term_body_layout = QVBoxLayout(term_body)
        term_body_layout.setContentsMargins(14, 8, 8, 8)
        self.terminal_widget = None  # created on first use
        self.term_body_layout = term_body_layout
        term_layout.addWidget(term_body, 1)
        self.terminal_container.hide()
        self.splitter.addWidget(self.terminal_container)
        self.splitter.setStretchFactor(0, 1)
        self.splitter.setStretchFactor(1, 0)

        self.sidebar_was_visible = True

        self._build_header()
        self._build_activity_bar()
        self._build_statusbar()
        self.sidebar_dock.visibilityChanged.connect(self._sync_chrome_state)

        self._update_window_title()
        self._setup_menubar()
        self._setup_shortcuts()
        self._update_status()

        self.branch_timer = QTimer(self)
        self.branch_timer.setInterval(4000)
        self.branch_timer.timeout.connect(self._refresh_branch)
        self.branch_timer.start()

        self.handle_startup_arguments()

    def _build_sidebar_empty(self):
        page = QFrame()
        page.setObjectName("SidebarEmpty")
        col = QVBoxLayout(page)
        col.setContentsMargins(24, 0, 24, 40)
        col.setSpacing(8)
        col.addStretch(1)
        ic = QLabel()
        ic.setAlignment(Qt.AlignmentFlag.AlignCenter)
        ic.setPixmap(icons.pixmap("folder-open", theme.FG_MUTED, 34, 1.5))
        self.empty_title = QLabel(t("ui.empty.title"))
        self.empty_title.setObjectName("EmptyTitle")
        self.empty_title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.empty_text = QLabel(t("ui.empty.text"))
        self.empty_text.setObjectName("EmptyText")
        self.empty_text.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.empty_text.setWordWrap(True)
        self.empty_btn = QPushButton(_lab("menu.file.open_folder"))
        self.empty_btn.setProperty("role", "primary")
        self.empty_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        self.empty_btn.clicked.connect(self.open_project_folder)
        for w in (ic, self.empty_title, self.empty_text):
            col.addWidget(w)
        col.addSpacing(8)
        col.addWidget(self.empty_btn)
        col.addStretch(2)
        return page

    def _spacer(self):
        s = QWidget()
        s.setSizePolicy(QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding)
        s.setStyleSheet("background: transparent;")
        return s

    def _header_button(self, icon_name, text, slot, primary=False):
        b = QPushButton(text)
        if icon_name == "dot":
            px = QPixmap(32, 32)
            px.fill(Qt.GlobalColor.transparent)
            p = QPainter(px)
            p.setRenderHint(QPainter.RenderHint.Antialiasing)
            p.setPen(Qt.PenStyle.NoPen)
            p.setBrush(QColor(theme.OK))
            p.drawEllipse(10, 10, 12, 12)
            p.end()
            px.setDevicePixelRatio(2.0)
            b.setProperty("role", "ghost")
            b.setCursor(Qt.CursorShape.PointingHandCursor)
            b.setIcon(QIcon(px))
            b.setIconSize(QSize(16, 16))
            b.clicked.connect(lambda *_: slot())
            return b
        b.setProperty("role", "primary" if primary else "ghost")
        b.setCursor(Qt.CursorShape.PointingHandCursor)
        b.setIcon(icons.icon(icon_name, "#ffffff" if primary else theme.FG_DIM, 16, hover=None if primary else theme.FG_BRIGHT))
        b.setIconSize(QSize(16, 16))
        b.clicked.connect(lambda *_: slot())
        return b

    def _build_header(self):
        # i worked hard on this
        bar = QToolBar("Header")
        bar.setObjectName("Header")
        bar.setMovable(False)
        bar.setFloatable(False)
        bar.setContextMenuPolicy(Qt.ContextMenuPolicy.PreventContextMenu)
        self.addToolBar(Qt.ToolBarArea.TopToolBarArea, bar)
        self.header_bar = bar

        brand = QWidget()
        brand.setStyleSheet("background: transparent;")
        brow = QHBoxLayout(brand)
        brow.setContentsMargins(0, 0, 14, 0)
        brow.setSpacing(10)
        logo = QLabel()
        if os.path.exists(icon_path):
            from PyQt6.QtGui import QPixmap
            logo.setPixmap(QPixmap(icon_path).scaled(32, 32, Qt.AspectRatioMode.KeepAspectRatio, Qt.TransformationMode.SmoothTransformation))
        names = QVBoxLayout()
        names.setSpacing(0)
        title = QLabel("Antiwell")
        title.setObjectName("HeaderTitle")
        ver = QLabel(f"v{self._version}")
        ver.setObjectName("HeaderVersion")
        names.addWidget(title)
        names.addWidget(ver)
        brow.addWidget(logo)
        brow.addLayout(names)
        bar.addWidget(brand)
        bar.addWidget(self._spacer())

        self.hb_run = self._header_button("play", _lab("menu.task.run"), self.Drun, primary=True)
        self.hb_issues = self._header_button("bug", _lab("menu.task.issues"), self.issues)
        self.hb_build = self._header_button("hammer", _lab("menu.task.build"), task.compile)
        self.hb_git = self._header_button("git", t("ui.git_short"), lambda: self.open_git())
        self.hb_terminal = self._header_button("terminal", t("ui.terminal"), self.toggle_terminal)
        self.hb_terminal.setCheckable(True)
        self.hb_debug = self._header_button("bug-play", t("ui.debug"), lambda: self.Drun(debug=True))
        for b in (self.hb_run, self.hb_issues, self.hb_build, self.hb_git, self.hb_terminal, self.hb_debug):
            if self.sandboxed and b in (self.hb_run, self.hb_build, self.hb_git, self.hb_terminal, self.hb_debug):
                continue
            bar.addWidget(b)
        bar.addWidget(self._spacer())

        self.project_chip = self._header_button("dot", t("ui.no_project"), self.open_project_folder)
        self.project_chip.setToolTip(_lab("menu.file.open_folder"))
        bar.addWidget(self.project_chip)

    def _build_activity_bar(self):
        # pls accept pr
        bar = QToolBar("Activity")
        bar.setObjectName("Activity")
        bar.setOrientation(Qt.Orientation.Vertical)
        bar.setMovable(False)
        bar.setFloatable(False)
        bar.setIconSize(QSize(22, 22))
        bar.setContextMenuPolicy(Qt.ContextMenuPolicy.PreventContextMenu)
        self.addToolBar(Qt.ToolBarArea.LeftToolBarArea, bar)
        self.activity_bar = bar

        def add(name, tip, slot, checkable=False):
            b = QToolButton()
            b.setObjectName("ActivityBtn")
            b.setIcon(icons.icon(name, theme.FG_DIM, 22, hover=theme.FG_BRIGHT, checked=theme.ACCENT_BRIGHT))
            b.setIconSize(QSize(22, 22))
            b.setToolTip(tip)
            b.setCheckable(checkable)
            b.setCursor(Qt.CursorShape.PointingHandCursor)
            b.setFixedSize(46, 44)
            b.clicked.connect(lambda *_: slot())
            bar.addWidget(b)
            return b

        self.ab_files = add("files", _lab("dock.file_manager"), self.toggle_sidebar, True)
        self.ab_search = add("search", _lab("ui.search_tip") + "  " + _key("ui.search_tip"),
                             lambda: self._ed(lambda ed: ed.open_find(False)))
        self.ab_terminal = None
        if not self.sandboxed:
            self.ab_git = add("git", _lab("menu.git.dashboard"), lambda: self.open_git())
            self.ab_run = add("play", _lab("menu.task.run"), self.Drun)
            self.ab_terminal = add("terminal", t("ui.terminal"), self.toggle_terminal, True)
        bar.addWidget(self._spacer())
        self.ab_prefs = add("settings", _lab("menu.tools.preferences"), self.open_preferences)
        self.ab_about = add("info", _lab("menu.tools.about"), util.about)

    def _build_statusbar(self):
        sb = self.statusBar()
        sb.setSizeGripEnabled(False)
        self.st_branch = StatusItem("branch", "", accent=True)
        self.st_branch.hide()
        sb.addWidget(self.st_branch)
        self.st_pos = StatusItem(None, "")
        self.st_indent = StatusItem(None, "")
        self.st_enc = StatusItem(None, "UTF-8")
        self.st_lang = StatusItem(None, "")
        self.st_ver = StatusItem(None, f"Antiwell {self._version}")
        for w in (self.st_pos, self.st_indent, self.st_enc, self.st_lang, self.st_ver):
            sb.addPermanentWidget(w)

    def _sync_chrome_state(self, *_):
        self.ab_files.setChecked(self.sidebar_dock.isVisible())
        if self.ab_terminal is not None:
            self.ab_terminal.setChecked(self.terminal_container.isVisible())
        if hasattr(self, "hb_terminal"):
            self.hb_terminal.setChecked(self.terminal_container.isVisible())

    def _update_status(self, *_):
        ed = self.get_current_editor()
        for w in (self.st_pos, self.st_indent, self.st_enc, self.st_lang):
            w.setVisible(ed is not None)
        if ed is None:
            return
        cur = ed.text.textCursor()
        self.st_pos.set_text(t("ui.status.ln_col", line=cur.blockNumber() + 1, col=cur.positionInBlock() + 1))
        if self.settings.get("use_spaces", True):
            self.st_indent.set_text(t("ui.status.spaces", n=self.settings.get("tab_width", 4)))
        else:
            self.st_indent.set_text(t("ui.status.tabs", n=self.settings.get("tab_width", 4)))
        path = (self.get_current_path() or "").lower()
        if path.endswith((".md", ".markdown")):
            lang = t("ui.lang.markdown")
        elif path.endswith((".py", ".pyw", ".pyi")) or not path:
            lang = t("ui.lang.python") if (path or getattr(ed.text, "python_mode", False)) else t("ui.lang.plain")
        else:
            ext = os.path.splitext(path)[1]
            lang = syntax.LANGUAGES[ext][1] if ext in syntax.LANGUAGES else t("ui.lang.plain")
        self.st_lang.set_text(lang)

    def _git_branch(self):
        if not self.project_root:
            return None
        base = Path(self.project_root)
        for d in [base, *base.parents]:
            head = d / ".git" / "HEAD"
            try:
                if head.is_file():
                    text = head.read_text(encoding="utf-8").strip()
                    return text.split("/", 2)[-1] if text.startswith("ref:") else text[:7]
            except OSError:
                return None
        return None

    def _refresh_branch(self):
        branch = self._git_branch()
        self.hb_git.setText(f"{t('ui.git_short')} ({branch})" if branch else t("ui.git_short"))
        if branch:
            self.st_branch.set_text(branch)
            self.st_branch.show()
        else:
            self.st_branch.hide()

    def _refresh_tree(self):
        if self.project_root:
            self.file_model.setRootPath("")
            self.file_model.setRootPath(self.project_root)
            self.tree.setRootIndex(self.file_model.index(self.project_root))
            self._refresh_branch()

    def _update_window_title(self):
        if self.project_root:
            name = os.path.basename(self.project_root.rstrip(os.sep)) or self.project_root
            self.sidebar_dock.setWindowTitle(t("dock.file_manager_project", name=name))
            self.sidebar_title.setText(name.upper())
            self.setWindowTitle(f"{name} - Antiwell")
            self.project_chip.setText(name)
        else:
            self.sidebar_dock.setWindowTitle(t("dock.file_manager"))
            self.sidebar_title.setText(t("dock.file_manager").upper())
            self.setWindowTitle("Antiwell")
            self.project_chip.setText(t("ui.no_project"))
        self.sidebar_dock.toggleViewAction().setText(t("dock.file_manager"))

    def retranslate_ui(self):
        set_language(self.settings["language"])
        w = self.welcome_widget
        w.title.setText(t("welcome.title"))
        w.subtitle.setText(t("welcome.subtitle"))
        w.footer.setText(t("welcome.footer"))
        self.card_open_folder.set_title(_lab("menu.file.open_folder"))
        self.card_new_file.set_title(_lab("menu.file.new"))
        self.card_open_file.set_title(_lab("menu.file.open"))
        if self.sandboxed:
            self.card_fourth.set_title(_lab("menu.tools.preferences"))
        else:
            self.card_fourth.set_title(_lab("menu.git.dashboard"))
        self.hb_run.setText(_lab("menu.task.run"))
        self.hb_issues.setText(_lab("menu.task.issues"))
        self.hb_build.setText(_lab("menu.task.build"))
        self._refresh_branch()
        self.hb_terminal.setText(t("ui.terminal"))
        self.hb_debug.setText(t("ui.debug"))
        self.empty_title.setText(t("ui.empty.title"))
        self.empty_text.setText(t("ui.empty.text"))
        self.empty_btn.setText(_lab("menu.file.open_folder"))
        self.terminal_title.setText(t("ui.terminal").upper())
        self._update_window_title()
        self._update_status()
        self._setup_menubar()

    def handle_startup_arguments(self):
        if len(sys.argv) > 1:
            for arg in sys.argv[1:]:
                resolved_path = os.path.abspath(arg)
                if os.path.isdir(resolved_path):
                    self.load_project_folder(resolved_path)
                elif os.path.isfile(resolved_path):
                    parent_dir = str(Path(resolved_path).parent)
                    self.load_project_folder(parent_dir)
                    self.open_file_by_path(resolved_path)

    def load_project_folder(self, folder):
        self.project_root = folder
        self.file_model.setRootPath(folder)
        self.tree.setModel(self.file_model)
        self.tree.setRootIndex(self.file_model.index(folder))
        for col in range(1, 4):
            self.tree.setColumnHidden(col, True)
        self.sidebar_stack.setCurrentWidget(self.tree)
        if self.terminal_widget:
            self.terminal_widget.set_cwd(folder)
        self._update_window_title()
        self._refresh_branch()
        if not self.sidebar_dock.isVisible():
            self.sidebar_dock.show()
            self.resizeDocks([self.sidebar_dock], [290], Qt.Orientation.Horizontal)

    def open_project_folder(self):
        folder = QFileDialog.getExistingDirectory(self, t("dialog.open_folder"), QDir.homePath())
        if folder:
            self.load_project_folder(folder)

    def get_project_root(self):
        return self.project_root

    def _show_tree_context_menu(self, position):
        index = self.tree.indexAt(position)
        path = self.file_model.filePath(index) if index.isValid() else QDir.currentPath()
        is_dir = self.file_model.isDir(index) if index.isValid() else True

        menu = QMenu(self)
        menu.setWindowFlags(menu.windowFlags() | Qt.WindowType.FramelessWindowHint | Qt.WindowType.NoDropShadowWindowHint)
        menu.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        menu.setStyleSheet(theme.context_menu)

        act_new_file = menu.addAction(t("tree.new_file"))
        act_new_folder = menu.addAction(t("tree.new_folder"))
        menu.addSeparator()

        act_copy = None
        act_paste = None
        act_duplicate = None
        act_rename = None
        act_delete = None

        if index.isValid():
            act_copy = menu.addAction(t("tree.copy"))
            act_duplicate = menu.addAction(t("tree.duplicate"))

        target_folder = path if is_dir else str(Path(path).parent)
        if self.copied_path and os.path.exists(self.copied_path):
            act_paste = menu.addAction(t("tree.paste"))

        if index.isValid():
            menu.addSeparator()
            act_rename = menu.addAction(t("tree.rename"))
            act_delete = menu.addAction(t("tree.delete"))

        menu.addSeparator()
        act_reveal = menu.addAction(t("tree.show_in_explorer"))

        action = menu.exec(self.tree.viewport().mapToGlobal(position))

        if action == act_new_file:
            self._tree_create_file(target_folder)
        elif action == act_new_folder:
            self._tree_create_folder(target_folder)
        elif action == act_copy and path:
            self.copied_path = path
        elif action == act_paste:
            self._tree_paste_item(target_folder)
        elif action == act_duplicate and path:
            self._tree_duplicate_item(path)
        elif action == act_rename and path:
            self._tree_rename_item(path)
        elif action == act_delete and path:
            self._tree_delete_item(path)
        elif action == act_reveal:
            self._tree_show_in_explorer(path or target_folder)

    def _tree_create_file(self, parent_dir):
        name, ok = QInputDialog.getText(self, t("tree.new_file"), t("tree.new_file.prompt"))
        if ok and name.strip():
            target = os.path.join(parent_dir, name.strip())
            try:
                open(target, "w", encoding="utf-8").close()
            except Exception as e:
                QMessageBox.critical(self, t("common.error"), t("tree.err.create_file", err=e))

    def _tree_create_folder(self, parent_dir):
        name, ok = QInputDialog.getText(self, t("tree.new_folder"), t("tree.new_folder.prompt"))
        if ok and name.strip():
            target = os.path.join(parent_dir, name.strip())
            try:
                os.makedirs(target, exist_ok=True)
            except Exception as e:
                QMessageBox.critical(self, t("common.error"), t("tree.err.create_folder", err=e))

    def _tree_paste_item(self, target_folder):
        if not self.copied_path or not os.path.exists(self.copied_path):
            return
        src = Path(self.copied_path)
        dest = Path(target_folder) / src.name

        counter = 1
        while dest.exists():
            dest = Path(target_folder) / f"{src.stem}_copy{counter}{src.suffix}"
            counter += 1

        try:
            if src.is_dir():
                shutil.copytree(src, dest)
            else:
                shutil.copy2(src, dest)
        except Exception as e:
            QMessageBox.critical(self, t("common.error"), t("tree.err.paste", err=e))

    def _tree_duplicate_item(self, path):
        src = Path(path)
        parent = src.parent
        dest = parent / f"{src.stem}_copy{src.suffix}"

        counter = 1
        while dest.exists():
            dest = parent / f"{src.stem}_copy{counter}{src.suffix}"
            counter += 1

        try:
            if src.is_dir():
                shutil.copytree(src, dest)
            else:
                shutil.copy2(src, dest)
        except Exception as e:
            QMessageBox.critical(self, t("common.error"), t("tree.err.duplicate", err=e))

    def _tree_rename_item(self, old_path):
        p = Path(old_path)
        new_name, ok = QInputDialog.getText(self, t("tree.rename"), t("tree.rename.prompt"), text=p.name)
        if ok and new_name.strip() and new_name.strip() != p.name:
            new_path = p.parent / new_name.strip()
            try:
                os.rename(old_path, new_path)
            except Exception as e:
                QMessageBox.critical(self, t("common.error"), t("tree.err.rename", err=e))

    def _tree_delete_item(self, path):
        reply = QMessageBox.question(
            self, t("tree.delete.title"), t("tree.delete.body", path=path),
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        if reply == QMessageBox.StandardButton.Yes:
            try:
                if os.path.isdir(path):
                    shutil.rmtree(path)
                else:
                    os.remove(path)
            except Exception as e:
                QMessageBox.critical(self, t("common.error"), t("tree.err.delete", err=e))

    def _tree_show_in_explorer(self, path):
        if platform.system() == "Windows":
            subprocess.run(["explorer", "/select,", os.path.normpath(path)])
        else:
            parent_dir = os.path.dirname(path) if os.path.isfile(path) else path
            QDesktopServices.openUrl(QUrl.fromLocalFile(parent_dir))

    def _on_tree_double_clicked(self, index):
        file_path = self.file_model.filePath(index)
        if not self.file_model.isDir(index):
            self.open_file_by_path(file_path)

    def open_file_by_path(self, path):
        for widget, data in self.tabs_data.items():
            if data.get("path") == path:
                self.tabs.setCurrentWidget(widget)
                self.stack.setCurrentIndex(1)
                return

        try:
            with open(path, "r", encoding="utf-8") as f:
                content = f.read()
        except Exception as e:
            QMessageBox.critical(self, t("dialog.open_error.title"), t("dialog.open_error.body", err=e))
            return

        filename = Path(path).name
        self.create_new_tab(title=filename, content=content, file_path=path)

    def _setup_menubar(self):
        menubar = self.menuBar()
        menubar.clear()

        file_menu = self._menu(menubar, t("menu.file"))
        file_menu.addAction(t("menu.file.new"), self.new_file)
        file_menu.addAction(t("menu.file.open"), self.open_file)
        file_menu.addAction(t("menu.file.open_folder"), self.open_project_folder)
        file_menu.addSeparator()
        file_menu.addAction(t("menu.file.save"), self.save_file)
        file_menu.addAction(t("menu.file.save_as"), self.save_file_as)
        file_menu.addSeparator()
        file_menu.addAction(t("menu.file.close_tab"), self.close_current_tab)

        view_menu = self._menu(menubar, t("menu.view"))
        view_menu.addAction(self.sidebar_dock.toggleViewAction())
        if not task.is_sandboxed():
            view_menu.addAction(t("menu.view.toggle_terminal"), self.toggle_terminal)

        task_menu = self._menu(menubar, t("menu.task"))
        if not task.is_sandboxed():
            task_menu.addAction(t("menu.task.run"), self.Drun)
            task_menu.addAction(t("menu.task.build"), task.compile)
        task_menu.addAction(t("menu.task.issues"), self.issues)

        if not task.is_sandboxed():
            ai_menu = self._menu(menubar, t("menu.ai"))
            for command, (name, _url) in agents.AGENTS.items():
                ai_menu.addAction(name, lambda command=command: agents.open_agent(self, command))

        ext_menu = self._menu(menubar, t("menu.extensions"))
        extensions.fill_menu(self, ext_menu)
        ext_menu.aboutToShow.connect(lambda: extensions.fill_menu(self, ext_menu))

        tools_menu = self._menu(menubar, t("menu.tools"))
        if not task.is_sandboxed():
            tools_menu.addAction(t("menu.tools.venv"), util.project)
            tools_menu.addAction(t("menu.tools.updates"), lambda: updater.check(self))
            tools_menu.addSeparator()
        if self.settings.get("discord_rpc", True):
            tools_menu.addAction(t("menu.tools.rpc_reset"), discord.init_discord)
            tools_menu.addAction(t("menu.tools.rpc_custom"), discord.custom)
            tools_menu.addSeparator()
        tools_menu.addAction(t("menu.tools.preferences"), self.open_preferences)
        tools_menu.addSeparator()
        tools_menu.addAction(t("menu.tools.docs"), util.docs)
        tools_menu.addAction(t("menu.tools.about"), util.about)

        if not task.is_sandboxed():
            git_menu = self._menu(menubar, t("menu.git"))
            git_menu.addAction(t("menu.git.dashboard"), lambda: self.open_git())

    def _menu(self, menubar, title):
        menu = menubar.addMenu(title)
        menu.setWindowFlags(menu.windowFlags() | Qt.WindowType.FramelessWindowHint | Qt.WindowType.NoDropShadowWindowHint)
        menu.setAttribute(Qt.WidgetAttribute.WA_TranslucentBackground)
        return menu

    def _setup_shortcuts(self):
        if not task.is_sandboxed():
            binds = [
                ("Ctrl+S", self.save_file),
                ("Ctrl+Shift+S", self.save_file_as),
                ("Ctrl+O", self.open_file),
                ("Ctrl+N", self.new_file),
                ("Ctrl+W", self.close_current_tab),
                ("Ctrl+Tab", self.cycle_next_tab),
                ("F5", self.Drun),
                ("Ctrl+F5", task.compile),
                ("Ctrl+I", self.issues),
                ("Ctrl+B", self.toggle_sidebar),
                ("Ctrl+F", lambda: self._ed(lambda ed: ed.open_find(False))),
                ("Ctrl+R", lambda: self._ed(lambda ed: ed.open_find(True))),
                ("F1", util.docs),
                ("Ctrl+T", self.toggle_terminal),
                ("Ctrl+G", lambda: self.open_git()),
                ("F2", util.about),
                ("Ctrl+,", self.open_preferences),
                ("Ctrl+Shift+O", self.open_project_folder)
            ]
        else:
            binds = [
                ("Ctrl+S", self.save_file),
                ("Ctrl+Shift+S", self.save_file_as),
                ("Ctrl+O", self.open_file),
                ("Ctrl+N", self.new_file),
                ("Ctrl+W", self.close_current_tab),
                ("Ctrl+Tab", self.cycle_next_tab),
                ("Ctrl+I", self.issues),
                ("Ctrl+B", self.toggle_sidebar),
                ("Ctrl+F", lambda: self._ed(lambda ed: ed.open_find(False))),
                ("Ctrl+R", lambda: self._ed(lambda ed: ed.open_find(True))),
                ("F1", util.docs),
                ("F2", util.about),
                ("Ctrl+,", self.open_preferences),
                ("Ctrl+Shift+O", self.open_project_folder)
            ]
        for seq, fn in binds:
            action = QAction(self)
            action.setShortcut(QKeySequence(seq))
            action.triggered.connect(fn)
            self.addAction(action)

    def _ed(self, fn):
        ed = self.get_current_editor()
        if ed:
            fn(ed)

    def toggle_sidebar(self):
        if self.sidebar_dock.isVisible():
            self.sidebar_dock.hide()
        else:
            self.sidebar_dock.show()

    def get_current_editor(self):
        widget = self.tabs.currentWidget()
        if widget and widget in self.tabs_data:
            return self.tabs_data[widget]["editor"]
        return None

    def get_current_path(self):
        widget = self.tabs.currentWidget()
        if widget and widget in self.tabs_data:
            return self.tabs_data[widget]["path"]
        return None

    def create_new_tab(self, title=None, content="", file_path=None):
        if title is None:
            title = t("tab.untitled")
        editor = codeview.AntiwellEditor()

        if file_path and hasattr(editor, "set_file_path"):
            editor.set_file_path(file_path)

        editor.apply_settings(self.settings)
        index = self.tabs.addTab(editor, title)

        close_btn = QPushButton("×")
        close_btn.setFixedSize(18, 18)
        close_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        close_btn.setStyleSheet(theme.close)
        close_btn.clicked.connect(lambda: self.close_tab_by_widget(editor))
        self.tabs.tabBar().setTabButton(index, self.tabs.tabBar().ButtonPosition.RightSide, close_btn)

        self.tabs_data[editor] = {
            "editor": editor,
            "path": file_path,
            "title": title,
            "modified": False
        }

        if content:
            editor.insert("0.0", content)

        editor.text.document().setModified(False)
        editor.text.textChanged.connect(lambda: self.mark_tab_modified(editor))
        editor.text.cursorPositionChanged.connect(self._update_status)

        self.stack.setCurrentIndex(1)
        self.tabs.setCurrentIndex(index)
        self._update_status()

        if file_path and not discord.is_custom:
            discord.update_rpc(file_path, is_file_path=True)
        elif not discord.is_custom:
            discord.update_rpc(None)

        return editor

    def open_preferences(self):
        dlg = preferences.PreferencesDialog(self.settings, self)
        if not dlg.exec():
            return
        old = self.settings
        self.settings = dlg.result_settings
        settings.save(self.settings)
        self.apply_settings(old)

    def apply_settings(self, old):
        if old.get("language") != self.settings.get("language"):
            self.retranslate_ui()

        for editor in list(self.tabs_data):
            editor.apply_settings(self.settings)
            if not self.settings["lsp_enabled"]:
                editor.stop_lsp()
        if not self.settings["lsp_enabled"]:
            lsp.service.shutdown()

        self._update_status()

        if old["discord_rpc"] != self.settings["discord_rpc"]:
            if self.settings["discord_rpc"]:
                discord.init_discord()
            else:
                discord.disconnect()

    def mark_tab_modified(self, editor):
        if editor in self.tabs_data and not self.tabs_data[editor]["modified"]:
            self.tabs_data[editor]["modified"] = True
            idx = self.tabs.indexOf(editor)
            title = self.tabs_data[editor]["title"]
            self.tabs.setTabText(idx, f"• {title}")

    def mark_tab_saved(self, editor):
        if editor in self.tabs_data:
            self.tabs_data[editor]["modified"] = False
            idx = self.tabs.indexOf(editor)
            title = self.tabs_data[editor]["title"]
            self.tabs.setTabText(idx, title)

    def _on_tab_changed(self, index):
        self._update_status()
        editor = self.get_current_editor()
        if not editor:
            discord.update_rpc(None)
            return
        path = self.tabs_data[editor]["path"]

        if path and not discord.is_custom:
            discord.update_rpc(path, is_file_path=True)
        elif not discord.is_custom:
            discord.update_rpc(None)

    def close_tab_by_widget(self, widget):
        idx = self.tabs.indexOf(widget)
        if idx != -1:
            self.close_tab_by_index(idx)

    def _confirm_discard(self, widget):
        data = self.tabs_data.get(widget)
        if not data or not data["modified"]:
            return True
        self.tabs.setCurrentWidget(widget)
        answer = QMessageBox.question(
            self,
            t("dialog.unsaved.title"),
            t("dialog.unsaved.body", title=data["title"]),
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No,
            QMessageBox.StandardButton.No,
        )
        return answer == QMessageBox.StandardButton.Yes

    def close_tab_by_index(self, index):
        widget = self.tabs.widget(index)
        if not self._confirm_discard(widget):
            return
        widget.shutdown()
        if widget in self.tabs_data:
            del self.tabs_data[widget]
        self.tabs.removeTab(index)
        if self.tabs.count() == 0:
            self.stack.setCurrentIndex(0)
            discord.update_rpc(None)
        self._update_status()

    def close_current_tab(self):
        if self.tabs.count() > 0:
            self.close_tab_by_index(self.tabs.currentIndex())

    def cycle_next_tab(self):
        count = self.tabs.count()
        if count > 1:
            next_idx = (self.tabs.currentIndex() + 1) % count
            self.tabs.setCurrentIndex(next_idx)

    def do_undo(self):
        ed = self.get_current_editor()
        if ed:
            ed.text.undo()

    def do_redo(self):
        ed = self.get_current_editor()
        if ed:
            ed.text.redo()

    def new_file(self):
        self.create_new_tab(title=t("tab.untitled"))

    def open_file(self):
        path, _ = QFileDialog.getOpenFileName(
            self, t("dialog.open_file"), "", "Python (*.py);;Markdown (*.md);;Text (*.txt);;All files (*.*)"
        )
        if not path:
            return
        self.open_file_by_path(path)

    def save_file_as(self):
        EXTENSION_MAP = {
            "Python (*.py)": ".py",
            "Markdown (*.md)": ".md",
            "Text (*.txt)": ".txt",
        }
        editor = self.get_current_editor()
        if not editor:
            return False

        filters = "Python (*.py);;Markdown (*.md);;Text (*.txt);;All files (*.*)"
        path2, selected_filter = QFileDialog.getSaveFileName(self, t("dialog.save_file"), "", filters)
        if not path2:
            return False

        file_path = Path(path2)
        if not file_path.suffix:
            ext = EXTENSION_MAP.get(selected_filter, "")
            if ext:
                file_path = file_path.with_suffix(ext)

        path2 = str(file_path)

        try:
            content = editor.get()
            with open(path2, "w", encoding="utf-8") as f:
                f.write(content)

            filename = file_path.name
            self.tabs_data[editor]["path"] = path2
            self.tabs_data[editor]["title"] = filename
            self.mark_tab_saved(editor)
            self._run_save_hooks(path2)
            if hasattr(editor, "set_file_path"):
                editor.set_file_path(path2)
            discord.update_rpc(filename)
            self._update_status()
            return True
        except Exception as e:
            QMessageBox.critical(self, t("dialog.save_error.title"), t("dialog.save_error.body", err=e))
            return False

    def save_file(self):
        editor = self.get_current_editor()
        path = self.get_current_path()
        if not editor:
            return False
        if not path:
            return self.save_file_as()
        try:
            content = editor.get()
            with open(path, "w", encoding="utf-8") as f:
                f.write(content)
            self.mark_tab_saved(editor)
            discord.update_rpc(Path(path).name)
            self.statusBar().showMessage(Path(path).name + " saved", 2500)
            self._run_save_hooks(path)
        except Exception as e:
            QMessageBox.critical(self, t("dialog.save_error.title"), t("dialog.save_error.body", err=e))
            return False
        return True

    def reload_extensions(self):
        self.extensions = extensions.load(self)

    def _run_save_hooks(self, path):
        for hook in self.extensions.save_hooks:
            self.extensions.safe(hook, path)

    def open_git(self):
        import git
        git.open_git_manager(self)

    def _ensure_terminal(self):
        if self.terminal_widget is None:
            import terminal
            self.terminal_widget = terminal.AntiwellTerminal(self)
            if self.project_root:
                self.terminal_widget.set_cwd(self.project_root)
            self.term_body_layout.addWidget(self.terminal_widget)

    def show_terminal(self):
        self._ensure_terminal()
        if not self.terminal_container.isVisible():
            self.sidebar_was_visible = self.sidebar_dock.isVisible()
            self.terminal_container.show()
            if not self._terminal_sized:
                self._terminal_sized = True
                total = max(self.splitter.height(), 400)
                self.splitter.setSizes([int(total * 0.66), int(total * 0.34)])
        self.terminal_widget.set_focus()
        self._sync_chrome_state()

    def toggle_terminal(self):
        if self.terminal_container.isVisible():
            self.restore_codeview()
        else:
            self.show_terminal()

    def restore_codeview(self):
        self.terminal_container.hide()
        ed = self.get_current_editor()
        if ed:
            ed.text.setFocus()
        self._sync_chrome_state()

    def Drun(self, debug=False):
        self.show_terminal()
        path3 = self.get_current_path()
        if path3 and path3.lower().endswith(".py"):
            editor = self.get_current_editor()
            if editor and self.tabs_data[editor]["modified"]:
                self.save_file()
        else:
            path3, _ = QFileDialog.getOpenFileName(
                self, t("dialog.run_file"), "", "Python (*.py);;All files (*.*)"
            )
        if path3:
            if platform.system() == "Windows":
                cmd = f'python {"-m pdb " if debug else ""}"{path3}"'
            else:
                cmd = f"python3 {'-m pdb ' if debug else ''}{shlex.quote(path3)}"
            if hasattr(self.terminal_widget, "write"):
                self.terminal_widget.write((cmd).encode("utf-8"))
            self.terminal_widget.set_focus()

    def closeEvent(self, event):
        for widget in list(self.tabs_data):
            if not self._confirm_discard(widget):
                event.ignore()
                return
        for widget in list(self.tabs_data):
            widget.shutdown()
        lsp.service.shutdown()
        for dock in list(self.agent_docks.values()):
            dock.close()
        if self.terminal_widget:
            self.terminal_widget.term.shutdown()
        super().closeEvent(event)

    def show_files(self):
        self.sidebar_dock.toggleViewAction()

    def issues(self):
        ed = self.get_current_editor()
        dlg = IssuesDialog(ed, self)
        dlg.exec()


if __name__ == "__main__":
    app = QApplication(sys.argv)
    app.setDesktopFileName("io.github.litebands_pro.antiwell")
    app.setStyle("Fusion")
    app.setFont(theme.ui_font(10))
    app.setStyleSheet(theme.app)
    window = AntiwellApp()
    window.show()
    if window.settings["discord_rpc"]:
        discord.init_discord()
    if window.settings["check_updates"]:
        QTimer.singleShot(3000, lambda: updater.check(window, quiet=True))
    sys.exit(app.exec())