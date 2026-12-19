# Fonctions d'Abrak : ce qui est repris sur ton serveur

Inventaire fait le 07/12/2026 à partir du wiki public d'Abrak (wiki.abrak.fr).
Rien n'a été pris dans le client d'Abrak.

Légende :
- ✅ fait
- 🟡 déjà présent dans StarLoco, mais un peu différent d'Abrak
- 🔧 possible en recompilant le serveur (il faut le kit Java)
- ❌ impossible ou non repris

## 1. Fait (base de données et configuration)

| Fonction Abrak | Sur ton serveur | Où |
|---|---|---|
| Drops d'Abrak (taux x3 compris, Dofus sur les bons boss) | ✅ 5 329 drops pour 1 191 monstres | table `drops` (sauvegarde : `sauvegardes\drops-avant-abrak.sql`) |
| Pas de palier de prospection pour dropper | ✅ `rate.dropThreshold 0` | `serveur\game\game.config.properties` |
| XP des métiers x3 | ✅ `rate.job 3` | idem |
| Jusqu'à 16 personnages en même temps | ✅ `limitByIp 16` (avant : 8) | idem |
| Taux de drop x3 | ✅ déjà compris dans les drops importés, donc garder `rate.drop 1` | — |
| Exo PA, jets parfaits | ✅ commande admin `SETSTATS` | voir la conversation |
| Combats plus rapides (pas d'animation de sort) | ✅ (pas une fonction Abrak) | table `sorts` (sauvegarde : `sauvegardes\animations-sorts-restaurer.sql`) |

Ancienne configuration : `sauvegardes\game.config.properties.avant-abrak`.
**Redémarrer le serveur** pour appliquer les changements de configuration.

## 2. Déjà présent, avec une petite différence

| Fonction Abrak | StarLoco |
|---|---|
| Étoiles des groupes de monstres : +10 % XP et drop par heure | +5 % toutes les 20 min (soit +15 %/h), plafond 150 % |
| Pas de baisse de drop ni d'XP quand on farme la même carte | Aucun système de baisse dans StarLoco, donc c'est déjà le cas |
| Mode héros avec `.groupe` / `.maitre` | Plusieurs fenêtres (voir LISEZMOI) |

## 3. Possible en recompilant le serveur 🔧

Il faut d'abord installer le kit Java (JDK Temurin 21, environ 205 Mo, téléchargé chez Adoptium).
Kit Java installé dans `outils\jdk` (empreinte officielle vérifiée). Le `game.jar` d'origine est sauvegardé dans `sauvegardes\game.jar.original`.
Avant chaque modification, je sauvegarde `game.jar`.

| Fonction Abrak | Travail |
|---|---|
| XP par palier : x4 (niv. 1-59), x3 (60-119), x2 (120-189), x1 (190-200) | ✅ codé dans `serveur\game\game-abrak.jar` (actif quand il remplace `game.jar`) |
| Dégâts de zone : -10 % par case en s'éloignant du centre | ✅ codé dans `game-abrak.jar` (dégâts directs des sorts, pas les armes) |
| Rassembler drops et kamas sur le personnage maître | ✅ codé : les suiveurs d'un groupe avec `.maitre` envoient leurs drops et kamas au maître |
| Étoiles exactement comme Abrak (+10 %/h) | ✅ codé (plafond 150 % conservé) |
| Forgemagie : exo, limite de poids 101 par objet, prospection max 33 | ✅ exo PA/PM 2 %, PO 1 % ; poids 101 par ligne seulement (total par objet sans limite, à la demande), rune refusée et gardée au-delà (13/12, `AbrakFm.refusExo`) ; prospection bloquée à 33 par objet, la rune n'est pas consommée (13/12, `JobAction.java`) |
| Archimonstres qui réapparaissent (1h30 à 9h selon le niveau) | ✅ 14/12 : 285 paires monstre -> archimonstre lues dans Abrak ; un groupe peut contenir l'archi s'il est disponible, réapparition 1h30 à 9h selon le niveau après sa mort (`AbrakArchi.java`, état en mémoire : tous disponibles au redémarrage) |
| Ouvrir jusqu'à 20 pierres d'âme à la fois | ❌ StarLoco n'a pas ce système d'ouverture dans l'arène |
| Agressions des métiers de récolte dès le niveau 20 (10 %) | ✅ 13/12 : protecteur de la ressource, grade selon le niveau du métier (`scripts/data/Skills.lua`, sans recompiler) |
| Échange des parchemins +101 contre des +2 au temple | petit : un PNJ en script Lua (sans compiler) |
| Trousseau remis à zéro le dimanche et le mercredi | ✅ 13/12 : rechargé le dimanche et le mercredi à minuit (avant : tous les 3 jours) (`AbrakTrousseau.java`) |

## 4. Impossible ou non repris ❌

| Fonction Abrak | Pourquoi |
|---|---|
| Mode héros en **une seule fenêtre** (touche W, coffre des héros, menu couronne) | En cours de recréation sans le client d'Abrak. Lot 1 fait : `.connecter Nom` connecte un héros sans fenêtre (son compte doit avoir déjà joué depuis ce PC), `.deconnecter Nom` ou `tous`. Il suit le maître et joue ses tours dans sa fenêtre. À faire : touche W, menu couronne |
| Potion d'autopilotage (trajet automatique sur la carte du monde) | ✅ 14/12 : potions 2 / 7 / 30 jours (43605, 19349, 43604) vendues 5 000 / 15 000 / 50 000 k par Nikos Metik (zaap d'Astrub) ; Maj + clic sur la carte du monde -> confirmation -> le perso enchaîne les cartes tout seul (plus court chemin sur les sorties des cartes, marche animée jusqu'à chaque sortie) ; s'arrête si tu bouges, combat, échange. `AbrakAutopilote.java`, `LangAutopilote.as`, `creations\systemes\autopilote\` |
| Sélection multiple Ctrl+Maj dans les échanges | Fait le 13/12 (à vérifier en jeu), voir `creations/objets/forgemagie/LISEZMOI.md` |
| Contenu exclusif : île de Sakaï, donjons Merkator / Hell Mina / Sakaï, panoplies Grésil, Frima, Abysse, Hell Mina | Nouvelles cartes, monstres et images créés par Abrak, absents du client |
| Dofus exclusifs : Abyssal, Féral, Sinople, Émergent, Vulkain, Dokille, Cacao | Ces objets n'existent pas dans ton client |
| Boune Originel, recycleur d'apparats, fragments de jetons, PNJ des jetons | Objets et systèmes propres à Abrak |
| Mode hardcore (mort définitive) | Le « mode héroïque » de StarLoco s'appliquerait à **tous** tes persos actuels, Perso2 compris : risque de tout perdre. Non activé |
| Abonnement, ogrines, boutique, Discord | Spécifique à un serveur en ligne |
| Sorts de classe rééquilibrés | ✅ 14/12 : 9 sorts comme Abrak (Glyphe d'Aveuglement, Corruption, Dévouement, Roue de la Fortune, Épée Divine, Flèche d'Immobilisation, Châtiment Vitalesque (relance), Mot de Reconstitution niv. 1, Mot de Silence) ; serveur + infobulles client (`creations\systemes\abrak-contenu\sorts_classe.py`, `lang_sorts.py`). Non repris : Pile ou Face (3e effet de cible inconnue), Roulette, et les écarts d'écriture sans effet (Double, Momification, Rekop, Coffre Animé) |

## Taux compte abonné (wiki.abrak.fr/divers/aides-astuces, 2026-12-07)
- XP personnage : x4 (1-59), x3 (60-119), x2 (120-189), x1 (190+) — identique abonné ou non. En place.
- XP métiers : x4,5 (abonné) — rate.job 9, divisé par 2 dans le code (récolte, craft, FM, potions).
- Drop : x3, sans palier de prospection, pas de bonus abonné — en place (table drops Abrak, rate.drop 1).
- Exo FM : PA/PM 2 % (abonné), PO 1 %.
- FM runes normales : vrais taux et pertes relevés sur Abrak (13 400 fusions), 14/12, `AbrakFm.chances` / `perteRune`. Un exo saute presque toujours si on remet une rune normale.
- Étoiles : +10 % drop/XP par étoile, une étoile par heure. En place.

## Forgemagie : commandes (2026-12-07)
- `.runes` : sort toutes les runes de la banque ; `.runes ranger` : les remet en banque.
- `.jets` : min / max / valeur actuelle de l'objet posé dans l'atelier de FM (+ exos/overs).
- `.rune <stat> [pa|ra]` : pose la rune (sac, sinon banque) et lance la fusion. Ex : `.rune vita ra`, `.rune pa`.
- Exo PA/PM 2 %, PO 1 % corrigé dans craftMaging1 (le vrai code FM ; l'ancien réglage visait craftMaging, non utilisé).

## Donjons : vérification des entrées / sorties (13/12/2026)
Outil : `python -I C:/DofusLocal/outils/cartes/verifier_donjons.py [ids de cartes]` (lecture seule). Sauvegardes : `sauvegardes\donjons-blop-otomai-20261213-151340\`.
- Arche d'Otomaï : le Capitaine Flams envoyait dans le donjon d'Incarnam (10360) -> salle 1 (11067). Sortie à pied ajoutée sur l'entrée 11066 (cases 312/313 -> 11065). Sortie 11069 sans clef : retour à l'entrée au lieu de bloquer.
- Donjon Blop : la clef menait à la 3e salle (11881) -> 1re salle (11879, case 381). Sortie à pied ajoutée sur l'entrée 11878 (case 409 -> Cania 4416).
- Fungus : le PNJ de sortie testait la carte 111942 (faute de frappe) -> 11942.
- Sorties ajoutées là où on restait bloqué : entrée rats du château d'Amakna 9638, entrée Sandy 10155, salle du boss Firefoux 8349, dernière salle des Forgerons 2163 (-> taverne de Bonta 6021).
- Groupes posés sur une case infranchissable déplacés : rats de Bonta salle 10200, Arakne 8718. Firefoux 8338 -> 8279 : arrivée corrigée (case 408).
- Arrivées après combat sur case infranchissable corrigées : Bworker 7525 -> 7526 (case 388), Koulosse 8965 -> 9717 (case 388).
- Pas de soleil visible sur ces nouvelles sorties (cartes d'origine non chiffrées : `poser_soleils.py` ne les gère pas).
- Erreurs restantes seulement dans des salles sautées par l'ordre Abrak (non utilisées).
- Kolizeum (12 PA/PM, 6 PO) : absent de StarLoco, non fait. Parchemins +101 : règle exacte inconnue, non fait.

## Monstres, objets et apparences d'Abrak (14/12/2026)

- Dossier : `C:\DofusLocal\creations\monstres\abrak-monstres\` (`generer.py`, `generer_objets.py`, `sprites.py`, `installer.py`). Rapports détaillés : `sortie\RAPPORT.md` (monstres) et `sortie\RAPPORT-objets.md` (objets).
- **Ajouté** : 483 monstres d'Abrak avec leurs vrais PV, PA, PM, résistances, initiative et sorts. 563 sorts repris d'Abrak, sans les effets que mon serveur ne connaît pas. 457 butins, 205 objets (équipements avec stats, ressources de butin, ingrédients), 5 panoplies (Boostache, Wa Wobot, Daïgoro, Kanigroula, Reine Nyée) et 42 recettes.
- **Apparences** : les sprites Abrak sont convertis en swf animés (même numéro que chez Abrak) et les icônes en vectoriel.
- **Estimé** (Abrak ne le donne pas) : force, sagesse, intelligence, chance, agilité, XP et kamas. Ce sont les médianes de mes monstres du même niveau.
- **Écarté** : monstres dont Abrak cache les PV, PA et PM (820), monstres déjà présents sous le même nom, zones exclues (Chocolatée/Pwak, Kanniboul, Kwakwa, Maison Fantôme), objets des systèmes propres à Abrak (apparat, cadeaux, Altérés, toniques, titres, suiveurs, boxes...).
- **Non fait** : placer ces monstres sur des cartes. C'est le chantier des zones Abrak. On peut les faire apparaître avec les commandes admin.
- **Annuler** : `sortie\annuler.sql` et `sortie\annuler-objets.sql`, ou le dump dans `sauvegardes\abrak-monstres-install-*`.

