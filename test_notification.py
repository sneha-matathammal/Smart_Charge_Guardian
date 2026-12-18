
from winotify import Notification, audio

toast = Notification(
    app_id="Smart Charge Guardian",
    title="Smart Charge Guardian",
    msg="Your laptop has reached the charging limit!",
    duration="long"
)

toast.set_audio(audio.Default, loop=False)

toast.show()

print("Windows notification triggered!")
