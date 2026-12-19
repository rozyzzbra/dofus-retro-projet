---
name: abrak-reference-pour-tout
description: "Règle : Abrak est la référence pour tout le contenu du serveur (plus le client 1.50)"
metadata:
  node_type: memory
  type: feedback
  originSessionId: 7c414299-9d4a-4c84-8857-a61842bbe2c5
  modified: 2026-12-13T14:03:31.447Z
---

Règle donnée le 2026-12-13 : garder Abrak comme base pour tout. Monstres (niveaux, PV, PA/PM, résistances, esquive, initiative PAR GRADE, sorts), objets, panoplies, recettes, butin, cartes, donjons (nombre de salles, monstres), apparition des monstres (sous-zones `spawn` d'Abrak) : on reprend les valeurs d'Abrak (`travail\abrak-recuperation\textes\retro\ANKXTRASO_0_*.json`, noms sans accents).

**Why:** l'utilisateur veut que son serveur colle à Abrak, pas au client 1.50 ni à la version « ofc ».

**How to apply:** avant de créer ou corriger du contenu, comparer avec Abrak et suivre Abrak ; ne prendre le 1.50 ou Dofus 3 que pour ce qu'Abrak n'a pas (ex. composition des groupes par salle, non présente côté client) et le signaler. Exception technique gardée : dommages en effet 121 sur ce serveur. Remplace l'ancienne règle « référence 1.50 » de [[client-abrak-godot]]. Voir aussi [[donjons-et-butin-comme-abrak]].
