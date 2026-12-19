#!/bin/sh
cd /c/DofusLocal/creations/donjons/frigost/glours/sprites
for n in glourseleste aperiglours boulglours gloursaya glourmand glouragan meliglours; do
  echo "== $n"; python -I glours_anime.py $n 2>&1 | grep -v -i "warn" | tail -4
done
echo FINI
