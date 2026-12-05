import subprocess
import wave

from piper import PiperVoice

# python -m piper.download_voices en_US-lessac-medium
piper_voice = PiperVoice.load("en_US-lessac-medium.onnx")
player = None


def speak(text):
    """
    Play the coach's response out loud using paplay

    Args:
        text: Coach's response

    Returns:
        None
    """
    global player

    # create a temporary .wav and spawn a process to play it
    with wave.open("/tmp/coach.wav", "wb") as wf:
        piper_voice.synthesize_wav(text.replace("*", ""), wf)
    player = subprocess.Popen(["paplay", "/tmp/coach.wav"])