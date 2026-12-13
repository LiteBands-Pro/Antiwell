"""Claude Code and OpenCode, each in its own terminal panel."""
import shutil
import sys
from pathlib import Path

from PyQt6.QtCore import Qt
from PyQt6.QtWidgets import QDockWidget, QMessageBox

from i18n import t

AGENTS = {
    "claude": ("Claude Code", "https://code.claude.com/docs/en/setup"),
    "opencode": ("OpenCode", "https://opencode.ai/docs"),
}


def find(command):
    found = shutil.which(command)
    if found:
        return found
    # desktop launchers often start without the user's shell PATH
    home = Path.home()
    for folder in (".local/bin", ".opencode/bin", ".npm-global/bin"):
        found = shutil.which(command, path=str(home / folder))
        if found:
            return found
    return None


def command_for(path):
    if sys.platform == "win32" and path.lower().endswith((".cmd", ".bat")):
        return ["cmd.exe", "/c", path]
    return [path]


class AgentDock(QDockWidget):
    def __init__(self, window, command):
        super().__init__(AGENTS[command][0], window)
        self.setObjectName("Agent-" + command)
        self.setAttribute(Qt.WidgetAttribute.WA_DeleteOnClose)
        import terminal
        self.term = terminal.TerminalWidget(self, shell_cmd=command_for(find(command)))
        self.term.backend.cwd = window.project_root or str(Path.home())
        self.term.setMinimumWidth(420)
        self.setWidget(self.term)

    def closeEvent(self, event):
        self.term.shutdown()
        self.parent().agent_docks.pop(self.objectName(), None)
        super().closeEvent(event)


def open_agent(window, command):
    name, url = AGENTS[command]
    key = "Agent-" + command
    dock = window.agent_docks.get(key)
    if dock is None:
        if not find(command):
            QMessageBox.information(window, name, t("agent.missing", name=name, url=url))
            return
        dock = window.agent_docks[key] = AgentDock(window, command)
        window.addDockWidget(Qt.DockWidgetArea.RightDockWidgetArea, dock)
        window.resizeDocks([dock], [560], Qt.Orientation.Horizontal)
    dock.show()
    dock.raise_()
    dock.term.setFocus()
