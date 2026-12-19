---
name: patch-19-12-ia-vol-pandawa
description: Patch 19/12 - Degelee Mominotor, vol de vie (108), lancer Pandawa (ordre 51/950) ; banc patch_test.py
metadata:
  type: project
---
Corrigé 19/12 (game-X.jar, validé sur serveur de test avec `test/robot-ia/patch_test.py <jar>`) :
- **IA lancer** : `InvocationFighterMind.lancer()` = sorts invoque-sur-case + frappe derrière (245, 825, 618, 2206) → case libre devant la cible alignée (comme Abrak, capture 14/12).
- **Vol de vie** : gain envoyé en GA **108** (le client 1.50 affiche toujours « perd » pour 100, quel que soit le signe).
- **Jeter Pandawa** : envoyer **51 avant 950** (sinon le client repose le perso sur l'ancienne case jusqu'à la fin du tour).
Pièges : `SPAWN id,min,max` = **niveaux**, pas grades (`SPAWN 831,1,1000`).
