import re
from PyQt6.QtGui import QColor, QSyntaxHighlighter, QTextCharFormat

import theme

_STR = r'''"(?:\\.|[^"\\])*"?|'(?:\\.|[^'\\])*'?'''
_NUM = r"\b(?:0[xX][\da-fA-F_]+|\d[\d_]*(?:\.\d+)?(?:[eE][+-]?\d+)?)\b"


def _lang(words="", line=None, block=None, string=_STR, extra=()):
    parts = []
    if block:
        parts.append(f"(?P<block>{re.escape(block[0])})")
    if line:
        parts.append(f"(?P<comment>{line})")
    parts += [f"(?P<{name}>{rx})" for name, rx in extra]
    parts += [f"(?P<str>{string})", f"(?P<num>{_NUM})", r"(?P<word>[A-Za-z_$][\w$]*)"]
    return re.compile("|".join(parts)), frozenset(words.split()), block


C_LIKE = dict(line=r"//.*", block=("/*", "*/"))
JS = _lang("async await break case catch class const continue default delete do else enum export extends "
           "false finally for from function if import in instanceof interface let new null of return super "
           "switch this throw true try type typeof undefined var void while yield", **C_LIKE,
           string=_STR + r"|`(?:\\.|[^`\\])*`?")
C = _lang("auto bool break case catch char class const constexpr continue default delete do double else enum "
          "extern false float for if include define inline int long namespace new nullptr private protected "
          "public return short signed sizeof static struct switch template this throw true try typedef "
          "typename union unsigned using virtual void volatile while", **C_LIKE)
JAVA = _lang("abstract boolean break byte case catch char class continue default do double else enum extends "
             "false final finally float for if implements import instanceof int interface long new null package "
             "private protected public return short static super switch this throw throws true try void while",
             **C_LIKE)
RUST = _lang("as async await break const continue crate dyn else enum extern false fn for if impl in let loop "
             "match mod move mut pub ref return self Self static struct super trait true type unsafe use where "
             "while", **C_LIKE, string=r'"(?:\\.|[^"\\])*"?|\'(?:\\.|[^\'\\])\'')
GO = _lang("break case chan const continue default defer else fallthrough false for func go goto if import "
           "interface map nil package range return select struct switch true type var", **C_LIKE,
           string=_STR + r"|`[^`]*`?")
SHELL = _lang("if then else elif fi for while until do done case esac function in return export local exit "
              "echo cd set unset source", line=r"(?<![^\s;])#.*")
CONFIG = _lang("true false null yes no on off", line=r"(?<![^\s])#.*",
               extra=[("cls", r"^\s*\[+[^\]\n]*\]+"), ("func", r"^\s*(?:- )?[\w.-]+(?=\s*[:=])")])
JSON = _lang("true false null", extra=[("func", r'"(?:\\.|[^"\\])*"(?=\s*:)')])
CSS = _lang("important", block=("/*", "*/"),
            extra=[("deco", r"[@.#][A-Za-z_-][\w-]*"), ("func", r"[\w-]+(?=\s*:)")])
HTML = _lang(block=("<!--", "-->"),
             extra=[("kw", r"</?[A-Za-z][\w:-]*|/?>"), ("func", r"[\w:-]+(?==)")])

LANGUAGES = {}
for _exts, _spec, _name in [
    ("js jsx ts tsx mjs cjs", JS, "JavaScript / TypeScript"), ("c h cpp hpp cc cxx", C, "C / C++"),
    ("java", JAVA, "Java"), ("rs", RUST, "Rust"), ("go", GO, "Go"), ("sh bash zsh", SHELL, "Shell"),
    ("toml yaml yml ini cfg", CONFIG, "Config"), ("json", JSON, "JSON"), ("css", CSS, "CSS"),
    ("html htm xml svg", HTML, "HTML / XML"),
]:
    for _ext in _exts.split():
        LANGUAGES["." + _ext] = (_spec, _name)


class GenericHighlighter(QSyntaxHighlighter):
    def __init__(self, document, spec):
        super().__init__(document)
        self.token, self.words, self.block = spec
        self.f = {}
        for name, color in theme.SYNTAX.items():
            fmt = QTextCharFormat()
            fmt.setForeground(QColor(color))
            if name == "comment":
                fmt.setFontItalic(True)
            self.f[name] = fmt

    def _close_block(self, text, start, search_from):
        end = text.find(self.block[1], search_from)
        stop = len(text) if end < 0 else end + len(self.block[1])
        self.setFormat(start, stop - start, self.f["comment"])
        if end < 0:
            self.setCurrentBlockState(1)
        return stop

    def highlightBlock(self, text):
        pos = 0
        self.setCurrentBlockState(0)
        if self.previousBlockState() == 1 and self.block:
            pos = self._close_block(text, 0, 0)
        while m := self.token.search(text, pos):
            kind, start, pos = m.lastgroup, m.start(), m.end()
            if kind == "block":
                pos = self._close_block(text, start, pos)
                continue
            if kind == "word":
                if m.group() in self.words:
                    kind = "kw"
                elif text[pos:pos + 1] == "(":
                    kind = "func"
                else:
                    continue
            self.setFormat(start, pos - start, self.f[kind])
