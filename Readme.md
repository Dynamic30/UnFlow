<p align="center">
  <img src="logo/01-bars.svg" width="96" alt="UnFlow logo">
</p>

<h1 align="center">UnFlow</h1>

<p align="center">Press a hotkey, speak, and get the text on your clipboard. Runs fully on your machine, with no cloud APIs.</p>

<p align="center">
  <img src="https://img.shields.io/badge/Python-3.10%2B-3776AB" alt="Python 3.10+">
  <img src="https://img.shields.io/badge/faster--whisper-1.x-FF6F00" alt="faster-whisper">
  <img src="https://img.shields.io/badge/PySide6-6.x-41CD52" alt="PySide6">
  <img src="https://img.shields.io/badge/license-see%20LICENSE-lightgrey" alt="License">
</p>

## What it does

UnFlow is a local take on Wispr Flow. You press a hotkey and speak, and a small floating bar shows that it is listening. When you press the hotkey again, it transcribes what you said and copies the text to your clipboard, ready to paste anywhere.

Speech recognition runs locally with faster-whisper, so no audio leaves your machine.

## Features

- One-key toggle: the same hotkey starts and stops a recording.
- Floating bar: a small pill near the bottom of the screen with bars that move with your mic level, and a blue wave while it transcribes.
- Click to stop: click the bar to stop and transcribe, or click the red **X** to cancel and throw away the recording.
- Drag to move: drag the bar anywhere on screen.
- Local speech to text: faster-whisper `small` model on the CPU, English, with voice-activity filtering to skip silence.
- Clipboard output: the result is copied with `pyperclip`, so you paste it with Ctrl+V.

## How it works

```
hotkey -> toggle.sh -> record audio -> speech to text -> (LLM cleanup) -> clipboard
```

1. **Toggle.** `toggle.sh` is bound to a hotkey. On the first press it starts `main.py` in the background and writes its PID to `/tmp/unflow.lock`. On the second press it sends that process `SIGTERM`.
2. **Overlay.** `ui.py` shows the floating bar. Qt owns the main thread, and the rest of the steps run in a background worker thread.
3. **Record.** `record.py` captures 16 kHz mono audio with `sounddevice` and sends the mic level to the bar. It stops on `SIGTERM` or a click on the bar, and returns nothing if you cancel.
4. **Transcribe.** `llm_transcribe.py` runs faster-whisper on the recorded audio and joins the segments into one string.
5. **Clean up (planned).** A small local model through Ollama will remove filler words and tidy the phrasing. This step is not added yet.
6. **Copy.** `main.py` copies the final text to the clipboard and the app exits.

Stack: Python, sounddevice, faster-whisper, PySide6, pyperclip, and a bash toggle script.

## Project structure

```
main.py             Entry point: runs the pipeline in a worker thread under the overlay
record.py           Microphone capture, stop on SIGTERM / click, cancel support
llm_transcribe.py   faster-whisper transcription (LLM cleanup will live here)
ui.py               Floating recorder bar (PySide6); run it alone for a demo
toggle.sh           Start/stop script to bind to a hotkey (Linux/macOS)
toggle.ps1          Start/stop script for Windows
.env.example        Template for PROJECT_DIR and PYTHON_BIN used by toggle.sh
requirements.txt    Python dependencies
SETUP.md            Full setup guide, including hotkey binding per OS
```

## Getting started

### Prerequisites

- Python 3.10 or newer.
- A working microphone.
- A clipboard tool on Linux: `xclip` on X11, or `wl-clipboard` on Wayland.
- About 500 MB of disk space for the Whisper `small` model, downloaded on first run.

### Install

```bash
git clone https://github.com/Dynamic30/UnFlow.git
cd UnFlow
pip install -r requirements.txt
```

### Configure

Copy `.env.example` to `.env` and set your paths. The file is in `.gitignore`.

```bash
PROJECT_DIR="/absolute/path/to/UnFlow"
PYTHON_BIN="/absolute/path/to/your/python"
```

Then make the toggle script executable:

```bash
chmod +x toggle.sh
```

### Run

```bash
./toggle.sh   # starts recording, the bar appears
./toggle.sh   # stops, transcribes, copies to the clipboard
```

Logs go to `/tmp/unflow.log`. To try only the overlay with fake audio levels, run `python ui.py`.

### Bind a hotkey

Bind `toggle.sh` to a global shortcut in your desktop environment. [SETUP.md](SETUP.md) has steps for KDE, macOS and Windows.

### Using the app

Press the hotkey and speak. The white bars follow your voice. Press the hotkey again, or click the bar, to stop. The bars turn into a blue wave while it transcribes, and the bar closes when the text is on your clipboard. Click the red **X** to cancel without transcribing.

## Limitations

- English only, and the `small` model runs on the CPU, so long recordings take a few seconds to transcribe.
- The model loads on every run, which adds a delay before each transcription.
- The text is copied to the clipboard, not typed into the active window. You paste it yourself.
- LLM cleanup with Ollama is not added yet.
- On Linux the overlay runs through XWayland (`QT_QPA_PLATFORM=xcb`), because native Wayland cannot position frameless windows.
