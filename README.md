# 🖱️ AutoClicker

# AutoClicker

A lightweight Windows auto clicker written in Python using `tkinter` and `pynput`. Built to automate repetitive clicking tasks with global hotkey support so you can toggle it without keeping the window focused.

![Python](https://img.shields.io/badge/Python-3.9%2B-blue)
![Platform](https://img.shields.io/badge/platform-Windows-lightgrey)
![License](https://img.shields.io/badge/license-MIT-green)

## Features

- Custom click interval down to 10 ms
- Random interval jitter (±%) to avoid robotic timing
- Left, right, and middle mouse button support
- Single or double click mode
- Optional click limit (set `0` for infinite)
- Global start/stop hotkeys (`F6`–`F10`)
- Live click counter & always-on-top compact window

## Quick Start

### Option 1: Download the `.exe`
Grab the latest `AutoClicker.exe` from the [Releases](../../releases) page and run it. No Python installation required.

*Note: Windows SmartScreen might flag the executable because it isn't code-signed (standard for PyInstaller builds). If you prefer, you can inspect the code and build it yourself.*

### Option 2: Run from source
```bash
git clone https://github.com
cd AutoClicker
pip install -r requirements.txt
python autoclicker.py
```

## Usage

1. Set your click interval, mouse button, and optional click limit.
2. Hover your cursor where you want to click.
3. Press **F6** (or click **Start**) to begin, and press **F6** again to stop.

## Building the `.exe`

On Windows with Python 3.9+ installed, just run:
```bat
build.bat
```

Or build manually via PyInstaller:
```bash
pip install -r requirements-dev.txt
pyinstaller --onefile --noconsole --name AutoClicker autoclicker.py
```
The compiled binary will be placed in `dist/AutoClicker.exe`.

## Running Tests

```bash
pip install -r requirements-dev.txt
pytest
```

## Project Layout

```text
AutoClicker/
├── autoclicker.py          # Tkinter GUI and global hotkeys (pynput)
├── clicker_core.py         # Core worker thread, timing, and click limits
├── tests/                  # Unit tests for the core logic
├── build.bat               # Windows build script
├── requirements.txt
└── .github/workflows/      # CI pipeline (runs pytest + builds exe)
```

## Technical Notes

- **Decoupled core:** `clicker_core.py` has zero UI or `pynput` dependencies, making it straightforward to unit-test without simulating actual mouse inputs.
- **Responsive stop:** Uses `threading.Event.wait()` instead of `time.sleep()`, so stopping the clicker interrupts long intervals immediately.
- **Thread-safe UI:** Global hotkey callbacks run on a background `pynput` listener thread and safely schedule Tkinter updates via `after()`.

## Disclaimer

Intended for UI testing and automating repetitive desktop tasks. Using auto clickers in online games or restricted services may violate their Terms of Service — use responsibly.

## License

[MIT](LICENSE)
