# Guide pour Claude : projet Dofus Retro « façon Abrak » (StarLoco + client 1.50)

Ce dépôt est la copie complète d'un projet de serveur Dofus Retro **solo / entre amis** : un serveur StarLoco modifié,
un client 1.50 recompilé, du contenu (donjons, monstres, cartes, PNJ) et les outils qui l'ont fabriqué.
L'utilisateur qui t'a confié ce dépôt veut **piocher** dedans : une fonction, un donjon, un outil.
Lis ce fichier, puis seulement le dossier utile. Réponds en français.

**Ne copie jamais tout à l'aveugle** dans son installation : identifie les fichiers de la fonction voulue,
compare avec les siens (diff), sauvegarde avant (son `game.jar`, ses sources, sa base), puis intègre.

## Carte du dépôt

| Dossier | Contenu |
|---|---|
| `serveur/game/` | Serveur de jeu StarLoco modifié (port 5555) : `src/` Java, `scripts/` Lua (PNJ, cartes, donjons), `game.jar` compilé, `libs/`, `abrak-*.txt` (données lues au démarrage, vides pour l'état des joueurs), `game.config.properties` (mots de passe remplacés par `CHANGER_MOI`) |
| `serveur/login/` | Serveur de connexion (port 450), `login.jar`, config |
| `client/` | Client 1.50 : fork de [retro-client](https://github.com/emkagari/retro-client) (sources AS2 `src/`, outils `tools/`), `overlay-local/` = fichiers ajoutés au client (cartes .swf, sprites, musiques) |
| `base/` | Export de la base MariaDB **sans comptes ni persos** (voir plus bas) |
| `frigost/` | **Tout Frigost, à part** : voir [frigost/LISEZMOI.md](frigost/LISEZMOI.md) |
| `creations/donjons/` | Un dossier par donjon (générateur Python → `sortie/` SQL + Lua + cartes) : `sakai`, `sakai-abrak` (Mine de Sakaï), `merkator` / `mercator` (Aquadôme de Merkator), `hell-mina`, `pandocre`, `cochon-tot` (Minotot + Dragon Cochon), `punk`, `valgivre`, `donjons-abrak` (générateur global : salles et butin d'Abrak pour tous les donjons classiques) |
| `creations/monde/` | Cartes : `cartes/` (salles par id), `cartes-abrak/`, `carte_monde/`, `sakai-ile/`, `decor-abrak/` |
| `creations/monstres/` | `abrak-monstres/` (stats et sprites des monstres d'Abrak), IA de Tynril |
| `creations/objets/` | `forgemagie/` (fenêtre FM, runes), `cartes-paquets/` (cartes Lainu, recycleur), `abrak-inventaire/` |
| `creations/systemes/` | Mécaniques : `autopilote/`, `abrak-mecaniques/`, `abrak-contenu/` (archimonstres), `corrections-abrak/`, `corrections-cibles-cc/`, `officiel-150/` |
| `creations/extraction/` | Extraction depuis Abrak : `abrak-skins/` (skins → PNG, PNJ Kosme Tik), `sprites-abrak/`, `encyclopedie/` |
| `outils/` | `installer.py` (déploiement), `java.sh` (compile .java → game.jar), `abrak/` (lecture du client Abrak, extraction de persos : scripts seuls, données retirées), `cartes/`, `donjons/`, `d3/` (lecture des données Dofus 3), `base/` (requêtes SQL), `icones/` |
| `scripts/` | PowerShell / Python appelés par les lanceurs : launcher 1.50 (`launcher150.py`, port 8084), connexion auto, inscription |
| `lanceurs/` | Les `.bat` (lancer / arrêter le serveur, launcher, fenêtre FM…) |
| `web/` | Fichiers servis au client : `lang/` (1.39), `v150/lang/` (1.50), `heros.html`, `fm.html`, `launcher150.html` (sans onglet Forgemagie) |
| `site/` | Petit site local (commandes, etc.) |
| `docs/` | Notes et décisions (`docs/notes/INDEX.md` d'abord), `LISEZMOI.md`, `COMMANDES-CONSOLE.md`, `ABRAK-FONCTIONS.md` (liste de tout ce qui est repris d'Abrak), audits, `CLAUDE-projet-original.md` (le guide du projet d'origine) |
| `.claude/skills/contenu-retro/` | Skill Claude : règles, formats et pièges pour créer du contenu (donjons, monstres, sorts, PNJ). **À lire avant de créer ou modifier du contenu.** |

## Chemins écrits en dur

Les scripts et les notes parlent des chemins de la machine d'origine. Correspondance :

| Chemin d'origine | Dans ce dépôt |
|---|---|
| `C:\DofusLocal\serveur\game\...` | `serveur/game/...` (sauf Frigost : `frigost/serveur/...`) |
| `C:\DofusLocal\creations\donjons\frigost\...` | `frigost/creations/...` |
| `C:\DofusLocal\creations\...`, `outils\`, `scripts\`, `web\`, `docs\` | même nom à la racine |
| `C:\DofusLocal\*.bat` | `lanceurs/` |
| `C:\RetroClient\...` | `client/...` (Frigost : `frigost/client/...`) |
| `C:\DofusLocal\outils\jdk`, `outils\mariadb`, `outils\ffdec` | **absents** : JDK 25 (Temurin), MariaDB, FFDec à installer soi-même |
| `C:\DofusLocal\secrets\` | **absent** : mots de passe de la base, à recréer |
| `C:\Users\utilisateur\...` | dossier utilisateur de la machine d'origine (anonymisé) |

Avant de lancer un script, adapte ses constantes de chemin (souvent `R = 'C:/DofusLocal'` en tête de fichier).

## Fonctions principales et où les trouver

| Fonction | Fichiers |
|---|---|
| **Mode héros** (fenêtre « Mes héros », couronne, touche W, héros sans fenêtre, coffre partagé touche X, options drops/kamas/XP) | `serveur/game/src/org/starloco/locos/command/AbrakHeros.java`, `AbrakSansFenetre.java`, `AbrakCoffreHeros.java`, `AbrakFmHttp.java` (API HTTP port 8082) ; client `client/src/classes/dofus/HerosWindow.as` ; `web/heros.html` |
| Forgemagie (fenêtre, exo, limites) | `AbrakFm.java`, `AbrakFmHttp.java`, `job/JobAction.java` ; client `FmPanel.as`, `FmBanque.as` ; `creations/objets/forgemagie/` |
| Autopilote | `AbrakAutopilote.java`, client `LangAutopilote.as` + `MapExplorer.as`, `creations/systemes/autopilote/` |
| Archimonstres | `AbrakArchi.java`, `creations/systemes/abrak-contenu/` |
| Apparat, restat, raccourcis, couleurs, classeur, paquets, trousseau | `command/Abrak*.java` (un fichier par fonction, commentaire en tête) |
| Launcher 1.50 multi-comptes | `scripts/launcher150.py`, `web/launcher150.html`, client `AutoConnect.as` |
| Donjons | `creations/donjons/<nom>/`, Lua dans `serveur/game/scripts/data/`, textes client `client/src/classes/dofus/Lang<Nom>.as` |
| Drops et salles d'Abrak | `creations/donjons/donjons-abrak/` (génère `AbrakDonjons.lua`, ne pas éditer ce Lua à la main) |

Liste complète et état de chaque fonction : `docs/ABRAK-FONCTIONS.md`. Commandes joueur/admin : `docs/COMMANDES-CONSOLE.md`.

## Base de données (`base/`)

| Fichier | Contenu |
|---|---|
| `starloco_game.sql` | Tout le contenu du jeu (monstres, sorts, objets, drops, cartes, PNJ, quêtes, Frigost compris) |
| `starloco_game-maisons-enclos-coffres.sql` | Maisons, enclos, coffres, **sans propriétaires ni contenu** |
| `starloco_game-tables-joueurs-vides.sql` | Tables d'état des joueurs (banques, HDV, cadeaux…), structure seule |
| `starloco_login.sql` | Contenu du serveur de connexion (zones, maisons de base, serveurs, boutique) |
| `starloco_login-tables-joueurs-vides.sql` | Comptes, persos, objets des persos : structure seule |

Importer dans MariaDB : bases `starloco_game` et `starloco_login`, tous les fichiers de chaque base.
Certains textes anciens de StarLoco ont des `?` à la place des accents : c'est déjà le cas dans la base d'origine.

## Compiler
- Serveur : JDK 25 (bytecode Java 21). `outils/compile-check.sh` compile tout pour verifier (pilote MariaDB via le cache Gradle). `outils/java.sh` montre la méthode (javac avec `game.jar;libs/*` dans le classpath, puis `jar uf`), à adapter aux chemins. Ou Gradle (`serveur/game/build.gradle`).
- Client : suivre `client/README.md` (Docker, ou Node + Java + FFDec) : `tools/build.mjs` puis `tools/package.mjs`. Les fichiers de `frigost/client/` doivent être remis à leur place avant (au moins les `Lang*.as`).
- Le `game.jar` fourni est celui qui tournait, Frigost compris.

## Règles du projet d'origine (utiles si tu continues le contenu)
- **Abrak = référence** pour les valeurs (stats par grade, salles, drops) ; sinon Dofus Retro 1.50 officiel ; Dofus 3 seulement quand rien d'autre n'existe. Voir `docs/notes/`.
- Toujours sauvegarder avant de toucher `game.jar` ou la base.
- Après un ajout de contenu, relancer l'encyclopédie (`creations/extraction/encyclopedie/generer.py`).

## Ce qui n'est pas dans le dépôt
Comptes, persos, mots de passe et clés (remplacés par `CHANGER_MOI`), captures réseau, sauvegardes, journaux, l'ancien client 1.39,
les copies pour amis, le dossier `travail/` (analyses en cours), les programmes tiers (JDK, MariaDB, FFDec, bibliothèques Python de `outils/d3/pylib` : `pip install UnityPy` etc.),
le cache `outils/d3/cache` (retéléchargé par les scripts d3). Les noms de persos dans les notes ont été remplacés (`Perso1`, `Heros1`…).
