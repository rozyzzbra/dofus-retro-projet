# Ecrit les fichiers de config des serveurs StarLoco a partir des secrets locaux.
# A relancer seulement si les secrets changent : sinon, modifie directement
# serveur\game\game.config.properties (taux, niveau de depart...).
param([switch]$Force)
$ErrorActionPreference = 'Stop'
$root = Split-Path -Parent $PSScriptRoot
$dbPass = (Get-Content (Join-Path $root 'secrets\mariadb-starloco.txt') -Raw).Trim()
$exKey  = (Get-Content (Join-Path $root 'secrets\exchange-key.txt') -Raw).Trim()

# Serveur 601 / cle "eratz" : la ligne qui existe deja dans world_servers (login.sql).
$serverId = 601; $serverKey = 'eratz'

$login = @"
# StarLoco - serveur de connexion (genere par scripts\Ecrire-configs.ps1)
system.server.exchange.ip 127.0.0.1
system.server.exchange.port 666
system.server.exchange.key $exKey

system.server.login.port 450
# Version minimale acceptee du client (1.39.8 electron).
system.server.login.version 1.39.8e

database.login.host 127.0.0.1
database.login.port 3306
database.login.user starloco
database.login.pass $dbPass
database.login.name starloco_login

# ---- Securite (facultatif : valeurs par defaut si absent) ----
# Connexions simultanees au login par IP, et delai avant de couper une connexion muette (secondes)
securite.connexions.parIp 10
securite.inactivite.secondes 60
"@

$game = @"
# StarLoco - serveur de jeu (genere par scripts\Ecrire-configs.ps1)
system.server.exchange.ip 127.0.0.1
system.server.exchange.port 666
system.server.exchange.key $exKey
system.server.encryption false
system.server.debug false
system.server.logs true

database.login.host 127.0.0.1
database.login.port 3306
database.login.user starloco
database.login.pass $dbPass
database.login.name starloco_login

database.game.host 127.0.0.1
database.game.port 3306
database.game.user starloco
database.game.pass $dbPass
database.game.name starloco_game

system.server.game.ip 127.0.0.1
system.server.game.port 5555
system.server.game.id $serverId
system.server.game.key $serverKey
system.server.game.version 1.39.8e

# ---- Taux (nombres entiers ; dropThreshold accepte les decimales) ----
system.server.game.rate.xp 1
system.server.game.rate.drop 1
system.server.game.rate.dropThreshold 1
system.server.game.rate.honor 1
system.server.game.rate.kamas 1
system.server.game.rate.job 1
system.server.game.rate.fm 1

# ---- Depart des nouveaux personnages ----
system.server.game.start.message Bienvenue sur ton serveur local !
system.server.game.start.level 1
system.server.game.start.kamas 0
system.server.game.start.map -1
system.server.game.start.cell -1

# ---- Regles ----
system.server.game.limitByIp 8
system.server.game.subscription false
system.server.game.autoReboot false
system.server.game.resetLimit true
system.server.game.maxPets false
system.server.game.allZaap false
system.server.game.allEmotes false
system.server.game.allowMulePvp false
system.server.game.timeByTurn 30
system.server.game.mode.christmas false
system.server.game.mode.halloween false
system.server.game.mode.heroic false
system.server.game.mode.event false
system.server.game.timeBetweenEvent 60

# ---- Securite (facultatif : valeurs par defaut si absent) ----
# API HTTP 8082 (fenetre Mes heros, forgemagie) : adresses d'ecoute separees par des virgules.
# Pour des amis via Tailscale : 127.0.0.1,<IP Tailscale de ce PC>
securite.api.ip 127.0.0.1
# Le ticket de connexion doit venir de la meme IP que celle vue par le serveur de login
securite.ticket.ip true
"@

$targets = @{
    (Join-Path $root 'serveur\login\login.config.properties') = $login
    (Join-Path $root 'serveur\game\game.config.properties')   = $game
}
foreach ($t in $targets.Keys) {
    if ((Test-Path $t) -and -not $Force) { Write-Host "Deja present, conserve : $t"; continue }
    [IO.File]::WriteAllText($t, $targets[$t].Replace("`r`n", "`n"), [Text.Encoding]::ASCII)
    Write-Host "Ecrit : $t"
}
