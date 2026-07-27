import sounddevice as sd
import numpy as np
from scipy.io import wavfile
from faster_whisper import WhisperModel


SAMPLE_RATE = 16000  # Standard CD-quality audio (Hz)
DURATION = 5.0       # Duration of the recording in seconds
CHANNELS = 1         # 1 for mono, 2 for stereo


def record():
    print("recording")
    audio_data = sd.rec(
        int(DURATION * SAMPLE_RATE), 
        samplerate=SAMPLE_RATE, 
        channels=CHANNELS, 
        dtype='float32'  # Returns values normalized between -1.0 and 1.0
    )

    sd.wait() # wait till recording is complete for that duration

    print("Finished Recording")
    print(f"Data type: {type(audio_data)}")
    print(f"Array shape: {audio_data.shape}")

    output_filename = "recorded_audio.wav"
    wavfile.write(output_filename, SAMPLE_RATE, audio_data)


    return audio_data.flatten()


def transcribe(audio_1d):
    model = WhisperModel("small", device="cpu", compute_type="float32")
    segments, info = model.transcribe(audio_1d, beam_size=5,language="en",vad_filter=True)

    full_text = " ".join(segment.text.strip() for segment in segments)


    return full_text

if "__main__" == __name__:
    audio_1d = record()
    text = transcribe(audio_1d)
    print(text)