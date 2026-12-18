
Set WshShell = CreateObject("WScript.Shell")

WshShell.CurrentDirectory = "C:\Users\Sneha\OneDrive\Desktop\Smart_Charge_Guardian"

WshShell.Run """C:\Users\Sneha\OneDrive\Desktop\Smart_Charge_Guardian\venv\Scripts\pythonw.exe"" ""C:\Users\Sneha\OneDrive\Desktop\Smart_Charge_Guardian\background_monitor.py""", 0, False
