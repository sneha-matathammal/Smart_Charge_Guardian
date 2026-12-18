# Smart Charge Guardian 🔋

**A Python-Based Laptop Battery Monitoring and Charging Alert Application**

Smart Charge Guardian is a Windows desktop application developed using Python to help users maintain healthier laptop charging habits. It continuously monitors battery percentage and charging status, provides customizable charging threshold alerts, records battery activity, and displays battery statistics through an interactive dashboard.

The application runs in the background through the Windows system tray and can launch automatically when the user signs in to Windows.

---

## ✨ Features

- **Real-Time Battery Monitoring:** Tracks battery percentage and charger connection status.
- **Custom Charging Threshold:** Allows users to configure a preferred charging alert threshold between 50% and 100%.
- **Desktop Notifications:** Displays Windows notifications when the configured charging threshold is reached.
- **Custom Sound Alerts:** Plays a custom alert sound when the charging threshold is reached while connected to power.
- **Battery Activity Logging:** Stores battery percentage, date, time, and charging status in a CSV file.
- **Interactive Dashboard:** Displays live battery information and application status.
- **Battery Analytics:** Visualizes historical battery activity using graphs.
- **Settings Management:** Saves the configured charging threshold for future sessions.
- **Background Monitoring:** Continues monitoring through the Windows system tray, even after closing the dashboard.
- **Automatic Startup:** Launches the background monitor automatically when the user signs in to Windows.
- **Persistent Data Storage:** Stores application settings and battery history in the Windows AppData directory.

---

## 🖥️ Application Screenshots

### 1. Dashboard

![Dashboard](screenshots/dashboard.png)

### 2. Battery Analytics

![Analytics](screenshots/analytics.png)

### 3. Settings

![Settings](screenshots/settings.png)

---

## 🛠️ Technologies Used

| Technology | Purpose |
|---|---|
| Python | Core application development |
| CustomTkinter | Modern desktop user interface |
| Psutil | Battery monitoring |
| Matplotlib | Battery analytics and visualization |
| Winotify | Windows desktop notifications |
| Pystray | System tray integration |
| Pillow | System tray icon creation |
| CSV | Battery activity logging |
| JSON | Application settings storage |
| Threading | Background battery monitoring |
| PyInstaller | Packaging Python scripts into Windows executables |
| Windows Task Scheduler | Automatic application startup |

---

## ⚙️ Project Workflow

1. The application retrieves real-time battery information using Psutil.
2. It monitors battery percentage and charger connection status.
3. Battery activity is periodically recorded in a CSV file.
4. The application compares the current battery percentage with the saved charging threshold.
5. When the threshold is reached while the charger is connected, a Windows notification and custom sound alert are triggered.
6. The background monitoring process continues running independently through the system tray.
7. Users can open the dashboard to view battery information, analytics, and settings.

---

## 📁 Project Structure

```text
Smart_Charge_Guardian/
│
├── dashboard.py
├── background_monitor.py
├── battery_monitor.py
├── battery_logger.py
├── config.py
│
├── alert.wav
│
├── start_monitor.bat
├── start_monitor.vbs
│
├── screenshots/
│   ├── dashboard.png
│   ├── analytics.png
│   └── settings.png
│
├── requirements.txt
├── .gitignore
└── README.md
```

**Note:** Application settings and battery history are stored separately in:

```text
%LOCALAPPDATA%\SmartChargeGuardian\
│
├── settings.json
└── charging_history.csv
```

This keeps application data persistent and separate from the application installation folder.

---

## 🚀 Installation and Execution

### Prerequisites

- Windows 10 or Windows 11
- Python 3.10 or a compatible version
- Git

### 1. Clone the Repository

```bash
git clone https://github.com/sneha-matathammal/Smart_Charge_Guardian.git
```

### 2. Navigate to the Project Folder

```bash
cd Smart_Charge_Guardian
```

### 3. Create a Virtual Environment

```bash
python -m venv venv
```

### 4. Activate the Virtual Environment

```bash
venv\Scripts\activate
```

### 5. Install Dependencies

```bash
pip install -r requirements.txt
```

### 6. Run the Dashboard

```bash
python dashboard.py
```

### 7. Run Background Monitoring

Open another terminal and execute:

```bash
python background_monitor.py
```

The background monitor runs independently and provides system tray controls to open the dashboard or exit the application.

---

## 🪟 Windows Application (EXE)

Smart Charge Guardian can also run as a packaged Windows desktop application using PyInstaller.

The project contains two separate executables:

| Executable | Purpose |
|---|---|
| SmartChargeGuardian.exe | Opens the desktop dashboard |
| SmartChargeGuardianMonitor.exe | Runs background battery monitoring |

The packaged application supports:

- Background monitoring without an open dashboard.
- Windows system tray integration.
- Desktop notifications and custom sound alerts.
- Persistent settings and battery history.
- Automatic startup after Windows sign-in.

The packaged executables are generated using PyInstaller.

---

## ⚠️ Important Note

Smart Charge Guardian is a software-based laptop battery monitoring and alert application.

It monitors charging activity and notifies users when their configured threshold is reached. It does **not** physically disconnect the charger or automatically stop electrical charging.

Users must manually disconnect the charger after receiving the alert.

---

## 🔮 Future Improvements

- Advanced battery health analytics.
- Charging pattern analysis and reports.
- Battery usage statistics.
- Enhanced notification customization.
- Additional historical battery insights.
- Improved cross-platform compatibility.

---

## 👩‍💻 Author

**Sneha M.**

B.Tech – Artificial Intelligence

Developed as a Python desktop application to encourage better laptop charging habits through real-time monitoring, customizable alerts, and battery activity analytics.

**GitHub:** [sneha-matathammal](https://github.com/sneha-matathammal)

---

⭐ If you find this project interesting, consider giving the repository a star!