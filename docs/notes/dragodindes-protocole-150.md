---
name: dragodindes-protocole-150
description: "les paquets monture StarLoco etaient en 1.29 ; portage vers le client 1.50 (Rp, ECK16, Ef*) + import des 8 dragodindes Abrak"
metadata:
  node_type: memory
  type: project
  originSessionId: df2e28ac-db27-42c2-9447-fc6780eef600
  modified: 2026-12-14T19:12:08.300Z
---

Les dragodindes ne marchaient pas car les paquets monture de StarLoco etaient au format ancien (1.29), pas celui du client 1.50 (RetroClient `src/classes/dofus/aks/Mount.as` + `Exchange.as`). Reference verifiee : le client 1.50 ET la capture Abrak (`%APPDATA%\Godot\app_userdata\Abrak Retro\logs\*.log`, paquets en clair `<< ...`).

Formats attendus par le client 1.50 (corriges le 2026-12-14, serveur `C:\DofusLocal\serveur\game`) :
- `Rp<mapId>|owner;price;size;maxObj;guild;emblem;instance` (avant il manquait `mapId|` et `;instance` -> enclos jamais enregistre). `GAME_SEND_Rp_PACKET`.
- Etable = `ECK16|<etable>~<enclos>~<certificats>` (3 sections ; `onCreate` case 16). `Player.openMountPark`.
- Ajout/retrait monture dans un onglet = `Ef<tab><op><data>` : tab 0=inventaire(certif), 1=etable, 2=enclos, 3=montee ; op `+`/`~`/`-`. PAS de `Ee` cote client. `SocketManager.GAME_SEND_MOUNT_TAB`.
- Entrant (client->serveur) : `Efm<de>|<vers>|<id>` deplacer, `Efc`, `Eff`, `EfF`, `Efr`. Gere par `GameClient.mountExchange/mountMove/...` (route depuis parseExchangePacket case 'f'). L'ancien `putInInventory`/`putInMountPark` (R-protocole) est mort avec le 1.50.
- `Mount.parse()` : ajoute champ [21]=isMine, [22]=ownerName (sinon drag bloque).

Piege corrige : en quittant une etable (ExchangeAction.IN_MOUNTPARK), le serveur supprimait tout objet type 97 sans monture -> detruisait le Mimibiote (objet 4052, 995=0). Desormais supprime seulement un certificat avec 995 != 0 pointant vers une monture disparue.

Import : 8 dragodindes Turquoise (color 15 = gen 7 ; montable car maturity=maxMaturity=7000) equipees sur Perso1/Heros1/Heros2/Heros3 (10001-3,10007) et Heros4/dos/res/quatro (10004-6,10008). SQL dans `sauvegardes\dragodindes-*\`. A appliquer SERVEUR ARRETE (sinon WorldSave ecrase world_players.mount). Stats recalculees par `getMountStats`, donc seules les colonnes scalaires comptent.

Portee du 14/12 : voir + equiper + monter. Elevage/reproduction en enclos (checkBaby) non retouche. Voir [[abrak-reference-pour-tout]], [[import-perso-morphmode-obligatoire]].
