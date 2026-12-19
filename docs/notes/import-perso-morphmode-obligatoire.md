---
name: import-perso-morphmode-obligatoire
description: import de persos Abrak doit remplir morphMode sinon crash / by zero et inventaire ecrase a la connexion
metadata:
  node_type: memory
  type: feedback
  originSessionId: 4bde9215-8917-4f14-a1ef-5d8c470deace
  modified: 2026-12-14T13:09:27.976Z
---

Quand on importe un perso Abrak dans `world_players` (outil [[extraction-perso-abrak-log]], `importer.py`/`comptes_perso.py`), la colonne `morphMode` DOIT valoir `'0;0'` (pas NULL).

**Why:** dans `Player.java` (~ligne 379) le constructeur fait `morphMode.equals("")` sans test null. `morphMode` NULL → NullPointerException (loggee sur stderr, PAS dans game.log) → le calcul de `maxPdv` (ligne 450) et `parseObjects` sont sautes → `maxPdv=0`. A la deconnexion `get_pdvper` fait `100*curPdv/maxPdv` → `ArithmeticException: / by zero` (visible dans game.log via `PlayerData.update`), et la sauvegarde ecrit un inventaire vide (`objets` = un seul id type `4883|`) : le perso qui tente de se connecter perd son equipement.

**How to apply:** l'INSERT d'`importer.py` ajoute deja `,morphMode) VALUES (...,'0;0')` (corrige le 2026-12-14). Verifier ce champ apres tout import. Les objets ne sont pas perdus (ils restent dans `world_objects`) : on restaure la colonne `objets` depuis `import.sql`. Toujours faire la reparation DB serveur de jeu ARRETE (il recache les lignes et reecrit a la deconnexion). Cas perso1/compte traite : sauvegarde dans `sauvegardes/perso1-team-secours-20261214-135618/`.

**2e piege (mode heros) :** les comptes crees par `comptes_perso.py` avaient `lastIP=NULL`. Or l'interface mode heros (`AbrakHeros.java`, page web port 8082) ne liste les heros recuperables que via `world_accounts.lastIP = IP du maitre` (requete `PlayerData.abrakPersosDeIp`, ligne ~405). NULL/'' => heros invisibles, impossible a recuperer. Fix : `UPDATE world_accounts SET lastIP='127.0.0.1'` sur les comptes transferes (serveur peut rester allume, cache 15 s). `comptes_perso.py` corrige le 2026-12-14 pour creer les comptes avec `lastIP='127.0.0.1'`.

**3e piège (zaaps) :** Un perso **transféré/importé** (outil `outils/abrak/extraction-perso/importer.py`, ids ≥ 10001) ne peut pas prendre les zaaps : l'INSERT dans `world_players` ne remplissait pas la colonne `zaaps` → défaut `''` = aucun zaap découvert. Le serveur a `allZaap=false` (`game.config.properties`), donc il ne donne PAS les zaaps à la création non plus ; les persos normaux les découvrent en marchant dessus (`verifAndAddZaap`), un transféré n'a jamais marché ici.

**Why:** l'utilisateur veut « tous les zaaps lors d'un transfert » (comme Abrak où le perso les avait déjà).

**How to apply:** `importer.py` remplit maintenant `zaaps` = tous les zaaps du serveur = cartes dont le Lua a un `zaapCell` (~33, fonction `_liste_zaaps()`). Pour les persos déjà transférés : `UPDATE starloco_login.world_players SET zaaps='<liste>' WHERE id>=10001` (fait le 14/12 pour 10001-10009). Les **zaapis** n'ont PAS de liste par joueur (serveur : `openZaapiMenu` lit `Constant.ZAAPI` selon la zone Bonta/Brakmar) → rien à corriger en base, ils marchent dès que le perso peut zaaper jusqu'à la ville.
