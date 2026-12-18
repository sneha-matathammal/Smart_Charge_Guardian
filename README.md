\# Smart Charge Guardian 🔋



A Python-based laptop battery monitoring application designed to help users maintain healthier charging habits through real-time battery monitoring, alerts, and charging activity tracking.



\## Features



\- \*\*Real-Time Battery Monitoring:\*\* Tracks battery percentage and charging status.

\- \*\*Custom Charging Threshold:\*\* Allows users to configure a preferred charging alert threshold.

\- \*\*Sound Alerts:\*\* Plays a custom sound when the configured threshold is reached while charging.

\- \*\*Desktop Notifications:\*\* Sends notifications to inform users when the charging threshold is reached.

\- \*\*Battery Activity Logging:\*\* Records battery percentage and charging status in a CSV file.

\- \*\*Interactive Dashboard:\*\* Displays battery information and charging history.

\- \*\*Background Monitoring:\*\* Runs in the Windows system tray.

\- \*\*Automatic Startup:\*\* Launches automatically when the user signs in to Windows.



\## Technologies Used



\- Python

\- CustomTkinter

\- Psutil

\- Matplotlib

\- Winotify

\- Pystray

\- Pillow

\- CSV

\- Windows Task Scheduler



\## Project Workflow



1\. The application monitors the laptop battery percentage and charging status.

2\. Battery activity is recorded in a CSV file.

3\. The application checks whether the configured charging threshold has been reached.

4\. When the threshold is reached while connected to power, it sends a desktop notification and plays an alert sound.

5\. Background monitoring continues through the system tray.



\## Project Structure



```text

Smart\_Charge\_Guardian/

│

├── dashboard.py

├── background\_monitor.py

├── battery\_monitor.py

├── battery\_logger.py

├── config.py

├── charging\_history.csv

├── alert.wav

├── start\_monitor.bat

├── start\_monitor.vbs

└── README.md

```



\## Installation and Execution



1\. Clone or download this repository.

2\. Create and activate a Python virtual environment.

3\. Install the required dependencies.

4\. Run the dashboard:



```bash

python dashboard.py

```



5\. Run background monitoring:



```bash

python background\_monitor.py

```



\## Important Note



Smart Charge Guardian is a software-based monitoring and alert application. It does not physically disconnect the charger or automatically stop electrical charging.



\## Future Improvements



\- Advanced battery health analytics.

\- Charging pattern visualization.

\- Battery usage reports.

\- More configurable notification settings.



\## Author



Developed as a Python desktop application to encourage better laptop charging habits.

