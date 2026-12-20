# Audit 4 : IA de combat (dofus-retro-projet)

Dépôt audité en lecture seule : `/Users/lowatell/Documents/GitHub/dofus-retro-projet`. Aucun fichier n'a été modifié.
Les chemins sont relatifs au dépôt. `S/` = `serveur/game/src/org/starloco/locos/`.
Données vérifiées dans `base/starloco_game.sql` (tables `monsters` et `sorts`, lues avec un script). Le serveur n'a pas été lancé.

---

## 1. Résumé

- **Une seule IA moderne est vraiment utilisée** : la « newia » (`FighterMind` et ses dérivés), pilotée par `IA1`, `IA2`, `IA3` et `IA10`, ainsi que par les ajouts Abrak (`IABoss2`, `IABoss3`, `IAPeki`, `IATynril`). Elle joue **1 297 des 1 423 monstres** (IA 2 : 642, IA 3 : 655). L'ancienne IA (`AbstractIA`/`AbstractNeedSpell` + `Function`) ne sert plus qu'à quelques boss scriptés (Kimbo, Rasboul, Kaskargo, tentacules), aux invocations de classe, aux dopeuls et au percepteur.
- **Les héros et l'autopilote ne sont jamais joués par l'IA.** `PlayerFighter.aiControlled()` renvoie `false` (`S/fight/PlayerFighter.java:149`). Les héros sont joués par la fenêtre du maître, ou passent leur tour avec l'option « passe auto » (`S/fight/Fight.java:1951-1956`). L'autopilote ne fait que des trajets hors combat et s'arrête dès qu'un combat commence (`S/command/AbrakAutopilote.java:26, 200`).
- **Ce qui marche bien.** Le moteur Abrak fait plusieurs choses correctement :
  - choix de l'attaque par score : cible qu'on peut achever, dégâts par PA, priorité à l'Eniripsa pour les boss ;
  - réserve de PA pour attaquer avant de buffer ;
  - soin seulement sous 80 % de vie ;
  - cible invisible devinée ;
  - lancers de Tofu ;
  - Tynril et Peki : comportements scriptés cohérents.
- **Il reste trois familles de problèmes :**
  1. **Robustesse.** Le tour d'un monstre est une chaîne de tâches planifiées. La moindre exception la coupe en silence : le monstre reste figé environ 32 s. Pire, si l'exception tombe pendant un sort, `curAction` reste à « casting » et **le combat est gelé pour toujours** : l'IA et `endTurn` attendent sans fin.
  2. **Logique.** Le mécanisme de « relance du dernier sort » (`last`) contourne toutes les règles de choix. Le monstre tape dans la case vide de la cible qu'il vient de tuer. Il soigne en boucle un allié déjà plein. Le Crocodaille (IA 1, 73 cartes d'Amakna) frappe ses alliés en priorité, puis relance sur eux.
  3. **Données.** Plusieurs monstres ont une IA incohérente avec leurs sorts :
     - Zonos et Meddsin de Zonos passent leur tour ;
     - les Sergents Zoth et Gempa sont en IA 0 (ils passent leur tour) ;
     - Dopeul Dark Vlad est sur l'IA du Kralamoure, donc immobile ;
     - le Mage (30076) est sur l'IA du Tonneau, donc ne fait rien ;
     - la Branche Invocatrice est en IA 1, donc n'invoque jamais ;
     - 159 monstres au corps à corps sont en IA 3 « mi-distance » et fuient après avoir frappé ;
     - 52 sorts de monstres sont absents de la table `sorts` (Kolosso : Fleuro, Blerom, Wolvero ; Krtek, Manitou Zoth, Esprits…). Ces monstres ne tapent pas.

---

## 2. Déroulé d'un tour de monstre (vérifié dans le code)

1. `Fight.startTurn()` (`S/fight/Fight.java:1832`) remet `curAction` à vide. Il crée le minuteur de tour `Turn` : 30 s + 2 s (`S/fight/turn/Turn.java:20`, `Constant.TIME_BY_TURN = 30000`). Puis, si `current.aiControlled()`, il appelle `IAHandler.select(this, current)` (`Fight.java:1964-1966`).
2. `IAHandler.select` (`S/fight/ia/IAHandler.java:18`) choisit la classe d'IA :
   - selon l'id du monstre : 605 → Peki, 1072/1085-1087 → Tynril ;
   - sinon selon `monsters.AI_Type` ;
   - les boss en IA 2 ou 3 passent en `IABoss2`/`IABoss3`.
   Il planifie ensuite `apply()` 250 ms plus tard, divisé par 3 (« monstres 3x plus rapides », `AbstractIA.java:58-60`).
3. Les étapes s'exécutent sur un pool **global de 5 threads « AbstractIA »** partagé par tous les combats (`AbstractIA.java:16`). Chaque étape est enveloppée par `TimerWaiter.catchRunnable`.
4. `AbstractEasyIA.apply()` (`AbstractEasyIA.java:64-84`) déroule le tour :
   - si une action est en cours (`curAction` non vide), elle se replanifie (40 ms) ;
   - sinon elle appelle `run()` sur une étape (`flag`), puis planifie `decrementCount` ;
   - `count == 0` ou `stop` → `endTurn()`.
   Étapes d'`IA2`, de 1 à 6 : invocation → buff allié (avec réserve de PA) → attaque directe → soin → attaque avec déplacement → malus ennemi / piège / bond / marche. `IA3` est identique, mais l'étape 6 fait **fuir** (`moveFarIfPossible`) au lieu d'approcher.
