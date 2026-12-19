# Donjon "Aquadome de Merkator" (Dofus 3, donjon 73, niveau 200, boss Merkator 3534) pour le serveur Retro local.
#   sortie\merkator.sql            -> base starloco_game (sorts, monstres, clef, ressources, 3 panoplies, recettes, butin)
#   sortie\AquadomeMerkator.lua    -> serveur (groupes des 5 salles, fin de combat, PNJ gardien)
#   sortie\cartes\<id>_x_y.lua + <id>_0706131721X.swf -> serveur + client (salles converties des cartes Dofus 3)
#   sortie\LangMerkator.as         -> client (noms : monstres, sorts, objets, panoplies, recettes, PNJ, dialogue, sous-zone, cartes)
#   sortie\clips\items\<type>\<n>.swf -> client (icones Dofus 3)
#   sortie\adaptations.txt, rapport_cartes.txt, ids.json
# python -I generer.py   (n'installe rien)
# Ce fichier = DONNEES seulement ; tout le travail est dans moteur.py (reutilisable pour les prochains donjons).
# Donnees Dofus 3 : donnees\textes.json (donnees\extraire.py), monstres.csv (d3_monstres.py, sprites/PV choisis ici).
import os, sys
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
import cartes_abrak
from moteur import S, R, DMG, ALLIE, ALLIES, ENNEMI, LANCEUR, fabriquer

# ---------------------------------------------------------------- identifiants (= ids Dofus 3, verifies libres)
# Bosko Tho (3539), Poulpor (3540) et Kralab Rah (3541) retires : absents du donjon d'Abrak (MONSTRES_ANCIENS les efface de la base).
MER, PIK, HAR, KRB, ESK, CYC = 3534, 3535, 3538, 3542, 3543, 3544
CLEF = 14870
PILE, BOITE, PINCE, CARAPACE, PIC, HUILE, OEIL, SANG, CUIR, BRODERIE, BARBE_CYC, CHAUSSETTE, BARBE, COEUR = (
    14795, 14818, 14817, 14819, 14822, 14823, 14853, 14859, 14860, 14861, 14862, 14863, 14864, 14865)
METAL, DOFUS = 20162, 18043                       # Metal abyssal, Dofus Abyssal
ECLAT, GELE, ARDO = 20508, 20518, 20520           # crees par la Mine de Sakai (installer les deux donjons ensemble)
DORA, TALISMAN, ANNEAU = 14877, 14878, 14879

