@echo off
title Dofus Retro 1.50 - Launcher
netstat -ano | findstr /R /C:"127.0.0.1:8084 .*LISTENING" >nul
if not errorlevel 1 goto page
start "StarLoco - Launcher 1.50" /MIN python -I "%~dp0scripts\launcher150.py"
timeout /t 2 /nobreak >nul
:page
rem Fenetre sans barre d'adresse, comme une application (memes reglages que dans Chrome)
set "CH=%ProgramFiles%\Google\Chrome\Application\chrome.exe"
if not exist "%CH%" goto navigateur
start "" "%CH%" --app=http://127.0.0.1:8084/ --window-size=1256,800
exit /b
:navigateur
start "" http://127.0.0.1:8084/
