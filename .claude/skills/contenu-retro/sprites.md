# Sprites de monstres a partir d'une image (methode Casse Engloutie, dec. 2026)

Dossier : `C:\DofusLocal\creations\donjons\punk\`. Exemple complet et simple : le Pikoleur (`piko/decoupe.py`, `rig/pikoleur.py`).

## Etapes
1. **Image source** dans `punk/<court>/source.webp|png` (fond clair uni, personnage entier, vue 3/4).
2. **Detourage** : copier `punk/krab/decoupe.py` (le plus complet) et changer le chemin. Il :
   - inonde le fond clair depuis les bords (lum > 150, sat < 40) ;
   - retire les grandes ombres grises en ellipse (lum 170-215, sat < 25, > 20 000 px) ;
   - garde la plus grosse composante, bouche les trous ;
   - ROUVRE les trous blancs purs enfermes (lum > 246, sat < 12, > 200 px) : ex. entre bras et torse.
     NE PAS monter le seuil a lum > 150 : ca efface cheveux/barbe claires ;
   - retire les zones grises peu saturees enfermees (lum 150-232, sat < 14, > 1 500 px) : ombre entre les pattes ;
   - ecrit `punk/<court>/detoure.png` (pleine taille, ~650x850).
3. **Demi-taille** -> `punk/<nom>.png` (le rig travaille dessus, F = 0.5).
4. **Rig** `punk/rig/<nom>.py` (copier pikoleur.py ou harpo.py) :
   - `FICHIER`, `F = 0.5`, `_p`/`_q` convertissent les coordonnees mesurees sur detoure.png ;
   - `PIEDS` = point au sol ; `PARTS` = polygones (la PREMIERE partie listee prend les pixels communs ; `poly=None` = le reste) avec `pivot` et `parent` ;
   - `pose(anim, t, n)` -> `(P, teinte, alpha, eclair)` pour static / walk / run / anim* (attaque) / hit / bonus / die ;
   - ANIMS / FIN_ACTION si besoin (voir harpo.py).
   - Fragment qui reste en arriere pendant une attaque = polygone trop petit : l'agrandir.
5. **Apercu** : `cd punk/rig && python -I apercu_gif.py <nom> [hauteur]` -> `punk/<nom>-anim.gif`. Le montrer a l'utilisateur avant de continuer.
6. **SWF** : ajouter dans `punk/swf/fabrique.py` MONSTRES `'<nom>': dict(gfx=<n>, rig='<nom>', hauteur=<h>)` puis `cd punk/swf && python -I fabrique.py <nom>` -> `swf/<gfx>.swf`.
   - TAILLE : hauteur ~36-60 (monstre normal ~40, boss ~60). Les premieres versions a 80-120 etaient 2x trop grandes en jeu.
   - gfx deja pris : 9150-9160 (9153 = PNJ, 9154 = vieux Eskoglyphe inutilise). Prendre le suivant libre (`ls swf/`).

## Repos immobile (regle de l'utilisateur, 2026-12-12)
Comme dans Dofus Retro, un monstre ne bouge PAS au repos : `static` = une seule image, pas de respiration ni de boucle.
Les fabriques le font ; controle/correction : `python -I C:/DofusLocal/outils/sprites/repos_fixe.py [--essai]`.

## Mise en jeu
1. gfx du monstre : `punk/donjon/generer.py` (ou monstres.csv) puis `python -I generer.py` ; comparer casse.sql / LangPerso.as a une sauvegarde.
   Ou directement en base : `UPDATE monsters SET gfxID=<gfx> WHERE id=<id>` (dump avant).
2. `LangPerso.as` -> `C:\RetroClient\src\classes\dofus\LangPerso.as` (CRLF).
3. swf -> `C:\RetroClient\overlay-local\resources\app\retroclient\clips\sprites\`.
4. `cd C:/RetroClient && node tools/package.mjs` (arriere-plan si long) -> `dist\windows`.
5. Paquet ami (seulement si l'utilisateur le veut) : loader.swf + sprites dans `C:\DofusLocal\MajAmi150\fichiers\client150\resources\app\retroclient\` (+ `clips\sprites\`), une ligne CRLF dans LISEZMOI.txt. `installer.ps1` copie deja tous les sprites `*.swf`.
6. Redemarrer : serveur (gfx en base) + client.

## Filtre "Dofus Retro" (aplats + contour)
- `punk/filtre_retro_v2.py <detoure.png> <sortie.png>` : bilateral x4, meanshift, 16 couleurs, saturation x1.45, lignes internes sombres, contour exterieur epais, demi-taille. Version conseillee.
- `punk/filtre_retro.py` = version "plus forte" (11 couleurs) : perd trop de details.
- Pas encore applique aux sprites en jeu (decembre 2026, choix de l'utilisateur en attente). PNG d'avant : `sauvegardes\sprites-avant-filtre\`.

## Monstres Casse Engloutie (3950-3955) - deja faits
Harpo 9158 (plongeur harpon), Eskoglyphe 9157 (guerrier capuche), Merkator 9155 (boss punk vieilli), Cyclophandre 9156 (vieux mecano monocle), Krabouilleur 9159 (crabe lanterne), Pikoleur 9160 (mine marine).

## Images : ce qui coute
- Generation d'images payante (OpenRouter, etc.) : seulement avec accord explicite, 1 essai a la fois. Ne jamais ecrire une cle API dans un fichier.
- Pour vieillir/retoucher un visage sans IA : `punk/merka_original/vieillir.py` (PIL).
