
import math
import wave
import struct

sample_rate = 44100
duration = 0.22

# Three distinctive notes for the charging alert
frequencies = [660, 880, 1046]

with wave.open("alert.wav", "w") as sound:
    sound.setnchannels(1)
    sound.setsampwidth(2)
    sound.setframerate(sample_rate)

    for frequency in frequencies:

        for i in range(int(sample_rate * duration)):

            t = i / sample_rate

            # Smoothly fade the sound at the beginning and end
            fade = min(1, i / 1000, (sample_rate * duration - i) / 1000)

            value = 0.35 * fade * math.sin(
                2 * math.pi * frequency * t
            )

            sample = int(value * 32767)

            sound.writeframesraw(
                struct.pack("<h", sample)
            )

print("Custom charging alert created: alert.wav")
