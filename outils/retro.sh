#!/bin/bash
# Recherche rapide dans le jeu Retro LOCAL (base + cartes Lua), sortie courte.
#   retro.sh cherche <texte>      objets, monstres, sorts dont le nom contient <texte>
#   retro.sh objet <id>           fiche objet (type, niveau, stats)
#   retro.sh monstre <id>         fiche monstre (grades, sorts) + ses drops
#   retro.sh sort <id>            sort : niveaux 1 et 6, cibles, type
#   retro.sh carte <x> <y>        cartes Lua aux coordonnees x,y (id, fichier)
#   retro.sh carteid <id>         fichier Lua + coordonnees + sorties d'une carte
#   retro.sh pnj <idcarte>        PNJ poses sur une carte
Q="bash /c/DofusLocal/outils/base/q.sh"; M=/c/DofusLocal/serveur/game/scripts/data/maps
c="$1"; a="$2"; b="$3"
num() { [[ "$1" =~ ^-?[0-9]+$ ]] || { echo "nombre attendu : $1"; exit 2; }; }
case "$c" in
  cherche)
    [[ "$a" =~ ^[^\'\"\\\;]+$ ]] || { echo "texte invalide"; exit 2; }
    $Q "SELECT 'objet' t,id,name nom,level niv FROM item_template WHERE name LIKE '%$a%'
        UNION ALL SELECT 'monstre',id,name,'' FROM monsters WHERE name LIKE '%$a%'
        UNION ALL SELECT 'sort',id,nom,'' FROM sorts WHERE nom LIKE '%$a%' LIMIT 40";;
  objet) num "$a"; $Q "SELECT id,type,name,level,pod,panoplie,statsTemplate FROM item_template WHERE id=$a\G";;
  monstre) num "$a"; $Q "SELECT id,name,gfxID,grades,spells,stats FROM monsters WHERE id=$a\G" 2>/dev/null \
             || $Q "SELECT * FROM monsters WHERE id=$a\G"
           $Q "SELECT objectId,objectName,percentGrade1 pct FROM drops WHERE monsterId=$a";;
  sort) num "$a"; $Q "SELECT id,nom,sprite,type,effectTarget,lvl1,lvl6 FROM sorts WHERE id=$a\G";;
  carte) num "$a"; num "$b"; ls $M/*/*_${a}_${b}.lua $M/*_${a}_${b}.lua 2>/dev/null | sed "s#$M/##" | sort -u;;
  carteid) num "$a"; f=$(ls $M/*/${a}_*.lua $M/${a}_*.lua 2>/dev/null | head -1)
           [ -n "$f" ] || { echo "carte $a : pas de Lua (peut-etre en base, table maps)"; exit 1; }
           echo "${f#$M/}"; grep -oE "moveEndTeleport\([0-9]+, *[0-9]+\)" "$f" | sort | uniq -c;;
  pnj) num "$a"; $Q "SELECT npcid,cellid,orientation FROM npcs WHERE mapid=$a";;
  *) sed -n '2,9p' "$0";;
esac
