# Donjon "Mine de Sakai" (Dofus 3, niveau 190, boss Grolloum) -> serveur Retro + client 1.50.
#   python -I generer.py      ecrit tout dans sortie\ ; n'installe rien (voir installer_sakai.py)
# Donnees : donnees\textes_d3.json (donnees\extraire.py, lecture seule de Dofus 3) ; moteur.py fait SQL, Lua, AS, cartes, icones.
# PV, niveaux, degats, butin, recettes, bonus d'objets : chiffres d'Abrak. Caracteristiques (force...) : choisies ici (inconnues). Ids Retro propres a nous : les ids Dofus 3 de ces objets et monstres sont deja pris dans Retro 1.50.
import os, sys, json
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
from moteur import S, R, DMG, ALLIE, ALLIES, ENNEMI, LANCEUR, fabriquer

# ---------------------------------------------------------------- ids Dofus 3 -> Retro
MOB = {2932: 4100, 2933: 4101, 2934: 4102, 2935: 4103, 2936: 4104, 2937: 4105, 2941: 4106, 2942: 4107}
GOB, SAP, OUI, MAR, PER, COU, GOBUS, GRO = MOB.values()
CLEF, PEPITE, OREILLE, OEIL, PEAU, PERONE, OEUF, PIERRE, ECLAT, ESTOMAC = range(20500, 20510)
GELE, OBSI, ARDO = 20518, 20519, 20520
OBJ = {8329: CLEF, 11522: PEPITE, 11519: OREILLE, 11521: OEIL, 11527: PEAU, 11525: PERONE, 11533: OEUF, 11530: PIERRE,
       11517: ECLAT, 11110: OBSI, 12728: ARDO, 11468: 20510, 11469: 20511, 11473: 20512, 11474: 20513,
       11470: 20514, 11471: 20515, 11472: 20516, 11514: 20517,
       11943: 20432}                              # Queue de Glourseleste : existe deja (Antichambre des Gloursons)
SCEPTRE = 20517
# Deux ressources propres a Abrak : seulement le nom et le role ; textes ecrits ici, icones deja dans le client officiel
OBJETS_PERSO = {
    ESTOMAC: dict(nom="Estomac du Perkü", type=15, niv=186, poids=1, gfx=615, recette=None,
                  desc="Un Perkü avale tout ce qu'il trouve dans la mine, même les cailloux. Mieux vaut ne pas fouiller à l'intérieur."),
    GELE: dict(nom="Fragment gelé", type=51, niv=190, poids=1, gfx=141, recette=None,
               desc="Un morceau de la carapace du Grolloum. Il reste glacé, même près d'un bon feu."),
}

