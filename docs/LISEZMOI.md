# Serveur Dofus Retro local (StarLoco) — mode d'emploi

> Serveur solo, sur ce PC uniquement. Contraire aux CGU d'Ankama : à garder pour toi, jamais partagé ni monétisé.

Ce guide remplace l'ancien (Araknemu + client Abrak), qui ne pouvait pas marcher :
Araknemu n'a aucune donnée de jeu, et le client Abrak est une appli chiffrée qui ne parle qu'aux serveurs Abrak.

## Ce qui est installé

| Dossier | Contenu |
|---|---|
| `client\` | Client Dofus Retro 1.39.8 fourni par StarLoco, déjà réglé sur `127.0.0.1:450` |
| `serveur\login\` | Serveur de connexion (port 450) + `login.config.properties` |
| `serveur\game\` | Serveur de jeu v1.0.6 (port 5555) + `game.config.properties` |
| `web\lang\` | Fichiers « lang » lus par le client, servis sur `http://127.0.0.1/` |
| `outils\` | Java 21 (Temurin) et MariaDB 11.4, versions portables |
| `donnees\mariadb\` | La base de données (comptes, persos, monde) |
| `secrets\` | Mots de passe générés de la base. **Ne pas partager.** |
| `logs\` | Journaux : `login.log`, `game.log`, `lang.log`, `mariadb.log` (utiles en cas de souci) |

Rien n'est installé dans Windows : supprimer `C:\DofusLocal` enlève tout.

## Jouer

1. Double-clique **`Lancer-StarLoco.bat`**. Quatre fenêtres s'ouvrent (base, lang, connexion, jeu).
   Attends que **« StarLoco - Jeu »** affiche `The server is ready`.
2. La première fois : double-clique **`Creer-compte.bat`** et choisis nom de compte, pseudo, mot de passe.
   (Comptes d'exemple déjà présents : `test` / `test`.)
3. Lance **`client\Dofus Retro.exe`**.
   S'il réclame le launcher Ankama ou Zaap, essaie `client\resources\app\retroclient\Dofus.exe`.
4. Pare-feu Windows qui pose une question pour Java ou Python : **Annuler**. Le jeu marche quand même en local.

Pour arrêter : **ferme d'abord le client** (ton perso est sauvegardé à la déconnexion), puis double-clique **`Arreter-StarLoco.bat`**.

## Régler les taux

Ouvre `serveur\game\game.config.properties` avec le Bloc-notes, change les valeurs, puis relance le serveur :

```
system.server.game.rate.xp 1          # XP
system.server.game.rate.drop 1        # drop
system.server.game.rate.kamas 1       # kamas
system.server.game.rate.job 1         # métiers
system.server.game.rate.fm 1          # forgemagie
system.server.game.rate.honor 1       # honneur
system.server.game.start.level 1      # niveau des nouveaux persos
system.server.game.start.kamas 0      # kamas de départ
system.server.game.allZaap false      # true = tous les zaaps connus
system.server.game.allEmotes false    # true = toutes les émotes
system.server.game.timeByTurn 30      # secondes par tour en combat
```

Les taux sont des **nombres entiers** (`2`, pas `1.5`).

## Sauvegarder

Serveur arrêté, copie le dossier `donnees\mariadb\` ailleurs. Pour restaurer : remets-le à sa place.

## Sécurité

- La base n'écoute que sur ce PC (`127.0.0.1`). N'ouvre aucun port sur ta box.
- Le client et les `.jar` viennent des dépôts GitHub officiels de StarLoco et ont été analysés par Windows Defender (aucune menace), mais ce sont des programmes compilés qu'on ne peut pas relire.
- N'utilise pas ici le mot de passe de ton compte Ankama ou d'un autre compte.

## Dépannage

| Problème | Piste |
|---|---|
| Fenêtre « Jeu » boucle sur `Config : ... reloading` | Une ligne manque dans `game.config.properties` : relance `scripts\Ecrire-configs.ps1 -Force` (remet les taux à 1) |
| `Communications link failure` / erreur de base | La fenêtre « Base de données » est fermée : relance `Lancer-StarLoco.bat` |
| Client : « version incorrecte » | Baisser `system.server.login.version` dans `serveur\login\login.config.properties` |
| Client bloqué au chargement / écran noir | La fenêtre « Fichiers lang » doit être ouverte ; teste `http://127.0.0.1/lang/versions_fr.txt` dans un navigateur |
| Mot de passe refusé | Relance `Creer-compte.bat` avec le même nom de compte pour le redéfinir |

Sources : github.com/StarLoco (Login v1.0.1, Game v1.0.6, Client, Web).
