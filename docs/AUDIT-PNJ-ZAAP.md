# Audit des PNJ et des zaaps — 12 décembre 2026

> **Mise à jour : corrections faites le 12 décembre au soir** (voir juste en dessous). Le reste du document décrit l'état **avant** correction.

## Corrections faites

Contrôlées hors du jeu (mêmes tests que l'audit, relancés après correction). **Rien n'a été essayé en jeu.** Sauvegarde : `sauvegardes/audit-pnj-20261212-1827`.

### Zaaps et zaapis
- **Zaaps d'Otomaï** : Village côtier (10643) et Village des Zoths (11210) ne demandent plus les quêtes 231 et 232. Pour la Canopée (11170), aucun défaut trouvé dans les fichiers : à vérifier en jeu. Un zaap doit être ouvert une première fois sur place pour apparaître dans la liste.
- **Bouton « Sauvegarder » de la fenêtre du zaap** (oublié dans l'audit) : le serveur ignorait ce clic, pour tous les zaaps. Il enregistre maintenant la position.
- **Sufokia** : bonnes coordonnées (10,22) et bonne zone.
- **Zaapis** : il faut avoir les kamas, le prix payé est le prix affiché, et on arrive toujours sur une case libre (75 zaapis contrôlés). Celui de la carte 6167 est ajouté à la liste.
- Message quand on n'a pas assez de kamas ou le mauvais alignement.

### Kamas
- **Duty Free** : la case aux 1 000 000 de kamas ramène maintenant au zaap d'Astrub. Le zaap propose aussi les autres destinations.
- **Grizmine** : 1 chance sur 2 500 au lieu de 1 sur 6. La cagnotte reste à 20 000.
- **Dofusteuse Éclatante** : 20 000 à l'achat, comme à la revente.

### PNJ
- **Trocs** : tous fonctionnent. Ceux d'Oshimo étaient en plus à l'envers (ils auraient changé le familier en fantôme) : remis dans le bon sens, 51 trocs au lieu de 53 (un doublon et un mauvais familier retirés).
- **Tina Montini** : prend la clef et envoie dans la Grotte Hesque ; les cadeaux de sortie ne demandent plus de seconde clef.
- **Berthawa** (709) : prend maintenant la clef du donjon, elle laissait entrer sans la prendre.
- **Les 8 dialogues qui plantaient** sont réparés. Les quêtes 186, 198 et 230 sont écrites.
- **Réponses sans effet** : toutes font quelque chose. Les réponses vides et sans action connue sont retirées. Quêtes 139 (Haraquiri) et 168 (Bworkepik) ajoutées.
- **Métier de Chasseur** (PNJ 564) : le PNJ donne la marque de test, lance le combat, puis apprend le métier contre la cuisse de Bouftou.
- **Dopeuls** : l'échange de doplons fonctionne. Contre les doplons du temple : 14 pour deux petits parchemins, 14 moyen, 28 grand, 70 puissant (prix de la boutique). Contre ceux des 12 temples : 2, 2, 4 ou 10 de chaque. **Ces derniers prix sont un choix, pas une donnée officielle.**
- **Sécurité** : si un dialogue plante, il se ferme au lieu de bloquer le joueur.
- **Vendeur Bouclier de Pandala** : relié à l'hôtel de vente des boucliers.
- **`ADDNPC`** : les PNJ ajoutés restent après un redémarrage (fichier `abrak-pnj.txt`).
- **Carte 5803** : redevient une maison de Bonta, avec sortie à Bonta.
- **Client** : menus « Acheter », « Échanger » et « Parler » corrigés, textes manquants ajoutés.

### Pas fait
- **Quêtes 138, 190 et 127** : il manque des PNJ ou des étapes. Les réponses ferment le dialogue ou affichent un texte, sans lancer de quête.
- **Chevalier Hertuen, Gobelin et Greg Aougos** (carte 952) : aucune donnée d'apparence, retirés de la carte.
- **Fwoued**, les PNJ jamais placés et les boutiques réduites : laissés tels quels, c'est peut-être voulu.
- **PNJ dont le seul menu est « Parler », sans dialogue connu** : le dialogue se ferme.
- **Objets gratuits de Duty Free** : laissés à 0 kama.
- **`ADDNPCITEM`, `DELNPCITEM`** : toujours sans effet.

---

**Méthode** : tous les scripts Lua du serveur ont été chargés hors du jeu, avec la même machine Lua, et un joueur simulé a parcouru les dialogues (niveau 1 et 200, riche ou pauvre, avec ou sans objets, trois alignements, quêtes non commencées, en cours ou finies). Les résultats ont été comparés aux cartes, aux textes du client 1.50 et à l'ancienne base.

**Limites** : rien n'a été joué en vrai. Les objets, les zaapis et les anciennes données de PNJ viennent de la sauvegarde du 11 décembre (10 h 04), avant l'installation de Merkator, car la base était éteinte. La clef de Merkator est bien présente dans la base actuelle.

## En bref

| | Vérifié | Résultat |
|---|---|---|
| PNJ | 725 PNJ placés, 887 emplacements | tous les scripts se chargent, toutes les apparences existent dans le client |
| Destinations des dialogues | toutes les téléportations trouvées | aucune carte absente, aucune case bloquée ; une destination incohérente (Tina Montini) |
| Zaaps | 33 | les 33 arrivées sont bonnes ; 2 sont bloqués, 1 a de mauvaises coordonnées, 1 est isolé |
| Zaapis | 74 | 70 arrivées bonnes, 4 dans le décor |

## 1. Grave

| # | Problème | Où |
|---|---|---|
| G1 | **1 000 000 de kamas à chaque passage sur une case.** Aucune condition ni limite. La zone Duty Free est accessible à tous depuis Astrub. | carte 10114, case 250 ; entrées : carte 12095 (case 110), carte 534 (case 292), PNJ Pandale Douce (carte 7554) |
| G2 | **Duty Free n'a pas de sortie.** Ses 9 cartes ne mènent qu'entre elles et son zaap n'affiche aucune autre destination (autre continent). Seule une commande comme `.astrub` en sort. | cartes 10114 à 10122 |
| G3 | **Les zaaps d'Otomaï ne fonctionnent pas** (signalé par le propriétaire du serveur). Cause trouvée pour Village côtier et Village des Zoths. Ils exigent les quêtes 231 et 232, qui n'existent pas dans les scripts. Un clic ne fait rien, sans message. Pour la Canopée, aucun défaut trouvé dans les fichiers. | cartes 10643 et 11210 ; `Player.java:4363` |
| G4 | **Le zaapi ne vérifie pas les kamas.** Avec 0 kama, on voyage et on passe en négatif. | `Player.java:4574` |
| G5 | **Tina Montini (Grotte Hesque) envoie au donjon d'Incarnam**, et ne prend pas la clef. | PNJ 941, carte 10722 |
| G6 | **126 trocs impossibles chez 17 PNJ** (détail plus bas). | |
| G7 | **Loterie de Grizmine : environ 3 300 kamas gagnés par ticket en moyenne** (10 kamas le ticket, 1 chance sur 6 de gagner 20 000). | PNJ 80 |

### Détail de G6
- **Oshimo** (297, carte 1140) : ses 53 trocs échouent, le résultat est mal écrit dans le script.
- **Garde Montay** (913, carte 226) : ses 57 trocs sont mal écrits.
- **15 autres PNJ, 16 trocs** : le serveur exige des ingrédients rangés par numéro, et ils ne le sont pas. Lou Pachoups (107), Otho Laringo (111), Aga Dou (115), Assistant d'Otomaï (119), Agrid Shakoku (59), Anta Brok (874), Loopine (101), Lee Aibig (106, deux trocs), Quincy Praïze (110), Jimmy Rasta (114), Bolzano Vieilletrasse (117), Ozen Le sage (123), Eowïne Fiole (124), Drogho Cralasar (125), Lanseuft de Troille (88). Le tri et les deux mauvais formats (Oshimo, Garde Montay) peuvent se corriger en un seul endroit, `models/NPC.lua`.

**G1 et G2 vont ensemble** : Duty Free ressemble à une zone de test restée ouverte (elle vend aussi 120 articles à 0 kama). Fermer ses 3 entrées règle tout. Si tu la gardes exprès, il faut au moins une sortie.

## 2. Moyen

### Quêtes et dialogues qui plantent
| PNJ | Problème |
|---|---|
| Wilde Pyrite (506) | conditions inversées : la quête 45 ne peut pas être terminée |
| Djaycy Awooare (846) | erreur si on lui parle pendant la 2e étape de la quête 173 |
| Laura Thée (871) | la quête 186 n'existe pas : erreur dès qu'on lui parle |
| Gardien du pont de la mort (928) | la quête 230 n'existe pas : erreur dès qu'on lui parle |
| Gropinson Cruaulé (151) | faute de frappe `p:aks` : la réponse 481 plante |
| Employé de l'agence Touriste (157) | réponse mal écrite : la réponse 471 plante |
| Ma'ster Donge (886) | la quête 198 est vide : l'accepter provoque une erreur (carte 10352). L'entrée et la sortie du donjon fonctionnent. |
| Xelorat Masket (859) | erreur si le parchemin de la quête 182 a été perdu |

### Réponses sans effet
86 réponses chez 55 PNJ ne font rien quand on clique. Les 12 maîtres Dopeuls ont le même défaut : **l'échange de doplons contre des parchemins s'arrête au dernier choix**. Leur boutique en doplons n'est pas touchée.

Les plus gênantes :
- **Combats** : les 4 Gelées Royales (374 à 377), Unterix Unter (564), Bworkepik (842).
- **Voyages** : canon et tickets du Promoteur (153), Kib Roche vers Amakna (444), Norach (1217), Peki Peki (710).
- **Services** : mariage et divorce du Prêtre (163), Hel Munster (176, 11 réponses), Krowbe Jondon (608), Maître Koalak (757).
- **Métiers** : Shani Sings, Sam Croa, Deudoiné, Oli Venders, Enileda, Liroye Merline, Otomaï. Peu gênant, car chaque personnage connaît déjà tous les métiers.

L'ancienne base contient encore l'action prévue pour la plupart de ces réponses, ce qui aide à les refaire.

### Zaaps et zaapis
- **Zaap de Sufokia** (carte 1158) : le serveur lui donne les coordonnées de la Millifutaie (5,7) au lieu de (10,22). Les prix et la zone sont faux.
- **Zaapis qui déposent dans le décor** : 4090 (Forgerons de Bonta), 4178 (Bûcherons), 4218 (Bijoutiers), 5295 (Brâkmar). Le serveur ajoute 18 à la case du zaapi ; sur ces 4 cartes, la case +19 est libre.
- **Prix affiché différent du prix payé** : un Brâkmarien à Bonta (ou l'inverse) voit 20 kamas et en paie 10.
- **Refus sans message** : pas assez de kamas au zaap, ou zaap de Bonta/Brâkmar avec l'alignement ennemi.

### PNJ absents ou cartes fausses
- **`ADDNPC` ne survit pas à un redémarrage** : la commande enregistre le PNJ en base, mais le serveur ne replace jamais les PNJ de cette table (`NpcData.java`). Pour un PNJ durable, il faut l'écrire dans le script de la carte.
- **`ADDNPCITEM` et `DELNPCITEM`** sont citées dans `COMMANDES-CONSOLE.md`, mais aucun code Java ne les traite : elles ne font rien.
- **Vendeur Bouclier de Pandala** (678, carte 8039) : aucun hôtel de vente n'est relié à sa carte, donc « Acheter » et « Vendre » ne s'ouvrent pas.
- **3 PNJ invisibles** sur la carte 952, car leur script n'existe pas : Chevalier Hertuen (311), Gobelin (337), Greg Aougos (340).
- **Carte 5803** : c'est une maison de Bonta, mais le serveur en fait une copie d'Astrub. On y entre depuis Bonta (carte 2214), on ressort à Astrub, et les trois frères Pyrite y sont en double.

## 3. Mineur
- **Vendent, mais sans menu « Acheter » dans le client** : Papycha (1285, 55 objets), Charlotte (23), Allen Tokar (262), Disciple mercenaire (605).
- **Proposent « Acheter » sans rien vendre** : 18 PNJ, surtout des taverniers (292, 295, 321, 323, 326, 328, 397, 398, 401, 402, 404, 467, 608, 623, 644, 683, 711) et Harry Stote (127).
- **Proposent « Parler » sans dialogue** : 20 PNJ, par exemple Domen (367), Aida (458), les Maîtres d'Akwadala, Terrdala et Aerdala (634, 641, 642), Nikos Monote (770).
- **Textes manquants dans le client** : Fée Risette (1223), et des réponses affichées vides chez une trentaine de PNJ, dont les 12 maîtres Dopeuls.
- **Boutiques réduites par rapport à l'ancienne base** : potions d'oubli de sorts (37, 43, 45, 46, 79) et Duty Free (787, 812, 816). Peut être voulu.
- **Objets à 0 kama** : 120 articles, tous chez les vendeurs Duty Free.
- **PNJ définis mais jamais placés** : 126, surtout des PNJ de quêtes non scriptées.
- **Fwoued** (784) : présent sur 24 cartes dans l'ancienne base, absent de ces cartes aujourd'hui.
- **Sufokia, carte 1906** : le client affiche une icône de zaap, mais la carte n'en contient pas.
- **Zaapi de la carte 6167** (Brâkmar) : présent dans le décor, absent de la liste des destinations.

## Ce qui va bien
- Hôtels de vente : 55 vendeurs sur 56 sont bien reliés à un hôtel.
- Les 6 PNJ ajoutés (Gardien de la Casse, de la Serre, de la Ruche, des Cavernes, Scaphandrier, Capitaine Ardier) ont leur nom, leurs textes et des destinations valides.
- Aucun achat-revente rentable, sauf un : la Dofusteuse Éclatante (13095) s'achète 10 000 chez Nikos Métik et se revend 20 000.
- Les PNJ « derrière un comptoir » sur une case bloquée sont normaux.

## Ordre conseillé
1. Fermer les failles de kamas : G1, G4, G7 et la Dofusteuse.
2. Débloquer les voyages : G2, G3, G5, Sufokia et les 4 zaapis.
3. Réparer les 126 trocs.
4. Corriger les 8 dialogues qui plantent.
5. Refaire les réponses sans effet, en commençant par les Dopeuls, les Gelées et le Prêtre.
