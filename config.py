
import json
import os
import sys
import shutil

# Default application settings
CHARGE_LIMIT = 98
CHECK_INTERVAL = 5

# Find the application folder
if getattr(sys, "frozen", False):
    APP_DIR = os.path.dirname(sys.executable)
else:
    APP_DIR = os.path.dirname(os.path.abspath(__file__))

# Create one shared folder for application data
LOCAL_APP_DATA = os.environ.get("LOCALAPPDATA", os.path.expanduser("~"))
DATA_DIR = os.path.join(LOCAL_APP_DATA, "SmartChargeGuardian")
os.makedirs(DATA_DIR, exist_ok=True)

# Permanent data file locations
SETTINGS_FILE = os.path.join(DATA_DIR, "settings.json")
HISTORY_FILE = os.path.join(DATA_DIR, "charging_history.csv")


def migrate_existing_file(filename, destination):
    """Preserve and migrate existing application data."""

    if os.path.exists(destination):
        return

    possible_locations = [
        os.path.join(APP_DIR, filename),
        os.path.join(APP_DIR, "_internal", filename),
    ]

    for source in possible_locations:
        if os.path.isfile(source):
            shutil.copy2(source, destination)
            print(f"Existing {filename} migrated successfully.")
            return


# Migrate existing files if necessary
migrate_existing_file("settings.json", SETTINGS_FILE)
migrate_existing_file("charging_history.csv", HISTORY_FILE)


def get_charge_limit():
    """Read the saved charging threshold."""

    try:
        if os.path.exists(SETTINGS_FILE):
            with open(SETTINGS_FILE, "r") as file:
                settings = json.load(file)

            return int(settings.get("charge_limit", CHARGE_LIMIT))

    except (ValueError, TypeError, json.JSONDecodeError):
        pass

    return CHARGE_LIMIT


def save_charge_limit(value):
    """Save the charging threshold."""

    value = int(value)

    if not 50 <= value <= 100:
        raise ValueError("Threshold must be between 50 and 100.")

    settings = {"charge_limit": value}

    with open(SETTINGS_FILE, "w") as file:
        json.dump(settings, file, indent=4)

    return value
