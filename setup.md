# UnFlow Setup

Voice-to-clipboard transcription tool.

## Requirements

- Python 3.10+
- A working microphone

## 1. Clone and install dependencies

```bash
git clone <your-repo-url>
cd UnFlow

pip install -r requirements.txt
```

If `requirements.txt` isn't present, install manually:

```bash
pip install sounddevice numpy scipy faster-whisper pyperclip PySide6
```

## 2. Clipboard backend

### Linux
`pyperclip` needs a system clipboard tool. Check your session type:

```bash
echo $XDG_SESSION_TYPE
```

- `x11`: `sudo dnf install xclip` (or `apt install xclip` on Debian/Ubuntu)
- `wayland`: `sudo dnf install wl-clipboard`

### macOS
No extra install needed — `pyperclip` uses the built-in `pbcopy`.

### Windows
No extra install needed — `pyperclip` uses the built-in clipboard API.

## 3. Configure paths (Linux/macOS only)

Windows users can skip this — see Step 6 for the hotkey equivalent instead.

Copy the example env file and edit it:

```bash
cp .env.example .env
```

Edit `.env`:

```bash
PROJECT_DIR="/absolute/path/to/UnFlow"
PYTHON_BIN="/absolute/path/to/your/python"
```

Find your Python path with:

```bash
which python      # Linux/macOS
```

(run this inside the environment you installed dependencies into)

## 4. Make the toggle script executable (Linux/macOS)

```bash
chmod +x toggle.sh
```

## 5. Test manually

### Linux/macOS
```bash
./toggle.sh   # starts recording, overlay bar appears
./toggle.sh   # stops recording, transcribes, copies to clipboard
```

Check `/tmp/unflow.log` if something doesn't work.

### Windows
Run the equivalent toggle script (`toggle.ps1` or `toggle.bat`, if provided) twice the same way, or run `python main.py` directly for a manual test — Ctrl+C won't cleanly stop it once the overlay is running, so use the click-to-stop or hotkey path instead.

## 6. Bind to a hotkey

### Linux (KDE example)
1. **System Settings → Shortcuts → Custom Shortcuts**
2. Right-click → **New → Global Shortcut → Command/URL**
3. Name it (e.g. `UnFlow Toggle`)
4. **Trigger** tab → click the capture field → press your desired key
5. **Action** tab → Command:
   ```
   /absolute/path/to/UnFlow/toggle.sh
   ```
6. Apply, then test by pressing the key twice (start, then stop)

If your key isn't recognized by KDE's capture field, find its raw keycode first:

```bash
sudo libinput debug-events
```
or under X11:
```bash
xev
```

### macOS
Global hotkeys aren't scriptable from the terminal the way KDE allows. Use one of:
- **Automator** (Quick Action + Shell Script step running `toggle.sh`), bound to a keyboard shortcut in **System Settings → Keyboard → Keyboard Shortcuts → App Shortcuts**
- **Karabiner-Elements** / **BetterTouchTool** for finer-grained key remapping (e.g. mapping a Fn/Globe key)

### Windows
Windows has no built-in "run command on hotkey" UI. Use one of:
- **AutoHotkey** (recommended) — a small `.ahk` script binds a key combo to run your `toggle.ps1`/`toggle.bat`
- Task Scheduler with a keyboard-trigger workaround (clunkier, not recommended)

## Notes

- First run downloads the faster-whisper model (~500MB for `small`) — expect a delay.
- On Linux, the overlay requires `QT_QPA_PLATFORM=xcb` (already set in `ui.py`) since frameless windows can't be positioned under native Wayland. macOS/Windows don't need this.
- Stop the recording either by pressing the hotkey again or by clicking the floating bar.
- `toggle.sh` is Linux/macOS (bash). Windows needs a separate `toggle.ps1` (PowerShell) or `toggle.bat` using equivalent start/stop logic (process lock file + `Stop-Process`/`taskkill` instead of `kill -SIGTERM`). **Not included in this repo yet** — Windows users will need to write their own, or wait for it to be added.