
import os
import sys
import time
import threading
import subprocess
import winsound

import psutil
import pystray

from PIL import Image, ImageDraw
from winotify import Notification, audio

from battery_logger import log_battery_data
from config import CHARGE_LIMIT, CHECK_INTERVAL


# ==========================================
# APPLICATION CONFIGURATION
# ==========================================

BASE_DIR = os.path.dirname(os.path.abspath(__file__))
DASHBOARD_FILE = os.path.join(BASE_DIR, "dashboard.py")
ALERT_SOUND = os.path.join(BASE_DIR, "alert.wav")

CHECK_DELAY = 2

stop_event = threading.Event()
alert_triggered = False


# Ensure CSV logging uses the project folder
os.chdir(BASE_DIR)


# ==========================================
# BATTERY MONITORING
# ==========================================

def monitor_battery():

    global alert_triggered

    last_log_time = 0

    print("Smart Charge Guardian background monitor started.")
    print(f"Charging alert threshold: {CHARGE_LIMIT}%")

    while not stop_event.is_set():

        try:

            battery = psutil.sensors_battery()

            if battery is None:
                print("Battery information unavailable.")
                stop_event.wait(CHECK_DELAY)
                continue

            percentage = battery.percent
            charging = battery.power_plugged

            print(
                f"Battery: {percentage}% | "
                f"Charger connected: {charging}"
            )

            current_time = time.monotonic()

            # Record battery activity
            if current_time - last_log_time >= CHECK_INTERVAL:

                log_battery_data(
                    percentage,
                    charging
                )

                last_log_time = current_time

            # Check charging threshold
            if charging and percentage >= CHARGE_LIMIT:

                if not alert_triggered:

                    send_alert(percentage)
                    alert_triggered = True

            else:

                # Allow another alert after battery
                # falls below threshold or charger is removed.
                alert_triggered = False

        except Exception as error:

            print("Battery monitoring error:", error)

        stop_event.wait(CHECK_DELAY)

    print("Background battery monitoring stopped.")


# ==========================================
# NOTIFICATION AND SOUND
# ==========================================

def send_alert(percentage):

    print("Charging threshold reached!")

    try:

        if os.path.exists(ALERT_SOUND):

            winsound.PlaySound(
                ALERT_SOUND,
                winsound.SND_FILENAME | winsound.SND_ASYNC
            )

        toast = Notification(
            app_id="Smart Charge Guardian",
            title="Charging Limit Reached!",
            msg=(
                f"Your laptop battery has reached "
                f"{percentage}%. Please check your charger."
            ),
            duration="long"
        )

        toast.set_audio(audio.Default, loop=False)
        toast.show()

        print("Windows notification sent.")

    except Exception as error:

        print("Alert error:", error)


# ==========================================
# SYSTEM TRAY ICON
# ==========================================

def create_tray_image():

    image = Image.new(
        "RGB",
        (64, 64),
        color="#14212D"
    )

    draw = ImageDraw.Draw(image)

    # Green lightning symbol
    draw.polygon(
        [
            (35, 5),
            (17, 35),
            (29, 35),
            (23, 59),
            (48, 26),
            (35, 26)
        ],
        fill="#20C997"
    )

    return image


# ==========================================
# OPEN DASHBOARD
# ==========================================

def open_dashboard(icon, item):

    try:

        subprocess.Popen(
            [sys.executable, DASHBOARD_FILE],
            cwd=BASE_DIR
        )

        print("Dashboard opened.")

    except Exception as error:

        print("Could not open dashboard:", error)


# ==========================================
# EXIT APPLICATION
# ==========================================

def exit_application(icon, item):

    print("Exiting Smart Charge Guardian...")

    stop_event.set()

    icon.stop()


# ==========================================
# MAIN APPLICATION
# ==========================================


# ==========================================
# MAIN APPLICATION
# ==========================================

if __name__ == "__main__":

    monitor_thread = threading.Thread(
        target=monitor_battery,
        daemon=True
    )

    monitor_thread.start()

    tray_menu = pystray.Menu(
        pystray.MenuItem(
            "Open Dashboard",
            open_dashboard,
            default=True
        ),
        pystray.MenuItem(
            "Exit Smart Charge Guardian",
            exit_application
        )
    )

    tray_icon = pystray.Icon(
        "Smart Charge Guardian",
        create_tray_image(),
        "Smart Charge Guardian - Monitoring",
        tray_menu
    )

    print("System tray application started.")
    print("Use the tray menu to exit or press Ctrl+C.")

    try:
        tray_icon.run()

    except KeyboardInterrupt:
        print("\nCtrl+C detected. Stopping application...")

    finally:
        stop_event.set()
        tray_icon.stop()

        winsound.PlaySound(
            None,
            winsound.SND_PURGE
        )

        monitor_thread.join(timeout=3)

        print("Smart Charge Guardian exited.")