5. Chaque étape recrée un « esprit » (`AttackFighterMind`, etc.). Il calcule un A* vers chaque cible et n'exécute que la **première** action de sa liste.
6. Les sorts passent par `Fight.tryCastSpell` (synchronisé). Il met `curAction = "casting"` et le remet à vide 300 ms plus tard (200 ms en cas d'échec pour un monstre). Les déplacements passent par `Fight.onFighterMovement` (non synchronisé).

---

## 3. Carte des IA

| AI_Type (base) | Classe (`S/fight/ia/type/…`) | Rôle réel dans le code | Monstres (base) | Remarques |
|---|---|---|---|---|
| 0 | `Blank` | Passe son tour immédiatement | 84 : fantômes, poutchs, cœurs de village/Dopeuls, **Sergent Zoth Bontarien/Brâkmarien (1106/1107), Gempa (536), Nara (1129), Coffre Animé (285), Sac Animé (2617)** | Normal pour les fantômes et les cœurs. Incohérent pour les monstres qui ont de vrais sorts d'attaque (voir I-3). |
| 1 | `IA1` + `RandomAttackFighterMind` | Buff, puis attaque **au contact seulement, alliés compris**, puis marche | 6 : **Crocodaille (261, 73 cartes)**, **Branche Invocatrice (258)**, Prespic (Quête), Boufbowl, épouvantails, fantôme | Le commentaire de la base dit « 1 = Agressif ». Le code fait « attaque amis/ennemis ». Voir E-2. |
| 2 | `IA2` (newia complète) | Agressive : invocation, buff, attaque, soin, attaque mobile, malus/piège/bond, approche | 642, dont 49 boss (→ `IABoss2`) | IA principale. Le commentaire de la base dit « 2 = Fuyarde ». |
| 3 | `IA3` | Comme IA2, mais **fuit** en fin de tour | 655, dont 28 boss (→ `IABoss3`) | 159 de ces monstres n'ont que des attaques au CaC (PO ≤ 1), dont Bouftou Royal, Maître Corbac, Shin Larve, Skeunk, Royalmouth, Professeur Xa. |
| 2/3 + `isBoss` | `IABoss2` / `IABoss3` + `BossTactique` | Avant l'IA normale : se soigne sous 50 % (2 fois max), malus sur l'ennemi qui a le plus de PV | 77 boss | Ajout Abrak, non officiel. |
| (id 605) | `IAPeki` | Aboiement, Transpekisation, focus sur le plus faible (Bond + Croutage), puis IA2 | Péki Péki | Ajout Abrak, cohérent. |
| (ids 1072, 1085-1087) | `IATynril` | Trêve, une cible, Forque pour se rapprocher, Hiffe puis Helse, puis IA2 | 4 Tynrils | Ajout Abrak, cohérent. Voir `creations/monstres/tynril-ia.sql`. |
| 10 | `boss/IA10` | Buff, invocation d'un tentacule absent (états 35-38), attaque **sans déplacement** | **Kralamoure Géant (423)**, **Dopeul Dark Vlad (422)** | Normal pour le Kralamoure (statique). Faux pour Dark Vlad (E-6). |
| 11 | `boss/IA11` (ancienne) | Sorts d'état du Kraken, approche, frappe | 5 tentacules (424, 1090-1092, 425 sans sort) | Plusieurs sorts dans la même étape (E-9). |
| 15, 16 | `IA2` | Correctif Abrak (ces numéros faisaient passer le tour) | Serviteur de Zonos (3001), Snaï Pweur (3002) | |
| 17 | `boss/IA17` (ancienne) | Kimbo : Boum Boh pair/impair, invoque des disciples, transmet l'état | Kimbo (1045) | |
| 18 | `boss/IA18` (ancienne) | Disciple : glyphe pair/impair, puis va vers le Kimbo | Disciple du Kimbo (1088) | Retire l'état au Kimbo (E-12). |
| 20 | `boss/IA20` (ancienne) | Kaskargo : glyphes, téléportation, attaque | Kaskargo (1044) | Bugs E-9 et E-10. |
| 22, 23 | `boss/IA22`, `IA23` (anciennes) | Rasboul majeur et mineur | Silf (1071), Rasboul Mineur (1084) | E-9. |
| 30, 52 | aucune → `Blank` (cas `default`) | **Passe son tour** | **Zonos (3000)**, **Meddsin de Zonos (3003)**, Mili-Milimulou (437, sans sort) | E-1. |
| 100 | `invocations/Chafer` | Invocation de classe | Chaferfu, Chaferfu Lancier | |
| 102 | `invocations/Lapino` | Buff, soin des alliés, fuite | Lapino, La Gonflable, Sac Animé (237) | |
| 107 | `invocations/Tonneau` | Lance 1674 sur les ennemis alignés, 1675 s'il est porté | Tonneau (2727), **Mage (30076)** | Le Mage n'a pas ces sorts et ne fait rien (E-6). |
| 110-121 | `invocations/dopeuls/*` (anciennes) | IA par classe | 12 dopeuls invoqués | Non audités en détail. |
| — (`CloneFighter`) | `Blocker` | Double (Sram) | — | |
| — (`CollectorFighter`) | `IAPerco` | Percepteur : buffs, désenvoûtement, attaques de guilde | — | |
| — (`PrismFighter`, autres sans `MonsterGrade`) | `Blank` | Passe son tour | Prismes | À vérifier par rapport à l'officiel. |
| — (`PlayerFighter`) | aucune IA | Joué par un humain ou par la fenêtre du maître | Joueurs, héros | |

**Code mort ou doublons :**
- `AttackInvocationFighterMind` n'est jamais instancié. Il double `RandomAttackFighterMind`.
- Dans `Function`, `invoctantaIfPossible` et `getSpellByPo` ne sont pas utilisés.
- `Function` (1 923 lignes) contient l'ancienne IA complète (`attackIfPossible`, `HealIfPossible`, `buffIfPossible`, `moveNearIfPossible`…). Elle ne sert plus qu'aux IA 11, 17, 18, 20, 22, 23, aux invocations et au percepteur.
- `AbstractNeedSpell` (catégories BUFF, GLYPH, CAC, HIGHEST) et `AbstractEasyIA` (ATTACK, FRIEND-BUFF…) classent les sorts de deux façons différentes. Par exemple, le type 4 est « GLYPH » pour l'un et « TP » pour l'autre.
- Les deux comptes d'invocations coexistent : `nbInvocation()` dans l'ancienne IA (compte aussi les morts), `getNbrInvoc()` dans la newia.

---

## 4. Constats

Format de chaque constat : fichier:ligne, ce qu'on voit en jeu, la cause, puis le correctif proposé.

### Critique

| # | Fichier:ligne | Comportement observé en jeu | Cause | Correctif |
|---|---|---|---|---|
| C-1 | `S/fight/Fight.java:2711-2809` (`tryCastSpell`) ; `S/fight/ia/AbstractEasyIA.java:67-69` ; `Fight.java:1993-1995` | **Combat gelé définitivement** : le monstre ne joue plus, le minuteur de tour ne fait rien, aucun joueur ne peut passer. Il faut quitter le combat ou relancer le serveur. La note `docs/notes/ia-monstres-tape-rien.md` décrit un « serveur planté » au lancer de Clepsydre (760). C'est compatible. | `tryCastSpell` met `curAction = "casting"`, puis exécute sans `try/finally` : défis, `critStrikeCheck`, `addLaunchedSort`, les hooks `Glourseleste` / `Merkator` / `XaKolosso` / `Declencheurs.apresAction`, `verifIfTeamAllDead`. La boucle des effets protège chaque effet avec `catch (Exception)` (`S/fight/spells/Spell.java:376-457`), mais pas le reste, ni les `Error` (`StackOverflowError`…). Après une exception, `curAction` n'est jamais remis à vide. Ensuite :<br>- `AbstractEasyIA.apply` se replanifie toutes les 40 ms, sans fin ;<br>- `endTurn` se replanifie toutes les 100 ms, sans fin ;<br>- `playerPass` exige `curAction` vide. | Mettre tout le corps de `tryCastSpell` (et `forceCastSpellMob`, `onFighterMovement`) dans un `try { … } finally { planifier setCurAction("") }`. Ajouter une limite dans `endTurn` et dans `AbstractEasyIA.apply` : si `curAction` reste non vide plus de 3 s, la forcer à vide et le journaliser. |

### Élevé

| # | Fichier:ligne | Comportement observé en jeu | Cause | Correctif |
|---|---|---|---|---|
| E-1 | `S/fight/ia/IAHandler.java:120-127` ; base `monsters` 3000, 3003, 437 | **Zonos** (sort d'attaque Frappe Minérale 1583) et **Meddsin de Zonos** (soigneur : Mot Soignant 124, Bouture Revitalisante 919, Reconstitution 241) passent leur tour. | `AI_Type` 30 et 52 n'existent pas dans le `switch` : on tombe sur `default`, donc `Blank`. Le correctif Abrak n'a traité que 15 et 16 (Serviteur, Snaï Pweur). | Ajouter `case 30` et `case 52` vers `IA2` ou `IA3`, ou corriger la base (`AI_Type=2` pour 3000, `3` pour 3003), sauf si le Zonos passif est voulu (à confirmer). Plus largement : journaliser au démarrage tout `AI_Type` inconnu. |
| E-2 | `S/fight/ia/util/newia/RandomAttackFighterMind.java:29-30, 47-53` ; `S/fight/ia/type/IA1.java:28-31, 56-68` | Le **Crocodaille** (IA 1, présent sur 73 cartes d'Amakna) frappe un allié au contact **avant** l'ennemi qui est aussi au contact. Il vide ensuite ses PA sur cet allié. | 1. Les alliés sont ajoutés en premier, puis triés par longueur de chemin (tri stable). À égalité (tous les deux au contact), l'allié passe devant.<br>2. Le drapeau `friend = true` n'interdit les alliés que pour l'**esprit suivant**. Or `last = (allié, sort)` fait relancer le même sort sur l'allié jusqu'à épuisement des PA (`IA1.java:28-31`).<br>3. L'IA est recréée à chaque tour, donc cela recommence à chaque tour. | Si le comportement « fou » n'est pas voulu : passer le Crocodaille en IA 2. Sinon : ne jamais mettre `last` sur un allié, et trier ennemi d'abord. Vérifier l'officiel 1.29 pour le Crocodaille (voir §6). |
| E-3 | `S/fight/ia/type/IA2.java:35-39` (même chose `IA1.java:28`, `IA3.java:33`) ; `S/fight/Fight.java` `onFighterDie` (la case du mort n'est pas remise à null) | 1. Après avoir **tué** sa cible, le monstre relance le même sort **dans la case vide**, jusqu'à la limite par tour ou la fin de ses PA. Animation dans le vide, PA perdus.<br>2. Il **re-soigne** un allié déjà plein.<br>3. Il **re-buffe** au-delà de la réserve de PA prévue pour attaquer. | Le mécanisme `last` relance le dernier sort sur le dernier combattant, en vérifiant seulement `last.first.getCell() != null`. Il ne regarde pas : `isDead()`, ni si c'est un allié, ni le seuil de 80 % du soin, ni la réserve de `BuffFighterMind`. Les phases buff et soin (`IA2.java:67, 99`) remplissent aussi `last`. `canCastSpell1` ne vérifie ni qu'une cible est présente, ni le drapeau « case libre » (`isEmptyCell`, jamais lu). | Garder `last` seulement pour les attaques (étapes 3 et 5). Ajouter `!last.first.isDead() && last.first.getTeam() != fighter.getTeam() && last.first.getCell().getFirstFighter() == last.first`. Pour soin et buff, laisser l'esprit recalculer. |
| E-4 | `S/util/TimerWaiter.java:41-49` ; `S/fight/ia/AbstractIA.java:58-60` ; `AbstractEasyIA.java:64-84` | Un monstre **reste immobile environ 32 s**, puis son tour finit tout seul. | Le tour est une chaîne `schedule(apply)`, puis `schedule(decrementCount)`… Toute exception dans `run()` coupe la chaîne : plus rien n'est planifié, seul le `Turn` à 32 s termine le tour. En plus, `catchRunnable` fait `e.getCause().getMessage()` : `getCause()` vaut `null` pour une NPE, donc une nouvelle NPE sort du `catch`, et la cause réelle se perd dans le `Future`. | Dans `AbstractIA`, envelopper chaque étape d'IA : sur `Throwable`, journaliser (pile + monstre + carte) puis appeler `endTurn()`. Corriger `catchRunnable` (`e.getCause() != null ? … : e`). |
| E-5 | `S/fight/ia/util/Function.java:1735-1767` (`getCellToBeInTheSameLine`), appelée par `moveToAttack` (`Function.java:1630-1634`) | Gel de 32 s (E-4) pour les monstres à **sort en ligne** près du **haut ou du bas** de la carte, quand ils sont alignés avec la cible mais sans pouvoir lancer (ligne de vue bloquée, PO minimale). | `fight.getMap().getCase(id)` renvoie `null` hors de la carte (`GameMap.java:362-366`), puis `cell.getFirstFighter()` lève une NPE (`Function.java:1742-1744`). L'appel a lieu **même en mode évaluation** (`doneMove=false`) depuis `AttackFighterMind.init()`, donc dès qu'on construit l'esprit. Autre défaut : quand la case est occupée, `id` n'avance pas, et la même case est testée `maxPO` fois. | `if (cell == null) break;` puis avancer `id` dans tous les cas. Utiliser `GetCaseIDFromDirection(…, true)`, qui gère les bords. |
| E-6 | base `monsters` : 422 (AI 10), 30076 (AI 107), 1106/1107/536 (AI 0), 258 (AI 1) | - **Dopeul Dark Vlad** ne bouge jamais et prend les états de tentacule 35-38 du Kralamoure.<br>- **Mage** (30076) ne fait rien.<br>- **Sergents Zoth Bontarien/Brâkmarien** et **Gempa** passent leur tour, alors que les Disciples et Gamines Zoth des mêmes camps sont en IA 2.<br>- **Branche Invocatrice** n'invoque jamais. | Mauvaise attribution d'`AI_Type` :<br>- IA10 n'a pas d'étape de déplacement et appelle `ouvrirTentacule()` (`IA10.java:26-35, 59`) ;<br>- l'IA Tonneau cherche les sorts 1674/1675, absents du Mage ;<br>- IA1 n'a pas de phase d'invocation. | Base : 422 → 2, 30076 → 2 ou 3, 1106/1107/536 → 2, 258 → 3 (ou 2). Faire un rapport SQL des monstres « AI_Type incohérent avec leurs sorts » (requête du §5). |
| E-7 | base `sorts` (ids 3842-3849, 1755-1797, 1930-1945, 12000, 12003, 21112) | Les monstres **Fleuro, Blerom, Wolvero** (Cavernes du Kolosso), **Krtek, Kignon, Feu Follet, Attila, Manitou Zoth, Esprits (8 + 4 invocations), Minotoboule de Nowel (2819), Boumbombe, « N » (80014)** n'ont **aucun sort** chargé. Ils marchent sans jamais attaquer. | 52 ids de sorts référencés dans `monsters.spells` n'existent pas dans `starloco_game.sql`. Pourtant `frigost/LISEZMOI.md` affirme que l'export contient les sorts Frigost. Ces sorts sont dans `frigost/creations/kolosso/sortie/kolosso.sql`. `MonsterGrade` (`S/entity/monster/MonsterGrade.java:113-117`) ignore en silence un sort introuvable. | Réappliquer `kolosso.sql` (et vérifier les autres). Journaliser au chargement chaque sort de monstre introuvable. Vérifier si la base réelle de l'utilisateur a le même trou. |

### Moyen

| # | Fichier:ligne | Comportement observé en jeu | Cause | Correctif |
|---|---|---|---|---|
| M-1 | `S/fight/ia/type/IA3.java:118, 127` ; base (159 monstres) | Les monstres **au CaC en IA 3** (Bouftou Royal, Royalmouth, Maître Corbac, Skeunk, Shin Larve, Professeur Xa, Bouftons, Tofukaz, Mama Koalak…) frappent puis **s'enfuient** avec les PM restants. Ce n'est pas le comportement officiel de ces monstres. | L'étape 6 d'IA3 appelle toujours `moveFarIfPossible`. L'attribution 2/3 dans la base ne tient pas compte de la portée des sorts. Le commentaire de colonne (« 1 Agressif, 2 Fuyarde, 3 Soutient ») ne correspond pas au code. | Passer en IA 2 les monstres dont toutes les attaques ont PO ≤ 1, ou faire fuir IA3 seulement si l'IA a une attaque à PO ≥ 3. Corriger le commentaire `AI_Type`. |
| M-2 | `S/fight/ia/type/IA1.java:20-80` | Le Crocodaille et les autres IA 1 **ne frappent jamais le tour où ils s'approchent** et ignorent leurs sorts à distance. | `count = 4` : étapes 0 (vide), 1 buff, 2 attaque au contact, 3 marche, puis fin du tour. Rien ne relance l'attaque après la marche. `RandomAttackFighterMind` ne garde que les sorts au contact. | Après la marche, `setNextParams(1, 2, …)` pour retenter l'attaque. |
| M-3 | base `sorts.type` (types mal classés) ; `S/fight/ia/AbstractEasyIA.java:94-128` | Sorts de **soin classés « attaque » (type 0)** et donc lancés sur les joueurs :<br>- Reconstitution Crocoburiale 490 (soin de 1 000, cible 0 = tout le monde) ;<br>- Osgeren 1276 (Chafer Archer Maudit, soin de 500) ;<br>- Hod/Malkouth/Hokhmah/Tiphereth (Mihssih) ;<br>- Soin Mineur 2190 ;<br>- Puissance Sylvestre 197 (Gink).<br>Selon le ciblage du sort, cela **soigne les joueurs** ou gaspille des PA. À l'inverse :<br>- **Furie Crocoburiale 516** (1 000 dégâts) est classée soin (type 3), donc lancée sur les alliés ;<br>- 34 sorts de dégâts sont classés buff (type 1) et donc lancés sur les alliés : Cri du Mulou 254, Tanukick 559, Coup de Foudre 960, Drague 959, Attirance Sylvestre 977, Marteau de Mungam 901… Selon `effectTarget`, ils blessent un allié ou ne font rien. | Le rôle d'un sort ne dépend que de la colonne `type`. Ni les effets (108 = soin, 91-100 = dégâts), ni `effectTarget`, ne sont lus. La note de projet interdit de retyper en masse : une erreur a déjà fait planter le serveur. | Plutôt que retyper : classer dans `getListSpellOf` à partir des effets et des cibles (dégâts et `effectTarget` sans « sauf ennemis » → attaque ; 108 avec cible « alliés » → soin), en gardant `type` en secours. Tester sort par sort (banc `test/robot-ia`). |
| M-4 | `S/fight/ia/util/newia/AttackFighterMind.java:75-128` | Les sorts de zone touchent les alliés du monstre. Il lance aussi un sort de zone sur une invocation isolée plutôt que sur un groupe. | Le score ne compte que la cible principale : pas de calcul de zone, pas de malus « allié touché ». `getBestTargetZone` existe dans l'ancienne IA mais n'est pas utilisé ici. | Pour les sorts à zone, simuler les cases touchées (`Spell.getZone…`) : +score par ennemi, −score par allié. |
| M-5 | `S/fight/Fight.java:2783-2792` ; `S/fight/ia/util/newia/action/AttackAction.java:41-43` | Un monstre qui fait un **échec critique « fin de tour »** continue de jouer. | Pour `getMob() != null`, `tryCastSpell` renvoie 5 sans finir le tour. L'IA prend ce 5 pour un échec ordinaire et passe à l'action suivante. | Dans `tryCastSpell`, faire comme pour un joueur (`endTurn`) quand `isEcEndTurn`, ou faire arrêter l'IA sur un retour 5 (`stop = true`). |
| M-6 | `S/fight/ia/util/newia/BuffFighterMind.java:23-31, 70-80` ; `HealFighterMind` | Buffs en double : il rebuffe un allié qui a déjà le buff, si le sort n'a pas de limite par tour ou par cible. Il buffe aussi des alliés pour des sorts « lanceur seul » lancés sur une autre case (PA perdus). | Aucun contrôle des buffs déjà actifs (`getFightBuff`), ni de `effectTarget` (32 = lanceur seul). | Ignorer la cible si elle a déjà un buff de ce sort. Pour `effectTarget` 32, ne lancer que sur soi. |
| M-7 | `S/fight/ia/type/boss/IA20.java:42-51, 93` | Le Kaskargo ne lance au plus qu'un sort par étape. Le filtre « case libre » est faux. Il peut lever une NPE (gel de 32 s) quand l'ennemi est au contact sans case libre. | 1. Deux `tryCastSpell` à la suite dans la même étape : le second échoue toujours, car `curAction == "casting"`.<br>2. `haveFighterOnThisCell(temp, …)` reçoit une **distance** au lieu d'un id de case.<br>3. `bestCell` peut être `null` (`getCase(-1)`), puis `bestCell.getId()`. | Une action par étape. `haveFighterOnThisCell(cell.getId(), …)`. Tester `bestCell == null`. |
| M-8 | `S/fight/ia/type/boss/IA11.java:22-35, 90-103` ; `IA22.java:22-35` ; `IAPerco` | Tentacules, Rasboul et percepteur : la moitié de leur logique ne s'exécute jamais. Par exemple, le Rasboul ne se téléporte pas après « vulnérabilité ». | Même cause qu'en M-7. Ces anciennes IA enchaînent plusieurs `tryCastSpell` et déplacements dans la même étape sans attendre `curAction`. Un échec bloque aussi pendant 200 ms (`Fight.java:2793-2796`). | Les porter sur `AbstractEasyIA` (une action par étape, attente de `curAction`). |
| M-9 | `S/fight/ia/AbstractEasyIA.java:46-55` (`tryTeleportNear`) ; `IA2.java:177-191` (`tryTrap`) | Le bond ou la téléportation (Hell Mina…) et la pose de pièges échouent souvent alors qu'une autre case conviendrait. | La boucle essaie plusieurs cases ou plusieurs sorts avec `fight.tryCastSpell`. Le premier échec met `curAction = "casting"` pendant 200 ms, et tous les essais suivants renvoient 10 immédiatement. | Tester avec `canCastSpell1` avant d'appeler `tryCastSpell` (comme le fait `BossTactique`). |
| M-10 | `S/fight/ia/util/Function.java:1899` (`getCellsAvailableAround` avec `once=true`) ; `S/fight/ia/util/AStarPathFinding.java:31-44` | Un monstre qui veut rejoindre une cible **entourée** part vers la mauvaise case. Le recul pour respecter la PO minimale peut viser une case occupée ou un mur, et le déplacement est alors refusé. | Avec `once=true`, la condition `once ‖ (cell != null && cellAvailable)` ajoute les 4 voisines sans aucun filtre (null, occupées, non marchables). Conséquences :<br>- le test « cible entourée » de l'A* (`…isEmpty()`) n'est jamais vrai : le code Abrak « s'approcher au mieux » est mort ;<br>- la boucle PO minimale de `moveToAttack` (`Function.java:1611-1620`) peut choisir une case invalide. | `if (cell != null && (once ? cell.isWalkable(true,true,-1) && cell.getFirstFighter()==null : cellAvailable(fight, cell)))`. |
| M-11 | `S/fight/ia/type/boss/IA18.java:55-75` | Kimbo : l'état pair/impair est **retiré au Kimbo** dès qu'un disciple joue. La transmission (`IA17` étape 3) peut alors ne plus rien trouver, et un disciple sans état ne fait rien de tout le tour. | `findKimbo()` fait `kimbo.setState(30/29, 0)` puis se donne l'état. C'est l'ancien mécanisme, en conflit avec le nouveau (sorts 1075/1076 lancés par le Kimbo). | Supprimer le transfert d'état dans `findKimbo` : ne lire que l'état du disciple. |
| M-12 | `S/fight/Fight.java:2711-2809` | Après avoir tué le dernier joueur, un monstre peut encore « lancer » (relance `last`) sur un combat terminé : paquets GA envoyés après la fin. | `tryCastSpell` ne vérifie pas `getState() == FIGHT_STATE_ACTIVE` (`onFighterMovement` le fait). | Ajouter ce test en tête de `tryCastSpell`. |

### Faible

| # | Fichier:ligne | Comportement observé en jeu | Cause | Correctif |
|---|---|---|---|---|
| F-1 | `S/fight/ia/util/AStarPathFinding.java:75` ; `S/common/PathFinding.java:1240-1246` ; `Function.java:322` (`moveFarIfPossible`) | L'IA « voit » les invisibles : elle contourne leur case et les fuit. | `haveFighterOnThisCell(…, true)` et `getFighters(3)` incluent les combattants cachés. | Filtrer `isHidden()` pour les ennemis (le blocage réel reste géré par `isValidPath`). |
| F-2 | `AttackFighterMind.java:38` | Contrôle de lancer par cible fait sur la **vraie** case d'un invisible (fuite d'information mineure). | `canLaunchSpell(…, target.getCell())` au lieu de la case devinée. | Utiliser `cas.getFighterCell()`. |
| F-3 | `Function.java:1650, 1615` (`moveToAttack`) | `canCastSpell1(caster, spell, c, cellTarget)` est appelé avec les arguments inversés (case de chemin = « cible », cible = « position »). La limite **par cible** est donc testée sur une case vide. | Distance et ligne de vue sont symétriques, donc c'est presque juste. Mais `numLunchT` lit `c.getFirstFighter()`, qui est `null`. | Appeler `canCastSpell1(caster, spell, cellTarget, c.getId())`. |
| F-4 | `S/fight/ia/util/newia/AttackFighterMind.java:36, 43` | Calculs répétés (le même A* relancé à chaque appel de `getShortestPath()`) ; NPE possible si l'A* renvoie `null`. | `getShortestPath()` réutilise `openList`/`closeList` sans les vider, et peut renvoyer `null` (cible sur la case de départ). | Mémoriser le chemin dans une variable et tester `null`. |
| F-5 | `S/fight/ia/AbstractIA.java:16, 58-60` | Sous charge (beaucoup de combats), les monstres « rament » : 5 threads partagés, et un A* par ennemi et par sort à chaque étape. Le facteur ÷3 sur les délais peut aussi désynchroniser les animations du client 1.50 (à vérifier en jeu). | Pool fixe. Esprits recréés à chaque étape. | Mettre en cache, par tour, les chemins A* (invalider après chaque déplacement). Rendre le pool configurable. |
| F-6 | `S/fight/Fight.java:93, 1029-1035` | Visibilité entre threads de `curAction` (lu par le pool IA, écrit par `TimerWaiter`). | Le champ n'est pas `volatile`. | `private volatile String curAction`. |
| F-7 | `S/fight/ia/type/IA2.java:142-150` | Boucle de marche possible jusqu'au minuteur de 32 s si un déplacement « réussit » avec 0 pas. | `setNextParams(5, 2, …)` remonte `count` après chaque marche réussie avec PM > 0. | Ne relancer que si `getCurPm` a baissé. |
| F-8 | `S/fight/ia/AbstractEasyIA.java:82-84` | Si `apply()` est appelé alors que le monstre ne peut pas jouer, rien n'est planifié et rien ne finit le tour (le minuteur prend le relais). | La branche `else` met seulement `stop`. | Appeler `endTurn()` si c'est encore son tour. |
| F-9 | `S/fight/turn/Turn.java:35-38` | Si le combattant courant meurt sans que personne ne finisse son tour, le minuteur s'arrête sans finir le tour. | `if (stop ‖ fighter.isDead()) return;` | Appeler aussi `fight.endTurn(false, fighter)` quand il est mort et encore courant. |
| F-10 | `S/fight/ia/type/IA3.java:144-162` | L'IA 3 lance un désenvoûtement (132) même si l'ennemi n'a aucun buff. | Le filtre « effet 132 » existe dans IA2 (`IA2.java:157-165`) mais pas dans IA3. | Copier le filtre. |

**Hors périmètre, à transmettre à l'audit sécurité** : dans `S/common/PathFinding.java:54-59` et `S/fight/Fight.java:3146`, `isValidPath` renvoie un nombre de pas **négatif** (« stop »), et `onFighterMovement` fait `curFighterPm - nStep`. Le combattant **gagne des PM**. Un client modifié pourrait l'exploiter avec un chemin qui finit contre un obstacle.

---

## 5. Propositions d'amélioration

1. **Filet de sécurité unique** (couvre C-1, E-4 et E-5) :
   - `try/finally` autour de `tryCastSpell`, `forceCastSpellMob` et `onFighterMovement` ;
   - dans `AbstractIA`, une enveloppe qui, sur `Throwable`, journalise (monstre, sort, carte) et appelle `endTurn()` ;
   - un garde-fou « `curAction` bloquée plus de 3 s → forcée à vide ».
2. **Supprimer ou encadrer `last`** dans IA1, IA2 et IA3 (E-2, E-3) : attaques seulement, cible vivante, ennemie et toujours sur sa case.
3. **Contrôle des données au démarrage** :
   - `AI_Type` inconnu ;
   - sort de monstre introuvable ;
   - monstre IA 2/3 sans aucune attaque ;
   - monstre avec soins mais sans IA qui soigne.
   Requête équivalente à mon script : pour chaque monstre, les types de sorts, les effets (91-100 dégâts, 108 soin) et la PO max.
4. **Corrections de base proposées** (à tester une par une sur le serveur de test, comme le demande la note de projet) :
   - `AI_Type` : 3000 → 2, 3003 → 3, 422 → 2, 30076 → 2, 1106/1107/536 → 2, 258 → 3, 261 → 2 (si l'officiel le confirme) ;
   - passer en IA 2 les 159 monstres au CaC en IA 3, au moins les 6 boss ;
   - réimporter les sorts manquants (Kolosso…).
5. **Classer les sorts à partir des effets et de `effectTarget`** plutôt que du seul `type` (M-3, M-6) : moins risqué que de retyper la base.
6. **Score de zone** dans `AttackFighterMind` (M-4) en réutilisant le calcul de zone de `Spell`.
7. **Retirer le code mort** : `AttackInvocationFighterMind`, les fonctions inutilisées de `Function`. Porter les anciennes IA de boss (IA11, IA20, IA22, IA23) sur `AbstractEasyIA`.
8. **Banc de non-régression** : `docs/notes` cite `test/robot-ia/mesure_combat.py` et `patch_test.py`, absents de ce dépôt. Ajouter un scénario par boss scripté et par cas critique (cible tuée, Crocodaille au contact d'un allié, sort en ligne au bord de la carte).

---

## 6. Ce que je n'ai pas pu vérifier

- **Rien n'a été exécuté** : pas de serveur ni de client lancés. Les comportements « en jeu » sont déduits du code. Les gels C-1, E-4 et E-5 sont démontrés par la lecture du code, pas reproduits.
- **Conformité officielle 1.29/1.50** : pas de source en ligne consultée. Je n'ai pas pu confirmer si le Crocodaille est censé frapper ses alliés, si le Zonos est un totem passif voulu, ni le comportement exact des prismes, du Kimbo et du Kaskargo officiels. Les comportements Abrak (Tynril, Peki, BossTactique) ont été jugés cohérents sur leur logique, pas comparés à une capture.
- **Base réelle de l'utilisateur** : l'analyse porte sur `base/starloco_game.sql`. Les correctifs SQL de `creations/` (tynril-ia.sql, corrections-cibles-cc, corrections-abrak, officiel-150) semblent déjà inclus, mais ce n'est pas vérifié ligne par ligne. Les sorts Frigost/Kolosso manquants (E-7) peuvent être présents dans la vraie base.
- **Pas audités en détail** : les 12 IA de dopeuls (`type/invocations/dopeuls/*`), `Chafer`, `Blocker`, les hooks Frigost (`Royalmouth`, `XaKolosso`, `Glourseleste`, `Merkator`, `Declencheurs`) au-delà de leur interaction avec l'IA, et `SpellEffect` (effets).
- **Fichiers absents du dépôt** : `test/robot-ia/*` (bancs de test cités par les notes).
- **États** (porté, enraciné, pesanteur) : l'IA ne les teste nulle part, sauf par `hasInvalidState`/`hasNeededState` des sorts et le tacle dans `onFighterMovement`. L'impact réel en jeu n'a pas été mesuré.

---

## 7. Corrections appliquées (branche `correctifs/ia`)

Rien n'a été lancé (pas de base ni de serveur) : chaque changement a été relu, le serveur compile (`outils/compile-check.sh` : GAME et LOGIN `javac exit: 0`), et les lignes SQL modifiées ont été relues avec un analyseur (21 colonnes par monstre, 15 par sort, pas de doublon d'id).

| Constat | Correction | Commit |
|---|---|---|
| C-1 combat gelé si une exception tombe pendant un sort | `Fight.tryCastSpell` enveloppe son corps (`lancerSort`) : sur `Throwable`, journalise (sort, lanceur, carte) et libère `curAction`. Garde-fou `libererActionBloquee()` : une action en cours depuis plus de 5 s est libérée (appelé par `endTurn` et `AbstractEasyIA.apply`). | `d6a04faa` |
| M-12 lancer après la fin du combat | `tryCastSpell` refuse si le combat n'est plus `FIGHT_STATE_ACTIVE`. | `d6a04faa` |
| M-5 échec critique « fin de tour » ignoré par les monstres | Le tour finit aussi pour un monstre ou une invocation (PA/PM mis à 0 pour que l'IA s'arrête). | `d6a04faa` |
| F-6 `curAction` non `volatile` | `volatile`. | `d6a04faa` |
| E-4 monstre figé ~32 s après une exception ; `catchRunnable` qui relance une NPE | `AbstractEasyIA.apply` : une erreur dans une étape est journalisée et on passe à l'étape suivante. `AbstractIA.addNext` : une erreur dans une tâche est journalisée et le tour est fini. `TimerWaiter.catchRunnable` journalise l'erreur d'origine (`Throwable`), sans `getCause()`. | `d6a04faa` |
| F-8 `apply` sans suite | Si c'est encore son tour, `endTurn()`. | `d6a04faa` |
| E-5 NPE de `getCellToBeInTheSameLine` au bord de la carte | `GetCaseIDFromDirection(..., true)` (gère les bords), arrêt sur case nulle, occupée ou bloquée. | `d6a04faa` |
| PM négatifs (`isValidPath` renvoie `-pas`) | `onFighterMovement` prend la valeur absolue (`stop` et `stoptp`) : plus de PM gagnés. | `69a38c23` |
| Spectateurs sans paquets du combat | `getFighters(7)` ajoute enfin les spectateurs ; les boucles de logique qui l'utilisaient (multi-IP, bouclier de fin de tour, `hasMobInFight`, percepteur) passent à `getFighters(3)` pour garder leur comportement. | `69a38c23` |
| E-2 / E-3 relance `last` | `relanceValide()` : attaques seulement, cible ennemie vivante, visible, toujours sur sa case, PA suffisants, sort lançable. Plus de `last` après un buff ou un soin (l'esprit recalcule, donc seuil de 80 % et réserve de PA respectés). IA1, IA2, IA3. | `f4ba7b34` |
| E-2 Crocodaille frappe ses alliés | `RandomAttackFighterMind` ne vise plus que les ennemis. | `f4ba7b34` |
| M-2 IA1 ne frappe pas le tour où elle s'approche | Une nouvelle attaque après la marche (une fois). | `f4ba7b34` |
| M-1 monstres de corps à corps en IA 3 qui fuient | IA3 étape 6 : sans attaque à PO ≥ 3, le monstre s'approche (comme IA2, avec une nouvelle attaque) au lieu de fuir. Couvre les 159 monstres sans toucher la base. | `f4ba7b34` |
| F-7 boucle de marche | IA2/IA3 ne relancent la marche que si des PM ont été consommés. | `f4ba7b34` |
| F-10 désenvoûtement inutile en IA3 | Même filtre qu'en IA2. | `f4ba7b34` |
| M-4 sorts de zone qui touchent les alliés | `AttackFighterMind.bilanZone()` simule la zone (mêmes filtres `effectTarget` que `Spell`) : attaque écartée si elle touche trop d'alliés (moins de 2 ennemis en plus par allié), bonus de score par ennemi supplémentaire. Le lanceur n'est pas compté (17 sorts de monstre centrés sur lui ont `effectTarget = 0`). | `f4ba7b34` |
| E-1 / E-6 `AI_Type` incohérents | Base : Zonos 3000 → 2, Meddsin de Zonos 3003 → 3, Dopeul Dark Vlad 422 → 2, Mage 30076 → 3, Sergents Zoth 1106/1107 → 2, Gempa 536 → 2, Nara 1129 → 2, Branche Invocatrice 258 → 2. `IAHandler` signale une fois chaque `AI_Type` inconnu. | `82aaf409` |
| E-7 sorts absents (Kolosso) | Sorts 3842-3849 (Fleuro, Blerom, Wolvero) repris tels quels de `frigost/creations/kolosso/sortie/kolosso.sql`. `frigost/LISEZMOI.md` corrigé (l'export n'était pas complet). | `0de5f546` |
| M-3 sorts mal typés (cas sans ambiguïté) | Soin pur classé attaque → soin (3) : 490 Reconstitution Crocoburiale, 1210 Hod, 1211 Malkouth, 1275 Hokhmah, 1276 Osgeren. Dégâts purs → attaque (0) : 516 Furie Crocoburiale (était soin), 158 Concentration (était buff, mono-cible). | `0de5f546` |
| Code mort | `AttackInvocationFighterMind`, `Function.invoctantaIfPossible`, `Function.getSpellByPo` supprimés (aucune référence). | `8fc187a2` |
| F-9 minuteur et combattant mort | Le minuteur finit le tour d'un combattant mort encore courant. | `4a42b465` |

## 8. Non corrigé

| Constat | Raison |
|---|---|
| 44 sorts de monstres toujours absents : 1755-1797 (Krtek, Boumbombe, Kignon, Feu Follet, Attila, Manitou Zoth, Esprits), 1930-1945 (Esprits invoqués, Manitou Zoth, Minotoboule de Nowel), 12000 et 12003 (« N »), 21112 (Dopeul Crâ) | Aucune définition dans le dépôt (ni `creations/`, ni `frigost/`, ni `serveur/game/db-init/`, qui s'arrête à 1754). À recréer ou à reprendre d'une autre base. |
| Autres sorts mal typés : 34 dégâts classés buff (Cri du Mulou, Tanukick, Clepsydre, Vent de Panique…), 197 Puissance Sylvestre, 209 Chatataque, 1191, 1274 Tiphereth, 2190 Soin Mineur | Ambigus (sorts centrés sur le lanceur avec `effectTarget = 0`, effets mêlés buff/dégâts, ciblage « invocations seulement », données mal formées pour 2190). La note `docs/notes/ia-monstres-tape-rien.md` rapporte un plantage du serveur de test après le retypage en lot de 512, 759, 760, 808, 1158, 327 : à faire un par un, en jeu. Le plantage venait probablement du gel C-1, désormais corrigé, mais ce n'est pas vérifié. |
| Coffre Animé 285, Sac Animé 2617 (IA 0) | Invocations de classe, passives à l'officiel : laissées en IA 0. |
| Crocodaille 261 laissé en IA 1 | Le code d'IA1 est corrigé (ennemis seulement, attaque après approche) ; le comportement officiel n'a pas pu être vérifié. Son sort Vent de Panique (zone autour de lui, classé buff) reste lancé en phase buff. |
| M-6 buffs en double | Demande de comparer les buffs actifs par sort et `effectTarget` 32 ; non fait faute de test en jeu. |
| M-7, M-8 anciennes IA (Kaskargo, tentacules, Rasboul, percepteur) qui enchaînent plusieurs actions par étape | Demande de les porter sur `AbstractEasyIA` : réécriture, non testable sans serveur. Le garde-fou C-1 et l'enveloppe d'erreur d'`AbstractIA` évitent déjà les gels. |
| M-9 bond/pièges qui échouent | Remplacer `tryCastSpell` par `canCastSpell1` dans les boucles : faisable mais hors liste prioritaire ; reste à faire. |
| M-10 `getCellsAvailableAround(once = true)` sans filtre | Change le comportement de l'A* (`AStarPathFinding`, confié à l'agent performances) : à faire après la fusion. |
| M-11 Kimbo (état retiré au Kimbo) | Mécanique scriptée non testable sans serveur. |
| F-1, F-2 l'IA « voit » les invisibles ; F-3 arguments inversés dans `moveToAttack` ; F-4 A* recalculé | F-3 : la case visée est remplacée par une case d'alignement juste avant, l'inversion simple ne suffit pas. F-4 et F-5 relèvent de l'agent performances. F-1/F-2 : impact mineur, non traités. |
| Commentaire de colonne `AI_Type` (« 1 Agressif, 2 Fuyarde, 3 Soutient ») | Changer le `CREATE TABLE` de l'export n'apporte rien au jeu ; la vraie table est en §3. |
