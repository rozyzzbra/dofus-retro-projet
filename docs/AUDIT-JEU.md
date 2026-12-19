# Audit du serveur (StarLoco 1.0.6) — 7 décembre 2026

StarLoco est en pleine migration de son code Java vers des scripts Lua.
Une partie du jeu a été coupée côté Java sans être réécrite en Lua : c'est la cause de la plupart des pannes.

## Corrigé aujourd'hui
| Fonction | Problème | État |
|---|---|---|
| Zaapis Bonta / Brâkmar | menu jamais envoyé | installé |
| Ateliers de tous les métiers d'artisanat | aucun script | installé |
| Ateliers de forgemagie (tous) | aucun script | installé |
| **Craft et forgemagie : poser les objets / Fusionner** | code commenté, rien ne se passait | **jar prêt, à installer (arrêter le serveur)** |
| Mineur | minerais mal numérotés (cuivre → étain, etc.) | installé |
| Maisons, coffres de maison, enclos (accès), livre des artisans, concasseur | code commenté | installé |
| XP de récolte | taux métier ignoré (x1) | installé (x4,5) |

## Ne fonctionne pas — gros morceaux (pas de correction rapide)
- **Quêtes** : seulement 20 sur 410 sont scriptées (Incarnam + 2 à Astrub). Les quêtes des Dofus (Ocre, Turquoise…), d'alignement, etc. ne marchent pas.
- ~~Donjons sans script~~ → **corrigé** : Koulosse (= « Koolich ») et Rasboul (= « BherbGully ») existaient déjà. Kitsounes créé (`dungeons/Kitsoune.lua`, 8 salles), Firefoux : boss Touchparak et Peki Peki ajoutés (`dungeons/FirefouxBoss.lua`).
- ~~Cartes non chargées~~ → **corrigé** : les données étaient saines (vérifiées par déchiffrement). 269 cartes réactivées dans `scripts/data/maps/restaurees/`. Une seule écartée (7787, taille incohérente).
- **258 PNJ marqués « non testés »** par les auteurs (`scripts/data/npcs/untested`) : dialogues possiblement faux.

## Ne fonctionne pas — petits manques
- Enclos : acheter / vendre / changer le prix (guilde).
- Établi à patates, tas de patates, machine de force, Quaquack, table pyrotechnique, recycleur de cartes.
- Pêche : poissons rares non gérés. Paysan : céréales spéciales non données.
- Dopeuls : les certificats sont donnés directement au lieu d'être drop.
- Actions de PNJ coupées en Java (anciennes quêtes, Maître Corbac, jeu payant) : remplacées par Lua pour la plupart.

## Vérifié et OK
- Tous les paquets client ont un traitement (rien de vide).
- Dialogues PNJ : 821 scripts Lua (plus que les 763 PNJ de la base).
- Récolte : bûcheron, paysan, alchimiste, pêcheur bien numérotés.
- 39 donjons scriptés sur 43 de la base.

Sauvegardes de chaque fichier modifié : `sauvegardes\` (*.orig, *.avant-*).
