# Demarre seulement la base MariaDB (pas le serveur de jeu), comme l'etape 1 de Lancer-StarLoco.bat.
$R = 'C:\DofusLocal'
$adm = "$R\outils\mariadb\bin\mariadb-admin.exe"
& $adm "--defaults-extra-file=$R\secrets\client-starloco.cnf" ping 2>$null | Out-Null
if ($LASTEXITCODE -ne 0) {
    Start-Process -FilePath "$R\outils\mariadb\bin\mariadbd.exe" -ArgumentList "--defaults-file=`"$R\donnees\mariadb\my.ini`"", "--log-error=`"$R\logs\mariadb.log`"" -WindowStyle Minimized
}
& $adm "--defaults-extra-file=$R\secrets\client-starloco.cnf" --wait=30 ping
