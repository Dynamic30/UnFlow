import sounddevice as sd
import numpy as np
from scipy.io import wavfile
import queue
import threading
import time
import os
import tempfile

import signal

stop_flag = threading.Event()
STOP_FILE = os.path.join(tempfile.gettempdir(), "unflow.stop")

def handle_stop(signum, frame):
    stop_flag.set()

signal.signal(signal.SIGTERM, handle_stop)


SAMPLE_RATE = 16000  # Standard CD-quality audio (Hz)
# DURATION = 5.0       # Duration of the recording in seconds
CHANNELS = 1         # 1 for mono, 2 for stereo


q = queue.Queue()
_overlay = None


def callback(indata, frames, time, status):
    q.put(indata.copy())
    if _overlay is not None:  # NEW: feed mic level to the UI bars
        _overlay.set_level(float(np.sqrt(np.mean(indata**2))))


def voice_record(overlay=None):
    global _overlay
    _overlay = overlay
    if os.path.exists(STOP_FILE):
        os.remove(STOP_FILE)

    stream = sd.InputStream(
        samplerate=SAMPLE_RATE,
        channels=CHANNELS,
        dtype='float32',
        callback=callback
    )
    print("Recording Started")
    stream.start()

    while not stop_flag.is_set():
        if os.path.exists(STOP_FILE):
            os.remove(STOP_FILE)
            break
        if overlay is not None and overlay.stop_requested.is_set():  # NEW: allow click-to-stop
            break  # NEW
        if overlay is not None and overlay.cancel_requested.is_set():  # NEW
            stream.stop()
            stream.close()
            return None
        time.sleep(0.1)


    stream.stop()
    stream.close()
    chunks = []
    while not q.empty():
        chunks.append(q.get())

    audio_data = np.concatenate(chunks, axis=0)
    # wavfile.write("recorded_audio.wav", SAMPLE_RATE, audio_data)
    return audio_data.flatten()

if "__main__" == __name__:
    data = voice_record()
    print(data)