import csv
import os
from datetime import datetime
from config import HISTORY_FILE


def log_battery_data(percentage, charging):
    os.makedirs(os.path.dirname(HISTORY_FILE), exist_ok=True)

    file_exists = os.path.isfile(HISTORY_FILE)

    with open(HISTORY_FILE, "a", newline="", encoding="utf-8") as file:
        writer = csv.writer(file)

        if not file_exists:
            writer.writerow([
                "Date",
                "Time",
                "Battery Percentage",
                "Charging Status"
            ])

        now = datetime.now()
        status = "Charging" if charging else "Disconnected"

        writer.writerow([
            now.strftime("%Y-%m-%d"),
            now.strftime("%H:%M:%S"),
            percentage,
            status
        ])

    print("Battery activity recorded.")