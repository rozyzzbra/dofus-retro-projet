# Audit du launcher — avant de le donner à ton ami

Date : 08/12/2026. Fichiers relus : `Launcher.bat`, `scripts\launcher.py`, `scripts\connexion_auto.py`, `web\launcher.html`, le dossier `PourMonAmi\` et `PourMonAmi.zip`.

## Verdict

**Le launcher ne peut pas être donné tel quel.** Chez toi, il fonctionne bien. Mais il a été écrit pour le PC qui fait tourner le serveur : il lit la liste des comptes directement dans ta base de données. Chez ton ami, il n'y a pas de base de données, donc **la page resterait vide et rien ne serait lançable**.

Il faut une « version ami », avec les 5 corrections bloquantes ci-dessous.

---

## 1. Bloquant : ne marchera pas chez ton ami

| # | Problème | Où | Ce qu'il se passerait chez lui |
|---|---|---|---|
| B1 | La liste des comptes est lue dans ta base de données. Il faut aussi le fichier de mot de passe de la base, `secrets\client-starloco.cnf`. | `launcher.py` → `comptes()` | Page vide : « Aucun compte ». Le bouton Lancer reste grisé. |
| B2 | Le groupement automatique en fin de lancement appelle `127.0.0.1:8082`, c'est-à-dire son propre PC, au lieu de ton serveur `127.0.0.1:8082`. | `connexion_auto.py` → `grouper()` | Ses persos ne sont jamais groupés, et aucun chef n'est désigné. |
| B3 | Le changement de fenêtre en combat lit `logs\tour.txt` sur le disque local, alors que ce fichier n'existe que sur ton PC. | `connexion_auto.py` → `_suivre_tours()` | La fenêtre du perso qui doit jouer ne passe jamais devant. |
| B4 | L'état du serveur est vérifié sur son propre PC : le port 5555 est testé en local. | `launcher.py` → `/serveur` et `Launcher.bat` | Il verra toujours « Serveur éteint », même quand ton serveur tourne. |
| B5 | Les liens Mes héros, Forgemagie et Créer un compte pointent vers `127.0.0.1`. | `launcher.html` | Les liens ne s'ouvrent pas chez lui. |

**Réglé dans le paquet :** son client pointe bien vers ton serveur (`127.0.0.1`, port 450, dans `config.xml`).

## 2. À prévoir pour lui

| # | Point | Détail |
|---|---|---|
| P1 | **Python doit être installé** sur son PC | Le launcher est un programme Python. Sans Python, `Launcher.bat` affiche une erreur. Il faut soit qu'il installe Python (cocher « Add to PATH »), soit que je fasse un `.exe` autonome. |
| P2 | **Son client n'a pas tes améliorations** | Son `loader.swf` est l'original, vérifié par empreinte. Il garde l'écran Configuration au démarrage et l'attente de 1,5 s à chaque mort. Le launcher sait cliquer OK sur cet écran, donc ça marche quand même, juste plus lentement. Il suffit de lui copier ton `loader.swf`. |
| P3 | **Mots de passe** | Ils sont chiffrés par Windows pour **sa** session, et ne sont lisibles que sur son PC. Ton fichier `donnees\launcher-mdp.json` ne doit **pas** lui être envoyé : il serait inutilisable chez lui, et c'est le tien. Il enregistrera les siens dans la page. |
| P4 | **Les clics dépendent d'un client identique** | Les positions de clic ont été mesurées sur ce client et dans cette langue. Son client est le même, donc c'est bon. Il ne faut pas qu'il le mette à jour. |
| P5 | **Ancien script `Fenetre-auto.bat`** | Il fait la même chose que le launcher pour le changement de fenêtre. Si les deux tournent en même temps, ils se battent pour le premier plan. Il faut en garder un seul. |

## 3. Sécurité

| Niveau | Point | Avis |
|---|---|---|
| ✅ | Le launcher n'écoute que sur `127.0.0.1:8083` | Personne d'autre que lui ne peut s'y connecter, ni sur Tailscale ni sur internet. |
| ✅ | Lancer et enregistrer un mot de passe exigent un en-tête `X-Launcher` | Un site web malveillant ne peut pas déclencher un lancement ni changer un mot de passe à sa place. |
| ✅ | Mots de passe chiffrés par Windows (DPAPI), jamais affichés ni renvoyés par la page | Correct. |
| ✅ | Le paquet `PourMonAmi` ne contient ni `secrets\` ni tes mots de passe | Vérifié. Le seul dossier nommé « secret » est un module de Google dans le client, sans rapport. |
| ⚠️ | **La saisie du mot de passe tape au clavier** | Le launcher vérifie que la fenêtre Dofus est devant avant de taper. Mais si une autre fenêtre passe devant **pendant** la saisie (notification, Discord…), le mot de passe peut être tapé dans cette fenêtre. Le risque est faible mais réel : il ne faut pas toucher le PC pendant la connexion. La page le dit déjà. On peut ajouter une vérification entre chaque caractère. |
| ⚠️ | API de jeu 8082 ouverte sur Tailscale | Elle est protégée : un perso ne peut être piloté que depuis le PC d'où il joue, car l'IP est vérifiée. Ton pare-feu ne l'ouvre qu'aux adresses Tailscale. C'est bon tant que tu ne partages pas ton réseau Tailscale avec d'autres. |
| ℹ️ | Les routes `/fenetre` et `/switch` n'ont pas l'en-tête de protection | Au pire, un site pourrait faire passer une de ses fenêtres Dofus devant, ou couper le changement automatique. Sans gravité. |

## 4. Robustesse

| Niveau | Point | Détail |
|---|---|---|
| ⚠️ | Blocage du launcher déjà vu une fois | Le 07/12, le serveur du launcher écoutait mais refusait les connexions, et il a fallu le relancer. La cause n'a pas été trouvée. Solution de secours : fermer la fenêtre Python réduite et relancer `Launcher.bat`. |
| ⚠️ | Si une fenêtre Dofus met plus de 40 s à s'ouvrir | Les comptes en trop ne sont pas connectés, sans message d'erreur. Sur un PC lent, il faudrait allonger ce délai ou afficher un message. |
| ⚠️ | Il ne faut pas toucher la souris pendant la connexion | Le launcher déplace la vraie souris pour cliquer. |
| ✅ | Double lancement d'un même compte bloqué | Vérifié. |
| ✅ | Fenêtre déplacée ou sur un 2ᵉ écran | Elle est replacée avant chaque clic. Vérifié. |
| ✅ | Compte sans personnage | Le launcher se connecte puis rend la main. Vérifié. |
| ℹ️ | `PourMonAmi.zip` date du 07/12 à 18:58 | Il ne contient ni le launcher, ni la page des héros mise à jour, ni le nouveau `Fenetre-FM`. Il faudra le refaire. |

---

## Ce que je propose de faire

1. **Version ami du launcher**, avec une seule adresse de serveur à régler (`127.0.0.1`) :
   - il saisit ses comptes une fois dans la page (nom du compte + mot de passe chiffré), sans base de données ;
   - il sait si un compte a des persos en le demandant au serveur ;
   - le groupement, l'état du serveur, le changement de fenêtre (via `tour.txt` sur ton serveur) et les liens pointent tous vers ton serveur.
2. **Copier ton `loader.swf` amélioré** dans son client.
3. **Retirer `Fenetre-auto.bat`** de son paquet : le launcher fait déjà ce travail.
4. **Vérification à chaque caractère** pendant la saisie du mot de passe.
5. **Refaire `PourMonAmi.zip`** et mettre à jour le LISEZMOI, en précisant d'installer Python ou en fournissant un `.exe`.
