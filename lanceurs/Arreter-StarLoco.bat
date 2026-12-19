@echo off
rem Arrete le serveur Dofus local StarLoco (ferme d'abord le client Dofus).
where pwsh >nul 2>&1
if errorlevel 1 (
    powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0scripts\Arreter.ps1"
) else (
    pwsh -NoProfile -ExecutionPolicy Bypass -File "%~dp0scripts\Arreter.ps1"
)
timeout /t 3 >nul
