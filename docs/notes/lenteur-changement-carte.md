---
name: lenteur-changement-carte
description: "Écran noir de ~2 s à chaque changement de carte (client 1.50) — corrigé le 14/12/2026, rapidité confirmée en jeu par l'utilisateur"
metadata:
  type: project
---

Cause : `mapLoaded` → `MiniMap.updateHints` parcourt ~700 repères, chacun lit 3 fois ou plus les données de cartes ("MA"), et `DofusTranslator.getValueFromSOXtra` rejouait les 23 `Lang*.appliquer` à chaque lecture (LangMusiques sur MA et LangCarte sur HI sans garde « déjà fait »). Serveur hors de cause.

Correction (14/12/2026) : retour direct dans `getValueFromSOXtra` après 3 passages par donnée, coordonnées gardées dans `Hint.as`, repères gardés d'une carte à l'autre dans `MiniMap.as` (`_oReperes`). Sauvegarde (sources + ancien loader.swf) : `C:\DofusLocal\sauvegardes\lenteur-carte-20261214-192321`.

**How to apply:** si l'utilisateur dit que c'est encore lent, mesurer de nouveau `mapLoaded` avant d'accuser autre chose. Les extensions Lang* doivent finir leur travail en 3 lectures maximum : une donnée ajoutée plus tard ne serait plus reprise.

**Piège du compilateur (FFDec) :** dans une fonction qui utilise `_global`, la variable `_loc2_` prend le même registre et écrase `_global`. Après un build, décompiler la classe touchée et chercher `_global = ` ; contourner avec `this.api` ou `isNaN` tout court. Voir [[client-abrak-godot]] pour l'autre client.
