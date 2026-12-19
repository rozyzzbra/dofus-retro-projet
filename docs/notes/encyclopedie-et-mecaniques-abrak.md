---
name: encyclopedie-et-mecaniques-abrak
description: Encyclopédie client générée depuis la base (à relancer après tout ajout) ; donjons Sakaï/Merkator aux chiffres d'Abrak
metadata:
  type: project
---

Décision de l'utilisateur (2026-12-13) : Sakaï et Merkator doivent être « comme Abrak » (chiffres, drops, recettes, mécaniques), donc la règle « pas de gameplay Dofus 3 » ne s'applique pas à ces deux donjons. Textes : Dofus 3 ou écrits par nous ; images de Merkator : celles d'Abrak (voir plus bas). Salles de Merkator : l'utilisateur veut la disposition d'Abrak (19x22, avec décor, plus de mode tactique, `creations\donjons\merkator\cartes_abrak.py`, contrôle `verifier.py` car `verifier_carte.py` ne lit que le 15x17) ; celles de Sakaï viennent encore de Dofus 3.

**Why:** l'encyclopédie officielle ne montrait ni les taux de butin du serveur ni les objets ajoutés, et 63 panoplies avaient un bonus faux en base.

**How to apply:** après chaque ajout de monstres, butin, objets ou recettes, relancer `C:\DofusLocal\creations\extraction\encyclopedie\generer.py` puis `installer.py --vraiment` (serveur arrêté). Sorts déclenchés (effets 2950-2962) : `creations\systemes\abrak-mecaniques\java\Declencheurs.java`. Panoplie du Glourseleste = id 323 (216 = Grobe, officielle).

Sakaï (2026-12-13) : passeur gratuit sur la carte 9467 (7,-6), l'emplacement d'Abrak (« port d'Amakna »), PNJ 1641 « John Loque » (nom déduit), dialogues d'Abrak 32290-32297 ; généré par `creations\monde\cartes-abrak\generer.py` (plus au Port de Givre).

Carte du monde (2026-12-13) : clips/maps/0.swf vient des tuiles d'Abrak ; îles et icônes de donjon passent par `C:\DofusLocal\creations\monde\carte_monde\generer.py`.

Merkator (2026-12-13) : Pikoplie et Cartographe retirées (absentes d'Abrak), clef fabriquée par le Bricoleur (compétence 182).

2026-12-13 : pour Merkator, l'utilisateur veut les images de l'extraction d'Abrak (remplace « images Dofus 3 »). Sprites 9600-9602 et 9606-9608 = creations/extraction/sprites-abrak/faire_sprites.py (format .pieces décodé, 1 unité = 1 pixel Retro, réutilisable pour d'autres monstres) ; ne pas relancer merkator/sprites/merkator_anime.py qui les écraserait. Les icônes d'objets Merkator ne sont pas dans l'extraction, sauf la clef.

PNJ d acces comme Abrak (2026-12-13) : Merkator en 29705 [20,22] (antichambre Sufokia, atteinte par la carte 1161), bateau de Sakaï en 9467 (7,-6), les deux marqués sur la carte du monde (remplace Madrestam 167 et zaap d Astrub).

Mine de Sakaï (2026-12-13) : accès du Port de Givre retiré à la demande de l'utilisateur ; Contremaître (PNJ 1630) seulement en 32384 case 149, sortie du donjon en 32384 case 135.

Salles de Merkator (2026-12-13) : avec le décor d'Abrak, PAS en mode tactique (l'utilisateur s'est plaint de l'absence de décor). Réinstaller : `creations\donjons\merkator\decor_salles.py` ; contrôle : `verifier.py`. Roches noires 9508/9509 retirées exprès. Sprites de monstres faits en images : toujours SWF version 8 (en 7, images crénelées) et vues S/F/B en plus de R/L.

Accès Merkator (2026-12-13) : sur la 1161 l'îlot de la porte n'est relié au quai par aucune case (même chez Abrak) ; `creations\donjons\merkator\antichambre.py` ajoute les soleils 353 -> 407 et 421 -> 312. Après toute carte d'accès : vérifier le chemin à pied de l'arrivée à chaque soleil, pas seulement que la case est marchable.
