#!/bin/sh
cd /c/DofusLocal/creations/donjons/frigost/kolosso/sprites
for n in kolosso xa blerauve blerom wolvero croleur fleuro blerice; do
  echo "== $n"; python -I kolosso_anime.py $n 2>&1 | grep -v -i "warn" | tail -4
done
echo FINI
