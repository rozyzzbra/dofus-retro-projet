@echo off
title Dofus Retro - Launcher
for /f %%e in ('echo prompt $E^| cmd') do set "E=%%e"
set "O=%E%[38;2;255;125;38m"
set "J=%E%[38;2;232;200;138m"
set "V=%E%[38;2;127;214;142m"
set "R=%E%[38;2;255;138;122m"
set "G=%E%[90m"
set "N=%E%[0m"
cls
echo.
echo   %O%+======================================================+%N%
echo   %O%^|%N%                                                      %O%^|%N%
echo   %O%^|%N%       %J%D O F U S   R E T R O%N%   -   %O%L A U N C H E R%N%    %O%^|%N%
echo   %O%^|%N%                                                      %O%^|%N%
echo   %O%+======================================================+%N%
echo.
netstat -ano | findstr /R /C:":5555 .*LISTENING" >nul
if errorlevel 1 goto srvko
echo   %V%[OK]%N%  Serveur de jeu      %V%allume%N%
goto lanceur
:srvko
echo   %R%[!!]%N%  Serveur de jeu      %R%eteint%N%  %G%- lance Lancer-StarLoco.bat%N%
:lanceur
netstat -ano | findstr /R /C:"127.0.0.1:8083 .*LISTENING" >nul
if not errorlevel 1 goto dejala
start "StarLoco - Launcher" /MIN python -I "%~dp0scripts\launcher.py"
echo   %O%[..]%N%  Launcher            %O%demarrage...%N%
timeout /t 2 /nobreak >nul
goto page
:dejala
echo   %V%[OK]%N%  Launcher            %V%deja lance%N%
:page
start "" http://127.0.0.1:8083/
echo   %V%[OK]%N%  Page des comptes    %V%ouverte%N%
echo.
echo   %G%Cette fenetre se ferme toute seule...%N%
timeout /t 3 /nobreak >nul
