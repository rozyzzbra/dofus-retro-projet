# Lance le client Dofus Retro pour chaque compte coche.
# Usage : PowerShell -> .\lancer.ps1
# Les comptes sont lus dans comptes-choisis.txt (un nom par ligne).
# Les mots de passe ne sont jamais lus ni stockes par ce script : tu te connectes toi-meme.

$client = "C:\DofusLocal\client\Dofus Retro.exe"
$liste  = Join-Path $PSScriptRoot "comptes-choisis.txt"

if (-not (Test-Path $client)) {
    Write-Host "Client introuvable : $client" -ForegroundColor Red
    exit 1
}
if (-not (Test-Path $liste)) {
    Write-Host "Fichier absent : $liste" -ForegroundColor Red
    Write-Host "Cree-le avec un nom de compte par ligne."
    exit 1
}

$comptes = Get-Content $liste | Where-Object { $_.Trim() -ne "" }
if ($comptes.Count -eq 0) {
    Write-Host "Aucun compte dans $liste" -ForegroundColor Yellow
    exit 0
}

foreach ($c in $comptes) {
    Start-Process -FilePath $client -WorkingDirectory (Split-Path $client)
    Write-Host "Client lance pour le compte : $c  (connecte-toi a la main)"
    Start-Sleep -Seconds 3
}
