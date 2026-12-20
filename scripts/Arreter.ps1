# Arrete tout ce que Lancer-StarLoco.bat a demarre (uniquement les programmes de C:\DofusLocal).
# Le serveur de jeu est arrete PROPREMENT : on depose le fichier serveur\game\arret.demande, le serveur le voit
# (en 1 s), deconnecte les joueurs, sauvegarde tout le monde et s'arrete tout seul. On ne force (Stop-Process -Force,
# sans sauvegarde) qu'en dernier recours, si le serveur ne s'est pas arrete apres $attenteMax secondes.
$root = Split-Path -Parent $PSScriptRoot
$attenteMax = 180
$procs = Get-CimInstance Win32_Process -Filter "Name='java.exe' OR Name='python.exe' OR Name='python3.exe'" |
    Where-Object { $_.CommandLine -and ($_.CommandLine -like "*game.jar*" -or $_.CommandLine -like "*login.jar*" -or $_.CommandLine -like "*http.server*DofusLocal*") }

if (Get-Process -Name 'Dofus Retro', 'Dofus' -ErrorAction SilentlyContinue) {
    Write-Host "Le client Dofus est encore ouvert : ferme-le d'abord pour que ton perso soit sauvegarde." -ForegroundColor Yellow
    Read-Host "Puis appuie sur Entree"
    Start-Sleep -Seconds 3
}

# 1. Le jeu : arret propre (sauvegarde), puis attente.
foreach ($p in $procs | Where-Object { $_.CommandLine -like '*game.jar*' }) {
    $signal = Join-Path $root 'serveur\game\arret.demande'
    Write-Host "Arret propre du serveur de jeu (sauvegarde en cours, jusqu'a $attenteMax s)..."
    Set-Content -Path $signal -Value (Get-Date -Format o) -ErrorAction SilentlyContinue
    if (Get-Process -Id $p.ProcessId -ErrorAction SilentlyContinue) {
        try { Wait-Process -Id $p.ProcessId -Timeout $attenteMax -ErrorAction Stop } catch {}
    }
    if (Get-Process -Id $p.ProcessId -ErrorAction SilentlyContinue) {
        Write-Host "Le serveur de jeu ne s'est pas arrete seul : arret force (les dernieres secondes peuvent etre perdues)." -ForegroundColor Red
        Stop-Process -Id $p.ProcessId -Force -ErrorAction SilentlyContinue
    } else {
        Write-Host "  Serveur de jeu arrete et sauvegarde." -ForegroundColor Green
    }
    Remove-Item -Path $signal -ErrorAction SilentlyContinue
}

# 2. Puis la connexion et les fichiers lang (rien a sauvegarder de leur cote).
foreach ($motif in '*login.jar*', '*http.server*') {
    foreach ($p in $procs | Where-Object { $_.CommandLine -like $motif }) {
        Write-Host "Arret de $($p.Name) ($motif)..."
        Stop-Process -Id $p.ProcessId -ErrorAction SilentlyContinue
        Start-Sleep -Milliseconds 500
        if (Get-Process -Id $p.ProcessId -ErrorAction SilentlyContinue) {
            Stop-Process -Id $p.ProcessId -Force -ErrorAction SilentlyContinue
        }
    }
}

# 3. La base en dernier (le jeu a fini d'ecrire).
Write-Host "Arret de la base de donnees..."
& (Join-Path $root 'outils\mariadb\bin\mariadb-admin.exe') "--defaults-extra-file=$(Join-Path $root 'secrets\client-root.cnf')" shutdown 2>$null
Write-Host "Termine." -ForegroundColor Green
