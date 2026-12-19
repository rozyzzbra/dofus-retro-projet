# Commandes de console — serveur StarLoco local (Dofus Rétro)

Ce guide liste les commandes admin (console en jeu) et les commandes joueur qui commencent par un point (`.`).
Il a été écrit en lisant le code source. Quand une commande n'est pas claire ou ne semble pas branchée dans le code, elle est marquée **à vérifier**.

## Avant de commencer

> **Rappel important :** la console admin ne s'ouvre en jeu que si ton personnage a le groupe admin.
> Dans la base, la table `world_players` doit avoir `groupe = 1` pour ton perso (Fondateur, toutes les commandes).
> Exemple de vérification : `world_players.groupe = 1` sur la ligne de Perso2.

Autres points à savoir :

- Les paramètres sont séparés par un **espace**. Ils sont donnés **dans l'ordre**, sauf indication contraire.
- Quand un paramètre `[Pseudo]` est **optionnel**, la commande agit sur **toi** si tu ne le mets pas.
- Les exemples sont écrits sans préfixe. Si ta console demande un préfixe (`/` ou `!`), ajoute-le. **À vérifier en jeu.**
- Les ID d'objets, de sorts, de maps, etc. sont à remplacer par les vrais ID. Les exemples utilisent des valeurs fictives quand il le faut.
- Le groupe admin est défini dans `scripts/data/AdminGroups.lua`. Le groupe 1 (Fondateur) a toutes les commandes.

---

## 1. Commandes admin

### 1.1 Téléportation