# ---------------------------------------------------------------- sorts : chiffres d'Abrak, textes a nous
# Ids 4330-4354 : les anciens 4010-4048 existaient deja dans le client officiel (mauvais noms en jeu) -> SORTS_ANCIENS les efface.
# Sorts declenches : marques 2950-2962 (abrak-mecaniques\java\Declencheurs.java).
F = lambda eid, a, tours=0, **k: R(eid, a, tours=tours, de=True, **k)
def PCT(a, tours, zone='Pa', cible=LANCEUR): return F(138, a, tours, zone=zone, cible=cible)
def MARQUE(eid, sort, tours, cible=LANCEUR): return R(eid, sort, tours=tours, cible=cible)
def PESANTEUR(tours=1): return R(950, -1, -1, 7, tours=tours)
SORTS = [
    # ---- Merkator
    S(4330, "Torpillage de glace", "Dommages Eau au corps à corps ; la cible perd beaucoup de vitalité et ne peut plus être déplacée pendant 1 tour.",
      [DMG(96, 121, 140), R(2962, 250, 500, tours=1, de=True), PESANTEUR()], [DMG(96, 151, 170), R(2962, 300, 600, tours=1, de=True), PESANTEUR()],
      pa=5, po=(1, 1), ldv=False, tour=2, cible=1),
    S(4331, "Sondage de Bronze", "Dommages Terre en ligne à courte portée.",
      [DMG(97, 101, 120, 'Le', ENNEMI)], [DMG(97, 121, 140, 'Le', ENNEMI)], pa=5, po=(1, 3), ligne=True, tour=1, cc=20),
    S(4332, "Baphe Thysca", "Merkator se prépare : au début de son prochain tour, la Marée Descendante attire tous les ennemis alignés avec lui, puis Sondage de Bronze frappe le plus proche.",
      [MARQUE(2961, 4334, 1)], pa=1, po=(0, 0), ldv=False, tour=1, cd=2, type=1, cc=0, ec=0),
    S(4333, "Bouche-à-Bouche", "Appelle un mercenaire au hasard.", [R(181, '%d:%d:%d:%d' % (CYC, PIK, ESK, KRB), 1)],
      pa=5, po=(1, 5), tour=1, cd=5, type=-1, libre=True, cc=0, ec=0),
    S(4334, "Marée Descendante", "Attire de 11 cases tous les ennemis alignés avec Merkator et leur retire 4 PM. Part aussi toute seule au tour qui suit Baphe Thysca.",
      [R(6, 11, zone='Xl', cible=ENNEMI), F(127, 4, 1, zone='Xl', cible=ENNEMI)],
      pa=4, po=(0, 0), ldv=False, tour=1, cc=0, ec=0),
    # ---- Pikoleur
    S(4336, "Par ici", "Échange de place avec la cible, l'attire de 9 cases, l'empêche d'être déplacée et lui retire 4 PM pendant 1 tour, puis dommages Feu.",
      [R(8), R(6, 9), PESANTEUR(), F(127, 4, 1), DMG(99, 30, 50)], pa=5, po=(1, 10), ligne=True, tour=1, cd=2, cc=0),
    S(4337, "Perforage", "Dommages Air autour du Pikoleur, selon sa vie.",
      [F(87, 10, zone='Ce', cible=ENNEMI)], [F(87, 15, zone='Ce', cible=ENNEMI)], pa=6, po=(0, 0), ldv=False, tour=1),
    # ---- Harpo
    S(4338, "Moule Chote", "Dommages Eau à distance et retire 3 PO pendant 2 tours.",
      [DMG(96, 30, 50), F(116, 3, 2)], [DMG(96, 40, 60), F(116, 3, 2)], pa=4, po=(5, 12), modpo=True, tour=2, cible=1),
    S(4339, "Tireur Franc", "Dommages Terre en ligne et repousse d'une case.",
      [DMG(97, 60, 80), R(5, 1)], [DMG(97, 80, 120), R(5, 1)], pa=4, po=(4, 6), ligne=True, tour=2, cible=1),
    S(4340, "Campeur et sans reproches", "Le Harpo ne bouge plus, renforce beaucoup Moule Chote, repousse les ennemis à son contact.",
      [R(293, 4338, -1, 150, tours=1, cible=LANCEUR), F(169, 10, 1, cible=LANCEUR), R(5, 4, zone='Xb', cible=ENNEMI)],
      pa=4, po=(0, 0), ldv=False, tour=1, cd=3, type=1, cc=0),
    S(4341, "Cessez-le-feu", "Part tout seul quand un Harpo qui campe est frappé.", [R(108, 90, 150, de=True)], pa=0, po=(0, 0), ldv=False, cc=0),
    # ---- Krabouilleur
    S(4342, "Pince d'or", "Vole de la vie dans l'élément Terre ; la cible ne peut plus être déplacée pendant 1 tour.",
      [DMG(92, 60, 70), PESANTEUR()], [DMG(92, 70, 80), PESANTEUR()], pa=4, po=(1, 3), tour=2, cible=1),
    S(4343, "Pincendie", "Dommages Feu et attire la cible de 3 cases.",
      [DMG(99, 50, 60), R(6, 3)], [DMG(99, 60, 70), R(6, 3)], pa=4, po=(2, 5), ligne=True, tour=2, cible=1),
    S(4344, "Flou de mer", "Pendant 1 tour, celui qui frappe le Krabouilleur est renvoyé sur sa case de début de tour, et le Krabouilleur réduit les dommages suivants.",
      [MARQUE(2957, 4345, 1)], pa=4, po=(0, 0), ldv=False, tour=1, cd=3, type=1, cc=0),
    S(4345, "Flou de mer : protection", "Part toute seule quand un Krabouilleur sous Flou de mer est frappé.", [F(105, 100, 1, cible=LANCEUR)],
      pa=0, po=(0, 0), ldv=False, cc=0),
    # ---- Eskoglyphe
    S(4346, "Maraude à la Joie", "Vole de la vie dans l'élément Air, plus 10 % de la vie qui manque à l'Eskoglyphe (Terre).",
      [DMG(93, 50, 70), F(276, 10)], [DMG(93, 71, 80), F(276, 12)], pa=4, po=(1, 3), ligne=True, ldv=False, tour=2, cible=1),
    S(4347, "Glycol Roulé", "Pose un glyphe en croix de 6 cases pendant 3 tours et y vole de la vie dans l'élément Feu. Ne finissez jamais votre tour sur le glyphe !",
      [R(402, 4348, 1, 1, tours=3, zone='Xg'), DMG(94, 35, 50, 'Xg', ENNEMI)], pa=4, po=(0, 0), ldv=False, tour=1, cc=0),
    S(4348, "Glyphe du Glycol", "En fin de tour : tue l'ennemi qui se trouve sur le glyphe ; l'Eskoglyphe perd 70 points de vie.", [R(141, 1, cible=ENNEMI), F(109, 70, cible=LANCEUR)],
      pa=0, po=(0, 0), ldv=False, cc=0),
    S(4349, "Prédateur de gloire", "L'Eskoglyphe gagne 2 PM ; s'il est frappé pendant 1 tour, ses alliés proches gagnent 1 PM et 100 % de dommages.",
      [F(128, 2, 1, cible=LANCEUR), MARQUE(2958, 4350, 1)], pa=4, po=(0, 0), ldv=False, cd=3, type=1, cc=0),
    S(4350, "Filouteriposte", "Part toute seule quand un Eskoglyphe sous Prédateur de gloire est frappé.",
      [F(128, 1, 1, zone='Ci', cible=ALLIE), PCT(100, 1, 'Ci', ALLIE)], pa=0, po=(0, 0), ldv=False, cc=0),
    # ---- Cyclophandre
    S(4351, "Apnée Crochue", "Dommages Eau au corps à corps.", [DMG(96, 50, 60)], [DMG(96, 60, 70)], pa=4, po=(1, 1), ldv=False, tour=2, cible=1),
    S(4352, "Gras de marée", "Attire la cible de 4 cases, lui inflige des dommages Feu selon la vie du Cyclophandre, puis la repousse de 4 cases.",
      [R(6, 4), F(88, 20), R(5, 4)], pa=4, po=(1, 6), ligne=True, tour=2, cible=1, cc=0),
    S(4353, "Relou de mer", "Le Cyclophandre gagne 2 PM ; s'il est frappé au corps à corps pendant 2 tours, il protège ses alliés au contact.",
      [F(128, 2, 2, cible=LANCEUR), MARQUE(2959, 4354, 2)], pa=4, po=(0, 0), ldv=False, cd=3, type=1, cc=0),
    S(4354, "Relou de mer : protection", "Part toute seule quand un Cyclophandre sous Relou de mer est frappé au corps à corps.",
      [F(105, 100, 1, zone='Xb', cible=ALLIES)], pa=0, po=(0, 0), ldv=False, cc=0),
]
ADAPTATIONS_SORTS = [
    "Par ici et Gras de maree : la cible est gardee pour tous les effets du sort (Declencheurs.cibles), dans l'ordre d'Abrak.",
    "Glyphe du Glycol : fin de tour, en croix ; tue les ennemis et coute 70 points de vie au lanceur (effets 141 et 109 d'Abrak).",
    "Une marque part une seule fois par sort ou coup d'arme.",
]

