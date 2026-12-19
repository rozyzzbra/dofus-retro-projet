#!/bin/sh
# Extrait les os Dofus 3 puis fabrique les 9 sprites animes (n'installe rien). ~ plusieurs minutes.
cd /c/DofusLocal/creations/donjons/merkator/sprites
python -I extraire_os.py 2432 1890 1907 2418 2438 2439 2436 2437 2419 2>&1 | grep -v -i warn
for n in merkator pikoleur harpo boskotho poulpor kralabrah krabouilleur eskoglyphe cyclophandre; do
  echo "== $n"; python -I merkator_anime.py $n 2>&1 | grep -v -i "warn" | tail -4
done
echo FINI
