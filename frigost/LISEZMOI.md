# Frigost (rangé à part)

Tout ce qui concerne Frigost est ici, **et seulement ici**. Le reste du dépôt marche sans ce dossier.
Les sous-dossiers reprennent les chemins du projet d'origine, pour savoir où chaque fichier va.

| Dossier | Contenu | Va dans |
|---|---|---|
| `creations/` | Générateurs et sorties (Python) : cartes, décors, clefs, donjons | Outils de création (ex-`creations\donjons\frigost`) |
| `creations/royalmouth/` | **Serre du Royalmouth** (Frigost I, niv. 120) : `generer.py` → `sortie/royalmouth.sql` + `SerreRoyalmouth.lua` + cartes 16010-16015 | |
| `creations/glours/` | **Antichambre des Gloursons** (Frigost II, niv. 190, boss Glourseleste) : `generer.py`, `installer_glours.py` → `sortie/glours.sql`, cartes 16020-16025, panoplie | |
| `creations/kolosso/` | **Cavernes du Kolosso** (Frigost II, niv. 190, Kolosso + Professeur Xa), Bâton Brageut : `generer.py`, `installer_kolosso.py` → `sortie/kolosso.sql`, cartes 16030-16034 | |
| `creations/clefs_monstres/` | Clefs des donjons et monstres qui les donnent (`sortie/clefs.sql`, Lua) | |
| `creations/decors_salles/`, `carte_monde/`, `visuels_d3/`, `royalmouth_icones/`, `royalmouth_lock/` | Décors des salles, carte du monde, visuels tirés de Dofus 3, icônes | |
| `creations/*.py` (racine) | Moteur de cartes : `mapio.py`, `swfmap.py`, `cellio.py`, `rendu.py`, `generer_carte(s).py` ; `lieux_frigost.json` | |
| `creations/xa-java/` | Brouillon de `XaKolosso.java` | |
| `serveur/scripts/data/*.lua` | `FrigostAcces.lua` (accès à Frigost, modifie aussi les cartes classiques 10201-11181), `AntichambreGloursons.lua`, `CavernesKolosso.lua`, `SerreRoyalmouth.lua` | `serveur/game/scripts/data/` |
| `serveur/scripts/data/maps/frigost/` | Les 27 cartes Frigost (ids 16000-16034) côté serveur | `serveur/game/scripts/data/maps/frigost/` |
| `serveur/src/.../fight/` | IA des boss : `Royalmouth.java`, `XaKolosso.java`, `Glourseleste.java` | `serveur/game/src/org/starloco/locos/fight/` |
| `client/src/classes/dofus/Lang*.as` | Textes du client : Frigost, clefs, Gloursons, Kolosso, Royalmouth | `client/src/classes/dofus/` |
| `client/overlay-local/.../data/maps/` | Les 27 cartes `.swf` du client | `client/overlay-local/...` |
| `ids.json` | Liste des ids de cartes Frigost | |

## À savoir
- **Le serveur Java ne compile pas sans `serveur/src/.../fight/*.java` d'ici** : `Fight.java` les appelle. Si tu ne veux pas Frigost, copie quand même ces 3 classes (elles ne font rien sans les monstres en base).
- `serveur/game/scripts/Data.lua` charge les 4 Lua Frigost (`requireReload("data/SerreRoyalmouth")`…) : sans Frigost, retire ces 4 lignes, sinon le serveur ne démarre pas.
- De même, `client/src/classes/dofus/DofusTranslator.as` appelle les `Lang*.as` d'ici : copie-les pour compiler le client.
- L'export de base (`../base/starloco_game.sql`) contient les monstres, sorts, objets et cartes Frigost. Les `sortie/*.sql` servent à les réinstaller sur une autre base.
  **Attention** : l'export d'origine n'était pas complet. Il lui manquait les sorts 3842 à 3849 (Fleuro, Blerom, Wolvero des Cavernes du Kolosso), qui ont été repris de `creations/kolosso/sortie/kolosso.sql` (audit IA, `docs/audits/4-ia.md`). Si ta base vient de l'ancien export, réapplique `kolosso.sql` ou vérifie que ces sorts existent.
- Ordre pour réinstaller un donjon : `python -I generer.py` (fabrique `sortie/`), puis l'installeur (`installer_*.py`, essai puis `--vraiment`), puis recompiler le client si des `Lang*.as` ont changé.
- Les scripts ont des chemins écrits en dur vers `C:\DofusLocal` et `C:\RetroClient` (voir `../CLAUDE.md`, tableau des chemins).
- Valeurs : comme Abrak quand Abrak a le donjon, sinon Dofus 3 (rapports dans `royalmouth/donnees/RAPPORT.md` et `validation-monstres.md`).