# ---------------------------------------------------------------- salles (id Retro, id Dofus 3, nom, x, y, groupe)
X, Y = 13, 27              # coordonnees affichees (quartier de Sufokia dans Retro)
SALLES = [
    (16200, 119276033, "Première salle", X, Y, [PIK, HAR, KRB, ESK, PIK, HAR, KRB, ESK]),
    (16201, 119277057, "Deuxième salle", X, Y, [HAR, KRB, ESK, CYC, PIK, HAR, KRB, ESK]),
    (16202, 119278081, "Troisième salle", X, Y, [PIK, KRB, ESK, CYC, HAR, CYC, PIK, KRB]),
    (16203, 119276035, "Quatrième salle", X, Y, [PIK, HAR, KRB, ESK, CYC, PIK, HAR, PIK]),
    (16204, 119277059, "Antre de Merkator", X, Y, [MER, PIK, HAR, KRB, ESK, CYC, PIK, HAR]),
]

# ---------------------------------------------------------------- objets, recettes et butin : chiffres d'Abrak
STATS_FIXES = {
    DOFUS: [(174, 101, 500)],
    DORA: [(125, 201, 250), (119, 31, 60), (138, 10, 15), (124, 21, 35), (176, 20, 30), (112, 6, 10), (115, 3, 5), (211, 3, 5), (212, 3, 5), (226, 16, 25)],
    TALISMAN: [(111, 1, 0), (117, 1, 0), (125, 251, 300), (123, 31, 60), (176, 21, 30), (138, 10, 15), (124, 26, 40), (112, 6, 10), (115, 3, 5),
               (213, 3, 5), (210, 3, 5), (241, 3, 5)],
    ANNEAU: [(117, 1, 0), (125, 151, 200), (126, 31, 50), (124, 26, 35), (176, 16, 25), (112, 4, 6), (115, 2, 3), (212, 3, 5), (174, 101, 200)],
}
BONUS_FIXES = {320: {2: [(119, 30, 0), (126, 30, 0), (123, 30, 0), (176, 10, 0), (112, 5, 0)],
                     3: [(119, 50, 0), (126, 50, 0), (123, 50, 0), (176, 20, 0), (112, 10, 0), (182, 1, 0)]}}
