# Phantom Notes

A fast, minimal, offline-first notes app for macOS — built with Python and PyQt6.

## Features

- **Instant notes** — create, edit, and autosave in under a second
- **Phantom Recall** — AI-powered banner that detects when you're writing something similar to a past note
- **Auto-tagging** — automatically tags notes with `#work`, `#idea`, `#code`, `#reminder` etc. based on content
- **Rich text editing** — bold, italic, underline, strikethrough, bullet lists, numbered lists, checklists
- **Attachments** — attach any file to a note, open with double-click
- **Trash with auto-cleanup** — deleted notes stay for 28 days then are permanently removed
- **Passcode lock** — optional 4-digit PIN to lock the app on startup
- **Dark / Light mode** — toggle anytime
- **Export** — export notes as PDF or plain text
- **Fully offline** — no account, no cloud, no internet required

## Requirements

- Python 3.13+
- PyQt6
=
## Installation

```bash
# Clone the repo
git clone https://github.com/suveerkh/notes.git
cd phantom-notes

# Create and activate virtual environment
python3 -m venv .venv
source .venv/bin/activate

# Install dependencies
pip install PyQt6 yake
```

## Running

```bash
.venv/bin/python main.py
```

## Building a macOS .app

```bash
pip install pyinstaller
pyinstaller Phantom_Notes.spec
```

The built app will be at `dist/Phantom Notes.app`.

## Project Structure

```
phantom-notes/
├── main.py              # Entry point
├── db.py                # NoteManager — all database logic
├── styles.py            # Stylesheet + color tokens (dark/light)
├── constants.py         # SVG icon strings
├── ui/
│   ├── app.py           # Main window and all UI logic
│   ├── widgets.py       # NoteWidget, CheckableTextEdit, TransientListWidget
│   └── dialogs.py       # PasscodeDialog, ConfirmDialog
├── notes.icns           # App icon (macOS)
├── notes.png            # App icon (PNG)
└── Phantom_Notes.spec   # PyInstaller build config
```

## How Phantom Recall Works

While writing a note, Phantom Recall runs a similarity check against your past notes using Jaccard similarity on meaningful words (stop words excluded). If two notes share 2+ meaningful words at 15%+ similarity, a subtle banner appears with a link to the similar note. It triggers 1.5 seconds after you stop typing.

## License

MIT — free to use, modify, and distribute. See [LICENSE](LICENSE) for details.

---

Made by Phantom