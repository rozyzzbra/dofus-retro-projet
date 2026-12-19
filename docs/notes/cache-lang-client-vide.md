---
name: cache-lang-client-vide
description: "undefined" en jeu sur effets/panoplies = cache lang du client vide (E, IS), pas les données ; corriger en montant la version dans web\v150\lang
metadata:
  type: project
---

2026-12-13 : « undefined » sur les effets d'objet et le nom/les bonus de panoplie venait du cache Flash du client 1.50 (dist) : ANKXTRASO_0_E et ANKXTRASO_0_IS vides (~145 octets) dans %APPDATA%\Dofus Retro\Pepper Data\Shockwave Flash\WritableRoot\#SharedObjects\9AHPF6ZT\localhost\##<hash>\00000001.sol (nom du SO lisible dans l'en-tête). Le client garde la version notée et ne recharge pas.

**Why:** j'ai d'abord cherché dans les données (encyclopédie) et annoncé la correction sans voir l'écran ; l'utilisateur a eu de nouveau « undefined ».

**How to apply:** pour un texte manquant en jeu, vérifier d'abord la taille des .sol du cache. Correction : copier swf/<fichier>_fr_N.swf en N+1 dans C:\DofusLocal\web\v150\lang et mettre N+1 dans versions_fr.txt (fait : effects 1401, itemsets 1397) ; le serveur de langue (port 80, Lancer-StarLoco.bat) doit tourner au lancement du client. Cause probable du vidage : client lancé sans le serveur de langue, non prouvée. Ne jamais dire « plus de undefined » sans contrôle en jeu.
