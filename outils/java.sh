#!/bin/bash
# Compile des .java du serveur dans game.jar.
#   bash C:/DofusLocal/outils/java.sh src/org/.../A.java [src/.../B.java ...]
# Chemins relatifs a serveur/game. Sauvegarde jar + sources dans sauvegardes/java-<date>/,
# fabrique game-X.jar, et remplace game.jar SEULEMENT si le port 5555 est libre.
set -e
G=/c/DofusLocal/serveur/game; J=/c/DofusLocal/outils/jdk/bin
cd $G
[ $# -ge 1 ] || { echo "usage: java.sh fichier.java ..."; exit 2; }
S=/c/DofusLocal/sauvegardes/java-$(date +%Y%m%d-%H%M%S); mkdir -p $S
cp game.jar $S/; for f in "$@"; do cp "$f" $S/; done
B=travail/build-java; rm -rf $B; mkdir -p $B
$J/javac -nowarn -encoding UTF-8 -cp "game.jar;libs/*" -d $B "$@" 2>&1 | grep -v "^Note:" || true
[ -n "$(find $B -name '*.class')" ] || { echo "ECHEC compilation"; exit 1; }
cp game.jar game-X.jar; $J/jar uf game-X.jar -C $B .
if netstat -ano | grep -q ":5555 .*LISTEN"; then
  echo "Compile OK -> game-X.jar. Serveur ALLUME : arreter puis relancer java.sh (ou cp game-X.jar game.jar)."
else
  cp game-X.jar game.jar; echo "Installe dans game.jar. Sauvegarde : $S. Relancer le serveur."
fi
