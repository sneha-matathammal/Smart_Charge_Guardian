
Set WshShell = CreateObject("WScript.Shell")

WshShell.CurrentDirectory = "C:\Users\Sneha\OneDrive\Desktop\Smart_Charge_Guardian\dist\SmartChargeGuardianMonitor"

WshShell.Run """C:\Users\Sneha\OneDrive\Desktop\Smart_Charge_Guardian\dist\SmartChargeGuardianMonitor\SmartChargeGuardianMonitor.exe""", 0, False
