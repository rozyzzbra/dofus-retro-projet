# Serre du Royalmouth — tout ce que contient Dofus 3 (lecture seule)

Source : `C:\Users\utilisateur\AppData\Local\Ankama\Games\dofus\Dofus_Data\StreamingAssets\Content` (bundles Unity lus avec UnityPy, textes FR dans `I18n\fr.bin`). Jeu non lancé, rien modifié.
Détails bruts : `fouille\` (sorts_rapport.md, fouille2_rapport.md, fouille3_rapport.md, JSON) ; cartes : `map_<id>.json` ; scripts : `scripts\`.

## Donjon
- Id 54, niveau optimal 120, niveau min 110, difficulté 2. Objet requis : **Clef de la serre du Royalmouth** (11174) x1.
- Recette de la clé : 2 Oreille de Bouftonmouth, 2 Laine de Boufmouth légendaire, 2 Corne de Boufmouth de guerre, 2 Laine de Boufmouth, 2 Viande Saignante, 2 Perche, 2 Graine de Pandouille, 2 Malt.
- Salles (5 combats + sortie) :
  | Salle | Carte D3 | Pos | Cases marchables | Placements joueurs/monstres |
  |---|---|---|---|---|
  | 1re | 55050240 | -84,-49 | 128 | 12 / 12 |
  | 2e | 55050242 | -84,-49 | 91 | 12 / 12 |
  | 3e | 55052290 | -83,-48 | 88 | 10 / 10 |
  | 4e | 55052288 | -83,-48 | 156 | 12 / 12 |
  | 6e (boss) | 55053312 | -82,-48 | 140 | 12 / 12 |
  | Sortie | 55054336 | -82,-48 | 140 | (copie de la salle du boss) |
  - « Cinquième salle » (54175536) : carte extérieure des Champs de glace, sans placement : pas une salle de combat.
  - Entrée extérieure 54176049 (-84,-49), sortie extérieure 54175024 (-82,-48).
- Sous-zone du donjon : 617 (entrée en 602, Champs de glace).

## Monstres (famille « Boufmouths », race 79)
- Stats complètes par grade dans `monstres_2850_2854.json` (déjà dans `..\monstres.csv` à l'échelle Retro).
- XP par grade : salles 32 000 → 40 000 ; boss 293 760 → 587 520.
- Esquive : seulement `paLostDodge` -8 à -12 et `mpLostDodge` 0.
- **Initiative : absente** (seul `initiativeBonus` = 0). **Kamas : absents** des monstres (calculés par le serveur). Champs kamas trouvés seulement pour les récompenses de quêtes/succès.

## Sorts des monstres (valeurs D3 niveau 1, critique entre parenthèses)
- **Boufmouth** : Krouth 5 PA, CàC, vol Terre 31-40 (41-50), 2/tour · Klougmouth 5 PA, PO 4-6, Eau 26-35 (36-45) + vole 2 PO 2 tours · Moumouth 5 PA, PO 1-5, renvoie 1-50 dommages 1 tour sur allié, relance 3.
- **Boufmouth de guerre** : Koudblouze 5 PA, PO 1-6, -50 % à toutes les résistances 1 tour + bonus dommages, 1/tour · Boufbaffe 5 PA, PO 1-7, Neutre 26-35 (36-45) + vole 1 PM · Hubermouth 5 PA, soi, +51-60 dommages aux alliés en cercle 2, 2 tours, relance 3.
- **Boufmouth légendaire** : Koudkorn 5 PA, CàC, Eau 41-50 (51-60) en T + -2 PA · Moutharde 5 PA, PO 4-5, Air 31-40 (41-50) + repousse 4 · Moubilité 5 PA, PO 1-5, +3 PM à un allié 2 tours, relance 3.
- **Bouftonmouth** : Moursure 4 PA, CàC, Air 31-40 (46-55) + vole 200 Agilité 2 tours · Bizmouth 4 PA, PO 1-6, soigne un allié 51-60 (Feu), relance 3.

## Boss Royalmouth (mécaniques)
- **Inimouth** (2356, passif au début) : état **Invulnérable** (56, « immunise contre les dommages ») permanent.
  - Déclencheur `P` : perd l'invulnérabilité 1 tour et gagne +4 PM 1 tour.
  - Déclencheur `PD` : lance **Berserkmouth** (2229) : +100 dommages à ses alliés 1 tour, retire les envoûtements et **tue** ses ennemis (zone croix 63 = toute la carte).
  - Lance aussi Alléamouth (32603) niveau 6 sur lui-même.
  - Mon interprétation, non garantie par les données : `P` = poussé, `PD` = dommages de poussée. Les défis (« Mains propres », « Parcimonie royale ») et la panoplie (Dommages Poussée) vont dans ce sens.
- **Aléamouth** (2355) : 5 PA, PO 1-3, relance 3. Invoque **un** Boufmouth au hasard (25 % chacun ; grade = grade du sort), puis le lie au boss (32603).
- **Alléamouth** (32603) : chaque Boufmouth invoqué donne un bonus au boss tant qu'il vit (retiré à sa mort) :
  - Boufmouth : +200 Puissance ;
  - de guerre : dommages subis x95 % ;
  - légendaire : +20 % critique et +30 dommages ;
  - Bouftonmouth : +1 PM.
- **Regroupmouth** (2230) : 5 PA, sur soi, croix 3 : attire de 3, -1 PM, Eau 57-67 (69-80), relance 3.
- **Lichemouth** (2231) : 5 PA, sur soi, croix 1 : vol Feu 66-75 (76-85), 1/tour.

## Butin (%, grade 1, détail par monstre dans `fouille\fouille2_rapport.md` et `objets_royalmouth.json`)
- Ressources : Laine de Boufmouth 33 %, Clavicule 5,48 % ; Corne de Boufmouth de guerre 31 %, Œil 5,16 % ; Laine du légendaire 30 %, Queue du légendaire 4,92 % ; Oreille de Bouftonmouth 36 %, Cuir 5,96 % ; Viande Saignante 30-36 % ; Eau calme ~5 %.
- Boss : Laine du Royalmouth et Queue du Royalmouth, Moumoute du Royalmouth (quête), Âme capturée : Royalmouth.
- Rares (tous) : fragments de carte de Bouflouth 1/5 à 5/5 (0,5-1 %), Mourtheau / Anneau Moutheur / Bague Moutheuze / Cape Mouthante 0,035 %.
- Beaucoup d'objets de quête (sang parasité, tiques, dent de sagesse…) : liés aux quêtes de Frigost.

## Panoplies
- **Panoplie du Royalmouth** (176) : Coiffe (125), Amulette (128), Bottes (118), Ceinture (130). Int/Cha/Sag/Vita, Prospection, Dommages Feu/Eau, Fuite, Dommages Poussée. Bonus : 2 obj. +30 Int +30 Cha +10 Dommages Poussée ; 3 obj. +1 PA ; 4 obj. +1 PA +20 Dommages Poussée.
- **Panoplie Moutheuze** (205) : Mourtheau (marteau 122), Anneau Moutheur, Bague Moutheuze, Cape Mouthante. Bonus jusqu'à +1 PA.
- Recettes de toutes ces pièces : `fouille\fouille2_rapport.md`.
- Bouclier « Royalmouclier » (apparat).

## Défis et succès
- Défis : Duo, Mains propres, Premier, Parcimonie royale, Solo.
- Succès : 72 (vaincre le Royalmouth), 523 Duo, 718 Mains propres, 719 Premier, 6197 Spécial (Parcimonie royale).

## Absent / non trouvé
- Initiative et kamas des monstres.
- Valeur d'esquive directe (seulement perte PA/PM).
- Sens officiel des codes de déclencheur `P` / `PD`.
- IA du boss (gérée côté serveur).
- Disposition des groupes de monstres dans chaque salle (côté serveur) : seules les cases de départ sont connues.
