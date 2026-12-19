#!/bin/sh
# Requete SQL sur starloco_game avec la configuration client du lanceur (le fichier n'est jamais affiche).
# Utilisation : sh q.sh "SELECT ..."   ou   sh q.sh < fichier.sql
DB=/c/DofusLocal/outils/mariadb/bin
CNF='C:/DofusLocal/secrets/client-starloco.cnf'
if [ -n "$1" ]; then
  "$DB/mariadb.exe" --defaults-extra-file="$CNF" --default-character-set=utf8 starloco_game -e "$1"
else
  "$DB/mariadb.exe" --defaults-extra-file="$CNF" --default-character-set=utf8 starloco_game
fi
