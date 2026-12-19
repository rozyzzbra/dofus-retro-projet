---
name: skins-abrak-extraction
description: "extraire les skins/sprites d'Abrak en PNG ; moteur rendu.py + extraction brute recup"
metadata:
  node_type: memory
  type: reference
  originSessionId: 064a0a20-1418-4249-a702-1d5c5ca1f8f3
  modified: 2026-12-14T21:24:41.982Z
---

Les skins d'Abrak sont dans des packs Godot 4.7 **non chiffrés** (`GDPC`, offsets relatifs à `file_base`, index en fin de fichier) sous `%APPDATA%\Abrak Launcher\Abrak\Game\resources\app\retroclient\*.pck`. Seul `data_lang.pck` (magie `ABRT`) est le format maison chiffré des textes. Lecteur pck déjà écrit : `outils\abrak\inventaire.py` (fonction `entrees`).

- Sprites animés : `data_sprites.pck` (~2242 gfx) = `.ctex` (texture GST2→WEBP/PNG) + `.pieces` (montage, format `GCPF`+zstd). Moteur de rendu/assemblage déjà fait : `creations\extraction\sprites-abrak\rendu.py` (`Sprite(gfx).dessiner(image, ech)` → PIL) + `lire.py` (décode `.pieces`/`.tris`). Entrées lues depuis `C:\extraction\recup\` (atlas + `_formats_abrak`).
- Extraction brute complète déjà sur disque : `C:\extraction\abrak_brut\` (+ `manifeste.csv`) et `C:\extraction\recup\` : sprites, accessories_hd/card, icons, maps, sprites_mesh...
- Apparences d'équipement : `recup\assets\accessories_hd\<type>_<id>.json` (frames + sides) + atlas `.png` déjà décodé.

Fait le 14/12 : `creations\extraction\abrak-skins\` = 1074 PNG persos/familiers/montures/PNJ (monstres exclus via lang `M`) + 3579 PNG apparences d'équipement, galeries HTML (`index.html`). Outils : `skins_sprites.py`, `skins_equipements.py`, `galerie.py`. 27 gros gfx 40xxx échouent (cv2.warpAffine). Voir [[abrak-monstres-sprites-swf]] pour la conversion SWF client.

PNJ **« Kosme Tik »** (= « cosmétique ») : mécanisme retenu = **items cosmétiques équipables** (chapeau/cape/bouclier portés via le système d'accessoires du client 1.50), pas MORPH. [[abrak-reference-pour-tout]]

Fait le 15/12 — **lot de test installé** (22 cosmétiques : 3 chapeaux, 4 capes, 15 boucliers). PNJ Kosme Tik id **1501**, gfx 9013, carte Astrub 7411 cell 309 (à côté de l'arrivée 311) ; il **donne** les 22 items. Tout dans `creations\extraction\abrak-skins\kosme-tik\` :
- `build_accessoires.py` → `a14.swf` : lib d'accessoires Godot→SWF. Chaque symbole `type_g` (ex. `16_50135`) = DefineSprite avec **5 faces étiquetées R/L/F/B/S** (le client fait `gotoAndStop(side)` pour les 5 orientations — cf. `GlobalSpriteHandler.as`). Les accessoires vanilla ont 5 faces ; Abrak n'en fournit que 2 pour capes (L/R/RR/RL) et boucliers (R/L) → **repli** (B←RR/RL, F/S←R). Images `recup\assets\accessories_hd\<t>_<g>.json`+atlas, ancrage (-ox,-oy), échelle 1/zoom.
- `patch_accessories.py` → patche `accessories.swf` (dézip zlib, +1 tag `ImportAssets` a14 chid 13, +PlaceObject du leurre `[Link a14]` dans l'agrégat, rezip). Copié dans overlay-local ET dist.
- `kosme.py` → `kosme.sql` (INSERT IGNORE item_template : type=t, name, level, **statsTemplate vide, conditions vide, panoplie=-1** = équipable sans restriction), `KosmeTik.lua` (donneur + spawn `MAPS[7411].npcs[1501]`), `LangKosmeTik.as` (cas `N`=nom PNJ `o.d[1501]`, `D`=dialogue, `I`=données des 22 items `o.u[id]` ; champs `s:`/`c:` retirés pour coller à la DB).
- `installer_kosme.py` (`--vraiment`) : sauvegarde dans `sauvegardes\kosme-tik-*` (Data.lua, DofusTranslator.as, les 2 accessories.swf, dump item_template), applique SQL, copie fichiers, +1 ligne `requireReload("data/KosmeTik")` dans Data.lua et `dofus.LangKosmeTik.appliquer(...)` dans DofusTranslator.as.
- **Familiers exclus** du lot : créature suiveuse (table `pets` + cycle de marche 85 frames), système séparé, pas un accessoire porté → étape dédiée plus tard.
- **Après install** : fermer le client, `cd C:/RetroClient && node tools/package.mjs`, redémarrer serveur + client. Kosme Tik donne les items → les équiper pour valider l'affichage porté (surtout les faces en repli des capes/boucliers).
- **Rollback** : restaurer les fichiers de `sauvegardes\kosme-tik-*`, `DELETE FROM item_template WHERE id IN (43748,43934,44277,43609,43747,43957,44641,18660,18692,18694,18695,18696,18698,18699,18701,18702,18703,18709,18711,18712,18715,18718)`, retirer les 2 lignes de wiring, supprimer KosmeTik.lua/LangKosmeTik.as/a14.swf, rebuild.
- **PIÈGE icône d'inventaire** (15/12, cases vides en jeu) : un item cosmétique a besoin de DEUX graphiques distincts côté client — (1) l'apparence portée = accessoire `type_g` dans a14.swf ; (2) **l'icône d'inventaire** = un SWF `clips/items/<type>/<gfx>.swf` (ex. `clips/items/16/50135.swf`), chargé À L'EXÉCUTION (cf. `Item.as` / `InventoryShortcutItem.as` : `ITEMS_PATH + type + "/" + gfx + ".swf"`). Sans ce fichier → case grise, même si le nom (lang `I`) est chargé. Généré par `build_icones.py` (source `accessories_card`, downscale ~90px, `icone_hd.icone_swf` couleurs 16 → vectoriel, géométrie scène 54px). Copié dans overlay-local ET dist `clips/items/<t>/`. **Pas de recompilation loader ni de redémarrage serveur pour les icônes** : juste copier + relancer le client. Rollback icônes : supprimer les 22 fichiers (gfx Abrak, n'écrasent aucun vanilla).
- Vérifs utiles : la classe compile-t-elle dans le loader → `ffdec -export script` puis grep (le `-dumpSWF` ne montre pas toutes les constantes de chaîne, faux négatif). Le build est incrémental (ne compile que les classes `changed` absentes de la base) : le log dit « new class dofus.LangX » + « compiling N files ».
- **Déploiement du reste** (après validation visuelle) : reprendre `selection_test.json` → élargir aux 3579 apparences, mêmes scripts (a15.swf…, batch d'items, batch d'icônes). Vérifier d'abord qu'une clé n'est pas déjà un `type_g` vanilla (1825 clés dans a1-a13+accessories). Chaque item = ligne item_template + `o.u[id]` dans le lang + symbole `type_g` + icône `clips/items/<t>/<g>.swf`.
