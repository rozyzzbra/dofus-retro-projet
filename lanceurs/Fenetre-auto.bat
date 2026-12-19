@echo off
rem Mode heros : affiche automatiquement la fenetre du perso dont c'est le tour en combat.
rem A lancer apres avoir ouvert les fenetres du jeu. Fermer la fenetre pour arreter.
start "StarLoco - Fenetre auto" /MIN pwsh -NoProfile -ExecutionPolicy Bypass -File "%~dp0scripts\Fenetre-auto.ps1"