def traduire():
    """textes_d3.json (ids Dofus 3) -> textes.json (nos ids) ; les objets inconnus de Retro passent en negatif (remplaces dans les recettes)"""
    t = json.load(open(os.path.join(ICI, 'donnees', 'textes_d3.json'), encoding='utf-8'))
    n = lambda i: OBJ.get(int(i), -int(i))
    t['objets'] = {str(n(k)): v for k, v in t['objets'].items()}
    for o in t['objets'].values():
        if o['recette']: o['recette']['ing'] = [[n(i), q] for i, q in o['recette']['ing']]
    for p in t['panoplies'].values(): p['objets'] = [n(i) for i in p['objets']]
    t['butin'] = {str(MOB[int(m)]): [dict(d, objet=n(d['objet'])) for d in b] for m, b in t['butin'].items()}
    json.dump(t, open(os.path.join(ICI, 'donnees', 'textes.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

# ---------------------------------------------------------------- sorts : chiffres d'Abrak, textes a nous
# Sorts declenches : une marque (effets 2950-2962, abrak-mecaniques\java\Declencheurs.java) contient le numero du sort qui part tout seul.
F = lambda eid, a, tours=0, **k: R(eid, a, tours=tours, de=True, **k)
def PCT(a, tours, zone='Pa', cible=LANCEUR): return F(138, a, tours, zone=zone, cible=cible)      # + a % de dommages
def MARQUE(eid, sort, tours, cible=0, zone='Pa'): return R(eid, sort, tours=tours, zone=zone, cible=cible)
INVUL = '56'
SORTS = [
    # ---- Gobosteur
    S(4300, "Piolaid", "Dommages Air au corps à corps et retire 2 PA pendant 1 tour.",
      [DMG(98, 31, 40), F(101, 2, 0)], [DMG(98, 61, 80), F(101, 4, 0)], pa=6, po=(1, 1), ldv=False, tour=2, cible=1),
    S(4301, "Piochekour", "Augmente de 50 % les dommages du Gobosteur et des alliés à son contact pendant 4 tours.",
      [PCT(50, 4, 'Xb', ALLIES)], [PCT(100, 4, 'Xb', ALLIES)], pa=6, po=(0, 0), ldv=False, tour=1, cd=3, type=1),
    S(4302, "Piochetron", "Dommages Terre à distance, en ligne, et retire 1 PM pendant 1 tour.",
      [DMG(97, 21, 30), F(127, 1, 0)], [DMG(97, 41, 60), F(127, 2, 0)], pa=6, po=(4, 6), ligne=True, modpo=True, tour=2, cible=1),
    # ---- Sapeur
    S(4303, "Lipopette", "Dommages Feu autour du Sapeur, qui gagne 25 % de dommages pendant 4 tours.",
      [DMG(99, 31, 50, 'Xb', ENNEMI), PCT(25, 4)], [DMG(99, 61, 100, 'Xb', ENNEMI), PCT(50, 4)], pa=6, po=(0, 0), ldv=False, tour=1),
    S(4304, "Nowel", "Pendant 1 tour, si le Sapeur est frappé, il explose : dommages Terre autour de lui et 10 % de dommages en plus pendant 4 tours.",
      [MARQUE(2950, 4324, 1, LANCEUR)], pa=6, po=(0, 0), ldv=False, tour=1, cd=3, type=1, cc=0),
    # Nicheuze : Abrak = echange puis degats ; ici les cibles sont relues a chaque effet, la cible echangee ne serait plus touchee -> degats d'abord.
    S(4305, "Nicheuze", "Dommages Eau en croix, puis échange de place avec la cible.",
      [DMG(96, 16, 25, 'Xb', ENNEMI), R(8)], [DMG(96, 31, 50, 'Xb', ENNEMI), R(8)], pa=6, po=(5, 5), modpo=True, tour=2, cible=1),
    S(4324, "Goblosion", "Part toute seule quand un Sapeur sous Nowel est frappé.",
      [DMG(97, 21, 30, 'Xb', ENNEMI), PCT(10, 4)], pa=0, po=(0, 0), ldv=False, cc=0),
    # ---- Ouilleur
    S(4306, "Daipe", "Vole de la vie dans l'élément Terre ; 20 % des dommages que la cible reçoit pendant 1 tour baissent aussi sa vie maximum.",
      [F(776, 20, 1), DMG(92, 46, 60)], [F(776, 20, 0), DMG(92, 91, 120)], pa=6, po=(1, 1), ldv=False, cible=1),
    S(4307, "Shatte", "Pendant 1 tour, si l'Ouilleur est frappé, il gagne un bonus au hasard : soin, 2 PM, 50 % de dommages, 6 PA ou coups critiques.",
      [MARQUE(2951, 4325, 1, LANCEUR, 'Xa')], [MARQUE(2951, 4325, 1, LANCEUR)], pa=6, po=(0, 0), ldv=False, tour=1, cd=3, type=1),
    S(4308, "Krape", "Soigne un allié ; pendant 1 tour, il est soigné à nouveau quand il est frappé.",
      [R(108, 21, 30, de=True, cible=ALLIE), MARQUE(2953, 4327, 1, ALLIE)],
      [R(108, 41, 60, de=True, cible=ALLIE), MARQUE(2953, 4327, 1, ALLIE)], pa=6, po=(1, 4), modpo=True, cible=1, type=3),
    S(4325, "Shatte : bonus", "Part tout seul quand un Ouilleur sous Shatte est frappé.",
      [R(108, 50, ch=20, de=True, cible=LANCEUR), R(128, 2, tours=1, ch=20, de=True, cible=LANCEUR), R(138, 50, tours=1, ch=20, de=True, cible=LANCEUR),
       R(111, 6, tours=1, ch=20, de=True, cible=LANCEUR), R(115, 50, tours=1, ch=20, de=True, cible=LANCEUR)], pa=0, po=(0, 0), ldv=False, cc=0),
    S(4327, "Krape : soin", "Part tout seul quand un allié sous Krape est frappé.", [R(108, 41, 60, de=True)], pa=0, po=(0, 0), ldv=False, cc=0),
    # ---- Marodeur
    S(4309, "Chapardage", "Vole de la vie dans l'élément Eau en ligne et repousse de 2 cases.",
      [DMG(91, 41, 60, 'Lc', ENNEMI), R(5, 2, zone='Lc', cible=ENNEMI)], [DMG(91, 81, 120, 'Lc', ENNEMI), R(5, 2, zone='Lc', cible=ENNEMI)],
      pa=6, po=(1, 2), ligne=True, tour=1),
    S(4310, "Escamotage", "Pendant 1 tour, si le Marôdeur est frappé, il gagne 25 % de dommages et esquive les coups suivants au corps à corps en reculant d'une case.",
      [MARQUE(2952, 4326, 1, LANCEUR)], [MARQUE(2952, 4326, 1, LANCEUR)], pa=6, po=(0, 0), ldv=False, tour=1, cd=3, type=1),
    S(4311, "Filoutage", "Vole de la vie dans l'élément Eau en ligne et vole 1 PM.",
      [DMG(91, 21, 30, 'Lc', ENNEMI), F(77, 1, zone='Lc', cible=ENNEMI)], [DMG(96, 41, 60, 'Lc', ENNEMI), F(77, 2, zone='Lc', cible=ENNEMI)],
      pa=6, po=(3, 5), ligne=True, modpo=True, tour=1),
    S(4326, "Escamotage : esquive", "Part toute seule quand un Marôdeur sous Escamotage est frappé.",
      [PCT(25, 1), R(9, 100, 1, tours=1, cible=LANCEUR)], pa=0, po=(0, 0), ldv=False, cc=0),
    # ---- Perku
    S(4312, "Djatte", "Dommages Eau à longue portée ; pendant 1 tour, la cible perd de la vie quand elle est soignée.",
      [DMG(96, 46, 65), MARQUE(2954, 4328, 1, ENNEMI)], [DMG(96, 91, 130), MARQUE(2954, 4328, 1, ENNEMI)], pa=6, po=(1, 10), ligne=True, modpo=True, cible=1),
    S(4313, "Béni", "Les alliés proches font des dommages maximum et gagnent 50 % de dommages pendant 2 tours.",
      [R(782, tours=2, zone='Ce', cible=ALLIES), PCT(50, 2, 'Ce', ALLIES)], [R(782, tours=2, zone='Ce', cible=ALLIES), PCT(100, 2, 'Ce', ALLIES)],
      pa=6, po=(0, 0), ldv=False, tour=1, cd=3, type=1),
    S(4314, "Lautte", "Pose un Gobus, une bombe qui ne bouge pas.", [R(181, GOBUS, 179)], pa=6, po=(1, 10), ligne=True, modpo=True, cd=3, type=-1, libre=True, cc=0),
    S(4328, "Djatte : poison", "Part tout seul quand une cible de Djatte est soignée.", [DMG(96, 21, 30)], pa=0, po=(0, 0), ldv=False, cc=0),
    # ---- Courtilieur
    S(4315, "Minage", "Dommages Terre au corps à corps ; pendant 1 tour, la cible subit des dommages en plus quand elle est frappée.",
      [DMG(97, 51, 70), MARQUE(2955, 4329, 0, ENNEMI)], [DMG(97, 101, 140), MARQUE(2955, 4329, 0, ENNEMI)], pa=6, po=(1, 1), ldv=False, cible=1),
    S(4316, "Détourage", "Vole de la vie dans l'élément Eau autour du Courtilieur ; les cibles ne peuvent plus utiliser leur arme pendant 2 tours.",
      [R(950, -1, 9, 42, tours=2, zone='Xb', cible=ENNEMI), DMG(91, 26, 35, 'Xb', ENNEMI)],
      [R(950, -1, 9, 42, tours=2, zone='Xb', cible=ENNEMI), DMG(91, 51, 70, 'Xb', ENNEMI)], pa=6, po=(0, 0), ldv=False, cd=3),
    S(4317, "Chaupage", "Dommages selon la vie du Courtilieur (au plus fort à la moitié de sa vie) et attire de 4 cases.",
      [F(672, 10), R(6, 4, zone='Xa')], [F(672, 20), R(6, 4)], pa=6, po=(3, 5), ligne=True, modpo=True, cible=1),
    S(4329, "Minage : éboulement", "Part tout seul quand une cible de Minage est frappée.", [DMG(97, 26, 35)], pa=0, po=(0, 0), ldv=False, cc=0),
    # ---- Gobus
    # Gobus comme Abrak (sort 9613/9614) : 9 PA ; Gobtimisation (3 PA, +200 % dommages a lui et aux allies au contact)
    # puis Gobstruction (6 PA) : il se charge puis explose en croix sur toute la carte.
    S(4318, "Gobstruction", "Le Gobus explose : dommages Feu énormes sur toute la croix autour de lui.",
      [DMG(99, 1000, 1500, 'X_', ENNEMI), R(141, 1, cible=LANCEUR)], [DMG(99, 2001, 3000, 'X_', ENNEMI), R(141, 1, cible=LANCEUR)],
      pa=6, po=(0, 0), ldv=False, tour=1, cd=1),
    S(4319, "Gobtimisation", "Le Gobus se charge : +200 % de dommages pour lui et les alliés à son contact pendant 2 tours.",
      [PCT(200, 2, 'Xb', ALLIES)], [PCT(400, 2, 'Xb', ALLIES)], pa=3, po=(0, 0), ldv=False, tour=1, type=1),
    # ---- Grolloum (invulnerable : Declencheurs.java)
    S(4320, "Frimas", "Dommages Feu, plus 10 % de la vie qui manque au Grolloum, et échange de place avec la cible. Seulement quand il est vulnérable.",
      [DMG(99, 21, 30), F(276, 10), R(8)], [DMG(99, 41, 60), F(279, 20), R(8)], pa=5, po=(1, 4), ligne=True, ldv=False, tour=2, cible=1, interdit=INVUL),
    S(4321, "Gelée blanche", "Augmente de 200 % les dommages d'un allié pendant 1 tour. Si cet allié meurt dans les 2 tours, le Grolloum devient vulnérable.",
      [R(950, -1, -1, 40, tours=1, zone='C_', cible=ALLIE), PCT(200, 1, cible=ALLIE), MARQUE(2956, 0, 2, ALLIE)], [R(950, -1, -1, 40, tours=1, zone='C_', cible=ALLIE), PCT(400, 1, cible=ALLIE), MARQUE(2956, 0, 2, ALLIE)],
      pa=5, po=(1, 6), ldv=False, modpo=True, tour=1, cd=1, type=1),
    S(4322, "Banquise", "Vole de la vie dans l'élément Eau en ligne, retire 4 PO pendant 1 tour et soigne le Grolloum. Seulement quand il est invulnérable.",
      [DMG(91, 51, 70, 'Le', ENNEMI), F(116, 4, 1, zone='Le', cible=ENNEMI), R(108, 101, 150, de=True, cible=LANCEUR)],
      [DMG(96, 101, 140, 'Le', ENNEMI), F(116, 8, 1, zone='Le', cible=ENNEMI), R(108, 201, 300, de=True, cible=LANCEUR)],
      pa=5, po=(1, 1), ldv=False, tour=1, etat=INVUL),
    # Cycle comme Abrak (6 invocations, chacune avec son niveau) ; un seul part (chances 17/17/17/17/16/16) car le serveur n'en pose qu'une par case.
    S(4323, "Cycle", "Appelle un Gobelin de la mine au hasard.", [R(181, m, l, ch=c) for m, l, c in ((GOB, 190, 17), (SAP, 191, 17), (OUI, 193, 17), (MAR, 194, 17), (PER, 196, 16), (COU, 197, 16))],
      pa=5, po=(5, 10), ldv=False, modpo=True, cd=2, type=-1, libre=True, cc=0, ec=0),
]
EFFETS = {                                        # textes du client pour les marques (Sakai + Merkator)
    2950: "Frappé : explose (Terre) et gagne des dommages", 2951: "Frappé : gagne un bonus au hasard",
    2952: "Frappé : gagne des dommages et esquive", 2953: "Frappé : reçoit un soin",
    2954: "Soigné : subit des dommages Eau", 2955: "Frappé : subit des dommages Terre en plus",
    2956: "S'il meurt : le Grolloum devient vulnérable", 2957: "Frappé : renvoie l'attaquant à sa case de début de tour",
    2958: "Frappé : ses alliés proches gagnent 1 PM et 100 % de dommages", 2959: "Frappé au corps à corps : protège les alliés à son contact",
    2960: "Frappé : reçoit un soin", 2961: "Marée Descendante et Sondage de Bronze au prochain tour", 2962: "Retire #1{~1~2 à }#2 de vitalité",
}
ADAPTATIONS_SORTS = [
    "Les deplacements (attirer, pousser, echanger) passent apres les dommages : le serveur ne retrouve plus la cible sinon.",
    "Gobstruction : un Gobus n'explose pas a son tout premier tour (sinon aucune parade).",
    "Grolloum : invulnerable jusqu'a la mort d'un allie sous Gelee blanche, vulnerable jusqu'a la fin de son tour suivant ; toujours vulnerable s'il est seul.",
    "Une marque part une seule fois par sort ou coup d'arme.",
]

# ---------------------------------------------------------------- salles (id Retro, id Dofus 3, nom, x, y, groupe)
X, Y = -60, -30
SALLES = [
    (16040, 57935617, "Première salle", X, Y, [GOB, SAP, OUI, MAR, GOB, SAP, OUI, MAR]),
    (16041, 57936641, "Deuxième salle", X, Y, [PER, COU, GOB, SAP, GOBUS, PER, COU, GOB]),
    (16042, 57937665, "Troisième salle", X, Y, [MAR, PER, COU, GOB, OUI, GOBUS, MAR, PER]),
    (16043, 57938689, "Quatrième salle", X, Y, [GOB, SAP, OUI, MAR, PER, COU, GOBUS, GOB]),   # Gobus dans les groupes : un Gobus invoque ne donne rien
    (16044, 57934593, "Antre du Grolloum", X, Y, [GRO, GOB, SAP, OUI, MAR, PER, COU, GOB]),
]

# ---------------------------------------------------------------- objets, recettes et butin : chiffres d'Abrak
COIFFE, TUNIQUE, ANNEAU_F, AMU, ANNEAU_G, BOTTES, CAPE = 20513, 20512, 20511, 20510, 20514, 20515, 20516
STATS_FIXES = {
    CAPE: [(174, 151, 200), (125, 201, 250), (126, 41, 60), (118, 41, 60), (138, 10, 15), (124, 31, 40), (176, 11, 20), (115, 2, 3), (112, 6, 10),
           (214, 6, 10), (240, 6, 10), (242, 6, 10), (182, 1, 2)],
    BOTTES: [(128, 1, 0), (125, 201, 250), (126, 41, 60), (118, 41, 60), (124, 26, 35), (176, 11, 25), (112, 6, 10), (115, 2, 3), (210, 6, 10), (244, 6, 10)],
    ANNEAU_G: [(125, 201, 250), (117, 1, 0), (138, 26, 40), (124, 26, 40), (176, 11, 25), (115, 2, 3), (112, 6, 10), (213, 6, 10), (243, 6, 10)],
    SCEPTRE: [(100, 9, 14), (99, 8, 12), (98, 8, 12), (101, 1, 0), (117, 1, 0), (125, 251, 300), (118, 41, 60), (126, 41, 60), (124, 31, 40), (112, 3, 5),
              (174, 151, 200), (176, 21, 30), (211, 6, 10), (241, 6, 10), (115, 1, 2)],
    COIFFE: [(125, 201, 250), (123, 41, 70), (119, 41, 70), (124, 31, 40), (176, 11, 25), (112, 6, 10), (115, 4, 6), (213, 6, 10), (243, 6, 10)],
    TUNIQUE: [(125, 251, 300), (119, 41, 60), (123, 41, 60), (124, 26, 40), (176, 11, 20), (112, 6, 10), (182, 1, 2), (214, 6, 10), (210, 6, 10),
              (244, 6, 10), (240, 6, 10), (115, 1, 0)],
    ANNEAU_F: [(174, 201, 300), (125, 201, 250), (124, 31, 40), (176, 11, 20), (112, 6, 10), (115, 2, 3), (210, 6, 10), (243, 3, 5), (241, 3, 5),
               (240, 3, 5), (211, 6, 10)],
    AMU: [(111, 1, 0), (117, 1, 0), (174, 201, 250), (125, 201, 250), (119, 41, 60), (123, 41, 60), (124, 31, 50), (176, 11, 25), (112, 6, 10),
          (115, 3, 4), (213, 6, 10), (241, 6, 10)],
}
BONUS_FIXES = {
    322: {2: [(119, 15, 0), (123, 15, 0)], 3: [(119, 30, 0), (123, 30, 0), (138, 5, 0)], 4: [(119, 50, 0), (123, 50, 0), (138, 10, 0), (111, 1, 0)]},
    321: {2: [(126, 15, 0), (118, 15, 0)], 3: [(126, 30, 0), (118, 30, 0), (117, 1, 0), (138, 10, 0)],
          4: [(126, 50, 0), (118, 50, 0), (117, 1, 0), (128, 1, 0), (138, 20, 0)]},
}
RECETTES_FIXES = {
    COIFFE: (27, 63, [(PERONE, 30), (OEIL, 26), (ESTOMAC, 14), (PEPITE, 8), (PEAU, 6), (GELE, 4), (PIERRE, 3), (ECLAT, 1)]),
    AMU: (16, 12, [(PEAU, 34), (OEUF, 24), (PIERRE, 13), (PEPITE, 12), (GELE, 6), (OEIL, 3), (ARDO, 2), (ECLAT, 1)]),
    ANNEAU_F: (16, 11, [(OEIL, 24), (OREILLE, 23), (ESTOMAC, 15), (PEPITE, 9), (GELE, 5), (OEUF, 4), (PERONE, 4), (ECLAT, 1)]),
    TUNIQUE: (15, 14, [(PERONE, 36), (PEAU, 35), (PIERRE, 15), (PEPITE, 11), (GELE, 6), (OEIL, 4), (OREILLE, 3), (ECLAT, 1)]),
    CAPE: (27, 64, [(PEAU, 31), (OREILLE, 27), (OEUF, 25), (PEPITE, 8), (GELE, 6), (PIERRE, 4), (ESTOMAC, 3), (ECLAT, 1)]),
    ANNEAU_G: (16, 11, [(PIERRE, 22), (OEUF, 22), (OREILLE, 19), (PEPITE, 9), (GELE, 4), (PEAU, 4), (ARDO, 2), (ECLAT, 1)]),
    BOTTES: (15, 13, [(OEUF, 29), (OEIL, 22), (ESTOMAC, 21), (PEPITE, 13), (PERONE, 6), (GELE, 5), (OREILLE, 3), (ECLAT, 1)]),
    SCEPTRE: (18, 17, [(PERONE, 34), (OREILLE, 31), (OEIL, 28), (PEPITE, 10), (OEUF, 6), (GELE, 5), (ARDO, 4), (ECLAT, 1)]),
    CLEF: (65, 182, [(OEUF, 2), (PERONE, 2), (OEIL, 2), (PEAU, 2), (OREILLE, 2), (PIERRE, 2), (OBSI, 1), (PEPITE, 1)]),
    ARDO: (24, 32, [(442, 10), (443, 10), (444, 10), (445, 10), (446, 10), (7032, 10), (7033, 10), (OBSI, 10)]),
}
NIVEAUX = {COIFFE: 188, AMU: 192, ANNEAU_F: 195, TUNIQUE: 197, CAPE: 194, ANNEAU_G: 196, BOTTES: 190, SCEPTRE: 192, CLEF: 190,
           PEPITE: 185, OREILLE: 180, OEIL: 181, PEAU: 183, PERONE: 184, OEUF: 189, PIERRE: 187, ECLAT: 190, OBSI: 200, ARDO: 200}
POIDS = {OEUF: 5, ECLAT: 5, OBSI: 5, ARDO: 100}
BUTIN = [(GOB, OREILLE, 45), (SAP, OEIL, 42), (SAP, OBSI, 0.6), (OUI, PEAU, 42), (MAR, PERONE, 42), (PER, ESTOMAC, 42), (COU, PIERRE, 42), (GOBUS, OEUF, 42),
         (GRO, ECLAT, 42), (GRO, GELE, 3), (GRO, PEPITE, 45)] + [(m, PEPITE, 1.5) for m in (GOB, SAP, OUI, MAR, PER, COU)]

CFG = dict(
    NOM='sakai', NOM_DONJON="Mine de Sakaï", SOURCE='C:\\DofusLocal\\creations\\donjons\\sakai\\generer.py',
    OUT=os.path.join(ICI, 'sortie'), DON=os.path.join(ICI, 'donnees'), CSV=os.path.join(ICI, 'monstres.csv'),
    SORTS=SORTS, ADAPTATIONS_SORTS=ADAPTATIONS_SORTS, SALLES=SALLES, THEME='tactique', FOND_D3=True,
    CLEF=CLEF, PRIX_CLEF=20000,
    RESSOURCES=[PEPITE, OREILLE, OEIL, PEAU, PERONE, OEUF, PIERRE, ECLAT, ESTOMAC, GELE, OBSI, ARDO],
    OBJETS_PERSO=OBJETS_PERSO, STATS_FIXES=STATS_FIXES, BONUS_FIXES=BONUS_FIXES, RECETTES_FIXES=RECETTES_FIXES, NIVEAUX=NIVEAUX, POIDS=POIDS,
    BUTIN_FIXE=BUTIN, EFFETS=EFFETS,
    PANOPLIES={173: 321, 174: 322},
    ARMES={SCEPTRE: ('4;1;2;40;50;7;1', ',e:[7,4,1,2,40,50,true,true],tw:true')},   # PA;POmin;POmax;CC;EC;bonus;deux mains
    ICONE_DEBUT=1000,
    SA_SERVEUR=320, SA_CLIENT=653, AREA_CLIENT=52,
    PNJ=1630, PNJ_GFX=30, QUESTION=10280, REP_CLEF=103180, REP_TROUSSEAU=6602,
    LUA_FICHIER='MineSakai', LUA_VAR='MineSakai', CLASSE_AS='LangSakai',
    ENTREE=(32384, 149), SORTIE=(32384, 135),      # comme Abrak : entree de la mine, sur l'ile de Sakai (bateau en 9467)
    TXT=dict(
        pnj_n="Contremaître de Sakaï",
        question="Brrr... Halte ! Je mène les courageux à la Mine de Sakaï, là où les Gobelins du comte Harebourg creusent sans relâche. \n \n"
                 "Pour y entrer, il te faut la Clef de la mine de Sakaï. Je peux t'en vendre une. \n \n"
                 "Méfie-toi : rien ne blesse leur chef, le Grolloum, tant qu'un de ses mineurs couverts de gelée blanche n'est pas tombé. Et les Gobus explosent !",
        rep_clef="Donner la Clef de la mine de Sakaï."),
)
if __name__ == '__main__':
    traduire(); fabriquer(CFG)
