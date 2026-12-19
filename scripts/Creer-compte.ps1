# Cree (ou met a jour) un compte de jeu dans la base StarLoco locale.
# Le mot de passe est tape ici, en local : il n'est ni affiche ni enregistre en clair.
# Format StarLoco : SHA-512( hex( MD5(mot de passe) ) ).

$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $PSScriptRoot
$bin  = Join-Path $root 'outils\mariadb\bin'
$cnf  = Join-Path $root 'secrets\client-starloco.cnf'

& "$bin\mariadb-admin.exe" "--defaults-extra-file=$cnf" ping *> $null
if ($LASTEXITCODE -ne 0) {
    Write-Host "La base de donnees n'est pas lancee. Double-clique d'abord sur Lancer-StarLoco.bat." -ForegroundColor Red
    exit 1
}

function Read-Valid([string]$prompt, [string]$pattern, [string]$aide) {
    while ($true) {
        $v = (Read-Host $prompt).Trim()
        if ($v -match $pattern) { return $v }
        Write-Host "  $aide" -ForegroundColor Yellow
    }
}

$account = Read-Valid "Nom de compte (pour se connecter)" '^[A-Za-z0-9_-]{3,30}$' "3 a 30 caracteres : lettres, chiffres, - ou _"
$pseudo  = Read-Valid "Pseudo (affiche en jeu)" '^[A-Za-z0-9_-]{3,30}$' "3 a 30 caracteres : lettres, chiffres, - ou _"

while ($true) {
    $p1 = Read-Host "Mot de passe" -AsSecureString
    $p2 = Read-Host "Confirme le mot de passe" -AsSecureString
    $s1 = [Runtime.InteropServices.Marshal]::PtrToStringBSTR([Runtime.InteropServices.Marshal]::SecureStringToBSTR($p1))
    $s2 = [Runtime.InteropServices.Marshal]::PtrToStringBSTR([Runtime.InteropServices.Marshal]::SecureStringToBSTR($p2))
    if ($s1.Length -lt 4) { Write-Host "  4 caracteres minimum." -ForegroundColor Yellow; continue }
    if ($s1 -ne $s2)      { Write-Host "  Les deux mots de passe ne correspondent pas." -ForegroundColor Yellow; continue }
    break
}

function Get-Hex([byte[]]$bytes) { -join ($bytes | ForEach-Object { $_.ToString('x2') }) }
$md5  = Get-Hex ([System.Security.Cryptography.MD5]::Create().ComputeHash([Text.Encoding]::UTF8.GetBytes($s1)))
$hash = Get-Hex ([System.Security.Cryptography.SHA512]::Create().ComputeHash([Text.Encoding]::ASCII.GetBytes($md5)))
$s1 = $null; $s2 = $null

$sql = "INSERT INTO world_accounts (account, pass, pseudo, logged) VALUES ('$account', '$hash', '$pseudo', 0) " +
       "ON DUPLICATE KEY UPDATE pass = VALUES(pass), pseudo = VALUES(pseudo), logged = 0;"
$sql | & "$bin\mariadb.exe" "--defaults-extra-file=$cnf" starloco_login
if ($LASTEXITCODE -ne 0) { Write-Host "Echec de l'enregistrement du compte." -ForegroundColor Red; exit 1 }

Write-Host ""
Write-Host "Compte '$account' pret. Connecte-toi avec ce nom et ton mot de passe." -ForegroundColor Green
