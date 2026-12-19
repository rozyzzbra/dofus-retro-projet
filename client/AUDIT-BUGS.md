# Audit des bugs potentiels — client 1.50 + serveur StarLoco

Date : 08/12/2026. Périmètre : tout ce qui a été ajouté ou modifié aujourd'hui (one window, Mes héros, launcher 1.50, brisage, cartes, pods). Audit fait en relisant le code, sans test en jeu.

Niveaux :
- 🔴 : peut bloquer une partie ou une fenêtre.
- 🟠 : gênant, mais on peut le contourner.
- 🟢 : mineur.

## 1. One window (serveur `Fight.java` / `GameClient.java`, client `HerosWindow.onPilote`)

| # | Niveau | Problème | Quand | Conséquence | Correction proposée |
|---|---|---|---|---|---|
| O1 | ✅ corrigé | Le maître **abandonne** le combat (ou en est expulsé) pendant le tour d'un héros. `leftFight` ne rend pas la fenêtre au maître. | Abandon ou fuite en plein combat | La fenêtre du maître reste sur le héros (ID, sorts, PA/PM) jusqu'à la déconnexion. | Appeler `abrakRendre(player)` dans `leftFight`. |
| O2 | ✅ corrigé | Le maître **se reconnecte** en plein combat pendant le tour d'un héros. Le serveur croit que la fenêtre pilote toujours le héros, donc il ne renvoie pas `yH`. | Crash ou reconnexion en combat | Les actions du maître partent au héros alors que l'écran affiche le maître. | Effacer l'entrée `ABRAK_PILOTE` du maître à sa connexion. |
| O3 | 🟠 | Pendant le tour d'un héros, le serveur envoie encore les **stats du maître** à sa fenêtre quand le maître est touché ou buffé (paquet `As`). | Le maître prend des dégâts pendant le tour d'un héros | La fiche et le cœur de PV affichent ceux du maître jusqu'au tour suivant. | Côté serveur, rediriger ces paquets vers le perso piloté, ou les ignorer côté client pendant le pilotage. |
| O4 | 🟠 | L'accusé de fin d'action (`GKK`) d'une action du héros vient de **la fenêtre du héros**. Si elle est réduite et ralentie, l'action suivante attend. | Fenêtres des héros réduites, PC chargé | Petits temps morts entre les actions d'un héros. | Faire envoyer le `GKK` par le maître et ignorer celui du héros. |
| O5 | 🟠 | Corps à corps : la barre affiche l'**arme du maître** (coût en PA, portée). | Tour d'un héros | La portée affichée peut être fausse. Le serveur utilise bien l'arme du héros. | Envoyer l'arme du héros au moment de la bascule. |
| O6 | 🟠 | Utiliser un objet (potion…) pendant le tour d'un héros l'utilise sur **le maître**. | Tour d'un héros | La potion part au mauvais perso. | Rediriger aussi `OU` vers le héros piloté, ou bloquer l'action. |
| O7 | 🟢 | Les raccourcis de sorts du héros viennent de sa liste serveur (`SL`). Une disposition personnalisée faite dans la fenêtre du héros n'est pas reprise. | Barre de sorts | Sorts rangés autrement. | — |
| O8 | 🟢 | Combat sans maître (héros seuls en combat) : pas de bascule. | Un héros combat sans le maître | Il faut jouer dans la fenêtre du héros. C'est normal. | — |

## 2. Fenêtre « Mes héros » (`HerosWindow.as`)

| # | Niveau | Problème | Conséquence | Correction proposée |
|---|---|---|---|---|
| H1 | 🟢 | L'adresse de l'API est fixée à `127.0.0.1:8082`. | La fenêtre ne marcherait pas chez votre ami, qui joue à distance. | Lire l'adresse du serveur dans `config.xml`. |
| H2 | 🟢 | La fenêtre interroge l'API toutes les 2 s tant qu'elle est ouverte. | Charge minime. | — |
| H3 | 🟢 | Au-delà de 16 persos, les cartes débordent de la fenêtre (4 × 4). | Rien avec 8 persos. | — |

## 3. Launcher 1.50 (`launcher150.py`, `AutoConnect.as`)

