import winsound

winsound.PlaySound(
    "alert.wav",
    winsound.SND_FILENAME
)

print("Custom charging alert played!")