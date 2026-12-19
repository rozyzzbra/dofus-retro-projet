# DofusLocal — carte rapide

Serveur Dofus Retro solo (StarLoco) + client 1.50 (`C:\RetroClient`). Règle : **Abrak = référence** pour les valeurs (voir mémoire).
Pour créer du contenu (donjons, monstres, sorts, PNJ) : charger la skill `contenu-retro` (dans `.claude\skills\`).

## Notes partagées (mémoire commune à tous les comptes Claude)
`docs\notes\INDEX.md` liste les règles, décisions et pièges (Abrak = référence, import de persos, IA monstres…). Lire l'index, ouvrir seulement la note utile.
**Écrire toute nouvelle leçon durable dans `docs\notes\`** (un fichier par sujet + une ligne dans INDEX.md), pas dans la mémoire personnelle du compte.

## Où chercher
| Dossier | Contenu |
|---|---|
| `serveur\game\` | Serveur de jeu (port 5555) : `src\` (Java), `game.jar`, `game.config.properties`, `data\` (Lua) |
| `serveur\game\abrak-*.txt` | Données lues par le serveur au démarrage (pano-drops, cartes, raccourcis, autopilote…) : ne pas déplacer |
| `serveur\login\` | Serveur de connexion (port 450) |
| `donnees\mariadb\` | Base de données (ne pas fouiller : requêtes SQL via `outils\base\q.sh` / `qf.sh`, dump `dump.sh`) |
| `web\` | Site + lang servis au client (`web\lang` = 1.39, `web\v150\lang` = 1.50), launchers HTML |
| `creations\donjons\` | merkator, mercator (dessins), sakai, sakai-abrak, frigost, pandocre, valgivre, hell-mina, cochon-tot, punk, xa, donjons-abrak (générateur global) |
| `creations\monde\` | cartes (salles par id), cartes-abrak, carte_monde, sakai-ile, decor-abrak |
| `creations\objets\` | cartes-paquets (Lainu), forgemagie, abrak-inventaire |
| `creations\monstres\` | abrak-monstres, tynril-ia.sql |
| `creations\systemes\` | abrak-mecaniques, autopilote, corrections-abrak, corrections-cibles-cc, officiel-150, abrak-contenu |
| `creations\extraction\` | abrak-skins, sprites-abrak, encyclopedie |
| `outils\` | `installer.py` (déploiement), `java.sh` (compile .java → game.jar), `retro.sh`, `perso.sh`, `abrak\`, `donjons\`, `cartes\` |
| `scripts\` | PowerShell/Python appelés par les `.bat` de la racine |
| `travail\` | Analyses en cours (paquets Abrak, captures, exports) |
| `docs` racine | `LISEZMOI.md`, `COMMANDES-CONSOLE.md`, `ABRAK-FONCTIONS.md`, `AUDIT-*.md` |
| `C:\RetroClient` | Client 1.50 (sources AS, `tools/package.mjs`) |

## Ignorés (fichier `.ignore`) — n'y aller que si nécessaire
`archives\` (vieux builds), `sauvegardes\` (8 Go), `PourMonAmi\` / `MajAmi150\` (copies pour l'ami), `test\`, `client\` (client 1.39), JDK/MariaDB, logs.

## Commandes
- Lancer / arrêter : `Lancer-StarLoco.bat` / `Arreter-StarLoco.bat` (fermer le client avant)
- Compiler du Java serveur : `bash outils/java.sh src/.../X.java` (remplace game.jar si port 5555 libre)
- Déployer une création : `python outils/installer.py ...`
- Journaux : `logs\game.log`, `logs\login.log`

## Habitudes pour économiser
- Chercher avec Grep ciblé sur un sous-dossier, lire avec offset/limit.
- Toujours sauvegarder avant de toucher game.jar ou la base (`sauvegardes\`).
