# Audit final — client 1.50, launcher et serveur StarLoco

Date : 08/12/2026. J'ai relu le code et les réglages, sans tester en jeu.

Niveaux :
- 🔴 : bloque l'envoi à ton ami.
- 🟠 : gênant.
- 🟢 : mineur ou voulu.

## 1. Envoyer le client 1.50 et son launcher à ton ami

Aujourd'hui, ton ami a le **client 1.39.8** et `Jouer.exe` (dossier `PourMonAmi`, créé par `Preparer-ami.bat`). Ce paquet marche toujours et je ne l'ai pas modifié. Le client 1.50 et son launcher ont été faits **pour ton PC**. Voici ce qui manque pour les envoyer.

| # | Niveau | Problème | Conséquence chez l'ami | Correction |
|---|---|---|---|---|
| A1 | 🔴 | `dist\windows\...\config.xml` pointe sur `127.0.0.1` (connexion et fichiers lang `/v150/`). | Le client cherche le serveur sur le PC de l'ami et ne trouve rien. | Dans la copie de l'ami, remplacer `127.0.0.1` par l'adresse Tailscale `127.0.0.1`, comme `Preparer-ami.ps1` le fait pour le 1.39.8. |
| A2 | 🔴 | Le launcher 1.50 (`launcher150.py`) lit les comptes dans **ta** base de données et les mots de passe enregistrés sur **ton** PC. Il lance aussi le client depuis `C:\RetroClient`. | Il ne peut pas marcher chez l'ami. | Faire un `Jouer150.exe` pour l'ami à partir de `Jouer.exe` : ses comptes sont sur son PC et il n'a pas besoin de base. Il donne les comptes au client par `127.0.0.1:8084/connexion`, sans clic simulé. |
| A3 | 🟠 | Le client 1.50 a besoin du réglage Flash « stockage illimité ». | Message « cache plein » au premier lancement. | `Jouer.exe` sait déjà écrire ce réglage (`autoriser_stockage`) : à reprendre dans `Jouer150.exe`. |
| A4 | ✅ corrigé | La fenêtre « Mes héros » appelait l'API sur `127.0.0.1:8082`. | Chez l'ami : « Serveur injoignable ». | Elle utilise maintenant l'adresse du serveur lue dans `config.xml`. Chez toi, rien ne change. |
| A5 | 🟢 | L'API héros (port 8082) vérifie que la demande vient du **même PC** que le perso. | Ton ami ne peut piloter que ses persos, et toi que les tiens. C'est bon. | — |
| A6 | 🟠 | Le pare-feu autorise les ports 80, 450, 5555 et 8082 depuis Tailscale, mais pas le **8080** (création de compte). Le `LISEZMOI` de l'ami parle pourtant de `:8080`. | Ton ami ne peut pas créer de compte seul. | Ajouter 8080 à la règle, ou créer ses comptes avec `Creer-compte.bat`. |
| A7 | 🟢 | Le serveur de fichiers (port 80) écoute sur toutes les cartes réseau. Le pare-feu ne l'ouvre qu'à Tailscale. | Si Windows a aussi autorisé « python » sur le réseau local, le dossier `web` est lisible sur ta box. Il ne contient pas de mot de passe. | Vérifier le pare-feu si tu reçois des gens chez toi. |
| A8 | 🟢 | Le serveur de jeu annonce l'adresse Tailscale (`system.server.game.ip 127.0.0.1`). | Bon pour l'ami et pour toi. | — |
| A9 | 🟠 | Le dossier `dist\windows` est gros : 2 209 fichiers en plus du client, dont toutes les cartes. | Long à envoyer. | Le compresser comme `PourMonAmi.zip`. |

**Ce qu'il faut pour un paquet 1.50 :** copier `dist\windows`, mettre l'adresse Tailscale dans son `config.xml` (A1), ajouter `Jouer150.exe` (A2 et A3) et un `LISEZMOI`. Le travail principal est `Jouer150.exe`. Le reste est une copie.

## 2. Launcher 1.50 chez toi (`launcher150.py`, `AutoConnect.as`)

