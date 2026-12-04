#!/usr/bin/env python3
"""Generate memo_alarm.wav: three short beeps + one long beep (44.1kHz 16-bit mono PCM)."""
import math
import os
import struct
import wave

RATE = 44100
OUT = os.path.join(os.path.dirname(__file__), "alarm", "memo_alarm.wav")


def tone(freq, dur, vol=0.5):
    n = int(RATE * dur)
    frames = bytearray()
    for i in range(n):
        t = i / RATE
        env = min(1.0, i / (RATE * 0.01)) * min(1.0, (n - i) / (RATE * 0.02))
        s = math.sin(2 * math.pi * freq * t) + 0.4 * math.sin(2 * math.pi * freq * 2 * t)
        frames += struct.pack("<h", int(vol * env * s * 32767 / 1.4))
    return frames


def silence(dur):
    return b"\x00\x00" * int(RATE * dur)


os.makedirs(os.path.dirname(OUT), exist_ok=True)
data = b"".join([
    tone(880, 0.18), silence(0.08),
    tone(880, 0.18), silence(0.08),
    tone(880, 0.18), silence(0.12),
    tone(660, 0.45),
])
with wave.open(OUT, "wb") as w:
    w.setnchannels(1)
    w.setsampwidth(2)
    w.setframerate(RATE)
    w.writeframes(data)
print("wrote", OUT, len(data), "bytes PCM")
