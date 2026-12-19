#!/bin/sh
# Fabrique les 8 sprites en parallele (os deja extraits par extraire_os.py ; n'installe rien).
cd /c/DofusLocal/creations/donjons/sakai/sprites
[ -d d3_1321 ] || python -I extraire_os.py 1321 1323 1324 1325 1326 1327 1328 1329
echo grolloum marodeur gobosteur sapeur ouilleur courtilieur perku gobus | tr ' ' '\n' | xargs -P 8 -I{} sh -c 'python -I sakai_anime.py {} > log_{}.txt 2>&1; echo "{} code $?"'
echo FINI
