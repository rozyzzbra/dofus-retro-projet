@echo off
rem Cree ton compte de jeu dans la base locale (le serveur doit etre lance).
where pwsh >nul 2>&1
if errorlevel 1 (
    powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0scripts\Creer-compte.ps1"
) else (
    pwsh -NoProfile -ExecutionPolicy Bypass -File "%~dp0scripts\Creer-compte.ps1"
)
pause
