# Audit 2 : consistance et intégrité des données (objets, kamas, échanges)

Dépôt audité : `dofus-retro-projet` (StarLoco modifié + ajouts « Abrak »), en lecture seule, le 20/12/2026.
Chemins relatifs à `serveur/game/src/org/starloco/locos/` sauf mention contraire.
Méthode : lecture du code uniquement (rien n'a été exécuté). Chaque constat cite les lignes lues ; les scénarios de course décrivent l'entrelacement exact.

---

## 1. Résumé

Le serveur n'a **aucun modèle de transaction** : chaque opération (échange, banque, coffre, HDV, marchand, drop) fait « vérifier puis modifier » sur des objets Java partagés (`HashMap`, champs `int quantity` / `long kamas` sans verrou), puis écrit en base par morceaux, sans transaction (tables MyISAM).
Plusieurs threads touchent l'inventaire, les kamas, la banque et les coffres d'un même joueur :

| Thread | Ce qu'il modifie |
|---|---|
| Processeurs MINA (1 thread par session, pool partagé) – `game/GameServer.java:32-35`, pas d'`ExecutorFilter` | tout ce que le joueur fait (paquets) ; deux joueurs = deux threads |
| Thread réseau **du maître** pour ses héros « sans fenêtre » – `game/GameClient.java:157-166` (`abrakRelayer`) | inventaire, équipement du héros |
| Pool HTTP 8082 (2 threads) – `command/AbrakFmHttp.java:32` | coffre de héros (dépôt/retrait objets et kamas), banque (runes), forgemagie, connexion de héros, entrée en combat, fin de tour |
| `TimerWaiter` (10 threads) – `util/TimerWaiter.java:13` | **distribution des drops de fin de combat** (`fight/Fight.java:5212`), craft répété (`job/JobCraft.java:20-26`), brisage répété (`game/GameClient.java:2191`, `2841`), retour carte des héros |
| IA (`fight/ia/AbstractIA.java:16`, 5 threads) | actions de combat (peut terminer un combat) |
| `WorldSave` (thread créé toutes les 20 min) – `game/scheduler/entity/WorldSave.java:19-34` | lit tout l'état et l'écrit en base pendant que le jeu continue |

Les verrous existants sont locaux et incohérents (moniteur du `GameClient`, de l'objet `PlayerExchange`, de la classe `AbrakCoffreHeros`, de la classe `AbrakFm`, de `objects` du joueur pour certaines écritures seulement). Deux chemins qui touchent la même donnée prennent presque toujours **des verrous différents**.

**Conséquences vérifiées** :
- **duplication d'objets ou de quantités sans aucune course**, simplement en arrêtant le serveur avec le script fourni (les quantités ne sont écrites en base que toutes les 20 minutes) ;
- **création de kamas** par débordement d'entier chez un marchand, et par des débits qui échouent silencieusement (`addKamas` renvoie `false` et personne ne regarde) ;
- **création d'objets** par quantité négative dans le paiement d'un craft sécurisé ;
- **duplication** par retrait simultané d'un coffre partagé (coffre de maison, coffre de héros fenêtre de jeu + HTTP 8082), de la banque (HTTP 8082 + fenêtre banque), d'un stock de marchand, du concasseur ;
- **journalisation** très partielle (échange, ramassage, jet au sol, achat HDV) : banque, coffres, drops, marchands, PNJ, HTTP 8082 et forgemagie ne laissent **aucune trace**. Une duplication ne serait pas détectable a posteriori.

Bon point : les identifiants d'objets viennent de l'`AUTO_INCREMENT` de la base, donc uniques même après redémarrage. Les doublons observables sont des **références au même GUID dans deux conteneurs** et des **quantités** fausses, pas des collisions de GUID.

Je n'ai pas trouvé de risque d'interblocage (voir §5).

---

## 2. Tableau des constats

### Critique

| # | Où | Problème | Scénario concret | Correctif |
|---|---|---|---|---|
| C1 | `database/data/login/PlayerData.java:187` (colonne `objets` = liste de GUID), `database/data/game/BankData.java:66`, `database/data/game/TrunkData.java:81`, `object/GameObject.java:75-88` (`getClone` insère le clone tout de suite), `game/scheduler/entity/WorldSave.java:83-95` (seul endroit où `world_objects.quantity` est mis à jour en général), `client/Account.java:481-514` (la déconnexion n'écrit pas les objets), `kernel/Main.java:39-51` (le hook d'arrêt ne sauvegarde pas), `scripts/Arreter.ps1` (`Stop-Process -Force`) | **Quantités écrites en base toutes les 20 min seulement**, alors que les listes de GUID (sac, banque, coffre) et les clones sont écrits immédiatement. L'arrêt normal tue le processus sans sauvegarde. | Perso avec 100 runes (GUID A). Il en dépose 40 en banque : `addInBank` (`client/Player.java:3536-3540`) met A à 60 **en mémoire**, insère un clone B (40) **en base**, et écrit la liste de la banque (B) **en base**. Le joueur ferme son client, puis lance `Arreter-StarLoco.bat` avant la sauvegarde des 20 min. Au redémarrage : A = 100 (ancienne valeur en base) + B = 40 : **+40 runes**. Ça marche de la même façon avec un échange partiel (`PlayerExchange.java:204-208`), un coffre, un marchand, un HDV, un drop au sol partiel. L'inverse (fusion dans un stack existant : la ligne source est supprimée tout de suite, la hausse du stack cible reste en mémoire) fait **perdre** des objets. Pas besoin de course : c'est reproductible à coup sûr, et ça peut arriver par accident. | Écrire la quantité **dans la même opération** que la liste qui la référence (marquer l'objet « modifié » dans `setQuantity`, puis vider ces objets modifiés dans `PlayerData/BankData/TrunkData.update`) ; dans une transaction InnoDB ; sauvegarder le monde dans le hook d'arrêt et faire en sorte que `Arreter.ps1` demande un arrêt propre (commande admin `SAVE` puis attente) au lieu de `-Force`. |
| C2 | `game/GameClient.java:1686-1729` (achat chez un marchand) | `int price = prixUnitaire * qua` calculé avec la quantité **demandée** (jusqu'à 100 000), en `int` : il déborde. Le contrôle `price > kamas` passe avec un prix négatif ; `qua` est ensuite ramenée au stock **sans recalculer le prix** ; `addKamas(-price)` crédite l'acheteur et `seller.addKamas(price)` (négatif) échoue sans bruit (`client/Player.java:2900-2905`). Le prix de vente n'a pas de plafond (`GameClient.java:2022-2034`, `Player.addInStore`). | Compte A met 1 objet en boutique à 1 500 000 000 k. Compte B (alt) envoie `EB<guid>|2` : 1,5 G × 2 déborde à −1 294 967 296. B reçoit 1 objet et **+1,29 milliard de kamas** ; A n'est pas débité. Cas secondaire : `EB<guid>|50` sur un stock de 1 fait payer 50 fois le prix. | Calcul en `long` avec `Math.multiplyExact` **après** avoir ramené `qua` au stock ; refuser si `!addKamas(-price)` ; plafonner les prix ; journaliser et alerter sur les rejets. |
| C3 | `game/GameClient.java:2850-2868` (`EP…`), `entity/exchange/CraftSecure.java:166-205` (`setPayItems`/`addItem`), `entity/exchange/PlayerExchange.java:238-251` (`giveObject`), `object/GameObject.java:60-64` | Craft sécurisé : la quantité des objets de paiement n'est **jamais contrôlée en positif**. `CraftSecure.addItem` borne seulement par le haut. À la validation, `giveObject` fait `objet.setQuantity(q - (−n))` (le payeur **gagne** n), puis `getClone(−n)` crée et insère en base un objet de quantité négative chez l'artisan. | Alt A (artisan) et alt B (client) ouvrent un craft sécurisé. B envoie `EP1O+<guid d'un stack de B>|-100000`, puis les deux valident (`ready` → `CraftSecure.apply`, `CraftSecure.java:47-70` ; aucune recette n'est nécessaire, le paiement est versé même si le craft échoue). Le stack de B gagne 100 000 unités. Si A n'a pas de stack similaire, il reçoit un objet à −100 000 (ou son stack similaire diminue). **Création d'objets.** | Refuser `quantity <= 0` dans `movementItemOrKamasDons` et `setPayItems` ; vérifier possession et quantité (moins ce qui est déjà engagé) comme pour l'échange joueur ; refuser une quantité < 1 dans `getClone` et dans le constructeur. |
| C4 | `entity/map/Trunk.java:180-199` (`enter` : pas d'exclusivité, deux membres de guilde ou deux persos qui ont le code peuvent l'ouvrir en même temps), `Trunk.java:216-400` (`addInTrunk`/`removeFromTrunk` sans verrou, `HashMap` `object` ligne 32), `game/GameClient.java:2689-2756` (kamas du coffre : lecture-modification-écriture sans verrou), `command/AbrakCoffreHeros.java:113-211` (verrou de **classe**, que le chemin réseau ne prend pas) | **Coffres partagés sans verrou.** Retrait concurrent du même stack ou des mêmes kamas. | **Coffre de héros, un seul joueur** : le maître ouvre le coffre (touche X) et envoie `EMO-<guid>|100` depuis sa fenêtre de jeu pendant qu'un script appelle `http://…:8082/heros/action?perso=Maitre&a=retirer&cible=Heros1|<guid>|100` en boucle. Thread réseau : `object.get(guid) != null` (l.320), puis `getSimilarItem` (parcourt le sac). Thread HTTP : `t.getObject().get(guid)` → non nul. Les deux font `object.remove(guid)` et `put(guid, objet)` dans leur sac : **le même objet (même GUID) dans deux inventaires**, et les deux listes sont sauvegardées en base. Version partielle (`newQua > 0`) : les deux lisent 100, les deux clonent 50 et écrivent 50 : **+50**. Kamas : les deux lisent `t.getKamas()=1 M`, les deux retirent 1 M : **+1 M**. Même chose avec deux membres de guilde dans le coffre de la maison. Une tentative ratée ne coûte rien (les objets reviennent), donc la course peut être forcée en boucle. | Un verrou par coffre (`synchronized (trunk)` ou `ReentrantLock`) pris par **tous** les chemins (réseau, HTTP, `AbrakCoffreHeros`), avec revérification à l'intérieur ; ou bien un seul ouvreur à la fois pour tous les coffres (comme `AbrakCoffreHeros.ouvrir` l.47-50) et faire passer les actions HTTP par ce même verrou. |

### Élevé

| # | Où | Problème | Scénario concret | Correctif |
|---|---|---|---|---|
| E1 | `entity/exchange/PlayerExchange.java:152-236`, `game/GameClient.java:1905-1907`, `client/Player.java:2900-2905` | Échange joueur ↔ joueur : (a) `toogleOk()` puis `apply()` sont **deux sections verrouillées séparées**, et `apply` ne revérifie ni `ok1 && ok2`, ni l'état « déjà appliqué » ; (b) les kamas ne sont pas revérifiés à la validation et le retour de `addKamas` est ignoré : si le débit de P1 échoue, P2 est **quand même crédité** (l.180-181) ; (c) l'ordre « kamas puis objets » sans possibilité de retour en arrière. | **Double application** : `ok1=false, ok2=true`. Thread de P1 : `toogleOk` → `ok1=true` → renvoie vrai, puis attend le verrou pour `apply`. Pendant ce temps, P2 (qui a envoyé `EK` deux fois d'affilée) : 1er `toogleOk` → `ok2=false`, 2e → `ok2=true` → vrai → `apply`. Deux `apply` sur le même échange. Au 2e, les objets ne sont plus à P1 (`hasItemGuid` faux, donc ignorés), mais `P1.addKamas(-1M)` échoue (P1 n'a plus rien) alors que `P2.addKamas(+1M)` réussit : **+1 M kamas**. **Modification après acceptation** : entre le `toogleOk` qui renvoie vrai chez P2 et l'`apply`, P1 envoie `EMG0` : `setKamas` remet les ok à faux, mais `apply` est déjà décidé et part avec 0 kamas (arnaque). | Faire `toogleOk` + `apply` dans **un seul** bloc verrouillé ; ajouter un état `appliqué/annulé` testé en tête de chaque méthode ; verrouiller les deux joueurs (ordre par id) et tout vérifier **avant** de modifier (kamas ≥ montant, objets présents, quantités) ; abandonner si `addKamas` renvoie faux. |
| E2 | `entity/exchange/CraftSecure.java:63-64`, `135-164` | Même défaut pour le paiement en kamas du craft sécurisé : l'artisan est crédité **avant** de débiter le client, et l'échec du débit est ignoré. `setPayKamas`/`setPayItems` ne sont pas `synchronized` alors qu'`apply` l'est. | Le client met 1 M de paiement, puis réduit ses kamas par un autre chemin (ou par la double application d'E1, qui a la même forme `ready` → `toogleOk` → `apply`) : l'artisan reçoit 1 M, le client n'est pas débité. | Débit d'abord, crédit seulement si le débit réussit ; synchroniser toutes les méthodes. |
| E3 | `command/AbrakFm.java:186-205` (`deplacerRunes` : ni `synchronized`, ni banque ouverte, ni coût), `AbrakFm.java:214-224` (`appliquerRune` prend en banque), `client/Player.java:3589-3670` (`removeFromBank` : `indexOf` puis `remove(index)`), `game/GameClient.java:2612-2687` | La **banque** (liste `ArrayList` du compte) est modifiée par le thread HTTP 8082 en même temps que par le thread réseau du joueur, banque ouverte. | Fenêtre banque ouverte, retrait de 50 runes sur un stack de 100 (thread réseau) au même moment que `GET /fm/runes?perso=X` (thread HTTP, retire tout). Les deux lisent `BankObj.getQuantity()=100`. Le réseau clone 50 et écrit 50. L'HTTP, avec la quantité lue avant, met l'objet entier dans le sac ou le clone : **+50 à +100 runes**. Avec des retraits complets, l'`index` calculé par l'un peut viser **un autre objet** après le `remove` de l'autre : un objet de la banque disparaît (perte). Remarque de fond : `/fm/runes` sort les runes de la banque **sans payer le coût de la banque** (contrairement à `transferer`, l.358-380). | Passer toute action HTTP par le même verrou que le joueur (ou la confier au thread réseau de sa session) ; `removeFromBank` doit chercher et supprimer par identité sous verrou ; faire payer le coût de la banque. |
| E4 | `game/GameClient.java:1909-1990` (`ready` brisage, non `synchronized`), `2188-2194` et `2833-2848` (`recursiveBreakingObject` sur `TimerWaiter`) | Le concasseur répété appelle `this.ready()` depuis un thread `TimerWaiter`, en parallèle des paquets `EK` traités par le thread réseau. Le contrôle `object.getQuantity() < couple.second` (l.1918) et la suppression (l.1964-1971) ne sont pas atomiques. | Lancer un brisage répété (`EMR10`) puis envoyer `EK` toutes les ~250 ms. Les deux threads passent le contrôle sur le même objet, calculent chacun les runes et ajoutent chacun un fragment : **runes en double** pour un seul objet brisé. | Verrou unique du joueur (ou `synchronized ready`) ; prendre puis vérifier l'objet dans la même section. |
| E5 | `fight/Fight.java:5185`, `5212-5240` (drops attribués dans `TimerWaiter`), `5336` (kamas vers le maître), `object/ObjectTemplate.java:452-455` (`createNewItemWithoutDuplication` : `setQuantity(getQuantity()+n)`), `hdv/BigStore.java:236-237` (crédit de la banque du vendeur depuis le thread de l'acheteur), `object/GameObject.java:27`, `client/Player.java:119` | **Mises à jour perdues** sur les quantités et les kamas : des threads différents font lecture-modification-écriture sur `quantity` (int) et `kamas` / `bankKamas` (long), sans verrou ni atomicité. Avec le mode héros, les drops et les kamas vont au **maître**, qui peut être hors du combat, en échange, en banque ou à l'HDV. | Le maître a un stack de 10 (S) dans un échange, part `qua=5`. Thread drop (`TimerWaiter`) : lit S=10. Thread de l'échange : `S.setQuantity(10-5)=5` et clone 5 chez P2. Thread drop : `S.setQuantity(10+3)=13`. Résultat : 13 + 5 = 18 au lieu de 13 : **+5**. Dans l'autre ordre, des drops disparaissent. HDV : le vendeur retire de sa banque pendant qu'un acheteur le crédite : selon l'ordre, le vendeur gagne ou perd le montant retiré. | Toute modification d'inventaire, de kamas ou de banque d'un joueur sous **son** verrou (y compris drops et crédits HDV) ; attribuer les drops via une file traitée par le thread du joueur ; quantités et kamas modifiés uniquement par des méthodes `add(delta)` qui vérifient. |
| E6 | `game/GameClient.java:1695-1720`, `client/Player.java:184` (`_storeItems` = `HashMap`) | Boutique de marchand : deux acheteurs (deux threads) peuvent acheter le **même** objet en même temps. | Acheteurs B et C (alts) envoient `EB<guid>|<tout>` au même instant. Les deux voient `containsKey`, les deux font `remove` puis `addItem(itemStore)` : **le même objet dans deux inventaires** ; le vendeur est payé deux fois. | Verrou par vendeur ; `remove` atomique dont le résultat décide qui achète ; revérifier le stock sous verrou. |
| E7 | `command/AbrakCoffreHeros.java:21-24`, `command/AbrakFmHttp.java:93-98` | Le coffre de héros est identifié par `hash(IP) mod 100 000 000`, et l'API 8082 autorise toute requête venant de **la même IP** que le joueur. | Des amis derrière la même box (même IP publique), ou tous les persos joués sur la machine du serveur (127.0.0.1), **partagent le même coffre** et peuvent déposer ou retirer depuis les persos des autres via `/heros/action`. Si l'IP change (box redémarrée, autre réseau), le joueur perd l'accès à son coffre, et le prochain qui obtient cette IP en hérite. Deux IP peuvent aussi tomber sur le même identifiant (collision de hash), et un compte sans IP tombe sur la clé `"?"`, partagée. | Rattacher le coffre à un identifiant stable (le compte du maître, ou un « groupe de héros » enregistré) ; exiger un jeton de session pour l'API 8082 (voir l'audit 1). |
| E8 | `kernel/Logging.java`, appels limités (§6) | Journal insuffisant et fragile : seuls l'échange (l'intention, écrite avant le transfert), le ramassage, le jet au sol, l'achat HDV, le craft et les commandes admin sont tracés. `Logging.write` n'est pas thread-safe (`ArrayList` + `BufferedWriter` partagés), il n'y a pas de rotation (date figée à la création, mois compté à partir de 0) et les dossiers sont incohérents (`logs` créé, `Logs/` écrit). | Une duplication par C1–C4 ou E3–E6 ne laisse **aucune ligne**. Des écritures concurrentes peuvent mélanger des lignes ou lever des exceptions. | Voir le journal proposé au §3. |

### Moyen

| # | Où | Problème | Scénario | Correctif |
|---|---|---|---|---|
| M1 | `game/GameClient.java:2475-2555`, `hdv/BigStoreListingLotSize.java`, `hdv/BigStoreListing.java:20-25` | Mise en vente HDV : la taxe est prélevée **avant** le contrôle de quantité (l.2526 contre 2531) ; l'objet est retiré du sac **avant** `addEntry`, et si l'insertion échoue l'objet est perdu (l.2549-2551). `amount` n'est borné qu'à ≤ 127 : `amount=4` donne `qua=100` mais `rAmount=1000`, et `fromValue(3)` renvoie `null`. Pas de contrôle de la position (objet équipé). | `EMO+<guid>|4|1000` sur un stack de 500 : les 500 partent dans une vente au lot `null`, impossible à acheter. `linesForTemplate` (`groupingBy` avec une clé `null`) lève une exception : l'affichage HDV de ce modèle est **cassé pour tout le monde**. | Valider `amount ∈ {1,2,3}` ; prélever la taxe et retirer l'objet seulement après la réussite de `addEntry`, ou annuler si elle échoue ; refuser un objet équipé. |
| M2 | `object/GameObject.java:75-88`, `object/ObjectTemplate.java:390-392`, `454-456` | `getClone`/`createNewItem` renvoient `null` si l'`INSERT` échoue, mais les appelants ont **déjà** réduit la quantité source (`PlayerExchange.java:204-208`, `Trunk.java:259-261`, `Player.java:3536-3540`) : NullPointerException au milieu d'un transfert, donc perte. `createNewItemWithoutDuplication` ignore l'échec de l'`INSERT` et renvoie un objet de GUID −1 : plusieurs objets −1 s'écrasent dans un sac (`objects.put(-1, …)`). | Base indisponible un instant (MariaDB redémarre, connexion coupée) pendant un échange ou un dépôt : la quantité est retirée et le clone n'existe pas. | Créer et insérer le clone **avant** de modifier la source ; refuser les GUID ≤ 0 dans les conteneurs. |
| M3 | `game/scheduler/entity/WorldSave.java:37-111`, tables MyISAM (`base/starloco_login-tables-joueurs-vides.sql:254`) | La sauvegarde du monde tourne sur un thread à part, sans instantané ni transaction, en même temps que les écritures immédiates du jeu. | Le thread de sauvegarde construit la ligne du perso (`parseObjetsToDB`, X présent). Le thread réseau dépose X en banque et écrit le perso (sans X) puis la banque (avec X). Le thread de sauvegarde exécute ensuite son `UPDATE` périmé : en base, X est **dans le sac et dans la banque**. Si le serveur s'arrête avant la prochaine écriture du perso, X est dupliqué au chargement (même GUID dans deux conteneurs). Une `ConcurrentModificationException` est aussi possible pendant le parcours des `HashMap`, et la sauvegarde est alors relancée jusqu'à 10 fois. | Sérialiser par joueur (prendre son verrou pendant qu'on lit son état) ; passer en InnoDB ; écrire par transaction (perso + banque + objets). |
| M4 | `base/starloco_game-tables-joueurs-vides.sql:44` (`banks.kamas int(11)`), `base/starloco_game-maisons-enclos-coffres.sql:68` (`coffres.kamas int(11)`), `client/Account.java:522` (`parseBank(int kamas…)`) | Kamas en `long` côté Java, en `int(11)` en base. | Au-delà de 2 147 483 647 kamas en banque (facile avec C2), l'`UPDATE banks SET kamas=?, items=?` échoue en mode strict, ou tronque sinon. Comme c'est la même requête, **la liste des objets de la banque n'est plus sauvegardée** : les objets déposés disparaissent au redémarrage. | Colonnes en `BIGINT` ; plafond logique des kamas ; alerte si un `UPDATE` échoue. |
| M5 | `command/AbrakCoffreHeros.java:94-110` (`equiper`) | Appelé depuis le thread HTTP, il met `exchangeAction = null` sur le perso, puis le remet après `movementObject`. | Pendant cette fenêtre, le thread réseau du maître peut accepter un échange (`setExchangeAction(PlayerExchange)`). Le `finally` le remplace ensuite par le coffre : le partenaire pointe encore vers l'échange, le maître non. Les états deviennent incohérents (fermeture et validation impossibles, ou objets du coffre déplaçables pendant l'échange). | Ne pas modifier `exchangeAction` hors du thread du joueur ; ajouter un chemin d'équipement qui n'exige pas `exchangeAction == null` quand l'action est le coffre de héros. |
| M6 | `job/JobAction.java:23` (`TreeMap ingredients`), `127-140`, `320-349`, `job/JobCraft.java:20-60`, `command/AbrakFm.java:214-248` | Craft et forgemagie : `ingredients` (`TreeMap`) est modifié par le thread réseau (`addIngredient`, sans verrou), par le thread HTTP (`appliquerRune`, verrou de classe `AbrakFm`) et par `TimerWaiter` (craft répété, verrou de l'instance). Le craft consomme les ingrédients **un par un** et s'arrête au premier manquant, donc les ingrédients précédents sont perdus. `items.put` écrase la quantité quand deux stacks du même modèle sont posés. | Craft répété en cours et retrait d'un ingrédient en parallèle : arbre corrompu, ingrédients consommés sans résultat. | Verrou du joueur pour tout l'atelier ; vérifier **tous** les ingrédients avant de consommer ; additionner les quantités par modèle. |
| M7 | `client/Player.java:148` (`objects` = `HashMap`), lecteurs sans verrou (`parseObjetsToDB` l.2573, `getItems().values()` partout) | Seuls `addItem` et `removeItem` prennent `synchronized(objects)`. Tous les autres lecteurs et écrivains (`objects.put` dans `removeFromBank`, `Trunk.removeFromTrunk`, `AbrakCoffreHeros.retirer`) n'ont pas de verrou, alors que `TimerWaiter` et HTTP ajoutent des objets. | `PlayerData.update` lève une `ConcurrentModificationException` (l'erreur est attrapée par `sendError`, donc **l'état n'est pas sauvegardé**), ou une exception au milieu d'un transfert déjà commencé (objet retiré du coffre mais pas ajouté au sac). | `ConcurrentHashMap` en dépannage, et surtout le verrou par joueur. |

### Faible

| # | Où | Problème | Correctif |
|---|---|---|---|
| F1 | `game/GameClient.java:3712-3727`, `client/Player.java:2689-2714` | `ES` (vente au PNJ) ne vérifie pas que le joueur est chez un PNJ marchand, ni que l'objet n'est pas équipé ou lié : vente partout, à tout moment, y compris pendant un échange (l'échange se protège à la validation). | Exiger `exchangeAction == TRADING_WITH_NPC` et la position « non équipé ». |
| F2 | `game/GameClient.java:6201-6211`, `area/map/GameCase.java:1054-1058` | Jet au sol : l'objet est retiré du sac **avant** `tryDropItem`, qui lève une exception si deux joueurs visent la même case libre : l'objet est perdu (orphelin en base). | Réserver la case (`putIfAbsent`) avant de retirer l'objet du sac. |
| F3 | `game/GameClient.java:6101-6103`, `command/AbrakAutopilote.java:99-112` | `OU` passe par `AbrakPaquets.utiliser` et `AbrakAutopilote.utiliser` **avant** le blocage « échange en cours ». Les paquets se protègent eux-mêmes (l.94-98), pas la potion d'autopilote. Pas de duplication grâce aux contrôles d'`apply`, mais un objet engagé dans un échange peut être consommé. | Faire le contrôle d'échange en tête de `parseObjectPacket`. |
| F4 | `hdv/BigStore.java:241` | `newOwner.addItem(obj…)` : si l'objet s'empile sur un stack existant, l'objet de la vente reste dans `World` et en base (orphelin), et la hausse de quantité n'existe qu'en mémoire (C1). | `if (!addItem(...)) World.removeGameObject(obj)`. |
| F5 | `entity/exchange/PlayerExchange.java:152-177` | Le journal de l'échange est écrit **avant** le transfert, avec les quantités demandées, pas celles réellement transférées (objets ignorés, quantités ramenées). | Journaliser après le transfert, avec avant et après (§3). |
| F6 | `entity/exchange/PlayerExchange.java:24-78` (`isPodsOK`) | `World.getGameObject` peut renvoyer `null` (objet détruit pendant l'échange) : NullPointerException dans `toogleOk`. | Ignorer les objets nuls. |

---

## 3. Journal des mouvements et règles d'alerte (proposition)

### 3.1 Principes
- **Une ligne par mouvement atomique**, écrite **après** l'application réussie, avec l'état avant et après. Une « transaction » (un échange, un craft, un retrait) partage un `tx_id`.
- Écriture **asynchrone** : une file bornée et un seul thread écrivain qui insère par lots, pour ne pas ajouter d'aller-retour SQL dans les threads de jeu. Si la base est indisponible : fichier JSONL de secours (`Logs/mouvements/AAAA-MM-JJ.jsonl`).
- Base **InnoDB** séparée (`starloco_journal`), en ajout seul (pas d'`UPDATE` ni de `DELETE` pour le compte du jeu).
- Un point d'entrée unique, par exemple `Mouvements.objet(...)` et `Mouvements.kamas(...)`, appelé par **chaque** chemin : échange, PNJ (achat, vente, échange), marchand, HDV (mise en vente, retrait, achat, crédit), banque, coffre de maison, coffre de héros (HTTP compris), drops (combat, maître), récolte, craft et FM (entrées, sortie, runes), concasseur, paquets et fragments, ramassage et jet au sol, destruction, commandes admin, scripts Lua (`script/proxy/SPlayer.java`), cadeaux, quêtes.

### 3.2 Schéma
```sql
CREATE TABLE mouvements (
  id           BIGINT AUTO_INCREMENT PRIMARY KEY,
  ts           DATETIME(3) NOT NULL,
  tx_id        CHAR(36)    NOT NULL,          -- UUID commun a une transaction
  type         VARCHAR(24) NOT NULL,          -- TRADE, NPC_BUY, NPC_SELL, MERCHANT_BUY, HDV_LIST, HDV_CANCEL, HDV_BUY,
                                              -- BANK_IN, BANK_OUT, TRUNK_IN, TRUNK_OUT, HERO_CHEST_IN/OUT, FIGHT_DROP,
                                              -- FIGHT_KAMAS, CRAFT_IN, CRAFT_OUT, FM, BREAK, PACK_OPEN, FLOOR_DROP,
                                              -- FLOOR_PICK, DESTROY, ADMIN, SCRIPT, CREATE, MERGE, SPLIT, REJECT
  canal        VARCHAR(8)  NOT NULL,          -- game / http8082 / timer / ia / admin / save
  thread       VARCHAR(48),
  compte_id    INT, perso_id INT, ip VARCHAR(45),
  objet_guid   INT,                           -- NULL pour un mouvement de kamas
  template_id  INT,
  qte_delta    INT,                           -- signe vu du conteneur source
  qte_avant    INT, qte_apres INT,
  guid_issu    INT,                           -- clone cree (SPLIT) ou stack absorbant (MERGE)
  src          VARCHAR(32),                   -- 'sac:123', 'banque:45', 'coffre:1000012345', 'hdv:7:listing:99', 'monde', 'sol:map:cell'
  dst          VARCHAR(32),
  kamas_delta  BIGINT, kamas_avant BIGINT, kamas_apres BIGINT,
  info         VARCHAR(255),                  -- paquet brut pour REJECT, prix HDV/marchand, etc.
  KEY (objet_guid), KEY (perso_id, ts), KEY (tx_id), KEY (type, ts)
) ENGINE=InnoDB;
```
Les paquets **rejetés** par une validation (quantité ≤ 0, quantité > stock, GUID non possédé, prix qui déborde, `amount` HDV invalide, double `EK`) sont journalisés en `REJECT` : c'est le meilleur signal d'une tentative.

### 3.3 Règles d'alerte
Un job toutes les 5 min (et un contrôle complet au démarrage, **avant** d'ouvrir le serveur) :

1. **Même GUID dans deux conteneurs** (critique) : parcourir `players.objets`, `players.storeObjets`, `banks.items`, `coffres.object`, `hdvs_items.itemID`, percepteurs, montures et pets. Un GUID présent deux fois : alerte, blocage des deux comptes, rapport.
2. **Objet apparu sans origine** : tout GUID présent dans un conteneur doit avoir un mouvement de création (`CREATE`, `FIGHT_DROP`, `CRAFT_OUT`, `NPC_BUY`, `PACK_OPEN`, `SPLIT`, `ADMIN`, `SCRIPT`) ou exister au dernier contrôle complet. Sinon : alerte.
3. **Conservation des quantités** par `(perso, template)` entre deux contrôles : `qte_maintenant − qte_avant = Σ qte_delta du journal`. Un écart non nul est une duplication ou une perte. Même règle globale par template : création − destruction.
4. **Kamas sans transaction** : pour chaque perso, chaque banque et chaque coffre, `kamas_maintenant − kamas_avant = Σ kamas_delta`. Masse monétaire totale (persos + banques + coffres + ventes HDV en cours) suivie par heure, avec les sources (combats, ventes PNJ) et les puits (achats PNJ, taxes) séparés.
5. **Valeurs impossibles** : quantité ≤ 0 ou > 100 000, kamas négatifs ou > 2³¹ (colonnes `int`), prix × quantité qui déborde, objet de GUID ≤ 0 dans un conteneur.
6. **Volumes anormaux** (seuils réglables) : kamas gagnés en 1 h > 5 × le percentile 99 du serveur ; plus de N échanges validés ou annulés par minute (forçage d'une course) ; plus de N appels `/heros/action` par seconde ; échanges très déséquilibrés entre comptes de la même IP ; plus de 3 `REJECT` en 10 min pour un même compte.
7. **Incohérence mémoire / base après sauvegarde** : après `WorldSave`, comparer quelques échantillons (`quantity` en base contre mémoire) ; un écart indique C1 ou M3.
8. **Commandes admin** : toute création d'objets ou de kamas par commande donne une ligne `ADMIN` avec l'auteur, la cible et les valeurs avant et après, et une notification.

Sortie des alertes : fichier `Logs/alertes.log`, message en jeu aux admins connectés, et commande admin `.journal <perso|guid> [heures]` pour consulter l'historique.

---

## 4. Ce qui est déjà bien fait
- **GUID uniques** : `AUTO_INCREMENT` de `world_objects` (`database/data/login/ObjectData.java:69-100`), stable après redémarrage. `World.addGameObject` n'écrase jamais un GUID existant (`game/world/World.java:226-230`).
- **Ramassage au sol atomique** : `ConcurrentHashMap.remove` dans `synchronized(cell)` (`area/map/GameMap.java:154`, `1498-1510`). Deux joueurs ne peuvent pas ramasser le même objet.
- **HDV** : listes protégées par `listingsLock` ; l'achat (contrôle du prix, débit qui vérifie son retour via `modKamasDisplay`, suppression de la vente) se fait dans une seule section (`hdv/BigStore.java:230-251`).
- **Échange joueur, contrôles à la validation** : `apply` revérifie l'existence, la position « non équipé », la possession (`hasItemGuid`) et ramène la quantité à ce qui reste (`PlayerExchange.java:184-224`). Un objet engagé puis déplacé (banque, destruction, FM, coffre de héros) n'est donc pas dupliqué par ce chemin. À l'ajout, la quantité est bornée à `stock − déjà engagé` et les valeurs ≤ 0 sont refusées (`GameClient.java:2768-2779`).
- **Une seule `exchangeAction` par joueur**, et `parseObjectPacket` bloque destruction, jet au sol et utilisation pendant une fenêtre ouverte (`GameClient.java:6102`) ; `movementObject` refuse d'équiper pendant un échange (l.6230).
- **Coffre de héros** : un seul ouvreur (`AbrakCoffreHeros.java:47-50`), refus si le héros est en combat ou en échange (l.76-82), opérations `synchronized` entre elles.
- `addKamas` refuse de rendre un solde négatif (`client/Player.java:2900-2905`) ; `setQuantity` ramène les valeurs négatives à 0 et journalise au-delà de 100 000 (`object/GameObject.java:270-278`).
- Fragments de brisage et résultats de FM écrits en base **tout de suite** (`GameClient.java:1981`, `job/JobAction.java:2211`). C'est exactement ce qu'il faut généraliser pour C1.
- Classeur de cartes écrit de façon atomique (fichier temporaire puis `move`, `command/AbrakClasseur.java:80-84`).
- Enchères par le chat désactivées (`GameClient.java:1000`), donc pas de débit concurrent de ce côté.

## 5. Interblocages
Graphe des verrous relevé : moniteur `GameClient` (`movementItemOrKamas`, `movementObject`) → moniteur de l'échange → `objects` du joueur ; classe `AbrakCoffreHeros` → moniteur `GameClient` du héros (`equiper`) ; classe `AbrakFm` → moniteur `JobAction` (`fusionner`) ; `listingsLock` → `objects`. Je n'ai trouvé aucun cycle : aucun chemin ne prend ces verrous dans l'ordre inverse, et un joueur ne peut être que dans un seul échange. Le correctif proposé (verrou par joueur) **en créera** un pour les échanges à deux : il faudra toujours verrouiller le joueur de plus petit id en premier.

## 6. Ce que je n'ai pas pu vérifier
- Rien n'a été exécuté : pas de serveur ni de base lancés, et aucune course reproduite. Les fenêtres temporelles sont estimées à la lecture (de quelques microsecondes à quelques millisecondes). Elles peuvent être forcées en boucle parce qu'une tentative ratée ne coûte rien.
- Le `sql_mode` réel de MariaDB (strict ou non), qui décide si M4 échoue ou tronque.
- Percepteurs (retraits concurrents de membres de guilde), enclos et montures (`IN_MOUNT`), cadeaux et boutique, récompenses de quêtes et objets donnés par les scripts Lua (`script/proxy/SPlayer.java`), `NpcExchangePets` et la résurrection de familiers : lus en partie seulement.
- Le thread exact qui termine chaque combat (réseau, IA ou minuterie) : je l'ai seulement constaté pour l'attribution des drops (`TimerWaiter`, `Fight.java:5212`).
- Le comportement côté client (la fenêtre 1.50 peut envoyer d'elle-même des paquets en rafale, ce qui rendrait E1 ou E4 accidentels).
- Le dossier `frigost/` (serveur séparé) n'a pas été audité.

## 7. Corrections appliquées — persistance

Branche `correctifs/persistance`. Compilation vérifiée (`outils/compile-check.sh` : GAME et LOGIN `javac exit: 0`). Rien n'a pu être exécuté contre une base : les requêtes SQL ont été relues contre les schémas de `base/`.

| Constat | Correction | Commit |
|---|---|---|
| **C1** quantités écrites toutes les 20 min, clones et listes tout de suite | `GameObject.setQuantity` / `setPosition` marquent l'objet « sale » (`database/ObjetsSales.java`). Toute écriture de liste vide d'abord ces objets : `PlayerData.update` / `updateObjets` dans **la même transaction** que la ligne du perso (même base `starloco_login`), `BankData`, `TrunkData`, `MountData`, `CollectorData`, `BigStoreListingData` juste avant leur `UPDATE`. La sauvegarde différée vide aussi la file toutes les 5 s. Un clone inséré sans liste reste orphelin (jamais chargé dans un conteneur) : plus de duplication possible par arrêt. | `e77af286` |
| **C1** fusion de piles : source supprimée tout de suite, hausse de la cible en mémoire | `ObjectData.delete` ne supprime plus immédiatement : la suppression est mise en file et écrite **dans la même transaction** que les quantités modifiées (mises à jour puis suppressions, par lots). | `e77af286` |
| **C1** déconnexion qui n'écrit pas les objets | `PlayerData.update` (appelé par `Account.disconnect`) écrit les objets sales et les objets du sac dont l'empreinte a changé dans sa transaction. | `e77af286` |
| **C1** arrêt `Stop-Process -Force` sans sauvegarde, hook d'arrêt qui ne sauvegarde pas | Hook d'arrêt : déconnexion des joueurs, `WorldSave`, sauvegardes différées, objets sales, `JournalMouvements.fermer()`. Le serveur surveille `serveur/game/arret.demande` (toutes les secondes) et appelle `Main.stop`. `scripts/Arreter.ps1` dépose ce fichier, attend jusqu'à 3 min et ne force qu'en dernier recours ; `Lancer-StarLoco.bat` efface une demande périmée. Ctrl+C dans la fenêtre du jeu sauvegarde aussi. | `31deb961` |
| Ordre d'écriture entre deux conteneurs (bases différentes) | Le conteneur qui **perd** l'objet est écrit en premier : retrait de banque (banque puis perso, avant l'inverse = duplication possible), dépôt en coffre (perso puis coffre, avant l'inverse). Un arrêt entre les deux écritures ne peut plus dupliquer. | `0344c25b` |
| **M3** sauvegarde du monde concurrente, `ConcurrentModificationException`, relance jusqu'à 10 fois | `WorldSave` : objets d'abord (seulement ceux qui ont changé), une erreur par élément est journalisée sans relancer la sauvegarde, copies sûres ; `World.accounts` / `players` en `ConcurrentHashMap`. `ObjetsSales.VERROU` sérialise toutes les écritures d'objets (plus de valeur périmée écrite après une plus récente). | `aec6a781` |
| **M3** tables MyISAM sans transaction | Tables d'état des joueurs en InnoDB, migrations `base/migrations/2026-12-persistance-1-login.sql` et `-2-game.sql`, schémas d'origine mis à jour. | `f6fd9c0c` |
| Crash pendant une sauvegarde | Les écritures liste + objets sont transactionnelles (rollback complet, les objets restent « sales » et seront réécrits) ; InnoDB se répare seul au redémarrage. | `e77af286`, `f6fd9c0c` |
| §6 alertes | Toute sauvegarde de perso ou d'objet en échec est écrite dans `logs/alertes.log` (`JournalMouvements.alerte`). | `e77af286` |

**Choix pour la sauvegarde par action** : les actions qui déplacent un objet ou des kamas entre deux conteneurs persistants (banque, coffre, coffre de héros, magasin, HDV, fin d'échange) restent écrites **immédiatement**, mais avec une écriture ciblée (`PlayerData.updateObjets` : kamas + listes + objets sales, une transaction) au lieu des 46 colonnes + guilde + monture + quêtes. Les actions qui ne déplacent rien entre conteneurs (équiper, carac, sorts, raccourcis, zaaps, canaux, téléportation, ouverture de banque) passent par `SauvegardeDifferee.planifier` : une sauvegarde complète au plus 5 s après, sur un thread dédié. Au pire, un arrêt brutal perd ces 5 s de progression, jamais un objet en double : équiper ne change que la position (objet sale) et une fusion au déséquipement est atomique (suppression + hausse dans la même transaction).

### Non corrigé (persistance)

| Point | Raison |
|---|---|
| Atomicité perso ↔ banque / coffre | `world_players` et `world_objects` sont dans `starloco_login`, `banks` et `coffres` dans `starloco_game` : deux pools, pas de transaction commune. Corrigé par l'ordre d'écriture (perte possible de l'objet en déplacement si arrêt brutal entre deux écritures de quelques ms, plus de duplication). Pour l'atomicité complète : mettre les deux bases sur le même serveur et écrire avec une seule connexion (noms qualifiés `starloco_game.banks`). |
| Échange entre joueurs (`PlayerExchange.java:234-235`) | Deux transactions successives (un perso puis l'autre) : un arrêt entre les deux peut perdre l'objet échangé, pas le dupliquer. Une transaction commune demanderait de toucher le code d'échange (périmètre de l'agent « verrous »). |
| Coffre de héros (`AbrakCoffreHeros.sauver`) | Écriture ciblée, mais même ordre pour dépôt et retrait (coffre puis héros) : un arrêt pile entre les deux écritures d'un **dépôt** peut encore dupliquer. Corriger demande un paramètre de sens aux 3 appelants, dans le code réécrit par l'agent « verrous ». |
| M3 état lu sans verrou pendant la sauvegarde | Les listes sont sérialisées hors du verrou d'écriture (pour ne jamais créer d'interblocage avec les verrous de jeu). Une écriture périmée reste possible si deux sauvegardes du même perso se croisent : c'est le verrou par joueur de l'agent « verrous » qui la supprime. |
| M4 `banks.kamas` / `coffres.kamas` en `int(11)` | Débordements : périmètre de l'agent « débordements ». |
| Clones orphelins | Un clone inséré dont la liste n'a jamais été écrite (arrêt brutal) reste une ligne `world_objects` sans conteneur : inoffensif, nettoyable par une requête de maintenance (non fournie, il faudrait parcourir toutes les listes). |
| Sauvegardes complètes restantes | Environ 35 appels `PlayerData.update` rares (montures, enclos, alignement, mariage, cadeaux…) gardent la sauvegarde complète immédiate : correcte, seulement plus coûteuse. |

---

## Corrections appliquées — débordements et journal

Branche `correctifs/debordements`. Rien n'a été exécuté (pas de base) : chaque changement a été relu et le serveur compile (`outils/compile-check.sh` : GAME et LOGIN `javac exit: 0`).
Bornes communes dans `kernel/Montants.java` : `KAMAS_MAX = 2 000 000 000` (tient dans les colonnes `int(11)` de la base, cf. M4), `QUANTITE_MAX = 100 000`, `prixTotal(unitaire, quantité)` en `long` avec `Math.multiplyExact` (renvoie −1 si négatif, débordement ou > `KAMAS_MAX`).

| Constat | Correction | Commit |
|---|---|---|
| Journal sans règles d'alerte (E8, §3.3) | `JournalMouvements` : règles sur le thread du journal (paquets rejetés, gains anormaux par minute, valeurs impossibles, même guid dans deux conteneurs), méthode `rejet(...)`, file vidée à l'arrêt de la JVM. Signatures `objet`/`kamas`/`alerte`/`fermer` inchangées. | `72a268ee`, `ba986bac` |
| **C2** marchand : `int price = prix × qua` débordait, quantité ramenée au stock sans recalcul, débit ignoré | Prix en `long` calculé **après** avoir ramené la quantité au stock, refus si débordement ; débit de l'acheteur vérifié **avant** tout transfert (remboursé si le transfert échoue), crédit du vendeur vérifié ; objet empilé : l'objet du marchand ne reste plus orphelin. | `9873725f` |
| Prix de boutique, d'HDV, d'enclos, de maison sans plafond ; prix négatifs d'enclos/maison (l'acheteur gagnait des kamas) | Prix bornés à `]0, KAMAS_MAX]` (enclos/maison : `[0, KAMAS_MAX]`) ; achat d'enclos/maison par `addKamas` vérifié. | `9873725f` |
| `addKamas` sans plafond ; `setKamas` / `setBankKamas` acceptaient tout | `addKamas` refuse un gain qui dépasse `KAMAS_MAX` (et `Long.MIN_VALUE`) ; `setKamas` et `Account.setBankKamas` ramènent la valeur dans `[0, KAMAS_MAX]` avec une alerte `KAMAS_HORS_BORNES`. | `9873725f` |
| **M1** HDV : taxe avant contrôle, lot `amount=4` → lot `null` qui casse l'HDV, objet perdu si `addEntry` échoue, objet équipé ou pris hors du sac | Lot limité à 1/2/3, quantité du lot cohérente (1/10/100), objet pris **dans le sac** et non équipé, taxe en `long` prélevée **après** l'enregistrement, objet rendu si l'enregistrement échoue ; achat HDV : lot/prix invalides refusés. | `9873725f` |
| **F4** HDV : objet acheté empilé → objet orphelin | `if (!addItem) removeGameObject` ; crédit de la banque du vendeur plafonné. | `9873725f` |
| Échange PNJ (troc / rachat) : quantité ramenée au stock mais le PNJ donnait tout ; **les kamas proposés au PNJ n'étaient jamais débités** ; rachat sans borne | Tout est revérifié avant d'appliquer (objets présents, non équipés, quantités, kamas) ; sinon refus sans rien bouger ; kamas proposés débités ; gains crédités par `addKamas`. | `9873725f` |
| **F1** vente au PNJ partout, objet équipé, prix `int` | Vente seulement en `TRADING_WITH_NPC`, objet du sac non équipé, prix en `long` borné. | `9873725f` |
| Déplacement / division de stack / nourrir la monture : quantité négative faisait **grossir** le stack | `movementObject` refuse `quantité <= 0`. `removeItem(guid, n, …)`, `removeItemByTemplateId` et `consumeCurrency` refusent les quantités négatives. | `9873725f`, `1d1bf454` |
| Percepteur : kamas retirés même si le crédit échoue | Le percepteur n'est débité que si le crédit du joueur réussit. | `9873725f` |
| **F3** potion d'autopilote utilisable pendant un échange | Autopilote seulement sans fenêtre ouverte (les paquets gardent leur propre contrôle). | `9873725f` |
| **C3** craft sécurisé : quantité négative de paiement → création d'objets | Paquet refusé si quantité `<= 0` ou objet hors du sac du client ; `CraftSecure` borne la quantité au stack moins ce qui est déjà engagé dans les deux paiements ; `giveObjects` ignore les quantités `<= 0`. | `db8cdfd4` |
| **E2** paiement en kamas du craft sécurisé : artisan crédité avant le débit | Débit du client d'abord, crédit de l'artisan seulement si le débit a réussi (alerte sinon). | `db8cdfd4` |
| **M6** (partie) craft : ingrédients consommés un par un, perte au premier manquant | Craft et craft sécurisé vérifient **tous** les ingrédients avant d'en retirer un. | `db8cdfd4` |
| Taxe de marchand : `storeAllBuy` en `int` débordait | Somme en `long`. | `58940dce` |
| Achat par script Lua (`tryBuyItem`) : `int` qui débordait | Prix en `long` (`prixTotal`), quantité > 0. | `1d1bf454` |
| Commande admin `ITEM` sans plafond | Quantité plafonnée à 100 000. | `1d1bf454` |
| Journal absent sur les drops, l'HDV, les marchands, les PNJ, le craft, la FM, la destruction, l'admin, les paquets, le recycleur | Lignes `JournalMouvements` sur : drops et kamas de fin de combat (y compris vers le maître en mode héros), HDV (mise en vente, retrait, achat), marchand, PNJ (achat, vente, troc, rachat, script), craft / craft sécurisé (ingrédients, objet créé, paiements), FM (runes consommées, résultat), brisage, destruction, paquets / fragments / cartes / recycleur, objets qui donnent des kamas, percepteur, enclos, maisons, commandes admin `KAMAS`, `ITEM`, `ITEMSET`, `ITEMQUEST`. | `9873725f`, `db8cdfd4`, `1d1bf454`, `58940dce` |

### Non corrigé (et pourquoi)

- **Échange joueur ↔ joueur, banque, coffres, coffre de héros** (E1, C4, E3, kamas de la banque et des coffres, journal de ces chemins) : périmètre de l'agent « verrous », qui réécrit cette logique. Les entrées des paquets d'échange étaient déjà validées (quantité > 0, `numb < 0` refusé) ; la banque et les coffres passent quand même par `setKamas` / `setBankKamas`, désormais bornés.
- **Courses entre threads** (E4, E5, E6, M7) : verrous, autre agent. Les contrôles ajoutés ici (débit vérifié, revérification avant d'appliquer) réduisent les cas mais ne remplacent pas un verrou par joueur.
- **C1, M2, M3, M4** (persistance, clones insérés avant la source, colonnes `int`) : agent « persistance ». `KAMAS_MAX` est choisi pour tenir dans les colonnes actuelles.
- **Échanges PNJ de familiers** (`PlayerExchange.NpcExchangePets` / `NpcRessurectPets`) : dans le fichier réécrit par l'agent « verrous » ; ils ne déplacent pas de kamas à la validation, pas de création constatée.
- **M6** (reste) : verrou de l'atelier entre thread réseau, HTTP et `TimerWaiter`, et cumul des quantités de deux stacks du même modèle : demande une refonte de `JobAction`.
- **F2** (jet au sol qui perd l'objet si deux joueurs visent la même case) : logique de carte, hors débordements.
- **Fusion de carte brillante** (`AbrakClasseur.fusionner`) : la carte est rangée avant le retrait des exemplaires ; si le retrait échoue, une alerte `CARTE_BRILLANTE_SANS_COUT` est écrite, mais l'ordre n'est pas inversé (le classeur est un fichier, pas de retour arrière simple).
- **Règles d'alerte qui demandent une base** (§3.3 : conservation des quantités, objet sans origine, comparaison mémoire/base après sauvegarde, masse monétaire) : impossibles sans base ni contrôle complet au démarrage. La règle « même guid dans deux conteneurs » est faite à bas coût, à partir du journal seulement (voir plus bas).
- Le journal est un fichier texte, pas la table InnoDB proposée au §3.2 (pas de base).

### Format de `logs/mouvements.log`

Une ligne par mouvement, champs séparés par des tabulations, écrite par un thread à part (`journal-mouvements`), dans le dossier `logs/` du répertoire de lancement du serveur :

```
date	type	origine	destination	objetGuid	templateId	quantite	kamas	detail
2026-12-20 14:03:11.512	MARCHAND	marchand:12	perso:34	88123	1557	5	0	achat pour 25000 k
2026-12-20 14:03:11.512	MARCHAND	perso:34	perso:12	-1	-1	0	25000	achat de 5 x 1557
```

- `date` : `yyyy-MM-dd HH:mm:ss.SSS` (heure du PC).
- `type` : `DROP`, `HDV`, `MARCHAND`, `PNJ`, `CRAFT`, `FM`, `BRISAGE`, `SUPPRESSION`, `PAQUET`, `RECYCLEUR`, `ADMIN`, `OBJET`, `PERCEPTEUR`, `ENCLOS`, `MAISON` (et, par l'agent « verrous » : `ECHANGE`, `BANQUE`, `COFFRE`, `COFFRE_HEROS`).
- `origine` / `destination` : `perso:<id>`, `banque:<compte>`, `coffre:<id>`, `coffreHeros:<compte>`, `marchand:<perso>`, `hdv:<id>`, `pnj:<modèle>` (`pnj:vente`, `pnj:script`), `percepteur:<id>`, `monde` (apparition : drop, craft, admin, paquet), `neant` (destruction, consommation).
- `objetGuid` / `templateId` / `quantite` : `-1` / `-1` / `0` pour un mouvement de kamas seul ; `objetGuid = -1` quand l'objet exact n'est pas connu (achat PNJ empilé, cartes retirées par modèle, paiement partiel d'un stack).
- `quantite` et `kamas` sont toujours positifs : le sens est donné par `origine → destination`.
- Pour un déplacement partiel d'un stack, on journalise le guid de l'objet qui **arrive** (le clone), pas celui qui reste dans l'origine.

### Format de `logs/alertes.log`

`date<TAB>CODE<TAB>…` ; les champs suivants dépendent du code :

| Code | Déclencheur | Champs |
|---|---|---|
| `REJET` | paquet client refusé par une validation (quantité ≤ 0 ou > 100 000, objet hors du sac, prix qui déborde, lot HDV invalide, échange PNJ incohérent…) | `perso:<id>`, `compte:<id>`, `ip:<ip>`, raison, paquet brut |
| `REJETS_REPETES` | plus de 3 rejets en 10 min pour un même perso (une seule ligne par franchissement) — réglable `-Djournal.rejets10min=N` | `perso`, `compte`, `ip`, nombre |
| `GAIN_KAMAS_ANORMAL` | plus de 5 000 000 k reçus en une minute par un même conteneur depuis une source (`monde`, `pnj`, `hdv`…, pas un autre joueur) — `-Djournal.kamasMinute=N` | destination, total, dernier mouvement |
| `GAIN_OBJETS_ANORMAL` | plus de 20 000 objets reçus en une minute depuis une source — `-Djournal.objetsMinute=N` | destination, total, dernier mouvement |
| `VALEUR_IMPOSSIBLE` | mouvement journalisé avec quantité ≤ 0 ou > 100 000, ou kamas < 0 ou > `KAMAS_MAX` | type, trajet, valeurs |
| `GUID_INVALIDE` | guid 0 ou < −1 dans un mouvement | type, trajet, guid |
| `GUID_DEUX_CONTENEURS` | un guid quitte un conteneur alors que le dernier mouvement connu l'avait fait arriver dans un **autre** conteneur (200 000 derniers guid suivis en mémoire, perdu au redémarrage) : signe d'un même objet référencé à deux endroits — « à vérifier » | type, guid, modèle, les deux conteneurs |
| `KAMAS_PLAFOND` | `addKamas` refuse un gain qui ferait dépasser `KAMAS_MAX` | perso, gain, solde |
| `KAMAS_HORS_BORNES` | `setKamas` / `setBankKamas` reçoit une valeur négative ou > `KAMAS_MAX` (ramenée dans les bornes) | perso ou banque, valeur |
| `MARCHAND_CREDIT_ECHOUE`, `HDV_CREDIT_PLAFOND`, `HDV_TAXE_ECHOUEE`, `CRAFT_SECURISE_PAIEMENT_ECHOUE`, `CARTE_BRILLANTE_SANS_COUT` | un débit ou un crédit attendu n'a pas pu se faire | joueurs, montant |

Les alertes sont écrites dans le fichier seulement (pas de message en jeu aux admins, pas de commande `.journal`).

---

## 8. Corrections appliquées — verrous

Branche `correctifs/verrous`. Compilation vérifiée (`outils/compile-check.sh` : GAME et LOGIN javac exit 0). Rien n'a pu être exécuté (pas de base) : chaque verrou a été relu pour l'ordre de prise.

### Modèle de verrouillage (`kernel/Verrous.java`)
- Un `ReentrantLock` par joueur (id du perso), un par conteneur partagé (coffre de maison, coffre de héros, percepteur). Utilisation en `try (Verrous.Prise v = Verrous.joueur(p)) { … }`.
- **Ordre de prise, toujours de haut en bas** :
  0. moniteurs existants de haut niveau : `GameClient` (méthodes `synchronized`), classe `AbrakCoffreHeros`, classe `AbrakFm` ;
  1. verrous de joueurs : `Verrous.joueurs(a, b)` prend **le plus petit id d'abord** ; un thread qui tient un joueur n'en prend jamais un second ailleurs ;
  2. verrou d'un coffre (`Verrous.coffre`, `Verrous.joueurEtCoffre`) : un seul à la fois ;
  3. moniteurs internes feuilles : échange (`PlayerExchange`, `CraftSecure`, `NpcExchange`), `JobAction`, `listingsLock` de l'HDV, `Player` (`addKamas`/`setKamas`), `Account` (`ajouterBankKamas`).
- Aucun code exécuté sous un verrou de joueur n'appelle une méthode `synchronized` d'un `GameClient`, ni `AbrakCoffreHeros`/`AbrakFm` (vérifié pour chaque section ; `GameClient.send` n'est pas `synchronized`). Les fenêtres d'un héros sans fenêtre sont fermées **avant** la prise des verrous du coffre de héros.
- Filet de sécurité : chaque prise attend au plus 5 s ; au-delà, alerte dans `logs/alertes.log` et `IllegalStateException` levée **avant** toute modification. Un interblocage oublié devient un refus d'action, jamais un serveur figé.

### Constat → correction → commit

| Constat | Correction | Commit |
|---|---|---|
| C4 coffres partagés | `Trunk.addInTrunk/removeFromTrunk` sous joueur puis coffre ; kamas du coffre (`GameClient`, `EMG` en `IN_TRUNK`) sous le verrou du coffre ; `AbrakCoffreHeros.kamas/deposer/retirer` (HTTP 8082) sous joueur (héros) puis coffre, avec revérification à l'intérieur. Débit vérifié (`addKamas`) avant crédit. Objets du coffre en `ConcurrentHashMap`. Achat de maison : coffres vidés sous leur verrou. | `9557fbe0`, `14a1cea1`, `d0b8f6b1` |
| E1 échange joueur | `ready()` prend les verrous des deux joueurs puis `Exchange.toogleOkEtAppliquer` (accepter + appliquer dans une seule section). État `termine` : plus d'ajout, de retrait, de kamas ni de seconde application. `apply` revérifie possession, position « non équipé », quantité et kamas des deux côtés avant toute modification (refus = acceptations retirées + alerte) ; débits avant crédits ; si un débit échoue, rien n'est crédité (le premier débit est rendu). | `d80e51d6`, `14a1cea1` |
| E2 craft sécurisé | Paiement vérifié avant le craft ; débit du client avant crédit de l'artisan ; `setPayKamas`/`setPayItems` `synchronized` ; validation sous les verrous des deux joueurs. | `d80e51d6` |
| E3 banque + HTTP 8082 | `Player.addInBank/removeFromBank` sous le verrou du joueur (pris aussi par `AbrakFm.deplacerRunes/appliquerRune/transferer`) ; banque du compte en `CopyOnWriteArrayList`. Refus des runes HTTP si des objets sont engagés dans une fenêtre d'échange. | `d0b8f6b1` |
| E4 brisage répété | Section de brisage de `ready()` sous le verrou du joueur (EK réseau et `TimerWaiter`), avec revérification que le concasseur est toujours ouvert. | `14a1cea1` |
| E5 mises à jour perdues | Drops différés de fin de combat sous les verrous du gagnant et du receveur (maître) ; craft et craft répété sous le verrou du joueur avant le `JobAction` ; `Player.addKamas/setKamas` atomiques ; `Account.ajouterBankKamas` atomique pour les crédits venant d'un autre thread (HDV, vente de maison, enclos, enchères, coût de banque) et pour les dépôts/retraits de kamas en banque. | `373adeb2`, `d0b8f6b1`, `14a1cea1` |
| E6 boutique de marchand | Achat sous les verrous de l'acheteur et du vendeur (ordre des id) : le second acheteur ne voit plus l'objet. | `14a1cea1` |
| M5 `equiper` du coffre de héros | Nouveau `GameClient.movementObjectCoffreHeros` : autorise l'équipement coffre de héros ouvert sans toucher à `exchangeAction`. | `14a1cea1` |
| M6 atelier concurrent | Verrou du joueur pris par le thread réseau (ajout d'ingrédients), `TimerWaiter` (craft, craft répété) et HTTP (forgemagie), toujours avant le moniteur du `JobAction`. | `373adeb2`, `d0b8f6b1` |
| M7 `objects` en `HashMap` | Sac du joueur en `ConcurrentHashMap` (plus de `ConcurrentModificationException` à la sauvegarde ou depuis HTTP). | `d0b8f6b1` |
| F1 vente PNJ | `ES` refusé hors d'un PNJ marchand (alerte journalisée) et pour un objet équipé ; sous le verrou du joueur. | `14a1cea1` |
| F2 jet au sol | La case est réservée (`tryDropItem`) avant de retirer l'objet du sac ; en cas d'échec, rien n'est perdu (le clone partiel est supprimé). | `14a1cea1` |
| F3 objet engagé consommé | Contrôle « fenêtre d'échange ouverte » placé avant les utilisations Abrak (paquets, potion d'autopilote). | `14a1cea1` |
| F5 journal de l'échange | Journal `ECHANGE` écrit après le transfert, avec les quantités réellement transférées. | `d80e51d6` |
| F6 `isPodsOK` | Objet détruit pendant l'échange ignoré (plus de NPE) ; `apply` le refuse. `NpcExchange.apply` : même NPE corrigée. | `d80e51d6` |
| Objet engagé dans un échange | Bloqué pour : équipement (déjà), destruction / jet / utilisation (F3), vente PNJ (F1), banque HTTP (E3), coffre de héros HTTP (déjà : héros « occupé »). Validation finale sous verrous des deux joueurs. | `14a1cea1`, `d0b8f6b1` |
| Percepteur (non listé) | Retrait de kamas et d'objets d'un percepteur sous le verrou du percepteur (deux membres de guilde). | `14a1cea1` |
| Audit 3 : collections du monde | `World.accounts` / `World.players` en `ConcurrentHashMap` ; ensembles d'acteurs par case en `ConcurrentHashMap.newKeySet()`. | `be46da28` |
| E8 journal | `JournalMouvements.objet/kamas` appelés pour : échange, coffre et coffre de héros (réseau et HTTP), banque (objets, kamas, coût FM), marchand, achat/vente/échange PNJ, achat HDV, percepteur, maison, enclos, craft sécurisé, jet au sol. `JournalMouvements.alerte` pour : échange refusé à la validation, validation d'un échange terminé, craft sécurisé non payable, `ES` hors PNJ, attente de verrou dépassée. | tous |

### Non corrigé (et pourquoi)
- **C1, M2, M3, M4** : hors de cette branche, traités par la branche persistance (§7). Les verrous par joueur sont prêts pour que la sauvegarde les prenne pendant la lecture d'un joueur (M3).
- **C2, C3, M1** : hors de cette branche, traités par la branche débordements (section suivante du §7). Les verrous ont été posés autour (marchand, craft sécurisé, HDV) sans toucher à ces validations.
- **E7** (coffre de héros identifié par l'IP) : changer l'identifiant (compte du maître) rendrait inaccessibles les coffres existants et touche à l'authentification de l'API 8082 (agent sécurité) ; décision de conception à prendre avec l'utilisateur.
- **E3, coût de banque** : `/fm/runes` et la pose de rune depuis la banque restent gratuits ; c'est un choix de jeu (fonction Abrak), pas une course.
- **M6, logique du craft** : « vérifier tous les ingrédients avant de consommer » et « additionner les quantités par modèle » demandent de réécrire `JobAction.craft` (2 500 lignes, forgemagie comprise) : non fait sans pouvoir tester.
- **F4** (HDV : objet de la vente orphelin quand il s'empile) : correctif simple mais il supprime une ligne `world_objects` ; laissé à l'agent persistance pour rester cohérent avec C1.
- **Scripts Lua, quêtes, cadeaux, montures (`IN_MOUNT`), percepteurs en combat** : ils modifient l'inventaire sans prendre le verrou du joueur. Ils s'exécutent sur le thread réseau du joueur (sauf exceptions non vérifiées), donc le risque est faible ; à reprendre avec `Verrous.joueur(p)` si un chemin hors thread réseau est trouvé.
- **Combats manipulés en parallèle** (IA, `TimerWaiter`, threads réseau sur `Fight`) : hors périmètre (fight/ia confié à un autre agent) ; seuls les drops et les kamas de fin de combat passent maintenant par les verrous des joueurs.

### Fusion avec `correctifs-audits` (persistance, débordements, sécurité, performances)
- Bornes de kamas conservées sous verrou : `Player.addKamas/setKamas` et `Account.setBankKamas` sont `synchronized` **et** plafonnés (`Montants`) ; `Account.ajouterBankKamas` refuse un dépassement du plafond, `Account.crediterBankKamasPlafonne` crédite atomiquement en tronquant au plafond (HDV, maison, enclos, enchères) avec alerte.
- Dépôt / retrait de kamas en banque et au coffre : si le crédit est refusé (plafond), le débit est annulé, rien ne bouge. Validation d'échange : refus si un des deux dépasserait le plafond (aucun crédit ne peut échouer après les débits).
- Coffre de héros : le point persistance « même ordre d'écriture pour dépôt et retrait » est réglé : `AbrakCoffreHeros.sauver(t, h, depot)` écrit le héros puis le coffre pour un dépôt, le coffre puis le héros pour un retrait.
- Journal : un seul enregistrement par mouvement (vente PNJ journalisée par `Player.sellItem`, achat HDV par `BigStore.buyItem`, échange PNJ par `NpcExchange`, marchand et achat PNJ par la version débordements).
