#!/bin/bash
# usage: qf.sh fichier.sql  (execute un fichier SQL sur starloco_game)
P=$(grep -E "^database\.game\.pass" /c/DofusLocal/serveur/game/game.config.properties | sed -E 's/^[^ =]+[ =]+//' | tr -d '\r')
MYSQL_PWD="$P" /c/DofusLocal/outils/mariadb/bin/mysql.exe -h127.0.0.1 --skip-ssl -ustarloco starloco_game --default-character-set=utf8 < "$1"
