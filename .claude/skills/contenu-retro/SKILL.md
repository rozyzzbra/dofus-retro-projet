---
name: contenu-retro
description: A lire avant de creer ou modifier du contenu sur le serveur Dofus Retro local (StarLoco C:\DofusLocal) et le client 1.50 (C:\RetroClient) - donjons, cartes/salles, monstres, sorts, PNJ, Frigost ou autre contenu Dofus 2 adapte. Donne les regles, les outils deja faits, les formats et les pieges, pour ne pas tout redecouvrir.
---

# Contenu Dofus Retro (StarLoco local + client 1.50)

Reponds en francais simple. L'utilisateur est impatient : regroupe le travail, un seul redemarrage par lot.

## Regles (obligatoires)
- Ne jamais afficher `C:\DofusLocal\secrets\`. Ne jamais taper de mot de passe.
- Ne pas lancer le serveur (.jar) ni le client : l'utilisateur redemarre lui-meme.
- `game.jar` : remplacer seulement si le port 5555 n'ecoute pas, apres copie dans `C:\DofusLocal\sauvegardes\`.
- Sauvegarder AVANT toute modif : DB (dump dans `sauvegardes\`), sources, cartes.
- `.java` : garder les fins de ligne d'origine (verifier CRLF/LF), pas de `sed -i`.
- Pas de mode.heroic, pas de `.ia`. Ne pas casser le client chiffre Abrak.
- Navigateur integre, pas Chrome. Commit seulement sur demande.
- Paquet ami `C:\DofusLocal\MajAmi150` : ne pas y ajouter de contenu sans demande explicite.
- Les vrais noms du jeu (Frigost, monstres, boss...) sont autorises.

## Reflexes (vitesse)
- Bug signale : `verifier_serveur.sh` + `perso.sh <nom>` + `retro.sh carteid <id>` AVANT de lire des fichiers. Si toujours flou : demander UNE question precise (ce que fait le perso) plutot que fouiller.
- Bug de carte : `verifier_carte.py <id>` d'abord ; ne decoder les cases (mapio) qu'ensuite.
- Toujours `--essai` puis vrai lancement ; enchainer sauvegarde+modif+verif dans un seul appel Bash.
- Serveur allume : preparer (game-X.jar, SQL pret) et demander l'arret UNE fois pour tout le lot.

## Economiser les tokens
- Utiliser les outils ci-dessous plutot que refaire les etapes a la main.
- Ne pas lister de gros dossiers (data/maps contient des milliers de fichiers) : `ls | grep`, `head`.
- Ne regarder une image que si necessaire ; les outils ecrivent un rapport texte.
- Les captures jointes ne sont pas toujours sur disque : `~/.claude/projects/C--RetroClient/<session>.jsonl` contient le base64.
- Taches longues (> 2 min) en arriere-plan.
- Ordre : donnees Dofus 3 (d3.py / d3_carte.py / d3_monstres.py) ; `faire_carte.py` (capture) seulement si la carte n'existe pas dans Dofus 3.
- Lancer `verifier_carte.py` apres CHAQUE installation de carte.
- Modele de donjon complet depuis Dofus 3 : `C:\DofusLocal\creations\donjons\frigost\royalmouth\generer.py` (ne pas le modifier : session Frigost).
- Sorts des monstres : on PEUT reprendre les sorts Dofus 3 (nom, element, PA, portee, degats x0,4, zone, retrait PA/PM, poussee, soin, vol de vie, invocation, etats simples...) mais SANS ajouter de gameplay propre a Dofus 3 : pas de tacle/fuite, erosion, bouclier en %, scripts/declencheurs, marques/glyphes speciaux, portails, boosts par tour ou effets que Retro n'a pas. Un effet sans equivalent Retro est retire ou remplace par un effet Retro simple (le signaler). Sinon reprendre un sort Retro existant proche.
- Relais des sessions filles : une ligne, pas un paragraphe.

## Outils prets
| Besoin | Outil |
|---|---|
| **D'ABORD** : chercher le contenu dans Dofus 3 (monstres, sorts, donjons, cartes, objets, textes FR) | `python -I C:/DofusLocal/outils/d3/d3.py cherche <nom>` puis `d3.py monstre|sort|donjon|objet|carte <id|nom>` (sortie courte ; `--json` pour le brut). Cache deja construit dans `outils\d3\cache\` (230 Mo, 15 688 cartes indexees). Reconstruire apres une maj du jeu : `d3cache.py --cartes` (~2 min, arriere-plan). UnityPy : `outils\d3\pylib`. Ne jamais lire les gros JSON du cache a la main. |
| Carte de combat Dofus 3 -> carte Retro (sans capture) | `python -I C:/DofusLocal/outils/cartes/d3_carte.py <id_d3> <id_retro> --x X --y Y [--sa 320] [--theme neige|tactique] [--nom "Salle 1"] [--installer frigost]` : lit la carte dans le jeu, ecrit Lua + swf, donne arrivee/groupe conseilles et la ligne o.m[...] du Lang client. Sans `--installer` n'installe rien. Teste : refait les 5 salles du Royalmouth a l'octet pres. Ids des salles d'un donjon : `d3.py donjon <nom>` (mapIds). |
| Monstres Dofus 3 -> lignes monstres.csv | `python -I C:/DofusLocal/outils/d3/d3_monstres.py 2850-2854 --boss 2854 --sortie monstres.csv` : PV x0,4, niveaux, PA/PM, res, stats, pas, xp. A valider/choisir : sprite (0), esquive, initiative, kamas, infos ; colonne sorts = ids Dofus 3 : les recreer en sorts Retro avec seulement des effets Retro (`d3.py sort <id>` montre les effets ; voir la regle Sorts plus haut). |
| INSTALLER une creation (SQL + Lua + Java + client) en une commande | `python -I C:/DofusLocal/outils/installer.py <dossier> [--essai] [--java F.java ...] [--sans-client]` : relance generer.py, n'installe que ce qui a change, sauvegarde dans `sauvegardes\installs\<date>-<nom>\` (dump DB inclus), applique SQL via `secrets\client-starloco.cnf` (jamais de mot de passe ; demarre la base si eteinte), copie .lua, compile .java dans game.jar si 5555 libre, LangPerso.as + package client, puis dit quoi redemarrer. Toujours lancer `--essai` d'abord. Client > 2 min : en arriere-plan. |
| Refaire une salle depuis une capture en MODE TACTIQUE | `python -I C:/DofusLocal/outils/cartes/faire_carte.py <capture> <id_carte> [--essai] [--corr "B@3,27 R@13,37 o@x,y #@x,y"] [--grille px,py,ox,oy] [--fenetre dI,dJ]` -> rapport + apercus dans `C:\DofusLocal\creations\monde\cartes\<id>\`, verifie pente/departs/chemins, sauvegarde dans `sauvegardes\cartes\<id>\`, installe serveur + client. Calage auto ~2 min. |
| VERIFIER des cartes / un donjon installes (sans rien modifier) - a lancer apres chaque installation | `python -I C:/DofusLocal/outils/cartes/verifier_carte.py 16000-16002 --donjon C:/DofusLocal/serveur/game/scripts/data/SerreRoyalmouth.lua` : Lua/swf (dist = overlay, meme data), pente, sols/objets existants, cases de depart, sorties, groupes, winDest, entree, PNJ, Data.lua. Code 1 si erreur. |
| Icones d'objets HD (vectorielles, style Retro) | `python -I C:/DofusLocal/outils/icones/icone_hd.py [--essai]` : convertit les icones bitmap 54x54 ajoutees (pixelisees), sauvegarde, installe sortie + overlay-local + dist, planche `avant-apres.png`. Une image : `icone_hd.py image.png icone.swf`. Nouveau generateur : `sys.path.insert(0,'C:/DofusLocal/outils/icones'); from icone_hd import icone_swf`, jamais un bitmap 54x54. |
| Lire/ecrire des cartes en Python | `C:/DofusLocal/outils/cartes/mapio.py` (lire_lua, dechiffrer, chiffrer, info, coder, num, xy, coder_pos...) |
| Generer un donjon (SQL + Lua + textes client) | modele `C:\DofusLocal\creations\donjons\punk\donjon\generer.py` : monstres dans `monstres.csv` (une ligne/monstre, `;`, listes `/`), sorts S()/R()/D() et salles SALLES dans le code. `python -I generer.py` ecrit casse.sql, CasseEngloutie.lua, LangPerso.as. |
| Sprite de monstre depuis une image (detourage, rig anime, swf, taille, filtre Retro, mise en jeu) | LIRE `sprites.md` (meme dossier que ce skill). `C:\DofusLocal\creations\donjons\punk\swf\fabrique.py` -> `clips\sprites\<gfx>.swf` |
| Decompiler / apercu swf | `/c/DofusLocal/outils/jdk/bin/java.exe -jar C:/DofusLocal/outils/ffdec/ffdec.jar` |
| SQL | `bash C:/DofusLocal/outils/base/q.sh "SELECT ..."` (base starloco_game ; prefixer `starloco_login.` pour l'autre base) ; `qf.sh fichier.sql` ; `dump.sh sortie.sql` (sauvegarde complete). Ne pas afficher leur contenu (lisent le mot de passe). Dump d'une table : `outils\mariadb\bin\mariadb-dump.exe --defaults-extra-file=C:/DofusLocal/secrets/client-starloco.cnf <base> <table>` |
| Chercher dans le jeu Retro LOCAL (avant tout SQL a la main) | `bash C:/DofusLocal/outils/retro.sh cherche <nom>` / `objet|monstre|sort <id>` (monstre = grades, sorts, drops) / `carte <x> <y>` / `carteid <id>` (fichier + sorties) / `pnj <idcarte>`. |
| Modifier le serveur Java | `bash C:/DofusLocal/outils/java.sh src/org/.../X.java ...` : sauvegarde, compile (JDK `outils\jdk\bin`, pas dans le PATH), installe dans game.jar seulement si 5555 libre. |
| Etat / depannage d'un perso | `bash C:/DofusLocal/outils/perso.sh <nom> [astrub|repare]` (repare = energie 10000 + fin du fantome gfx 8004 -> classe*10+sexe). Modifs serveur arrete. |
| Apres un demarrage serveur | `bash C:/DofusLocal/outils/verifier_serveur.sh` : etat + vraies erreurs groupees (ne pas lire game.log entier). |
| Soleils de changement de carte | `python -I C:/DofusLocal/outils/cartes/poser_soleils.py [--essai] <dossier|lua>` : objet 1030 sur une case visible (2 rangees du bord), hors cases d'arrivee, ajoute le moveEndTeleport, serveur + 2 swf client. Relancer apres une regeneration des cartes Frigost. |
| Base eteinte (ERROR 2002) | `powershell -File C:/DofusLocal/outils/base/demarrer_base.ps1` (demarre seulement MariaDB, pas le jeu). `Arreter-StarLoco.bat` eteint aussi la base. ATTENTION : une base lancee depuis le shell de Claude peut mourir quand Claude s'arrete (tables marquees crashed, serveur de jeu qui tombe). Apres usage, l'arreter (`mariadb-admin --defaults-extra-file=... shutdown`) avant que l'utilisateur lance `Lancer-StarLoco.bat`. Tables crashed : `mariadb-check --auto-repair --databases starloco_login starloco_game` apres un dump. |

## Cartes
- Serveur : `C:\DofusLocal\serveur\game\scripts\data\maps\**\<id>_*.lua` : `MapDef(id,"date","cle hex","data hex chiffree",15,17,x,y,sousZone)` + `map.positions = "equipe0|equipe1"` (2 car. base64 par case) + `map.capabilities`.
- Client : `data/maps/<id>_<date>X.swf` (meme data chiffree). Installer dans `C:\RetroClient\overlay-local\resources\app\retroclient\data\maps\` ET `C:\RetroClient\dist\windows\resources\app\retroclient\data\maps\`.
- Grille 15x17 = 479 cases ; (I,J) avec I+J pair, I 0..28, J 0..32 ; case = 10 car. base64 (`ank/battlefield/utils/Compressor.as` compressCell).
- Marchable : active + mov>0 (4). Bloc : active, mov 0, ligne de vue false. Inactif = hors carte.
- PIEGE : pente (groundSlope) = 1 sur chaque case active, sinon le sol (et la dalle tactique 100011/100013) est invisible.
- Mode tactique force sans decor : ajouter `m<id>:true` dans `CARTES_TACTIQUES` de `C:\RetroClient\src\classes\ank\battlefield\Battlefield.as`, puis recompiler.
- Rangees du bord (J<3, J>29, I<2, I>26) : a moitie hors ecran, NON cliquables. Ne rien y poser de cliquable.
- Ne jamais poser un declencheur sur/pres d'une case d'arrivee (sinon on repart aussitot).
- Soleil Retro = objet calque 2 n°1030 (4088 variante).
- Equipe 0 (premiere moitie de positions) = joueurs (rouge), equipe 1 = monstres (bleu).

## Sorts (table spells, colonne niveau)
`effets,crit,PA,POmin,POmax,tauxCrit,tauxEchec,ligne,LdV,caseLibre,POmodif,0,maxParTour,maxParCible,relance,zones,-1,...`
- Effet : `id;p1;p2;p3;tours;chance[;de]`. Cibles (effectTarget) `t1;t2:crit...` bits : 1 sauf allies, 2 sauf soi, 4 sauf ennemis, 8 invocs seulement, 16 sauf invocs, 32 lanceur seul, 64 allies sauf lanceur.
- Zones : forme + taille (alphabet base64). C cercle, X croix, L ligne, T, O anneau, P point.
- Ids utiles : 5 pousse, 6 attire, 8 echange, 85-89 % vie du lanceur, 91-95 vol de vie, 96-100 degats, 116 -PO, 127 -PM, 169 -PM non esquivable, 128 +PM, 141 tue, 153 -vita, 181 invocation, 210-214 %res, 265 reduction, 293 boost sort (`293;sort;-1;ajout;tours;0`), 401 glyphe (`401;sort;niv;0;duree;0`), 672 Punition, 776 %vita, 780 resurrection, 788 Chatiment, 950 etat (`950;-1;-1;etat;tours;0`).
- Glyphe en croix : effet 401 avec zone `X?` = un glyphe d'une case sur chaque case de la croix (`applyEffect_401` de `SpellEffect.java`, fichier en LF). Exemple : Glycol Roule 3605, zone `Xg`.
- Ajoutes au serveur : 275-279 = % de la vie MANQUANTE du lanceur (eau/terre/air/feu/neutre) dans `SpellEffect.java`.
- Etats : 6 Enracine (indeplacable), 7 Pesanteur (bloque teleportations/echanges).
- IA : types 0 attaque, 1 buff allie, 2 buff ennemi, 3 soin, 4 TP, 5 piege ; attirance lancee seulement si cible en ligne et inaccessible ; sort PO 0 d'attaque seulement au contact.
- Degats : `jet*(100+stat+perdom)/100 + dom`. Mise a l'echelle Dofus 2 -> Retro : ~x0.4 (perso 200 : ~2 000 PV Retro contre ~5 000).

## Compiler / installer
- Client : `cd C:/RetroClient && node tools/package.mjs` -> `dist\windows` (overlay-local copie par-dessus). Ne jamais lancer l'exe via le launcher Ankama.
- Serveur Java : `javac -nowarn -encoding UTF-8 -cp "game.jar;libs/*" -d travail/build-X Fichier.java`, `cp game.jar game-X.jar`, `jar uf game-X.jar -C build-X .` puis installer seulement si 5555 libre.
- Apres un lot : dire a l'utilisateur quoi redemarrer (serveur pour Lua/SQL/jar, client pour cartes/sprites/loader).

## Depannage
- Ecran de jeu noir apres connexion (chat seul visible, deconnexion apres quelques s) = la carte du perso ne se charge pas. Position : `SELECT name,map,cell FROM starloco_login.world_players WHERE name='X'`. Debloquer : serveur ARRETE (sinon il ecrase), dump de world_players, `UPDATE ... SET map=7411, cell=311` (Astrub), relancer. Puis reparer la carte (souvent une carte Frigost 16xxx refaite par une autre session).
- Plus aucun objet interactif utilisable (on marche mais pas de GA500) et/ou icones de carte absentes, meme avec un ancien loader = cache lang du client vide. Fichiers `ANKXTRASO_0_IO` / `_HI` de ~147 octets dans `%APPDATA%\Dofus Retro\Pepper Data\Shockwave Flash\WritableRoot\#SharedObjects\*\localhost\##*\`. Reparer client ferme : sauvegarder ce dossier, supprimer ces .sol vides + `ANKXTRASO_0` sans suffixe (liste VERSIONS des xtra ; celui qui contient le chemin `dist/windows`), relancer : le client recharge les lang. Supprimer `ANKLANGSO_0` NE suffit PAS. Cas du 14/12 (vides a 20h09).
- Persos : table `starloco_login.world_players` (pas starloco_game). Logs : `C:\DofusLocal\logs\` (game.log, login.log, lang.log) ; filtrer les lignes `Session ... created/opened/closed`.
- Client lance par `Launcher-150.bat` = `C:\RetroClient\dist\windows\Dofus Retro.exe`.
- Plusieurs sessions Claude travaillent en parallele (Frigost, donjons...) : notes dans `C:\Users\utilisateur\AppData\Local\Claude-Data\claude_pzs8sxrjxfjjc\side-session-notes\` ; verifier qui a modifie quoi avant d'accuser son propre travail.

## Deja fait (ne pas refaire)
- Energie : plus de perte a la mort (`Formulas.getLoosEnergy` renvoie 0, 2026-12-11).
- Soleils poses sur les 11 cartes Frigost avec sorties (2026-12-11).
- Donjon "La Casse Engloutie" : voir `C:\DofusLocal\session-donjon-personnalise.md` (session dediee "Donjon personnalise").