RECETTES_FIXES = {
    CLEF: (65, 182, [(2303, 10), (926, 4), (8363, 3), (1018, 3), (2646, 2), (2294, 2), (965, 2), (2274, 1)]),   # Abrak : clef fabriquee (Bricoleur)
    TALISMAN: (16, 12, [(BARBE_CYC, 36), (11529, 15), (PILE, 12), (HUILE, 9), (BARBE, 4), (GELE, 4), (ARDO, 2), (8863, 1)]),
    ANNEAU: (16, 11, [(CUIR, 54), (PILE, 12), (1696, 10), (CHAUSSETTE, 9), (ECLAT, 3), (8384, 1), (COEUR, 1), (9133, 1)]),
    DORA: (27, 63, [(PIC, 42), (8761, 14), (PILE, 12), (BRODERIE, 9), (8916, 7), (11531, 5), (BARBE, 4), (6481, 1)]),
}
NIVEAUX = {DORA: 195, TALISMAN: 198, ANNEAU: 197, DOFUS: 1}
NIVEAUX.update({i: 200 for i in (PILE, PINCE, CARAPACE, PIC, HUILE, OEIL, SANG, CUIR, BRODERIE, BARBE_CYC, CHAUSSETTE, BARBE, COEUR, METAL)})
POIDS = {i: 2 for i in (PILE, PINCE, CARAPACE, PIC, HUILE, OEIL, SANG, CUIR, BRODERIE, BARBE_CYC, CHAUSSETTE, BARBE, COEUR, METAL)}; POIDS[DOFUS] = 5
BUTIN = ([(MER, DOFUS, 0.03), (MER, COEUR, 0.3), (MER, BARBE, 3)] + [(m, PILE, 75) for m in (HAR, KRB, ESK, PIK)] + [(CYC, PILE, 60)]
         + [(m, METAL, 75) for m in (HAR, KRB, ESK, PIK, CYC)]
         + [(HAR, OEIL, 30), (HAR, SANG, 30), (KRB, PINCE, 30), (KRB, CARAPACE, 30), (ESK, BRODERIE, 30), (ESK, CUIR, 15), (PIK, HUILE, 30), (PIK, PIC, 30),
            (CYC, BARBE_CYC, 30), (CYC, CHAUSSETTE, 30)])

