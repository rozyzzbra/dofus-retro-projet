# Corrections du 13/12/2026 (comparatif Abrak)

**Règle** : la référence reste le client officiel 1.50 (choix du 12/12, `creations\systemes\officiel-150`). Pour un monstre dont le 1.50 cache les PV, PA ou PM, on prend la valeur d'Abrak, mais seulement si :
- elle est identique à celle du cache officiel d'Abrak ;
- elle correspond au même niveau que dans le 1.50.

Un champ n'est changé que si la valeur est connue pour tous les grades du monstre. Les créations (Frigost, Sakaï, Merkator…) ne sont jamais touchées.

`ref150.json` = client 1.50 décompilé, copié depuis les données du 12/12.

## Installé
- **77 monstres** (`corrections-monstres/`) :
  - surtout des PA/PM à 1;1 remplacés par les vraies valeurs : Torche, Oto Mustam, Robots, Fuu Yie, Mulou Grankrok, les Fantômes de familiers, Prismes, Miliciens…
  - PM -1 corrigés en 0 sur les invocations fixes (Totems, Coquille Soignante, Tonneau) ;
  - PV : Grasmera et Grozilla à 100 000, Péki Garou à 12 000-16 000, Tofu Dégénéré.
- **1 objet** (`corrections-objets/`) : Tête de Citwouille (initiative 1-10, vitalité 1-5).
- Sauvegardes complètes de la base : `sauvegardes\installs\20261213-114020-corrections-monstres` et `...-114112-corrections-objets`.

## Annuler
Base allumée, serveur de jeu éteint :

    bash C:/DofusLocal/outils/base/qf.sh C:/DofusLocal/creations/systemes/corrections-abrak/annuler-monstres.sql
    bash C:/DofusLocal/outils/base/qf.sh C:/DofusLocal/creations/systemes/corrections-abrak/annuler-objets.sql

## Volontairement non changé
- **Recettes** : elles sont alignées sur le 1.50 depuis le 12/12. Abrak suit une version officielle plus récente.
- **Objets** : l'équipement est déjà conforme au 1.50. Les écarts avec Abrak viennent d'une version plus récente (par exemple, Dofus Émeraude 51-200 chez Abrak, 51-100 dans le 1.50). Les dommages restent rangés sous l'effet 121 (choix du serveur, forgemagie comprise). Les consommables, Dofus et familiers ne sont pas touchés : 80 objets ont un 1.50 sans bonus, et leurs effets sont spéciaux.
- **Panoplies** : le 1.50 donne des bonus à 0 pour les 6 qui diffèrent (bronze, argent, or) : données cachées, donc non reprises.
- **Sorts de classe** : Abrak diffère de l'officiel (sorts modifiés par Abrak), donc pas de correction.
- **Butin** : 34 écarts d'arrondi seulement.
- **Demi Père Fwetar** : la référence lui donne 100 PA au grade 2, valeur farfelue, donc exclu.
- **Frigost** : les PV ×0,4 sont voulus.
- **Contenu absent** (donjons, monstres, objets d'Abrak) : ce n'est pas une correction mais un ajout de contenu.
