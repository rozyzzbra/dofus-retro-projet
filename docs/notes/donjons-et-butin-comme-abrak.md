---
name: donjons-et-butin-comme-abrak
description: Salles des donjons et taux de butin calques sur Abrak le 2026-12-13 ; generateur et choix a respecter
metadata:
  type: project
---

L'utilisateur veut les memes taux de butin et le meme ordre de salles qu'Abrak (hors Frigost, Sakaï, Merkator). Generateur : `C:\DofusLocal\creations\donjons\donjons-abrak\` (generer.py, installer.py --vraiment, cartes_client.py) ; `AbrakDonjons.lua` est genere, ne pas le modifier a la main.

**Why:** les ids d'objets d'Abrak ne correspondent pas toujours aux notres (13444 = bonbon chez eux, Bandeau de Djone Rando ici) : comparer aussi les noms.
**How to apply:** La Casse Engloutie a ete supprimee a sa demande le 2026-12-13 (ne jamais relancer `creations\donjons\punk\donjon\generer.py`) ; les Rats de Bonta ont donc les salles d'Abrak. Relancer ensuite l'encyclopedie, voir [[encyclopedie-et-mecaniques-abrak]].


Donjon des Firefoux (Péki Péki), 2026-12-13 : l'utilisateur veut seulement les 4 premiers Firefact (7373-7376), chaque personnage (héros compris) devant gagner et donner les siens. Donc les objets « action 7 » ne sont jamais regroupés sur le maître.

Nombre de monstres (2026-12-13, donné par l'utilisateur) : chez Abrak, Merkator et Sakaï ont 8 monstres dans TOUTES les salles, boss compris. Cette info n'existe pas dans le client extrait et wiki.abrak.fr refuse la lecture automatique (403) : demander à l'utilisateur. La répartition des types par salle est notre choix.

Minotoror / Minotot (« donjon tot ») et Dragon Cochon, 2026-12-13 : `creations\donjons\cochon-tot\` (generer.py, puis `donjons-abrak\generer.py`, puis installer.py --vraiment). INSTALLÉ le 2026-12-13 à 20:17 (sauvegarde `sauvegardes\installs\20261213-201749-cochon-tot`). Vraies salles d'Abrak 21210-21213 (lisibles dans C:\extraction), clef unique 44649 « Clef du Dragon Cochon » chez Fwoued. Groupes par salle = notre choix. Ne pas lancer `encyclopedie\installer.py --vraiment` quand une autre session a préparé un game-X.jar (il recompile World.java) : utiliser `--copie` puis `node tools/package.mjs`.
