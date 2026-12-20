@echo off
rem Arrete le serveur Dofus local StarLoco (ferme d'abord le client Dofus).
rem Arret PROPRE du jeu : sauvegarde complete puis arret (jusqu'a 3 min), force seulement en dernier recours.
rem Pour arreter le jeu seul a la main : creer le fichier serveur\game\arret.demande (ou Ctrl+C dans sa fenetre).
where pwsh >nul 2>&1
if errorlevel 1 (
    powershell -NoProfile -ExecutionPolicy Bypass -File "%~dp0scripts\Arreter.ps1"
) else (
    pwsh -NoProfile -ExecutionPolicy Bypass -File "%~dp0scripts\Arreter.ps1"
)
timeout /t 3 >nul
