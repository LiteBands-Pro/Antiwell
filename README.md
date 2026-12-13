<div align="center">

<img width="220" alt="Antiwell icon" src="src/AppIcon.png" />

# Antiwell

A lightweight Python and Markdown IDE built with **Python and PyQt6**.

[Releases](https://github.com/LiteBands-Pro/Antiwell/releases) · [Issues](https://github.com/LiteBands-Pro/Antiwell/issues) · [MIT License](LICENSE.md)

</div>

> [!NOTE]
> Antiwell is a fork of [Antimatter](https://github.com/ComicalSoftwares/Antimatter) by [@ComicalSoftwares](https://github.com/ComicalSoftwares) (Anir El Haddaj). Credit for the original IDE goes to them and its contributors. This fork is maintained separately.

## Features
- Edit and run Python/Markdown scripts.
- Compile scripts using easy-to-make build templates.
- Clean, distraction-free interface.
- Discord Rich Presence support.
- Zero telemetry and full privacy.
- Low memory usage and snappy UI. (~42.5mb or RAM when IDLE)
- Diagnostics and suggestions for your scripts **only when you ask for them**. No more annoying popups getting in your way.
- Straightforward wiki and documentation.

## Run from source
```bash
git clone https://github.com/LiteBands-Pro/Antiwell.git
cd Antiwell
pip install -r dependencies/linux.txt   # Windows: dependencies/windows.txt
python src/main.py
```

## How does it work?
Antiwell heavily relies on these dependencies from first and third-party libraries in order to operate correctly.
> [!Note]
> To get full list of dependencies, please read the contents of `dependencies/requirements.txt`.
- **UI**: Uses `PyQt6` to draw the main window and related GUIs, also integrates very well with the KDE Plasma desktop environment and works fine on Windows at the same time and can hardware accelerate some parts of the UI, which is a plus over other GUIs like Tkinter or GTK4/LibAdwaita.
- **Editor & Syntax Highlighting**: It uses a custom code-viewer back-end built from the ground up with multi-file editing, targeting and prioritizing speed and snappiness before everything.
- **Discord RPC**: Uses `pypresence` to handle this, it is the standard way of doing so.
- **Linting**: We use `Ruff` for fast Python diagnostics and to keep memory footprint low since this library is written in `Rust` which is **perfect** for Antiwell.
- **Terminal**: We use `pyte` and `pywinpty` to emulate a live terminal interface.
- **Language**: Full project is written in `Python` (with an `HTML` project site too).

## Prerequisites
- **OS**: Linux or Windows (building from source is possible elsewhere, though support is limited, especially on macOS).
- **Python**: Python 3.14+ recommended.. (any modern Python 3.x release works, avoid Python 2).
- **Ruff**: Required for issue/lint checking.
- **Compiler (optional)**: Tools like `pyinstaller` or `nuitka` would be nice to have if you package standalone builds.

## Credits
- [@ComicalSoftwares](https://github.com/ComicalSoftwares), creator of Antimatter
- [@Samiyyan](https://github.com/Samiyyan) and [@LiteBands-Pro](https://github.com/LiteBands-Pro), contributors

## License
MIT. The original copyright notice is kept in [LICENSE.md](LICENSE.md).
