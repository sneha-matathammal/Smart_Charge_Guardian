
import csv
import os
from datetime import datetime

LOG_FILE = "charging_history.csv"

def log_battery_data(percentage, charging):

    file_exists = os.path.isfile(LOG_FILE)

    with open(LOG_FILE, "a", newline="") as file:

        writer = csv.writer(file)

        # Add headings when the file is first created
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
