---
name: capture-donjons-abrak-paquets
description: "capturer la disposition des salles/donjons d'Abrak via les paquets du client (extracteur global)"
metadata:
  node_type: memory
  type: reference
  originSessionId: 4bde9215-8917-4f14-a1ef-5d8c470deace
  modified: 2026-12-14T17:56:41.489Z
---

Pour récupérer la vraie disposition d'un donjon/zone d'Abrak : parcourir (ou **spectater**, `Fight.joinAsSpectator` envoie les mêmes GM que les combattants) les salles dans le client Abrak, puis lancer l'extracteur global.

Outils dans `C:\DofusLocal\travail\analyse-paquets\` :
- `extracteur.py` : lit tous les logs (`godot*.log` lignes `<<`, `sessions/*.log` lignes `NET<`), suit `GDM|<mapId>` (carte courante), parse les `GM|` → sort `cartes.json` + `RAPPORT.md` (disposition par carte : groupes avec **case**, combats avec **case + stats réelles**).
- `guetteur.py` : surveille en arrière-plan, sort (exit 0) dès qu'une nouvelle carte d'une zone donnée apparaît dans un GDM.

Formats GM (source StarLoco) : `-3` = groupe sur carte `+cell;orient;etoile;groupId;ids;-3;gfx^t,..;niveaux,..;coul` (prendre `f[0]`=case, `f[t-1]`=ids avec doublons, `f[t+2]`=niveaux) ; `-2` = combattant `+cell;1;0;id;TEMPLATE;-2;gfx^t;grade;c;c;c;,,,,;pdvMax;pa;pm;res...`. ATTENTION : le rapport fusionne les doublons (set de niveaux) — pour les comptes exacts (listes du générateur) relire le champ `ids` brut du `-3`.

Les paquets viennent du client connecté à **Abrak** (serveur de référence), donc les mapId sont ceux d'Abrak, pas forcément ceux du serveur local.

Minotoror d'Abrak (capturé 14/12) : île 9538/9539/9550 ; labyrinthe 21210 (entrée Gamino+Scaratos) → 21211 (boss **Mominotor 831**) → 21212 (boss **Déminoboule 832**) → 21213 (les deux) → 9880 (final : Minotoror 121 + Mominotor + Déminoboule). Boss custom, pas forcés au grade max en jeu (Déminoboule vu grade 4 / 4300 PV). Compositions injectées dans `creations/donjons/donjons-abrak/generer.py` ligne des groupes MINO. Voir [[donjons-et-butin-comme-abrak]] et [[extraction-perso-abrak-log]].

**Sorts lancés** = paquet `GA;300;<fighterId>;<sortId>,<case>,...` (le `GA;302` est l'animation, pas le lancer). PIÈGE : les fighterId (`-2`,`-3`... négatifs = monstres ; gros positifs ~442xxx = joueurs) sont **réutilisés d'un combat à l'autre** → réinitialiser la table fighterId→template à **chaque `GDM`**, sinon mauvaise attribution. Un paquet prouve la **présence** d'un sort (il est lancé donc dans le set), jamais l'absence. L'**IA** (quel sort, ciblage) est côté serveur, PAS dans les paquets — seulement inférable de l'ordre des lancers.

Vérif sorts Minotoror (14/12) : Mominotor 831 (822-825) et minions (668,829,830,836) = déjà identiques au serveur local. Seul écart : **Déminoboule 832** lance 368 (poussée) là où le serveur avait 481 (même effet) → remplacé **481→368** sur les 5 grades (`UPDATE monsters`, id 832 non géré par aucune création donc edit DB direct durable). NB `creations/monstres/abrak-monstres/donnees/*_locaux.tsv` et `monstres_sorts.tsv` = **dump du serveur LOCAL**, pas des données Abrak.
