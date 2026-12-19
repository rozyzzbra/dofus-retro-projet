# Audit du client 1.50 (retro-client) avec le serveur StarLoco

Date : 08/12/2026. Client : `C:\RetroClient\dist\windows\Dofus Retro.exe` (officiel 1.50.1 + loader modifié, base 1.50.0).
Serveur : StarLoco dans `C:\DofusLocal` (prévu pour le client 1.39.8).

## 1. Corrections faites

| Sujet | Problème | Correction | Retour arrière |
|---|---|---|---|
| Abonnement | Tous les comptes avaient « fin d'abonnement = 1970 ». Le serveur de connexion envoyait 0 au client, qui affichait le compte comme non abonné (bouton S'abonner, écrans « zone abonnés ») | `world_accounts.subscribe` = 01/01/2100 pour tous les comptes, et valeur par défaut 01/01/2100 pour les futurs comptes. Le serveur de jeu avait déjà l'abonnement coupé (`system.server.game.subscription false`) | `sauvegardes\world_accounts.avant-abonnement.sql` |
| Menus admin | Le client officiel 1.50 n'a pas les fichiers de menu admin de StarLoco | `rc-menuadmin.xml` (clic droit) et `menuadmin.xml` (menu admin) ajoutés via `overlay-local\` | Supprimer les deux fichiers de `overlay-local\resources\app\retroclient\` puis `node tools/package.mjs` |
| Menus admin | Le fichier d'origine n'était pas un XML valide (espace manquant entre attributs, commentaires imbriqués) : le client pouvait ne rien afficher | Réparé : 786 entrées, XML valide | Original : `C:\DofusLocal\client\resources\app\retroclient\rc-menuadmin.xml` |
| Connexion | Le client 1.50 utilise un autre format de `config.xml` que le 1.39.8 | `overlay-local\...\config.xml` : serveur 127.0.0.1:450, fichiers de langue sur http://127.0.0.1/, connexion automatique Ankama désactivée | Supprimer le fichier de `overlay-local` |
| Enclume | Une seule ligne active (métier « en main ») | Toutes les actions des métiers connus sont actives (`DofusBattlefield.as`) | `git checkout src/` dans `C:\RetroClient` |

Droits admin : le compte `compte` (Perso2, groupe 1 « Fondateur ») a toutes les commandes. Le serveur de connexion envoie `AlK1` à ce compte, ce qui active la console admin dans le client. Rien n'a été retiré.

## 2. Tests faits (sans lancer le jeu)

| Test | Résultat |
|---|---|
| Serveur de connexion avec la version `1.50.0e` | Acceptée (attend les identifiants) |
| Même test avec `1.39.8e` (ton ancien client et celui de ton ami) | Acceptée, rien de cassé |
| Même test avec `1.30.0e` (contrôle) | Refusée, comme prévu |
| Fichiers de langue `http://127.0.0.1/lang/versions_fr.txt` | HTTP 200 |
| `config.xml`, `menuadmin.xml`, `rc-menuadmin.xml` de la copie | XML valides |
| Construction du loader modifié | OK, 23 s |

Non testé : la partie en jeu elle-même (connexion avec ton mot de passe, cartes, combats). C'est à toi de lancer le client.

## 3. Compatibilité client 1.50 / serveur StarLoco

Le client 1.50 envoie 202 types de messages. Le serveur en traite 133. Les 69 autres correspondent surtout à des fonctions ajoutées par Ankama après la 1.29. Le serveur les **ignore sans planter ni déconnecter** (vérifié dans `GameClient.java`) : le bouton ne fait simplement rien.

Fonctions qui ne marcheront pas avec StarLoco :

- Équipements rapides (sets enregistrés) : `xD`, `xE`, `xL`, `xS`
- Récompenses à choisir : `wb`, `wc`, `wd`, `wu`
- Signalement de joueur (modération) : `mC`, `mD`, `mS`, `ms`
- Mini-jeu de cartes / Ttg : `tc`, `td`, `tr`, `ts`, `tu`
- Événements et sondages : `YD`, `YT`, `Yd`, `Yi`, `zi`, `zs`
- Divers récents : `qp`, `rp`, `pi`, `nT`, `nt`, `jR`, `IM`, `Ir`
- Quelques variantes de sous-commandes (amis, groupe, quêtes, échange, guilde, objets) : à surveiller en jeu

## 4. Risques restants

1. **Textes de langue** : ton serveur sert les fichiers de langue de la 1.39.8. Les textes ajoutés en 1.50 peuvent s'afficher vides ou avec un code à la place.
2. **Version 1.50.0 / 1.50.1** : le code d'origine de retro-client est en 1.50.0, et le client officiel installé est en 1.50.1 (avertissement de l'outil). Écart mineur, mais il peut expliquer un affichage bizarre.
3. **Launcher Ankama** : ne pas lancer la copie par le launcher. Il la remettrait à jour et effacerait les modifications.
4. **Ton ami** : il reste sur le client 1.39.8 (Jouer.exe). Rien n'a changé pour lui.

## 5. Reconstruire après une modification

```
cd C:\RetroClient
node tools/package.mjs
```
