@echo off
rem Ouvre la fenetre de forgemagie (facon Abrak) a cote du jeu.
rem Option : Fenetre-FM.bat NomDuPerso
set PERSO=%~1
set URL=http://127.0.0.1/fm.html?perso=%PERSO%
start "" "%URL%"
