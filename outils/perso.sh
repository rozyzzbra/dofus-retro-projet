#!/bin/bash
# Etat / depannage d'un perso.
#   bash C:/DofusLocal/outils/perso.sh <nom>             -> carte, case, energie, apparence, niveau
#   bash C:/DofusLocal/outils/perso.sh <nom> astrub      -> teleporte a Astrub (7411, 311)
#   bash C:/DofusLocal/outils/perso.sh <nom> repare      -> energie 10000 + fin du fantome (gfx 8004)
# Les modifs exigent le serveur ARRETE (sinon il ecrase). Sauvegarde world_players avant.
Q="bash /c/DofusLocal/outils/base/q.sh"; N="$1"; A="$2"
[ -n "$N" ] || { echo "usage: perso.sh nom [astrub|repare]"; exit 2; }
[[ "$N" =~ ^[A-Za-z0-9_-]+$ ]] || { echo "nom invalide"; exit 2; }
if [ -n "$A" ]; then
  if netstat -ano | grep -q ":5555 .*LISTEN"; then echo "Serveur allume : l'arreter d'abord."; exit 1; fi
  S=/c/DofusLocal/sauvegardes/perso-$(date +%Y%m%d-%H%M%S).sql
  /c/DofusLocal/outils/mariadb/bin/mariadb-dump.exe --defaults-extra-file=C:/DofusLocal/secrets/client-starloco.cnf starloco_login world_players > $S
  case "$A" in
    astrub) $Q "UPDATE starloco_login.world_players SET map=7411, cell=311 WHERE name='$N'";;
    repare) $Q "UPDATE starloco_login.world_players SET energy=10000, gfx=IF(gfx=8004,class*10+sexe,gfx) WHERE name='$N'";;
    *) echo "action inconnue"; exit 2;;
  esac
  echo "Fait (sauvegarde $S)."
fi
$Q "SELECT name,level,map,cell,energy,gfx,IF(gfx=8004,'FANTOME','') etat FROM starloco_login.world_players WHERE name='$N'"