| # | Niveau | Problème | Conséquence |
|---|---|---|---|
| L1 | 🟠 | Un client ouvert à la main pendant un lancement prend le compte suivant de la file. | Un compte se connecte dans la mauvaise fenêtre. |
| L2 | 🟠 | Une demande de connexion expire après 180 s. | Un client très lent reste sur l'écran de connexion. |
| L3 | 🟠 | Le perso connecté est toujours le premier du compte. | Impossible de choisir un autre perso du même compte. |
| L4 | 🟢 | Les fenêtres des héros sont réduites d'après leur titre. | À vérifier en jeu. |
| L5 | 🟢 | Le mot de passe ne passe que sur `127.0.0.1`. Un site web ne peut pas le lire : vérifié, réponse 403. | — |
| L6 | 🟢 | `web\launcher150.html` est aussi visible sur le port 80. | Sans effet : la page ne parle qu'au launcher du PC qui l'ouvre. |

## 3. Ajouts d'aujourd'hui

| Sujet | État | Points d'attention |
|---|---|---|
| Trousseau de clefs (`AbrakTrousseau.java`) | 🟢 | Le format est le même que celui qu'attend le gardien de donjon en Lua (`hasTxtStat` / `consumeTxtStat`). La recharge de 3 jours se fait **à la connexion** : un perso connecté sans arrêt ne la reçoit qu'à sa prochaine connexion. |
| Donjons à 3 salles (`scripts\data\AbrakDonjons.lua`) | 🟠 | 31 donjons raccourcis. Non raccourcis : Dragon Cochon (boucle), Koulosse, Skeunk, Tofu, Bworker, Chêne Mou, Incarnam (déjà courts). **Pas encore vérifié en jeu.** Si une salle ne saute pas, regarder le journal du serveur au démarrage. |
| Boss au niveau max | 🟢 | Les boss marqués `isBoss` sont toujours au grade 5. La difficulté monte aussi dans les petits donjons, par exemple le Bouftou Royal toujours niveau 43. |
| Changements en base (`endfight_action`, `mobgroups_fix`) | 🟢 | Le serveur ne s'en sert pas pour les salles : les scripts Lua décident. Ces changements ne gênent pas. Sauvegarde : `sauvegardes\donjons-3salles\tables-avant.sql`. |
| XP et drop ×2 avant le niveau 90 | 🟠 | Ce bonus **s'ajoute** au bonus Abrak déjà en place (×4 avant 60, ×3 de 60 à 119). Ça donne **×8 avant 60** et **×6 de 60 à 89**. C'est voulu, mais la montée en niveau sera très rapide. |
| Dents de bouftou | 🟢 | Ne tombent plus. Pour les remettre : `sauvegardes\dents-bouftou\remettre-dents.sql`. |
| Numéros entre parenthèses | 🟢 | Le mode debug est coupé au démarrage. `/DEBUG` dans la console le rallume. |
| Mort instantanée des ennemis | 🟢 | Les alliés gardent leur animation. |
| Pods 40 000 | 🟢 | Aussi pour les comptes de ton ami. |

## 4. Points restés ouverts (audit précédent)

- **O3** 🟠 : pendant le tour d'un héros, si le maître est touché, sa fiche peut s'afficher jusqu'au tour suivant.
- **O4** 🟠 : petits temps morts possibles si les fenêtres des héros sont réduites.
- **O5** 🟠 : la portée affichée du corps à corps est celle de l'arme du maître.
- **O6** 🟠 : une potion utilisée pendant le tour d'un héros part sur le maître.
- **C1** 🟠 : 85 cartes n'existent dans aucun client.
- **D1** 🟠 : un échec de brisage peut passer sans message.
- **D3** : zaapis, pas de symptôme précis donné.
- **D5** 🟠 : **rien n'est commité dans `C:\RetroClient`**. Si le dossier est effacé, tout le travail sur le client 1.50 est perdu.

## 5. Ordre conseillé

1. **Faire le paquet 1.50 pour l'ami** : `Jouer150.exe` et `config.xml` avec l'adresse Tailscale (A1, A2, A3), puis ouvrir le port 8080 (A6).
2. **Tester chez toi** : un donjon Bouftou (3 salles, puis le boss niveau 43), un donjon avec trousseau, un perso de niveau 89 et moins (bonus ×2).
3. **Faire un commit** dans `C:\RetroClient` pour mettre le travail à l'abri (D5).
