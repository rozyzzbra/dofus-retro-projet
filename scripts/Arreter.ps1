# Arrete tout ce que Lancer-StarLoco.bat a demarre (uniquement les programmes de C:\DofusLocal).
$root = Split-Path -Parent $PSScriptRoot
$procs = Get-CimInstance Win32_Process -Filter "Name='java.exe' OR Name='python.exe' OR Name='python3.exe'" |
    Where-Object { $_.CommandLine -and ($_.CommandLine -like "*game.jar*" -or $_.CommandLine -like "*login.jar*" -or $_.CommandLine -like "*http.server*DofusLocal*") }

if (Get-Process -Name 'Dofus Retro', 'Dofus' -ErrorAction SilentlyContinue) {
    Write-Host "Le client Dofus est encore ouvert : ferme-le d'abord pour que ton perso soit sauvegarde." -ForegroundColor Yellow
    Read-Host "Puis appuie sur Entree"
    Start-Sleep -Seconds 3
}

# Le jeu d'abord, puis la connexion, puis les fichiers lang.
foreach ($motif in '*game.jar*', '*login.jar*', '*http.server*') {
    foreach ($p in $procs | Where-Object { $_.CommandLine -like $motif }) {
        Write-Host "Arret de $($p.Name) ($motif)..."
        Stop-Process -Id $p.ProcessId -Force -ErrorAction SilentlyContinue
    }
}

Write-Host "Arret de la base de donnees..."
& (Join-Path $root 'outils\mariadb\bin\mariadb-admin.exe') "--defaults-extra-file=$(Join-Path $root 'secrets\client-root.cnf')" shutdown 2>$null
Write-Host "Termine." -ForegroundColor Green
