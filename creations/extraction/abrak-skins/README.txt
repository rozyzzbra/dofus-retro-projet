SKINS RÉCUPÉRÉS DEPUIS ABRAK
============================
Extraction en lecture seule des packs Godot du client Abrak (non chiffrés).
Rien n'est modifié dans le dossier Abrak ni installé en jeu.

CONTENU
-------
index.html .......................... sommaire cliquable (ouvrir celui-ci)

persos-familiers-montures/ .......... 1074 PNG transparents (pose de face, assemblés)
    = tout data_sprites SAUF les monstres (1149 gfx monstres exclus).
    Contient persos, familiers, montures, PNJ, décor animé...
    _galerie.html ................... galerie à vignettes
    nom de fichier = id de gfx Abrak

equipements/ ........................ 3579 PNG = apparences d'équipement (vue de face)
    rangés par type :
      16_coiffes (922), 17_capes (760), 18_? (483), 82_boucliers (738),
      10_armes, 81_familiers-objet, 141_montures, etc.
    _galerie.html ................... galerie à vignettes par type
    nom de fichier = <type>_<idApparence>

OUTILS (réutilisables)
----------------------
skins_sprites.py ...... rend les sprites data_sprites en PNG (moteur rendu.py)
skins_equipements.py .. découpe les apparences d'équipement depuis les atlas
galerie.py ............ (re)génère les galeries HTML
_rapport_*.json ....... bilans (réussites / échecs)

LIMITES
-------
- 27 sprites non rendus (gros gfx 40xxx : matrice dégénérée dans cv2.warpAffine).
- "aperçu" = 1 pose fixe de face par skin, pas l'animation complète.
- ce sont des IMAGES ; pour une mise en jeu (SWF client + PNJ serveur), voir la
  discussion "Kosme Tik".