| Commande | Syntaxe | Ce qu'elle fait | Exemple |
|---|---|---|---|
| `TP` | `TP [mapId] [cellId] [Pseudo]` | Te téléporte sur la map et la cellule données. Avec un pseudo, téléporte ce joueur (refusé s'il est en combat). | `TP 7411 311` ou `TP 7411 311 Bob` |
| `GON` / `JOIN` / `GONAME` | `GON [Pseudo] [Pseudo2]` | Te téléporte sur le joueur `Pseudo`. Avec `Pseudo2`, téléporte `Pseudo2` sur `Pseudo`. | `GON Bob` |
| `NGO` / `NAMEGO` | `NGO [Pseudo] [Pseudo2]` | Amène le joueur `Pseudo` à toi (ou à `Pseudo2` si précisé). Le joueur doit être en ligne. | `NGO Bob` |
| `DEBUG` | `DEBUG [Pseudo]` | Envoie le joueur à son point de sauvegarde. Sans pseudo, ne fait rien. | `DEBUG Bob` |
| `INCARNAM` | `INCARNAM` | Te téléporte à Incarnam (map 10292, cellule 284). | `INCARNAM` |
| `ASTRUB` | `ASTRUB` | Te téléporte à Astrub (map 7411, cellule 311). | `ASTRUB` |
| `STRIGGER` | `STRIGGER` | Mémorise la map et la cellule où tu te trouves (pour `MPTOTP` / `RETURNTP`). | `STRIGGER` |
| `MPTOTP` | `MPTOTP` | Active ou désactive le mode : les joueurs qui t'envoient un MP sont téléportés à toi. Refaire la commande pour désactiver. | `MPTOTP` |
| `RETURNTP` | `RETURNTP` | Renvoie tous les joueurs à leur ancienne position (celle de `MPTOTP`). | `RETURNTP` |
| `JAIL` | `JAIL [Pseudo]` | Met le joueur en prison (map 666, une cellule au hasard parmi 4). Refusé si le joueur a un groupe admin. | `JAIL Bob` |
| `UNJAIL` | `UNJAIL [Pseudo]` | Sort le joueur de prison : il est renvoyé à son point de sauvegarde. | `UNJAIL Bob` |
| `FREEZE` | `FREEZE [Pseudo]` | Bloque ou débloque le déplacement du joueur (bascule). | `FREEZE Bob` |
| `WALKFAST` | `WALKFAST` | Active ou désactive le déplacement instantané pour toi. | `WALKFAST` |
| `MAPINFO` | `MAPINFO` | Affiche les PNJ de la map (id, template, cellule) et les groupes de monstres. | `MAPINFO` |
| `LISTMAP` | `LISTMAP` | Affiche les ID des maps qui ont les mêmes coordonnées x/y que la tienne. | `LISTMAP` |
| `GETAREA` | `GETAREA` | Affiche les ID de la sous-zone, de la zone et de la super-zone de la map actuelle. | `GETAREA` |
| `UTILITY LISTMAP` | `UTILITY LISTMAP area` ou `UTILITY LISTMAP subarea` | Liste les maps de la zone ou de la sous-zone actuelle. | `UTILITY LISTMAP area` |
| `ADDNPC` | `ADDNPC [npcId]` | Ajoute un PNJ sur ta cellule et le garde après un redémarrage (fichier `serveur/game/abrak-pnj.txt`). | `ADDNPC 1234` |
| `DELNPC` | `DELNPC [npcGUID]` | Supprime le PNJ de la map (ID GUID visible dans `MAPINFO`). | `DELNPC 5` |

### 1.2 Objets, exo, kamas, points

| Commande | Syntaxe | Ce qu'elle fait | Exemple |
|---|---|---|---|
| `ITEM` / `!getitem` / `getitem` | `ITEM [templateId] [qté] [MAX]` | Crée un objet dans **ton** inventaire. `MAX` donne des stats maximales. | `ITEM 1234 1 MAX` |
| `ITEM` (pour un autre joueur) | `ITEM [templateId] [qté] [jet] [Pseudo]` | Crée l'objet et l'attache au joueur `Pseudo`. **Il faut 5 mots** : le 3e est le jet (mis à `X` ou `MAX`, à vérifier), le 4e est le pseudo. Le code ne lit `MAX` que sur 4 mots. **À vérifier.** | `ITEM 1234 1 X Bob` |
| `ITEMSET` | `ITEMSET [panoplieId] [MAX]` | Ajoute toute la panoplie dans ton inventaire. `MAX` donne les stats maximales. | `ITEMSET 12 MAX` |
| `ITEMTYPE` | `ITEMTYPE [typeId]` | Affiche la liste des ID d'objets de ce type (niveau 2 à 50). Le texte de l'aide dit qu'il les ajoute, mais le code ne fait que les lister. **À vérifier.** | `ITEMTYPE 1` |
| `LISTTYPE` | `LISTTYPE [typeId]` | Affiche la liste des ID de templates d'un type d'objet. | `LISTTYPE 10` |
| `SETSTATS` | `SETSTATS [guidItem] [stats]` | Remplace les stats brutes d'un objet (GUID visible dans `SHOWITEM`). `-1` efface toutes les stats. Le format des stats est celui du jeu. **À vérifier avec un exemple connu.** | `SETSTATS 12345 -1` |
| `ITEMQUEST` | `ITEMQUEST [idQuête]` | **Désactivée dans le code** (commentée). | — |
| `KAMAS` | `KAMAS [qté] [Pseudo]` | Ajoute des kamas (négatif pour en retirer). Plafond : 1 000 000 000. | `KAMAS 1000000 Bob` |
| `POINTS` | `POINTS [qté] [Pseudo]` | Donne des points boutique au compte du joueur. | `POINTS 50 Bob` |
| `HONOR` | `HONOR [qté] [Pseudo]` | Ajoute des points d'honneur (refusé si le joueur est neutre). | `HONOR 500 Bob` |
| `ADDHONOR` | `ADDHONOR [qté] [Pseudo]` | Ajoute de l'honneur **uniquement** à un mercenaire. | `ADDHONOR 500 Bob` |
| `GIFTS` | `GIFTS [Pseudo] [templateId] [qté] [jp]` | Envoie un cadeau à un joueur (`jp` = 1 pour un jet, 0 sinon). | `GIFTS Bob 1234 1 0` |
| `ALLGIFTS` | `ALLGIFTS [templateId] [qté] [jp]` | Envoie un cadeau à **tous les comptes**. Attention, action massive. | `ALLGIFTS 1234 1 0` |
| `DELINVENTORY` | `DELINVENTORY [Pseudo]` | Supprime **tous** les objets de l'inventaire du joueur. Irréversible. | `DELINVENTORY Bob` |
| `SHOWITEM` | `SHOWITEM [Pseudo]` | Affiche l'inventaire du joueur (GUID, nom, quantité) et ses kamas. | `SHOWITEM Bob` |
| `SHOWBANK` | `SHOWBANK [Pseudo]` | Affiche la banque du compte du joueur et les kamas en banque. | `SHOWBANK Bob` |
| `SHOWSTORE` | `SHOWSTORE [Pseudo]` | Affiche les objets en vente du joueur (mode marchand). | `SHOWSTORE Bob` |
| `SHOWMOUNT` | `SHOWMOUNT [Pseudo]` | Affiche les objets de la monture du joueur. | `SHOWMOUNT Bob` |
| `SHOWPOINTS` | `SHOWPOINTS [Pseudo]` | Affiche les points boutique du joueur. | `SHOWPOINTS Bob` |
| `ERASEMAP` | `ERASEMAP` | Supprime tous les objets au sol de la map actuelle. | `ERASEMAP` |
| `ERASEALLMAP` | `ERASEALLMAP` | Supprime tous les objets au sol de **toutes** les maps. | `ERASEALLMAP` |
| `CONVERT` | `CONVERT [valeur]` | Convertit un nombre décimal en hexadécimal, ou un hexadécimal en décimal si la conversion en décimal échoue. | `CONVERT 255` |

### 1.3 Personnage et stats

| Commande | Syntaxe | Ce qu'elle fait | Exemple |
|---|---|---|---|
| `LEVEL` | `LEVEL [niveau] [Pseudo]` | Monte le niveau du joueur jusqu'au niveau donné. Ne fait jamais descendre le niveau. Plafond : niveau max de la table d'XP. | `LEVEL 200 Bob` |
| `CAPITAL` | `CAPITAL [qté] [Pseudo]` | Ajoute des points de capital. | `CAPITAL 100 Bob` |
| `SPELLPOINT` | `SPELLPOINT [qté] [Pseudo]` | Ajoute des points de sorts. | `SPELLPOINT 10 Bob` |
| `LIFE` | `LIFE [pourcentage] [Pseudo]` | Fixe la vie en pourcentage du maximum (0 à 100). | `LIFE 100 Bob` |
| `ENERGIE` | `ENERGIE [nombre] [Pseudo]` | Ajoute ou retire de l'énergie (négatif pour retirer). **Le pseudo est obligatoire** dans le code. Plafond : 10 000. | `ENERGIE 1000 Bob` |
| `RES` | `RES [Pseudo]` | Ressuscite le joueur (fantôme ou mort). Refusé s'il est en combat. | `RES Bob` |
| `ALIGN` | `ALIGN [0 à 3] [Pseudo]` | Change l'alignement : 0 = neutre, 1 = bontarien, 2 = brakmarien, 3 = mercenaire. | `ALIGN 3 Bob` |
| `SIZE` | `SIZE [taille] [Pseudo]` | Change la taille du personnage à l'écran. | `SIZE 150 Bob` |
| `MORPH` | `MORPH [morphId] [Pseudo]` | Transforme le joueur en un autre aspect. `-1` remet l'apparence d'origine. | `MORPH 1000 Bob` |
| `DEMORPHALL` | `DEMORPHALL` | Remet l'apparence d'origine à tous les joueurs connectés. | `DEMORPHALL` |
| `FULLMORPH` | `FULLMORPH [morphId]` | Te transforme entièrement (toi seulement). | `FULLMORPH 1000` |
| `UNFULLMORPH` | `UNFULLMORPH [Pseudo]` | Remet l'apparence d'origine après un `FULLMORPH`. Sans pseudo, agit sur toi. | `UNFULLMORPH` |
| `TITRE` | `TITRE [idTitre] [Pseudo]` | Change le titre du joueur. | `TITRE 3 Bob` |
| `RENAMEPERSO` | `RENAMEPERSO [Pseudo] [NouveauPseudo]` | Renomme le personnage. Refusé si le nom existe déjà. | `RENAMEPERSO Bob Robert` |
| `RENAMEGUILDE` | `RENAMEGUILDE [ancienNom] [nouveauNom]` | Renomme une guilde. | `RENAMEGUILDE Guilde1 NouvelleGuilde` |
| `CREATEGUILD` | `CREATEGUILD [Pseudo]` | Ouvre au joueur (connecté, sans guilde) le panneau de création de guilde. | `CREATEGUILD Bob` |
| `EMOTE` | `EMOTE [idEmote] [Pseudo]` | Donne une émote. **Bug à vérifier :** le code l'ajoute à **ton** perso, pas à `Pseudo`. | `EMOTE 5 Bob` |
| `PETSRES` | `PETSRES [idItem]` | Ressuscite le familier lié à l'objet (défaut : 1). | `PETSRES 12345` |
| `RESET` | `RESET [Pseudo]` | Réinitialise les statistiques (restat) du joueur. Sans pseudo, agit sur toi. | `RESET Bob` |
| `RESETALL` | `RESETALL` | Réinitialise les stats de **tous** les joueurs en ligne. Action massive. | `RESETALL` |
| `ONLINE` | `ONLINE [Pseudo]` | Déconnecte le joueur, le décharge puis le recharge depuis la base. Sert à débloquer un perso bugué. | `ONLINE Bob` |
| `SETGROUPE` | `SETGROUPE [groupeId] [Pseudo]` | Donne un groupe admin à un joueur. `-1` retire le groupe. Sans groupe valide, la liste des groupes s'affiche. | `SETGROUPE 6 Bob` |
| `SHOWRIGHTGROUPE` | `SHOWRIGHTGROUPE [groupeId] [filtre]` | Liste les commandes d'un groupe, avec un filtre optionnel. | `SHOWRIGHTGROUPE 6 KICK` |
| `INV` | `INV` | Te rend invisible, ou visible si tu l'es déjà. | `INV` |
| `WHOIS` | `WHOIS [Pseudo]` | Liste tous les comptes et personnages qui partagent la même IP que le joueur. | `WHOIS Bob` |

### 1.4 Métiers

| Commande | Syntaxe | Ce qu'elle fait | Exemple |
|---|---|---|---|
| `LJOB` | `LJOB [jobId] [Pseudo]` | Fait apprendre un métier au joueur. | `LJOB 11 Bob` |
| `XPJOB` | `XPJOB [jobId] [xp] [Pseudo]` | Ajoute de l'XP à un métier que le joueur possède. | `XPJOB 11 5000 Bob` |
| `DELJOB` | `DELJOB [idJob] [Pseudo]` | Supprime le métier du joueur. Il faut une déconnexion pour que ce soit visible. | `DELJOB 11 Bob` |
| `JOBLEFT` | `JOBLEFT [Pseudo]` | Annule l'action de métier en cours du joueur (utile si bloqué). | `JOBLEFT Bob` |
| `FM` (via UTILITY) | `UTILITY FM [coef]` | Règle le coefficient d'exo (exotique) pour les métiers. | `UTILITY FM 1.5` |

### 1.5 Sorts et quêtes

| Commande | Syntaxe | Ce qu'elle fait | Exemple |
|---|---|---|---|
| `LSPELL` | `LSPELL [sortId] [Pseudo]` | Fait apprendre un sort au joueur. | `LSPELL 367 Bob` |
| `UNLSPELL` | `UNLSPELL [Pseudo]` | Ouvre au joueur l'interface pour oublier un sort. Le code n'utilise que le pseudo. | `UNLSPELL Bob` |
| `DELQUEST` | `DELQUEST [idQuête] [Pseudo]` | Supprime la quête du joueur. | `DELQUEST 12 Bob` |
| `ADDQUEST` / `SKIPQUEST` / `FINISHQUEST` | — | **Désactivées dans le code** (commentées). Ne pas compter dessus. | — |

### 1.6 Monstres et combat

| Commande | Syntaxe | Ce qu'elle fait | Exemple |
|---|---|---|---|
| `SPAWN` | `SPAWN [monstreId,gradeMin,gradeMax]` | Fait apparaître un groupe de monstres sur ta cellule. Le texte d'aide dit qu'on peut en mettre plusieurs séparés par `;`, mais le code lit un seul mot. **À vérifier pour plusieurs.** | `SPAWN 31,1,3` |
| `RMOBS` | `RMOBS` | Recrée les groupes de monstres de la map actuelle. | `RMOBS` |
| `MOVEMOB` | `MOVEMOB` | Fait bouger les groupes de monstres de la map. | `MOVEMOB` |
| `NOAGRO` | `NOAGRO [Pseudo]` | Bascule : empêche ou autorise les monstres à agresser le joueur. | `NOAGRO Bob` |
| `LISTEXTRA` | `LISTEXTRA` | Liste les monstres « extra » (spéciaux) et leur map. | `LISTEXTRA` |
| `FINDEXTRAMONSTER` | `FINDEXTRAMONSTER` | Cherche les extra-monstres qui ne devraient pas être sur une map. Le détail sort dans la console serveur. | `FINDEXTRAMONSTER` |
| `STARTFIGHT` | `STARTFIGHT` | Lance le combat quand il est en phase de placement. Il faut être dans le combat. | `STARTFIGHT` |
| `ENDFIGHT` | `ENDFIGHT [0 ou 1 ou 2] [Pseudo]` | Termine le combat du joueur (toi si pas de pseudo). **Sens des valeurs à vérifier :** l'aide Lua dit `1` = les rouges gagnent et `0` = les bleus gagnent, le code parle de `0` = personne, `1` = rouge, `2` = bleu. | `ENDFIGHT 1 Bob` |
| `ENDFIGHTNULL` | `ENDFIGHTNULL [Pseudo]` | Termine le combat sans gagnant. | `ENDFIGHTNULL Bob` |
| `ENDFIGHTALL` | `ENDFIGHTALL` | Termine tous les combats en cours (les rouges gagnent). Ne touche pas aux combats trop récents. | `ENDFIGHTALL` |
| `KICKFIGHT` | `KICKFIGHT [Pseudo]` | Expulse le joueur de son combat (utile en cas de bug). | `KICKFIGHT Bob` |
| `CLEANFIGHT` | `CLEANFIGHT` | Supprime les combats enregistrés sur la map. Les combats en cours ne sont pas annulés. À faire après `KICKFIGHT`. | `CLEANFIGHT` |
| `WHOFIGHT` | `WHOFIGHT` | Liste les joueurs connectés qui sont en combat. | `WHOFIGHT` |
| `CHALL` | `CHALL [id]` | Ajoute un défi pendant le combat en cours. | `CHALL 3` |
| `BLOCKFIGHT` | `BLOCKFIGHT [0 ou 1]` | `1` bloque les combats, `0` les débloque. Prévient les joueurs. | `BLOCKFIGHT 1` |
| `SHOWFIGHTPOS` | `SHOWFIGHTPOS` | Affiche les cellules de départ des équipes sur la map. | `SHOWFIGHTPOS` |
| `STARTBOUFBOWL` | `STARTBOUFBOWL [Pseudo] [Pseudo]` | Lance un duel « Boufbowl » entre deux joueurs. Ne marche que sur la map 9862. | `STARTBOUFBOWL Bob Alice` |
| `KICKALL` | `KICKALL` | Expulse **tous** les joueurs. | `KICKALL` |
| `UTILITY MVM` | `UTILITY MVM [groupe1] [groupe2]` | Lance un combat monstres contre monstres sur ta cellule. | `UTILITY MVM 31,1,3 32,1,3` |

### 1.7 Sanctions et comptes

| Commande | Syntaxe | Ce qu'elle fait | Exemple |
|---|---|---|---|
| `KICK` | `KICK [Pseudo] [raison]` | Déconnecte le joueur. La raison (optionnelle) s'affiche dans son message. | `KICK Bob spam` |
| `MUTE` | `MUTE [Pseudo] [minutes]` | Coupe le chat du compte du joueur pendant N minutes. `MUTE *` ferme ou ouvre le canal général. | `MUTE Bob 10` |
| `UNMUTE` | `UNMUTE [Pseudo]` | Rend la parole au joueur. | `UNMUTE Bob` |
| `MUTEIP` | `MUTEIP [Pseudo] [minutes]` | Coupe le chat de **tous les comptes** qui ont la même IP. | `MUTEIP Bob 30` |
| `UNMUTEIP` | `UNMUTEIP [Pseudo]` | Rend la parole à tous les comptes de la même IP. | `UNMUTEIP Bob` |
| `MUTEMAP` | `MUTEMAP` | Bascule le chat de la map : personne ne parle sur la map. | `MUTEMAP` |
| `BAN` | `BAN [Pseudo] [jours]` | Bannit le compte du joueur et le déconnecte. Sans nombre de jours (ou 0), le ban dure 999 jours. | `BAN Bob 7` |
| `UNBAN` | `UNBAN [Pseudo]` | Débannit le compte du joueur. | `UNBAN Bob` |
| `BANACCOUNT` | `BANACCOUNT [nomDeCompte]` | Bannit un compte par son nom de compte. | `BANACCOUNT compteBob` |
| `BANBYID` | `BANBYID [id]` | Bannit le compte du personnage d'ID donné. | `BANBYID 42` |
| `BANIP` | `BANIP [Pseudo]` | Bannit l'IP du joueur : tous les comptes de cette IP sont bannis et expulsés. | `BANIP Bob` |
| `BANBYIP` | `BANBYIP [IP]` | Bannit une IP donnée et déconnecte les comptes concernés. | `BANBYIP 1.2.3.4` |
| `UNBANIP` | `UNBANIP [Pseudo]` | Retire le bannissement d'IP lié au joueur. | `UNBANIP Bob` |
| `JAIL` / `UNJAIL` | voir 1.1 | Prison. | — |

### 1.8 Messages et popups

| Commande | Syntaxe | Ce qu'elle fait | Exemple |
|---|---|---|---|
| `A` | `A [message]` | Envoie un message à tous les connectés, sous le nom « Server ». | `A Redémarrage dans 5 min` |
| `ANAME` | `ANAME [message]` | Envoie un message à tous, sous ton nom et ton groupe. Le HTML est accepté (les balises mal fermées sont nettoyées). | `ANAME Bienvenue !` |
| `WHO` | `WHO` | Liste les 30 premiers joueurs connectés (classe, sexe, niveau, map, IP). | `WHO` |
| `WHOALL` | `WHOALL` | Liste tous les joueurs connectés. | `WHOALL` |
| `SHOWPOINTS` | voir 1.2 | Points boutique. | — |
| `POPALL` / `POP` | — | **Non branchées dans le code** (présentes dans l'aide Lua). | — |
| `FLOOD` | — | **Non branchée dans le code.** | — |

### 1.9 Serveur

| Commande | Syntaxe | Ce qu'elle fait | Exemple |
|---|---|---|---|
| `INFOS` | `INFOS` | Affiche l'uptime, le nombre de joueurs, la mémoire et les threads. Avec un paramètre en plus, liste tous les threads. | `INFOS` |
| `SAVE` | `SAVE` | Lance une sauvegarde du serveur (si aucune n'est déjà en cours). | `SAVE` |
| `SHUTDOWN` | `SHUTDOWN [1 ou 0] [minutes]` | `1` programme un redémarrage dans N minutes (défaut : 30). `0` annule. Pendant un compte à rebours de 15 minutes ou moins, les combats sont bloqués. | `SHUTDOWN 1 10` |
| `EXIT` | `EXIT` | Redémarre le serveur tout de suite. | `EXIT` |
| `ETATSERVER` | `ETATSERVER [0 ou 1 ou 2]` | Change l'état du serveur : 0 = hors ligne, 1 = en ligne, 2 = sauvegarde. | `ETATSERVER 1` |
| `BLOCKTRADE` | `BLOCKTRADE [0 ou 1]` | `1` bloque tous les échanges, `0` les rouvre. | `BLOCKTRADE 1` |
| `BLOCKMAP` | `BLOCKMAP [0 ou 1]` | `1` bloque la map (le serveur le traite comme un blocage général), `0` le débloque. **À vérifier : effet exact.** | `BLOCKMAP 1` |
| `LOG` | `LOG` | Active ou désactive le mode debug de la console serveur. | `LOG` |
| `RELOAD` | `RELOAD [type]` | Recharge des données sans redémarrer. Types : `HOUSES`, `DROPS`, `ITEMS`, `SCRIPTS` (Lua), `ADMIN` (groupes), `MONSTERS`, `SPELLS`. | `RELOAD SCRIPTS` |
| `DLUA` | `DLUA [code]` | Exécute du code Lua dans la VM de données. **Très dangereux**, à ne pas utiliser à la légère. | `DLUA print("ok")` |
| `SETMAX` | `SETMAX [nombre]` | Change le nombre maximum de joueurs. **Commande présente dans le code mais absente de la liste Lua : à vérifier.** | `SETMAX 100` |
| `SEND` | `SEND [paquet]` | Envoie un paquet réseau brut à toi-même. Pour experts. | `SEND ...` |
| `SENDTOMAP` | `SENDTOMAP [paquet]` | Envoie un paquet brut à toute la map. Pour experts. | `SENDTOMAP ...` |
| `SENDTO` | `SENDTO [Pseudo] [paquet]` | Envoie un paquet brut à un joueur. Pour experts. | `SENDTO Bob ...` |
| `UTILITY` | `UTILITY [sous-commande] ...` | Boîte à outils. Sous-commandes utilisées dans le code : `CHECK-PA [valeur]`, `SPEC [Pseudo]`, `UP-STARS`, `COMPENSATIONS [true/false] [niveau]` (liste les comptes concernés), `EVENT-POS`, `EVENT [nom]` (lance un événement), `ENCRYPTION`, `MVM`, `FM [coef]`, `LISTMAP [area/subarea]`, `COLLECTOR GET [id]` ou `COLLECTOR` (liste), `RECEIVE [paquet]`, `DEBUG [position]`. | `UTILITY EVENT NomEvent` |
| `EXOPA` | `EXOPA [1-5]` | Ajoute n PA (1 par défaut) à chaque objet équipé du perso admin, sauf le familier. | `EXOPA 1` |
| `KITDEPART` | `KITDEPART [nom]` | Donne le kit de départ (panoplie Aventurier, 20 potions de soin du débutant, 5 potions de rappel, 10 000 kamas) à un perso déjà créé, en ligne ou non. | `KITDEPART Perso6` |

### 1.10 Autres commandes de la liste Lua (à vérifier)

Ces commandes ont une aide dans `AdminCommands.lua` mais **pas de traitement trouvé dans `CommandAdmin.java`**. Elles renverront « Commande invalide ! » sauf si un autre code les gère. **À vérifier en jeu avant de compter dessus.**

- Téléportation / triggers : `ADDTRIGGER`, `DELTRIGGER`, `SAVETHAT`, `APPLYTHAT`, `APTRIGGER`, `M` (téléporter à une map par coordonnées).
- Sorts de monstres (« schema de combat ») : `ADDSF`, `RSF`, `MSF`, `SF`, `ISSF`, `SHOWSF`, `HAVESF`, `DALLSFBUG`, `APPLYALEASF`.
- Cellules de combat : `ADDFIGHTPOS`, `DELFIGHTPOS`, `DELALLFIGHTPOS`.
- Sous-zones de monstres : `ADDMOBSUBAREA`, `GSMOBSUBAREA`.
- Enclos : `A1`, `B1`, `C1`, `O` (`ADDCELLPARK` est, lui, branchée).
- PNJ marchands : `ADDNPCITEM`, `DELNPCITEM`.
- Divers : `GMLVL` (utiliser `SETGROUPE` à la place), `RESTAT` (utiliser `RESET`), `MAPSTATE`, `POP`, `POPALL`, `FLOOD`.

---

## 2. Commandes joueur (commencent par un point)

Ces commandes sont tapées dans le chat par n'importe quel joueur. Le code est dans `CommandPlayer.java`.

| Commande | Alias | Ce qu'elle fait |
|---|---|---|
| `.help` | — | Affiche le message d'aide par défaut. |
| `.all [message]` | — | Envoie un message sur le canal général à tous les joueurs (pas d'envoi si le canal est coupé par admin ou si tu es en attente, délai de 10 s). |
| `.noall` | — | Bascule : tu ne vois plus / tu vois de nouveau les messages `.all`. |
| `.staff` | `.admin` | Liste les membres du staff connectés (hors invisibles). |
| `.deblo` | — | Te remet sur une cellule marchable si tu es bloqué sur une cellule non marchable. |
| `.infos` | — | Affiche l'uptime du serveur et le nombre de joueurs connectés. |
| `.groupe` | — | Crée un groupe avec les autres joueurs connectés depuis la **même IP** (hors combat, hors prison, jusqu'à 9). Toi, tu deviens le maître. |
| `.maitre` | `.master`, `.maître`, `.maestro` | Sans nom : tu deviens (ou arrêtes d'être) le maître de ton groupe. Avec un nom : passe le rôle de maître à ce joueur (il doit être dans ton groupe). |
| `.rappel` | `.heros` | Mode héros : le maître fait venir sur sa cellule tous les membres de son groupe (même IP, hors combat), depuis n'importe quelle map. Il faut être maître (`.maitre`). |
| `.transfert` | — | Transfère **tes objets** vers la banque (ou l'inverse). Il faut être ouvert sur la banque. Si tu es le maître, sans argument, il récupère les objets de tes héros. `.transfert bank` tire depuis la banque. Certains types d'objets sont exclus (équipements, objets de quête, etc.). |
| `.banque` | — | Ouvre ta banque, sans abonnement. Refusé en prison, en combat ou pendant un échange. |
| `.pass` | — | Bascule ton option « passer » dans le groupe (après le maître). |
| `.interval [1 à 29]` | — | Règle le délai entre les membres du groupe (maître seulement, 1 à 29 secondes). |
| `.start` | `.astrub` | Te téléporte à Astrub. Si tu es le maître, tes héros sur la même map suivent. |
| `.savepos` | — | Te renvoie à ton point de sauvegarde. Si tu es maître, tes héros sur la même map suivent. |
| `.walkfast` | — | Bascule ton déplacement instantané. |
| `.vip` | — | Affiche un message « VIP » (texte de langue). |
| `.event` | — | Inscrit ton perso à l'événement en cours. |
| `.auction` | — | Lance une commande d'hôtel des ventes (sous-commandes gérées par le module d'enchères). |

---

## 2b. Nouvelles commandes joueur (chat, avec un point)

| Commande | Syntaxe | Ce que ça fait | Exemple |
|---|---|---|---|
| `.restat` | `.restat` | Remet les caractéristiques à zéro (hors combat), points de capital rendus. | `.restat` |
| `.resetsorts` | `.resetsorts` | Remet tous les sorts au niveau 1 et rend les points de sort (hors combat). | `.resetsorts` |
| `.metier` | `.metier [numéro]` | Près d'un atelier partagé, liste les métiers possibles puis choisit le métier actif (ex. forgemagie) sans outil en main. | `.metier 2` |
| `.dutyfree` | `.dutyfree` | Réservé aux comptes compte, compte2, compte3 : active/coupe le duty free (achats aux PNJ gratuits). Actif par défaut. | `.dutyfree` |

À vérifier dans `ABRAK-FONCTIONS.md` : `.banque`, `.rune <stat> [pa|ra]`, `.runes [ranger]`, `.jets`.

## 2c. Infos serveur

- PNJ acheteur « Arone » au zaap d'Astrub (map 7411) : rachète les objets en masse, prix /10.
- Runes Gata Pa (20000) et Gata Pme (20001) : +1 PA / +1 PM garanti en FM.
- Échanges possibles avec les admins.
- Les nouveaux persos reçoivent le kit de départ automatiquement.

## 3. Vérifications à faire en jeu

Ces points ont été vus dans le code mais pas testés :

1. Le préfixe à taper devant les commandes admin (`/`, `!` ou rien). **À vérifier.**
2. La syntaxe exacte de `ITEM` pour un autre joueur (5 mots). **À vérifier.**
3. `ITEMTYPE` : la liste s'affiche, les objets ne sont pas donnés. **À vérifier.**
4. `EMOTE` : l'émote va sur ton perso et non sur le joueur ciblé. **Bug probable.**
5. Le sens des valeurs de `ENDFIGHT`. **À vérifier.**
6. Les commandes de la section 1.10. **À vérifier : probablement non branchées.**
7. `SPAWN` avec plusieurs monstres. **À vérifier.**
