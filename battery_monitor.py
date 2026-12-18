
import psutil
import time
import winsound
from winotify import Notification, audio

# Charging threshold
from config import CHARGE_LIMIT, CHECK_INTERVAL
from battery_logger import log_battery_data

print("=" * 45)
print("          SMART CHARGE GUARDIAN")
print("=" * 45)

print(f"Charging Threshold: {CHARGE_LIMIT}%")
print("Monitoring battery...")

while True:

    # Get battery information
    battery = psutil.sensors_battery()

    if battery is None:
        print("Battery information unavailable.")
        break

    percentage = battery.percent
    charging = battery.power_plugged
    log_battery_data(percentage, charging)
    
    print(f"\nBattery Percentage: {percentage}%")

    if charging:
        print("Status: Charger Connected")
    else:
        print("Status: Charger Disconnected")

    if not charging:
        print("Reminder: Please connect your charger if needed.")

    # Check whether charging limit is reached
    if charging and percentage >= CHARGE_LIMIT:

        print("\n" + "=" * 45)
        print("         CHARGING LIMIT REACHED!")
        print(f"         Battery: {percentage}%")
        print("=" * 45)

        # Play sound alert
        winsound.MessageBeep(
            winsound.MB_ICONEXCLAMATION
        )

        # Display Windows notification
        toast = Notification(
            app_id="Smart Charge Guardian",
            title="Charging Limit Reached!",
            msg=f"Your laptop battery has reached {percentage}%.",
            duration="long"
        )

        toast.set_audio(audio.Default, loop=False)
        toast.show()

        print("Sound alert played.")
        print("Desktop notification sent.")
        print("Monitoring stopped.")

        break

    print("-" * 45)

    time.sleep(CHECK_INTERVAL)