CFG = dict(
    NOM='merkator', NOM_DONJON="Aquadôme de Merkator", SOURCE='C:\\DofusLocal\\creations\\donjons\\merkator\\generer.py',
    OUT=os.path.join(ICI, 'sortie'), DON=os.path.join(ICI, 'donnees'), CSV=os.path.join(ICI, 'monstres.csv'),
    SORTS=SORTS, ADAPTATIONS_SORTS=ADAPTATIONS_SORTS, SALLES=SALLES, THEME='tactique', CARTES=cartes_abrak,   # disposition d'Abrak, mode tactique force (installer_merkator.py : TACTIQUE)
    CLEF=CLEF, PRIX_CLEF=20000,
    RESSOURCES=[PILE, BOITE, PINCE, CARAPACE, PIC, HUILE, OEIL, SANG, CUIR, BRODERIE, BARBE_CYC, CHAUSSETTE, BARBE, COEUR, METAL, DOFUS],
    STATS_FIXES=STATS_FIXES, BONUS_FIXES=BONUS_FIXES, RECETTES_FIXES=RECETTES_FIXES, NIVEAUX=NIVEAUX, POIDS=POIDS, BUTIN_FIXE=BUTIN,
    SORTS_ANCIENS=list(range(4010, 4049)), MONSTRES_ANCIENS=[3539, 3540, 3541],
    PANOPLIES={318: 318, 319: 319, 320: 320},      # id Dofus 3 -> id itemsets Retro (libres : max 216)
    ICONES_PNG={CLEF: 'C:/extraction/recup/assets/ui/evenementials/bestfarmer/3/84729.png'},   # seule icone d'objet presente dans l'extraction
    PANOPLIES_RETIREES=[318, 319],                 # Pikoplie et Cartographe n'existent pas chez Abrak
    INGREDIENTS_GARDES={11931},                    # Griffe de Kolosso (existe dans la base locale)
    SUBST_RARE=BARBE, SUBST_COMMUN=METAL, SUBST_MAX=10,   # Barbe de Merkator (3 %), Metal abyssal (75 %)
    ICONE_DEBUT=960,                               # clips\items\<type>\960.swf ... (libres dans dist)
    SA_SERVEUR=32, SA_CLIENT=807, AREA_CLIENT=0,   # sous-zone serveur de la carte 1908 ; sous-zone client = id Dofus 3 (A VERIFIER : zone 0)
    PNJ=1620, PNJ_GFX=30, QUESTION=10270, REP_CLEF=103170, REP_TROUSSEAU=6602,
    LUA_FICHIER='AquadomeMerkator', LUA_VAR='AquadomeMerkator', CLASSE_AS='LangMerkator',
    ENTREE=(29705, 240),                           # comme Abrak : antichambre de Sufokia [20,22] (antichambre.py)
    SORTIE=(29705, 254),                           # apres Merkator : retour a l'antichambre
    TXT=dict(
        pnj_n="Scaphandrier de l'Aquadôme",
        question="Blub... Sous ces eaux se cache l'Aquadôme de Merkator, le repaire des Mercemers. \n \n"
                 "Pour y descendre, il te faut la Clef de l'Aquadôme de Merkator. Je peux t'en vendre une. \n \n"
                 "Méfie-toi : Merkator appelle ses mercenaires en plein combat et attire ses proies à lui !",
        rep_clef="Donner la Clef de l'Aquadôme de Merkator."),
)

if __name__ == '__main__':
    fabriquer(CFG)