| # | Niveau | Problème | Conséquence | Correction proposée |
|---|---|---|---|---|
| L1 | 🟠 | Les comptes en attente sont donnés dans l'ordre aux clients qui les demandent. Un client ouvert à la main pendant un lancement **prend un compte de la file**. | Un compte connecté dans une autre fenêtre que prévu, et un client qui reste sur l'écran de connexion. | Ne pas ouvrir de client à la main pendant le lancement, ou lier chaque demande au processus lancé. |
| L2 | 🟠 | Si un client met plus de 180 s à démarrer, sa demande expire. | Ce client reste sur l'écran de connexion. | Allonger le délai, ou se connecter à la main. |
| L3 | 🟠 | Le perso connecté est **le plus haut niveau** du compte. | Impossible de choisir un autre perso du même compte. | Ajouter le choix du perso dans la page. |
| L4 | 🟢 | Les fenêtres des héros sont réduites d'après leur titre. Si le titre du client 1.50 n'a pas la forme « Nom - … », rien n'est réduit. | Fenêtres non réduites. | À vérifier en jeu. |
| L5 | 🟢 | Le mot de passe passe en clair sur `127.0.0.1` (sans réseau). Les sites web ne peuvent pas le lire : vérifié, réponse 403. | Seul un programme déjà sur le PC pourrait le lire. | — |

## 4. Cartes

| # | Niveau | Problème | Conséquence |
|---|---|---|---|
| C1 | 🟠 | **85 cartes** du serveur n'existent dans aucun des deux clients (ex. 10021, 15103, 15138-15142, 15201, 15202, 1588). | Erreur « Impossible de charger les données de la carte » sur ces cartes. |
| C2 | 🟢 | Délai de chargement porté à 20 s, avec 2 nouvelles tentatives. | Sur une carte vraiment manquante, l'erreur arrive après les 3 essais (le fichier absent est vu tout de suite, donc c'est rapide). |
| C3 | 🟢 | 1 972 cartes du 1.50 remplacées par celles du 1.39.8. | Si Ankama a corrigé un décor en 1.50, on revoit l'ancien. Les clés du serveur, elles, correspondent. |

## 5. Brisage, pods, divers

| # | Niveau | Problème | Conséquence |
|---|---|---|---|
| D1 | 🟠 | Le brisage utilise la fenêtre d'artisanat classique. Les codes de fin du serveur (`Ea2` arrêt, `Ea3` objet invalide) n'ont peut-être pas de message dans cette fenêtre. | Un échec de brisage peut passer sans message. |
| D2 | 🟢 | Pods : 40 000 de base pour tous les persos, y compris les comptes de votre ami. | Voulu. |
| D3 | 🟠 | **Zaapis** : pas encore diagnostiqué, faute de symptôme précis. | — |
| D4 | 🟢 | Le bouton couronne a fait passer la version de disposition de la barre de 4 à 5. | La disposition est gardée et le bouton est ajouté. Rien de perdu. |
| D5 | 🟢 | Rien n'est commité dans `C:\RetroClient`. | Risque de perte si le dossier est effacé ou réinitialisé. |

## Corrigé le 08/12/2026

- **O1** : `leftFight` rend la fenêtre au maître quand il quitte un combat.
- **O2** : à la reconnexion en combat, la fenêtre repart du maître, puis bascule sur le héros si c'est son tour.
- **Double drop** : 442 objets du fichier `abrak-pano-drops.txt` étaient **déjà** dans les drops normaux des mêmes monstres (table `drops`). Ils avaient donc deux tirages et pouvaient tomber deux fois. Ces objets ne sont plus ajoutés en double. Exemple : monstre 47, objets 2410, 2413, 2417…
- Sauvegarde : `C:\DofusLocal\sauvegardes\correctifs-audit\`.

## Priorités proposées

1. **O1 et O2** (fenêtre bloquée sur le héros) : correction serveur courte, à faire serveur arrêté.
2. **O3 et O6** (stats ou objets du maître pendant le tour d'un héros).
3. **L3** (choix du perso dans le launcher), puis **C1** (liste des 85 cartes, pour savoir si elles comptent).
