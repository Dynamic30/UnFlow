from record import voice_record
from llm_transcribe import transcribe
import pyperclip
import ui


def worker(overlay):  # NEW: this function now drives the whole pipeline
    overlay.set_state("recording")            # NEW: bar shows "recording" look
    audio_1d = voice_record(overlay=overlay)  # CHANGED: pass overlay through
    if audio_1d is None:          # NEW: cancelled, skip transcription entirely
        return

    overlay.set_state("thinking")             # NEW: bar shows "thinking" wave

    full_text = transcribe(audio_1d)
    print(full_text)
    pyperclip.copy(full_text)


if __name__ == "__main__":
    ui.run(worker)  # NEW: Qt owns main thread, runs worker() in background