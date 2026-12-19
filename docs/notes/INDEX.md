## Règles
- [Abrak = référence pour tout](abrak-reference-pour-tout.md) — suivre les valeurs Abrak (stats par grade, spawns, salles), plus le 1.50
- [Vrais taux FM Abrak](taux-fm-releves-abrak.md) — relevés en jeu dans `C:\Users\utilisateur\retro bot` ; jamais les chiffres Ankama

## Contenu fait
- [Donjons et butin comme Abrak](donjons-et-butin-comme-abrak.md) — générateur donjons-abrak ; comparer les noms d'objets ; Merkator/Sakaï 8 monstres par salle
- [Encyclopédie et mécaniques Abrak](encyclopedie-et-mecaniques-abrak.md) — relancer encyclopedie/generer.py après tout ajout ; décisions Sakaï/Merkator
- [Lainu Prof et recycleur de cartes](cartes-lainu-recycleur.md) — PNJ, recycleur, table magique (installés 13/12)
- [Dragodindes protocole 1.50](dragodindes-protocole-150.md) — paquets monture Rp/ECK16/Ef* ; 8 Turquoise importées ; piège Mimibiote
- [Monstres qui tapent rien](ia-monstres-tape-rien.md) — fix BuffFighterMind ; NE PAS retyper les sorts 1→0 en lot
- [Lenteur changement de carte](lenteur-changement-carte.md) — corrigée 14/12 ; piège compilateur `_global`/`_loc2_`
- [Combats héros rapides](combats-heros-rapides.md) — délais réduits 14/12 ; banc mesure_combat.py

## Abrak : sources et extraction
- [Client Abrak (Godot)](client-abrak-godot.md) — où est le jeu, pck lisibles, data_lang chiffré ; reprise des cartes (cartes-abrak)
- [Capture donjons via paquets](capture-donjons-abrak-paquets.md) — extracteur travail/analyse-paquets ; formats GM ; sorts = GA;300
- [Skins Abrak en PNG](skins-abrak-extraction.md) — moteur rendu.py ; abrak-skins ; PNJ Kosme Tik (lot test 22 cosmétiques installé, items équipables)
- [Cache lang du client vide](cache-lang-client-vide.md) — « undefined » en jeu : vérifier les .sol, monter la version dans web\v150\lang

## Import de persos Abrak
- [Extraction perso via log](extraction-perso-abrak-log.md) — extraire.py / importer.py / comptes_perso.py ; limites restantes
- [Pièges d'import](import-perso-morphmode-obligatoire.md) — morphMode '0;0', lastIP pour les héros, zaaps à remplir

- [Patch 19/12 IA/vol de vie/Pandawa](patch-19-12-ia-vol-pandawa.md) — lancer Dégelée, GA 108, ordre 51/950, SPAWN = niveaux
- [Dépôt GitHub partagé du mode héros](depot-partage-heros.md) — rozyzzbra/dofus-retro-heros (public) ; comment le mettre à jour
