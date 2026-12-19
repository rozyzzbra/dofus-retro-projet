# Lance un programme dans cette fenetre et recopie tout ce qu'il affiche dans un fichier journal
# (pour pouvoir diagnostiquer un probleme sans recopier l'ecran).
param(
    [Parameter(Mandatory)][string]$Journal,
    [Parameter(Mandatory)][string]$Programme,
    [string]$Arguments = ''
)
$argv = @($Arguments -split ' ' | Where-Object { $_ -ne '' })
"=== Demarrage $(Get-Date -Format 'yyyy-MM-dd HH:mm:ss') : $Programme $Arguments" | Set-Content -Path $Journal -Encoding utf8
& $Programme @argv 2>&1 | ForEach-Object {
    $ligne = "$_"
    Write-Host $ligne
    [IO.File]::AppendAllText($Journal, $ligne + [Environment]::NewLine)
}
"=== Arret $(Get-Date -Format 'yyyy-MM-dd HH:mm:ss') (code $LASTEXITCODE)" | Add-Content -Path $Journal -Encoding utf8
Write-Host ""
Write-Host "Le programme s'est arrete. Journal : $Journal"
Read-Host "Appuie sur Entree pour fermer"
