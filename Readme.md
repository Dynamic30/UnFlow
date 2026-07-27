# UnFLow

A Wispr Flow clone — press a hotkey, speak, get clean text pasted wherever you need it. Runs fully locally, no cloud APIs.

## Explanation

UnFlow lets you record your voice with a single hotkey, transcribes it locally using faster-whisper, optionally cleans it up with a local LLM (via Ollama), and copies the final text to your clipboard — ready to paste anywhere.


## pipeline 

1. Hotkey trigger — a key press toggles recording on/off (toggle.sh + OS shortcut binding)
2. Record audio — captured live via sounddevice, shown with a floating overlay bar
3. Speech to text — transcribed locally using faster-whisper (no internet required)
4. LLM cleanup (optional) — a small local model (via Ollama) removes filler words and cleans up phrasing
5. Paste text — final text copied to clipboard automatically (pyperclip)

### Architecture
[press hotkey] -> [record audio] -> [speech to text] -> [llm cleanup] -> [paste text]

# Tech Stack
- Python 3.10+
- sounddevice — audio capture
- faster-whisper — local speech-to-text
- Ollama (optional, not added yet) — local LLM for transcript cleanup
- PySide6 — floating recording overlay
- pyperclip — clipboard integration
- bash — hotkey toggle script (Linux/macOS)

## Usage
1. Clone the repo and install dependencies (see SETUP.md)
2. Configure .env with your local paths
3. Bind toggle.sh to a hotkey of your choice
4. Press the hotkey to start recording, press again to stop and transcribe
5. Click the 'X' button to stop transcription

- For more detail, see [SETUP.md](SETUP.md)