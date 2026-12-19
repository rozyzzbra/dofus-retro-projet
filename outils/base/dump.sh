#!/bin/bash
# usage: dump.sh <fichier.sql>  (sauvegarde complete de starloco_game)
P=$(grep -E "^database\.game\.pass" /c/DofusLocal/serveur/game/game.config.properties | sed -E 's/^[^ =]+[ =]+//' | tr -d '\r')
MYSQL_PWD="$P" /c/DofusLocal/outils/mariadb/bin/mysqldump.exe -h127.0.0.1 --skip-ssl -ustarloco --default-character-set=utf8 --single-transaction --routines starloco_game > "$1"
