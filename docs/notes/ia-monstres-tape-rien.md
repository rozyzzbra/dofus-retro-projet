---
name: ia-monstres-tape-rien
description: "Monstres qui \"tapent rien / passent tour\" - le vrai correctif (BuffFighterMind) et le piege du retypage de sorts"
metadata:
  node_type: memory
  type: project
  originSessionId: ecc1dbdf-f9f1-47d7-bd54-769f5a39ea85
  modified: 2026-12-14T16:41:23.787Z
---

Monstres qui ne tapent pas / passent leur tour sur StarLoco local.

**Vrai correctif (sûr, validé) :** le bug principal = la phase buff (type 1) tourne AVANT l'attaque et mange les PA (IA1/IA2/IA3/IA10 instancient tous `BuffFighterMind`, phases : invoc → buff allié → attaque → soin → attaque → buff ennemi). Corrigé dans `serveur/game/src/.../fight/ia/util/newia/BuffFighterMind.java` : réserver les PA de l'attaque de dégâts la moins chère avant de buffer. Couvre ~142 monstres (Mominotor, Poolay, Sphincter...). Jar installé le 14/12 (17:09).

**Piège à éviter :** repasser un sort de monstre de type 1→0 pour "réparer" un mob qui ne tape pas EST DANGEREUX. Testé le 14/12 sur 6 sorts (512,759,760,808,1158,327) → le serveur de test a PLANTÉ dès que la Momie Koalak a lancé le 760 Clepsydre (ciblage non-standard `effectTarget=0` qui casse l'IA d'attaque). Tout reverti. Ne retyper qu'au cas par cas avec test individuel, jamais en lot.

**Faux positifs fréquents** quand on cherche "aucun sort de dégâts" : invocateurs (Méga Craqueleur = invoque + buff, ses invoqués tapent), totems/cœurs/œufs/coffres (0-1 PA voulus), sorts qui TUENT (effet 141, ex. Doom du Gardien du Pont ≠ dégâts), PNJ dresseurs de dragodinde (PA3). Les mobs contact + PM faible (Rat Batteur) = équilibrage, pas un bug.

Voir [[capture-donjons-abrak-paquets]], [[abrak-reference-pour-tout]].
