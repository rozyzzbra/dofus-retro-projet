#!/bin/bash
# Resume court du dernier demarrage du serveur : vraies erreurs seulement.
#   bash C:/DofusLocal/outils/verifier_serveur.sh
L=/c/DofusLocal/logs/game.log
netstat -ano | grep -q ":5555 .*LISTEN" && echo "Serveur : ALLUME" || echo "Serveur : eteint"
grep -E "server is ready|All data was loaded" $L | tail -2
echo "--- erreurs (hors extra-monster, regroupees) ---"
grep -E "ERROR|Exception|lua.*error" $L | grep -v "extra-monster" \
  | sed -E 's/^[0-9:.]+ \[[^]]*\] //' | sort | uniq -c | sort -rn | head -15
echo "--- extra-monster : $(grep -c extra-monster $L) ligne(s) (connues, sans effet)"
