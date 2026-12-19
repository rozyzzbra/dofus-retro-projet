# Dofus Retro « façon Abrak » : projet complet (StarLoco + client 1.50)

Serveur Dofus Retro **StarLoco** modifié et **client 1.50** recompilé pour retrouver le confort d'Abrak :
mode héros dans une seule fenêtre, coffre partagé, forgemagie, autopilote, archimonstres, drops et donjons d'Abrak,
nouveaux donjons (Mine de Sakaï, Aquadôme de Merkator, Hell Mina, Pandocre, Minotot, Dragon Cochon…) et **Frigost** (rangé à part).

> **Avec Claude :** ouvrez ce dossier avec Claude Code et demandez-lui ce que vous voulez récupérer
> (« ajoute le mode héros à mon serveur », « installe la Serre du Royalmouth »…). Il lira [CLAUDE.md](CLAUDE.md),
> qui décrit tout le dépôt et où se trouve chaque fonction.

## Dossiers

| Dossier | Contenu |
|---|---|
| [`serveur/`](serveur) | Serveur de jeu (Java + Lua) et serveur de connexion |
| [`client/`](client) | Client 1.50 (sources ActionScript, outils de build, fichiers ajoutés) |
| [`base/`](base) | Export de la base de données, sans comptes ni persos |
| [`frigost/`](frigost) | Tout le contenu Frigost (Royalmouth, Gloursons, Kolosso, cartes, accès) |
| [`creations/`](creations) | Générateurs de donjons, cartes, monstres, objets, mécaniques |
| [`outils/`](outils), [`scripts/`](scripts), [`lanceurs/`](lanceurs) | Outils de déploiement, extraction, lancement |
| [`web/`](web), [`site/`](site) | Fichiers servis au client, pages héros / forgemagie, launcher |
| [`docs/`](docs) | Notes, liste des fonctions, commandes console |

Ce dépôt ne contient pas les programmes tiers (JDK 21, MariaDB, FFDec) ni aucun compte, mot de passe ou perso.
Les mots de passe de configuration sont à remplacer (`CHANGER_MOI`).
