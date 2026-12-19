---
name: client-abrak-godot
description: "Où est installé le vrai jeu Abrak (launcher) et ce qu'on peut y lire, pour comparer avec le serveur/client locaux"
metadata:
  node_type: memory
  type: reference
  originSessionId: ef72f9a8-51f1-4b8a-a712-3f5340f7ef93
  modified: 2026-12-13T10:19:53.039Z
---

`C:\Program Files\Abrak Launcher` est VIDE. Le jeu est dans `%APPDATA%\Abrak Launcher\Abrak\Game\` (Abrak.exe, moteur Godot 4.7.2), données dans `resources\app\retroclient\*.pck` (~5,5 Go). Launcher : `%LOCALAPPDATA%\Programs\Abrak Launcher RS`.

- Paquets `GDPC` lisibles (index de fichiers + contenu non chiffré) : cartes `assets/maps/<id>_<date>.json` dans data_misc.pck (JSON : id, mapData, backgroundNum, musicId... pas de sous-zone), sprites `sprites_mesh/<gfx>.tris`, accessoires HD.
- `data_lang.pck` (en-tête `ABRT`) : fichiers chiffrés (flag 1). Ne pas déchiffrer (règle : ne pas casser le chiffrement Abrak).

Inventaire (2026-12-13) : outil `C:\DofusLocal\outils\abrak\inventaire.py` -> `creations\objets\abrak-inventaire\RAPPORT.md` + cartes.csv + zones.json. 1 212 cartes manquantes lisibles (917 compatibles), 658 chiffrées (cartes « X », clé côté serveur Abrak : illisibles, ex. toute la série 16050-16402). Les tailles non 15x17 (8x12...19x22) existent déjà en local : pas un blocage.

Récupération déjà faite le 2026-12-12 : `C:\DofusLocal\travail\abrak-recuperation` (textes en cache de l'ancien client Abrak en JSON : MA cartes/zones, M monstres, I objets, S sorts, DU donjons... + COMPARAISON.md). Toujours la consulter avant de refouiller le client. Son LISEZMOI dit : ne pas intégrer ce contenu au serveur ni le redistribuer. `outils\abrak\lang_maps_abrak.json` en est tiré (carte -> zone/sous-zone/x,y).

Extraction complète déjà faite : `C:\extraction` (abrak_brut/assets/maps/*.json + manifeste.csv, cartes_abrak.csv avec statuts ; data_lang non déchiffré). L'utiliser comme source (demandé par l'utilisateur le 2026-12-13).

Reprise des cartes (décision utilisateur 2026-12-13 : reprendre les cartes d'Abrak) : `C:\DofusLocal\creations\monde\cartes-abrak\` — `generer.py <zone>` (ZONES, ex. vulkania) -> sortie/<zone>/ (Lua + swf générés, Lang<Zone>.as, RAPPORT.md), `installer_cartes.py <zone> [--vraiment]` (Lua dans data/maps/abrak-<zone>/, swf overlay+dist, ligne DofusTranslator, package client). Sorties = 1 case mov 2 par côté ouvert, reliée par coordonnées. Vulkania installée le 2026-12-13 (135 cartes, passeur Capitaine Brasier PNJ 1640 à la Baie de Cania 9866 <-> Port de Vulkania 32000, data/VulkaniaAcces.lua) ; zone sans monstres pour l'instant. Lua écrits avec la data CHIFFRÉE (sinon verifier_carte signale à tort « data ≠ swf », ce qu'il fait aussi sur les cartes officielles en clair comme 9866). Labyrinthe du Dragon Cochon volontairement NON repris (Abrak l'a supprimé, Fwoued contourne déjà).

Comparatif refait le 2026-12-13 après Vulkania : 1 736 ids de cartes Abrak absents du serveur (1 020 lisibles, 716 chiffrés) ; sprites : 1 187 gfx seulement chez Abrak ; effets de sorts identiques (286) ; extraction C:\extraction à jour (patch Abrak du 9 déc.).

Comparatif base (monstres, objets, butin, recettes, sorts, donjons) : `C:\DofusLocal\travail\abrak-recuperation\comparer_base.py` -> `comparaison-2026-12-13\` ; exige un export TSV frais de la base (commande dans sa docstring). Le 2026-12-13 : Sakaï/Merkator identiques à Abrak ; 252 recettes différentes à cause de l'alignement 1.50 voulu du 12/12 (creations\systemes\officiel-150).

Corrections du 2026-12-13 (`creations\systemes\corrections-abrak`, LISEZMOI + annuler) : faites avec le 1.50 comme référence (obsolète, voir [[abrak-reference-pour-tout]]) ; le cache « officiel » d'Abrak (TEMPANKXTRASO_ofc_*) est une version PLUS RÉCENTE que le 1.50, ne pas l'utiliser comme référence. Dommages = effet 121 sur ce serveur (voulu).

Voir [[encyclopedie-et-mecaniques-abrak]] et [[donjons-et-butin-comme-abrak]].

- 2026-12-13 : décors Abrak (.tvd = vectoriel maison, couleurs en BGR) convertis en Flash par `creations\monde\sakai-ile\conv.py <lib> <nom>` (o16 -> o13.swf, posé dans overlay-local\clips\gfx + objects.swf patché par patch_objects.py). `apercu.py <carte> --num` rend une carte avec numéros de cases. Soleils 1030/4088 = sorties dans les cartes Abrak. Île de Sakaï installée (zone `sakai` de cartes-abrak ; passeur PNJ 1641 déplacé en 9467, voir [[encyclopedie-et-mecaniques-abrak]]). Donjons Pandala validés mais pas encore faits (au 2026-12-13).
