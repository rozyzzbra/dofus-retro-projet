# Fenetre de forgemagie en jeu (13/12/2026)

Tableau min / max / actuel, runes simple / Pa / Ra en un clic (sac puis banque), historique, dans la
fenetre ForgemagusCraft du client 1.50. Images des emplacements reprises de `C:\extraction`
(mise en page refaite d'apres une capture de la fenetre Abrak ; verifiee au banc d'essai Flash, pas encore en jeu).

- Client : `C:\RetroClient\src\classes\dofus\FmPanel.as`, images `src\assets\new\forge\`,
  image `forge/croix`, retouches dans `ForgemagusCraft.as`, `aks\Exchange.as`, `aks\DataProcessor.as`.
- Serveur : `AbrakFm.paquet` / `paquetClient`, cas `EZ` dans `GameClient.parseExchangePacket`.
- Runes PA, PM et PO : pas de bouton dans le tableau. On les pose a la main depuis l'inventaire
  (double-clic ou glisser dans la case de rune) puis "Fusionner". Leur ligne reste affichee,
  sans bouton (`aLaMain` dans `AbrakFm.paquet`). Elles restent dans "Runes en banque".
- Fluidite : le serveur fusionne sans delai et pousse le resultat (`EZF`) puis l'etat (`EZE`) ; aucune minuterie client.
- Exos comme Abrak (wiki.abrak.fr/metiers/forgemagie) : PA/PM 2 %, PO 1 %. 101,4 de poids au plus par ligne
  (sauf jet natif), sans limite sur l'objet : PA + PM + PO se cumulent (choix local, Abrak limite a 101) ; au-dela la rune est refusee et gardee (`AbrakFm.refusExo`).
  Resistances : 4 (en %) et 5 (fixe) pour cette limite. Chasse ne saute jamais. Chances affichees apres la fusion.
- Exo PA/PM/PO rate : perte comme Abrak (14/12, a la demande) : environ 87 de poids pour une Ga Pa, sur 1 a 5 lignes (Abrak 89, 30 releves). Le reliquat ne paie pas. PM / PO : meme regle, au prorata du poids, sans releve.
- Taux des runes normales = vrais taux Abrak (14/12/2026) : `AbrakFm.chances` / `taux`, table ajustee sur 13 400 fusions relevees
  en jeu sur Abrak (`C:\Users\utilisateur\retro bot\bot_forgemagie\historique_forges.csv`), a 3 points pres sur 95 % des releves.
  Plus de 30 de poids au-dessus du max : jamais releve, ancien calcul.
- Pertes des runes normales = Abrak (`AbrakFm.perteRune` / `pertesRune`), verifiees en rejouant 15 691 fusions relevees :
  reussite 39,5 % (Abrak 37,6), rates qui coutent 35 % (35), perte moyenne 0,23 du poids de la rune (0,25).
- Un exo ou une ligne au-dessus du max paie en premier (91 %) : remettre une rune normale apres un exo PA le fait presque toujours sauter (a la demande).
- Une rune posee a la main (Ga Pa...) reste dans sa case quand on clique les runes du tableau (`AbrakFm.appliquerRune`).
- Robots de test (serveur de test) : `test/robot-ia/fm_ecran.py` clique dans la fenetre visible jusqu'au +1 PA ; `fm_max.py` sans fenetre.
- Inventaire : `Exchange.inventory` est une copie faite a l'ouverture ; `FmPanel.synchroniser` la recale sur le vrai
  sac (runes de banque, rune consommee). `GameClient` refuse de poser plus que le stock du sac.
- Tableau (14/12) : image de la rune si le sac en contient, case grise sinon ; quantite dans l'infobulle (`FmPanel.chargerIcone`).
  La rune d'invocation a sa case ; seules PA / PM / PO se posent a la main (`AbrakFm.paquet`, `aLaMain`).
- Historique : la fusion la plus recente en haut, 80 lignes au maximum.
- Paquets : client `EZG` (etat), `EZF` (fusionner la rune posee), `EZR<idRune>` (poser une rune du sac + fusionner), `EZQ` (contenu banque),
  `EZT<id>:<qte>;...` (transfert) ; serveur `EZF<resultat>;<rune>;<effet:ecart,...>`
  (0 succes, 1 neutre, 2 echec), `EZE...` (etat), `EZQ<cout>|...`.
- "Runes en banque" (`FmBanque.as`) : transfert banque -> sac, au cout d'une ouverture de banque
  (1 kama par objet different en banque). Filtre "apparat" (masque) ajoute a l'inventaire de forge.
- Installer : `python -I outils/installer.py creations/objets/forgemagie --java <AbrakFm.java> <GameClient.java>`
  puis `node tools/package.mjs` dans RetroClient.
- Avant la refonte fluide : `sauvegardes/forgemagie-fluide-20261213/` (client + serveur).
- Annuler : remettre le `game.jar` de `sauvegardes/installs/<date>-forgemagie/`.

## Transferts rapides (tous les echanges)
- Ctrl+clic pour choisir plusieurs objets, puis Ctrl+double-clic : ajoute a l'artisanat (Craft, SecureCraft).
- Banque / coffre / concasseur : menu "Trier / Transferer" (tous les objets, ou ceux deja presents).
- Serveur : un paquet `EMO` avec plusieurs objets est decoupe (`movementItemOrKamas`) ; concasseur : 250 objets.
- Client : `Exchange.movementItems` envoie par paquets de 20 (limite serveur 1024 octets).
- Fichiers : `InventoryViewer`, `Storage`, `Decraft`, `Craft`, `SecureCraft`, `GameClient.java`, `Player.java`.
