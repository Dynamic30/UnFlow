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

## 3. Configure paths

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

On Windows, set only `PYTHON_BIN`, pointing to `pythonw.exe` (e.g. `C:\path\to\UnFlow\.venv\Scripts\pythonw.exe`). `PROJECT_DIR` is not needed.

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
```powershell
powershell -ExecutionPolicy Bypass -File toggle.ps1   # starts recording
powershell -ExecutionPolicy Bypass -File toggle.ps1   # stops, transcribes, copies to clipboard
```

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
Windows has no built-in "run command on hotkey" UI. Use **AutoHotkey v2**. This `.ahk` script binds Ctrl+Alt+Space:

```
^!Space::Run 'powershell -NoProfile -WindowStyle Hidden -ExecutionPolicy Bypass -File "C:\path\to\UnFlow\toggle.ps1"'
```

Put the `.ahk` file in `shell:startup` so it runs at login.

## Notes

- First run downloads the faster-whisper model (~500MB for `small`) — expect a delay.
- On Linux, the overlay requires `QT_QPA_PLATFORM=xcb` since frameless windows can't be positioned under native Wayland. `ui.py` sets it only on Linux.
- Stop the recording either by pressing the hotkey again or by clicking the floating bar.
- `toggle.ps1` is the Windows version. Since Windows has no SIGTERM, it stops recording by creating a stop file in `%TEMP%`.