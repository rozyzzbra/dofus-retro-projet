> **SUPPRIMÉ le 13/12/2026 à la demande de l'utilisateur.** Ne pas réinstaller `creations\donjons\punk\donjon` (generer.py ferait revenir le donjon et écraserait LangPerso.as). Sauvegarde complète : `sauvegardes\installs\20261213-082808-retrait-casse-engloutie`.

# Session : donjon personnalisé « La Casse Engloutie » (StarLoco, Dofus Retro 1.50)

Mis à jour le 10/12/2026. Session dédiée : « Donjon personnalisé (StarLoco) ». Tout le travail sur le donjon se fait là.

## Règles à respecter
- Ne jamais afficher `secrets\`. Ne jamais taper de mot de passe.
- Ne pas lancer le .jar ni le client : l'utilisateur arrête et relance le serveur lui-même.
- Remplacer `game.jar` seulement si le port 5555 n'écoute pas, après sauvegarde dans `sauvegardes\`.
- Sauvegarder avant toute modif de la DB, des sources ou des cartes.
- Garder les fins de ligne d'origine dans les .java (pas de `sed -i`).
- Pas de mode.heroic, pas de `.ia`. Ne pas casser le client chiffré Abrak.
- Utiliser le navigateur intégré, pas Chrome. Commit seulement si on le demande.
- Le paquet de l'ami (MajAmi150) ne contient PAS le donjon pour l'instant : ne pas le remettre sans demande.

## Le donjon
- Niveau 150-200. Entrée : PNJ « Gardien de la Casse » (PNJ 1600) au zaap d'Astrub (carte 7411, cellule 392). Il vend la « Clef de la Casse Engloutie » (objet 20400).
- Salles reprises des égouts de Bonta (cartes 10203, 10204, 10205, 10210, 10211), plus visitées par les raccourcis Abrak.
- Mécaniques et valeurs copiées du donjon Merkator (Aquadôme, Dofus 2), mises à l'échelle Retro d'après les captures de l'utilisateur.

### Monstres (sorts 3600-3619)
| Monstre | Niveaux | PV | Sprite |
|---|---|---|---|
| Harpo | 190-198 | 5600-6000 | 9158 |
| Eskoglyphe | 189-197 | 5600-6000 | 9157 |
| Cyclophandre | 188-196 | 5900-6300 | 9156 |
| Krabouilleur | 185-193 | 5600-6000 | 9159 |
| Pikoleur | 183-191 | 5600-6000 | 9160 |
| Merkator (boss) | 500 | 18000, 20 PA / 5 PM | 9155 |

- Sprites dans `C:\RetroClient\overlay-local\resources\app\retroclient\clips\sprites\` (9150-9160).
- Etat Pesanteur (7) ajouté à Pince à Ferraille, Par Ici la Ferraille et Torpille de Cambouis. L'utilisateur a choisi de le garder.
- Effets ajoutés au serveur (game.jar) : 275-279 = dégâts en % de la vie manquante du lanceur (eau/terre/air/feu/neutre), dans `SpellEffect.java`.
- Non reproduits : les dégâts subis ×50 % de Mer Kantile (remplacés par +40 % de résistance), les effets déclenchés et le « délai initial ».

### Salles (toutes en mode tactique, sans décor)
| Salle | Carte | Arrivée -> groupe | Départs rouges (joueurs) | Départs bleus (monstres) |
|---|---|---|---|---|
| 1 | 10203 | 332 -> 300 | 8 | 8 |
| 2 | 10204 | 383 -> 182 | 8 | 8 |
| 3 | 10205 | 375 -> 412 | 8 | 7 |
| 4 | 10210 | 410 -> 370 | 8 | 8 |
| Boss | 10211 | 415 -> 226 | 8 | 13 |
Sortie : carte 10213, cellule 452.

- Dispositions refaites d'après les captures de l'utilisateur. Les salles étaient plus larges qu'une carte Retro : environ 30 à 50 cases perdues sur les bords. Les zones cachées par la barre vidéo sont remplies en sol.
- groundSlope doit valoir 1 sur chaque case. À 0, le sol tactique est invisible : bug vu en salle 2, corrigé sur les 4 cartes.
- Client : `ank/battlefield/Battlefield.as` (liste CARTES_TACTIQUES), `DofusBattlefield.as` et `MapHandler.as` forcent le mode tactique sur ces 5 cartes, sans décor coloré. Dernier build : loader 7ce94633532e.

## Fichiers
- Générateur unique : `C:\DofusLocal\creations\donjons\punk\donjon\generer.py`. Il produit :
  - `casse.sql`, appliqué à la DB ;
  - `CasseEngloutie.lua`, copié dans `serveur\game\scripts\data\` ;
  - `LangPerso.as`, copié dans `C:\RetroClient\src\classes\dofus\`.
- Cartes serveur : `serveur\game\scripts\data\maps\dungeons\BontaRat\<id>_Bonta_Rat_N.lua`.
- Cartes client : `C:\RetroClient\overlay-local\resources\app\retroclient\data\maps\<id>_0706131721X.swf`, aussi copiées dans `dist`.
- Sauvegardes : `sauvegardes\casse-engloutie\`. On y trouve :
  - les cartes d'origine (`cartes\*.avant`) ;
  - le jar d'avant (`game.jar.avant-vieman`) et `SpellEffect.java.avant` ;
  - les anciens generer et CasseEngloutie.lua ;
  - les .as du client d'avant le mode tactique ;
  - le paquet ami avec donjon (`ami-avec-donjon\`).
- Dumps DB : `sauvegardes\starloco_game-avant-casse-*.sql`.
- Note technique détaillée (outils pour refaire une salle depuis une capture) : `passation-donjon-salles.md` dans les notes de session.

## Où on en est
Tout est installé (DB, serveur, game.jar, client). Le donjon n'a pas encore été testé en entier en jeu. Seule la salle 2 a été vue, avec le sol invisible : c'est corrigé, pas encore revu.

## À faire
1. Relancer le client (et le serveur une fois), puis traverser le donjon de la salle 1 au boss. Vérifier : sol visible, blocs, cases de départ, arrivées, combats.
2. Groupe du boss : 6 monstres pour 13 cases bleues, à équilibrer si voulu.
3. Taux d'XP et de drop : question restée sans réponse.
4. Remettre le donjon dans le paquet de l'ami quand l'utilisateur le demandera.
