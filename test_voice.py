import wave

from faster_whisper import WhisperModel
from piper import PiperVoice

TEXT = "Use Protect with Meowscarada this turn."

voice = PiperVoice.load("en_US-lessac-medium.onnx")
with wave.open("test.wav", "wb") as wf:
    voice.synthesize_wav(TEXT, wf)

print("'paplay test.wav' to test")
