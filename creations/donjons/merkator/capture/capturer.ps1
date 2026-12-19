# Capture (lecture seule) des echanges entre TON client Abrak et le serveur Abrak, pour etudier le combat de Merkator.
#   powershell -File capturer.ps1            -> trouve le jeu Abrak lance, son serveur, et capture jusqu'a Ctrl+C (ou 60 min)
#   powershell -File capturer.ps1 -Liste     -> montre seulement ce qui serait capture
# Ecrit captures\abrak-<date>.pcapng ici. N'envoie rien, ne modifie rien, ne touche pas au client Abrak.
param([switch]$Liste, [int]$Minutes = 60)
$tshark = 'C:\Program Files\Wireshark\tshark.exe'
$ici = Split-Path -Parent $MyInvocation.MyCommand.Path
$procs = Get-Process | Where-Object { $_.Path -match 'Abrak' -and $_.Path -notmatch 'Launcher|updater' }
if (-not $procs) { $procs = Get-Process | Where-Object { $_.Path -match 'Abrak' } }
if (-not $procs) { Write-Host 'Jeu Abrak non trouve : lance-le et connecte un perso, puis relance ce script.'; exit 1 }
$cx = Get-NetTCPConnection -State Established -OwningProcess $procs.Id -ErrorAction SilentlyContinue |
      Where-Object { $_.RemoteAddress -notmatch '^(127\.|::1|0\.)' }
if (-not $cx) { Write-Host 'Aucune connexion du jeu vers un serveur : connecte un perso puis relance.'; exit 1 }
$ips = $cx.RemoteAddress | Sort-Object -Unique
Write-Host ('processus : ' + (($procs | ForEach-Object { "$($_.ProcessName) ($($_.Id))" }) -join ', '))
$cx | Select-Object RemoteAddress, RemotePort | Sort-Object RemoteAddress, RemotePort -Unique | Format-Table | Out-String | Write-Host
# interface utilisee pour joindre le serveur (VPN compris)
$alias = (Find-NetRoute -RemoteIPAddress $ips[0] | Select-Object -First 1).InterfaceAlias
$num = (& $tshark -D) | Where-Object { $_ -match "\($([regex]::Escape($alias))\)" } | ForEach-Object { ($_ -split '\.')[0] } | Select-Object -First 1
$filtre = ($ips | ForEach-Object { "host $_" }) -join ' or '
Write-Host "interface : $alias (tshark $num) ; filtre : $filtre"
if ($Liste) { exit 0 }
New-Item -ItemType Directory -Force (Join-Path $ici 'captures') | Out-Null
$sortie = Join-Path $ici ("captures\abrak-{0}.pcapng" -f (Get-Date -Format 'yyyyMMdd-HHmmss'))
Write-Host "capture -> $sortie (Ctrl+C pour arreter, sinon $Minutes min)"
& $tshark -i $num -f $filtre -a "duration:$($Minutes * 60)" -w $sortie
