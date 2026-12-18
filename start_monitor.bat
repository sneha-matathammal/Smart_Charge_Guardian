
@echo off
cd /d "C:\Users\Sneha\OneDrive\Desktop\Smart_Charge_Guardian"
echo Starting Smart Charge Guardian... > startup_log.txt
"C:\Users\Sneha\OneDrive\Desktop\Smart_Charge_Guardian\venv\Scripts\python.exe" "C:\Users\Sneha\OneDrive\Desktop\Smart_Charge_Guardian\background_monitor.py" >> startup_log.txt 2>&1
echo Monitor stopped or failed. >> startup_log.txt
