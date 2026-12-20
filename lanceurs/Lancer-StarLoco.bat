@echo off
rem ==========================================================
rem  Lance le serveur Dofus local StarLoco (tout reste sur ce PC)
rem  Ordre : base de donnees -> fichiers lang -> connexion -> jeu
rem ==========================================================
setlocal
set "ROOT=%~dp0"
set "JAVA=%ROOT%outils\java\bin\java.exe"
set "DB=%ROOT%outils\mariadb\bin"
rem Java 25 requis : l'option UseCompactObjectHeaders (moins de memoire) n'existe pas avant.
"%JAVA%" -XX:+UseCompactObjectHeaders -version >nul 2>&1 || (echo Java 25 requis dans outils\java ^(JDK Temurin 25^). & pause & exit /b 1)
set "PS=pwsh"
where pwsh >nul 2>&1 || set "PS=powershell"
set "WRAP=%PS% -NoProfile -ExecutionPolicy Bypass -File "%ROOT%scripts\Lancer-avec-journal.ps1""
if not exist "%ROOT%logs" mkdir "%ROOT%logs"

netstat -ano | findstr /R /C:":450 .*LISTENING" >nul
if not errorlevel 1 (
    echo Le serveur est DEJA lance. Pas besoin de relancer ce fichier.
    echo Pour tout arreter : Arreter-StarLoco.bat
    pause
    exit /b 0
)

echo [1/4] Base de donnees...
"%DB%\mariadb-admin.exe" --defaults-extra-file="%ROOT%secrets\client-starloco.cnf" ping >nul 2>&1
if errorlevel 1 (
    start "StarLoco - Base de donnees" /MIN "%DB%\mariadbd.exe" --defaults-file="%ROOT%donnees\mariadb\my.ini" --log-error="%ROOT%logs\mariadb.log"
    "%DB%\mariadb-admin.exe" --defaults-extra-file="%ROOT%secrets\client-starloco.cnf" --wait=30 ping >nul 2>&1
    if errorlevel 1 (
        echo   ERREUR : la base ne demarre pas. Details dans logs\mariadb.log
        pause
        exit /b 1
    )
)
echo   OK

echo [2/4] Fichiers lang (http://127.0.0.1/)...
netstat -ano | findstr /R /C:":80 .*LISTENING" >nul
if errorlevel 1 (
    start "StarLoco - Fichiers lang" /MIN %WRAP% -Journal "%ROOT%logs\lang.log" -Programme python "-Arguments:-I -m http.server 80 --bind 0.0.0.0 --directory %ROOT%web"
)
echo   OK

netstat -ano | findstr /R /C:":8080 .*LISTENING" >nul
if errorlevel 1 (
    start "StarLoco - Inscription" /MIN %WRAP% -Journal "%ROOT%logs\inscription.log" -Programme python "-Arguments:-I %ROOT%scripts\inscription.py"
)

echo [3/4] Serveur de connexion (port 450)...
start "StarLoco - Connexion" /D "%ROOT%serveur\login" %WRAP% -Journal "%ROOT%logs\login.log" -Programme "%JAVA%" "-Arguments:-Xms256m -Xmx512m -XX:+UseCompactObjectHeaders -jar login.jar"
timeout /t 8 /nobreak >nul

echo [4/4] Serveur de jeu (port 5555)...
rem Une demande d'arret restee d'une session precedente arreterait le serveur des son demarrage.
if exist "%ROOT%serveur\game\arret.demande" del /q "%ROOT%serveur\game\arret.demande"
start "StarLoco - Jeu" /D "%ROOT%serveur\game" %WRAP% -Journal "%ROOT%logs\game.log" -Programme "%JAVA%" "-Arguments:-Xms1536m -Xmx1536m -XX:+UseCompactObjectHeaders -XX:+UseG1GC -XX:MaxGCPauseMillis=50 -XX:+UseStringDeduplication -XX:+HeapDumpOnOutOfMemoryError -XX:HeapDumpPath=. -Xlog:gc*:file=gc.log:time,uptime:filecount=5,filesize=10m -jar game.jar"

echo.
echo Le serveur de jeu met environ 2 minutes a charger le monde.
echo Attends que la fenetre "StarLoco - Jeu" affiche "The server is ready",
echo puis lance le client : %ROOT%client\Dofus Retro.exe
echo.
echo Si le pare-feu Windows pose une question pour Java ou Python : clique ANNULER.
echo (Le jeu marche quand meme sur ce PC, et reste invisible depuis le reseau.)
echo.
pause
