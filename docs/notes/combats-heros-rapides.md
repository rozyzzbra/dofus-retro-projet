---
name: combats-heros-rapides
description: "Entrée des héros en combat et « Prêt » accélérés (14/12/2026) — délais serveur ; banc de mesure mesure_combat.py"
metadata:
  type: project
---

Attentes volontaires du serveur réduites le 14/12/2026 : entrée des héros 1 s → 0,2 s, « Prêt » du maître → combat 1 s → 0,1 s (mesuré sur le serveur de test, 2 héros sans fenêtre). Calcul dans `Party.abrakDelaiCombat` ; le réglage `.interval` ajoute (n-1) secondes ; une vraie fenêtre garde 0,4 s (1 s si ramenée d'une autre carte).

Installé dans game.jar le 14/12/2026. Sauvegarde : `sauvegardes\combats-rapides-20261214-193312`.

**How to apply:** pour mesurer : `python -I C:/DofusLocal/test/robot-ia/mesure_combat.py <jar>` (serveur de test, ports 4450/5556 ; arrêter ensuite). L'API 8082 est celle du vrai serveur s'il tourne : ne pas lancer heros_test.py à ce moment. Voir [[lenteur-changement-carte]].
