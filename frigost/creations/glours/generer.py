# Genere tout le donjon "Antichambre des Gloursons" (Frigost II, niveau 190, boss Glourseleste) :
#   sortie\glours.sql               -> base starloco_game (sorts, monstres, clef, ressources, panoplie, butin)
#   sortie\AntichambreGloursons.lua -> serveur (groupes des salles, fin de combat, PNJ gardien sur 16018)
#   sortie\cartes\<id>_x_y.lua      -> serveur (MapDef des 6 salles, converties des cartes Dofus 3)
#   sortie\cartes\<id>_0706131721X.swf -> client (meme data chiffree)
#   sortie\LangGlours.as            -> client (noms : monstres, sorts, objets, panoplie, PNJ, dialogue, sous-zone, cartes)
#   sortie\clips\items\<type>\900.swf -> client (icones de la clef et de la panoplie, converties de Dofus 3)
# python -I generer.py   (n'installe rien)
# Modele : creations\donjons\frigost\royalmouth\generer.py. Donnees : donnees\ (lues dans Dofus 3, lecture seule).
# Mise a l'echelle Retro : PV et degats x0,4 ; resistances, PA/PM, stats tels quels.
import os, sys, json, csv, unicodedata, struct, zlib
ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, 'C:/DofusLocal/outils/cartes'); sys.path.insert(0, 'C:/DofusLocal/creations/donjons/punk/swf')
import d3_carte as D
from swfgen import Swf, tag, rect
from PIL import Image

OUT = os.path.join(ICI, 'sortie'); os.makedirs(os.path.join(OUT, 'cartes'), exist_ok=True)
DON = os.path.join(ICI, 'donnees')
TXT_D3 = json.load(open(os.path.join(DON, 'textes.json'), encoding='utf-8'))

# ---------------------------------------------------------------- identifiants
APE, BOU, GSA, GMA, GRA, MEL, GLE = 2861, 2862, 2863, 2987, 2988, 2989, 2864
CLEF = 11181                                # meme id que Dofus 3 (libre dans la base Retro)
PANO = 323                                  # itemsets : 215 = derniere panoplie de la base
PNJ, PNJ_GFX = 1611, 30                     # 1610 = Capitaine Ardier
QUESTION, REP_CLEF, REP_TROUSSEAU = 10220, 103120, 6602
ENTREE_CARTE = 16018                        # Mont Torrideau -63,-75 (generee par generer_cartes.py)
SA_SERVEUR = 320                            # sous-zone serveur provisoire (Nowel), comme le Royalmouth
SA_CLIENT, AREA_CLIENT = 752, 52            # "Antichambre des Gloursons" dans "Ile de Frigost"
ICONE = 900                                 # icones converties : clips\items\<type>\900.swf

# ---------------------------------------------------------------- sorts (Dofus 3 -> Retro)
ECH = 0.4
def j(a, b): return max(1, int(round(a * ECH))), max(1, int(round(b * ECH)))
def R(eid, p1=-1, p2=-1, p3=-1, tours=0, de=False, zone='Pa', cible=0, ch=0):
    return dict(e=eid, p=(p1, p2, p3), t=tours, de=de, zone=zone, cible=cible, ch=ch)
def DMG(eid, a, b, zone='Pa', cible=0):
    x, y = j(a, b); return R(eid, x, y, de=True, zone=zone, cible=cible)
def S(id, n, d, eff, crit=None, pa=4, po=(1, 1), ligne=False, ldv=True, modpo=False, tour=0, cible=0, cd=0,
      type=0, cc=15, libre=False, etat=''):
    return dict(id=id, n=n, d=d, eff=eff, crit=crit, pa=pa, po=po, ligne=ligne, ldv=ldv, modpo=modpo, tour=tour,
                cible=cible, cd=cd, type=type, cc=cc, libre=libre, etat=etat)
ALLIE = 6     # effectTarget : allies seulement, sauf le lanceur
ALLIES = 4    # allies (lanceur compris)
ENNEMI = 1
LANCEUR = 32

SORTS = [
    # ---- Aperiglours
    S(3820, "Miellat", "Dommages Feu au corps à corps et réduit les soins reçus par la cible pendant 1 tour.",
      [DMG(99, 71, 80), R(179, j(500, 500)[0], tours=1, de=True)], [DMG(99, 81, 90), R(179, j(700, 700)[0], tours=1, de=True)],
      pa=4, po=(1, 1), ldv=False, tour=2, cible=1),
    S(3821, "Nectar", "Soigne les alliés autour de l'Apériglours.",
      [R(108, *j(36, 45), de=True, zone='Ce', cible=ALLIES)], [R(108, *j(46, 55), de=True, zone='Ce', cible=ALLIES)],
      pa=4, po=(0, 0), ldv=False, tour=1, type=3),
    S(3822, "Pollen", "Répand du pollen : soigne les alliés autour de l'Apériglours.",
      [R(108, *j(36, 45), de=True, zone='Ce', cible=ALLIES)], [R(108, *j(46, 55), de=True, zone='Ce', cible=ALLIES)],
      pa=4, po=(0, 0), ldv=False, cd=3, type=3),
    # ---- Boulglours
    S(3823, "Fructose", "Vole de la vie dans l'élément Terre en T et retire 4 PA pendant 1 tour.",
      [DMG(92, 86, 95, zone='Tb', cible=ENNEMI), R(101, 4, tours=1, de=True, zone='Tb', cible=ENNEMI)],
      [DMG(92, 96, 105, zone='Tb', cible=ENNEMI), R(101, 6, tours=1, de=True, zone='Tb', cible=ENNEMI)],
      pa=4, po=(1, 1), ldv=False, tour=1),
    S(3824, "Glucause perdue", "Vole de la vie dans l'élément Eau en croix.",
      [DMG(91, 66, 75, zone='Xe', cible=ENNEMI)], [DMG(91, 76, 85, zone='Xe', cible=ENNEMI)],
      pa=4, po=(3, 7), tour=2, cible=1),
    S(3825, "Saccharose", "Tous les alliés du Boulglours gagnent 2 PM pendant 2 tours.",
      [R(128, 2, tours=2, de=True, zone='C_', cible=ALLIES)], [R(128, 3, tours=2, de=True, zone='C_', cible=ALLIES)],
      pa=4, po=(0, 0), ldv=False, cd=2, type=1),
    # ---- Gloursaya
    S(3826, "Butinage", "Vole de la vie dans l'élément Air et empêche la cible d'être téléportée pendant 1 tour.",
      [DMG(93, 66, 75), R(950, -1, -1, 7, tours=1)], [DMG(93, 76, 85), R(950, -1, -1, 7, tours=1)],
      pa=4, po=(1, 1), ldv=False, tour=2, cible=1),
    S(3827, "Trophallaxie", "Vole 4 PM aux ennemis en croix.",
      [R(77, 4, de=True, zone='Xb', cible=ENNEMI)], [R(77, 5, de=True, zone='Xb', cible=ENNEMI)],
      pa=4, po=(4, 6), tour=1),
    S(3828, "Propolis", "Le Gloursaya augmente ses dommages pendant 1 tour.",
      [R(112, 40, tours=1, de=True, cible=LANCEUR)], [R(112, 48, tours=1, de=True, cible=LANCEUR)],
      pa=4, po=(0, 0), ldv=False, cd=2, type=1),
    # ---- Glourmand
    S(3829, "Glourmandale", "Dommages Feu au corps à corps et repousse de 2 cases.",
      [DMG(99, 86, 95), R(5, 2)], [DMG(99, 96, 105), R(5, 2)], pa=4, po=(1, 1), ldv=False, tour=2, cible=1, cc=20),
    S(3830, "Glourmandise", "Vole de la vie dans l'élément Eau en croix et repousse d'une case.",
      [DMG(91, 56, 65, zone='Xb', cible=ENNEMI), R(5, 1, zone='Xb', cible=ENNEMI)],
      [DMG(91, 66, 75, zone='Xb', cible=ENNEMI), R(5, 1, zone='Xb', cible=ENNEMI)], pa=4, po=(3, 3), tour=1),
    S(3831, "Gloursbi-boulga", "Le Glourmand augmente ses dommages (en %) pendant 1 tour.",
      [R(138, 40, tours=1, de=True, cible=LANCEUR)], [R(138, 52, tours=1, de=True, cible=LANCEUR)],
      pa=4, po=(0, 0), ldv=False, cd=2, type=1),
    # ---- Glouragan
    S(3832, "Gloursonde", "Dommages Neutre en T ; le Glouragan gagne 2 PM pendant 1 tour.",
      [DMG(100, 86, 95, zone='Tb', cible=ENNEMI), R(128, 2, tours=1, de=True, cible=LANCEUR)],
      [DMG(100, 96, 105, zone='Tb', cible=ENNEMI), R(128, 2, tours=1, de=True, cible=LANCEUR)], pa=4, po=(1, 1), ldv=False, tour=1),
    S(3833, "Glourdavu", "Dommages Terre en ligne ; soigne les alliés touchés.",
      [DMG(97, 56, 65, zone='Le', cible=ENNEMI), R(108, *j(16, 25), de=True, zone='Le', cible=ALLIE)],
      [DMG(97, 66, 75, zone='Le', cible=ENNEMI), R(108, *j(26, 35), de=True, zone='Le', cible=ALLIE)], pa=4, po=(4, 4), ligne=True, tour=1),
    S(3834, "Glours poursuite", "Attire vers le Glouragan les ennemis alignés avec lui.",
      [R(6, 8, zone='X_', cible=ENNEMI)], pa=4, po=(0, 0), ldv=False, cd=2),
    # ---- Meliglours
    S(3835, "Glours contre la montre", "Vole de la vie dans l'élément Eau autour du Méliglours.",
      [DMG(91, 76, 85, zone='Xb', cible=ENNEMI)], [DMG(91, 86, 95, zone='Xb', cible=ENNEMI)], pa=4, po=(0, 0), ldv=False, tour=1),
    S(3836, "Gloursombilical", "Le Méliglours protège un allié (il prend les coups à sa place) et lui donne de la vitalité pendant 3 tours.",
      [R(765, tours=1, cible=ALLIE), R(125, 400, tours=3, de=True, cible=ALLIE)],
      [R(765, tours=1, cible=ALLIE), R(125, 480, tours=3, de=True, cible=ALLIE)], pa=4, po=(1, 6), tour=2, cible=1, type=1),
    S(3837, "Glourson de cloche", "Un coup de cloche : retire 2 PA aux ennemis proches pendant 1 tour.",
      [R(101, 2, tours=1, de=True, zone='Cg', cible=ENNEMI)], pa=4, po=(0, 0), ldv=False, cd=2),
    # ---- Glourseleste
    S(3838, "Gloursondulation", "Vole de la vie dans l'élément Air et échange de place avec la cible.",
      [DMG(93, 91, 100), R(8)], [DMG(93, 111, 120), R(8)], pa=5, po=(1, 5), tour=2, cible=1),
    S(3839, "Gloursombre", "Dommages Eau égaux à 10 % de la vie qui manque au Glourséleste.",
      [R(275, 10, de=True)], [R(275, 13, de=True)], pa=5, po=(1, 1), ldv=False, tour=2, cible=1),
    S(3840, "Rattrapage", "Retire 3 PM (non esquivables) aux ennemis autour du Glourséleste pendant 1 tour.",
      [R(169, 3, tours=1, de=True, zone='Cd', cible=ENNEMI)], pa=5, po=(0, 0), ldv=False, cd=2, cc=0),
    S(3841, "Petit Glours Brun", "Ramène à la vie le dernier allié tombé, avec toute sa vie.",
      [R(780, 100, de=True)], pa=5, po=(1, 6), cd=4, type=-1, libre=True, cc=0),
]

# ---------------------------------------------------------------- monstres
def lire_monstres(chemin):
    L = []
    with open(chemin, encoding='utf-8-sig', newline='') as f:
        for r in csv.DictReader(f, delimiter=';'):
            li = lambda k: [int(x) for x in r[k].split('/')]
            L.append(dict(id=int(r['id']), n=r['nom'], gfx=int(r['sprite']), niv=li('niveaux'), res=li('res_neutre_terre_feu_eau_air'),
                          esq=int(r['esquive']), stats=li('stats_for_sag_int_cha_agi'), pas=li('pas_par_grade'), pdv=li('pdv'),
                          pts=(int(r['pa']), int(r['pm'])), init=int(r['initiative']), xp=li('xp'),
                          kamas=(int(r['kamas_min']), int(r['kamas_max'])), infos=r['infos'].replace('/', ';'), sorts=li('sorts'),
                          boss=r['boss'] == 'oui', res_fixes=r['res_fixes'] == 'oui'))
    return L
MONSTRES = lire_monstres(os.path.join(ICI, 'monstres.csv'))
def grade(m, g):
    if m['res_fixes']: return m['res'] + [m['esq'], m['esq']], [x + p * g for x, p in zip(m['stats'], m['pas'])]
    return [v + 2 * g for v in m['res']] + [m['esq'] + 10 * g] * 2, [s + p * g for s, p in zip(m['stats'], m['pas'])]

# ---------------------------------------------------------------- objets
def d3(i): return TXT_D3[str(i)]
# ressources : id Retro: (id Dofus 3, type Retro, icone Retro existante)
RESS = {20420: (11933, 47, 51), 20421: (11934, 106, 513), 20422: (11935, 109, 516), 20423: (11936, 54, 557),
        20424: (11941, 104, 212), 20425: (11942, 15, 107), 20426: (11939, 47, 48), 20427: (11940, 56, 534),
        20428: (11937, 57, 654), 20429: (11938, 56, 535), 20430: (11945, 65, 525), 20431: (11946, 47, 55),
        20432: (11943, 65, 594), 20433: (11944, 47, 59)}
# panoplie : id Retro: (id Dofus 3, type, effets (id Retro, min, max))  -- effets Dofus 3 sans equivalent Retro retires :
# retrait PM, fuite, tacle, resistance critiques/poussee ; dommages Feu/Air/Eau -> dommages (une seule fois)
CARACS = lambda a, b: [(126, a, b), (119, a, b), (123, a, b)]
PANOPLIE = {
    20440: (11718, 16, [(125, 301, 400)] + CARACS(31, 50) + [(124, 31, 50), (138, 16, 25), (115, 2, 3), (117, 1, 1), (112, 8, 12)]),
    20441: (11719, 17, [(125, 251, 300)] + CARACS(31, 40) + [(124, 31, 40), (115, 4, 5), (178, 7, 10), (112, 8, 12),
                                                              (243, 8, 12), (242, 8, 12), (241, 8, 12)]),
    20442: (11720, 1, [(125, 201, 250)] + CARACS(31, 50) + [(124, 31, 50), (115, 3, 4), (117, 1, 1), (111, 1, 1), (128, 1, 1),
                                                             (112, 7, 10)]),
    20443: (11721, 10, [(125, 251, 300)] + CARACS(31, 40) + [(124, 31, 40), (115, 3, 4), (117, 2, 2), (112, 7, 10),
                                                              (244, 8, 12), (240, 8, 12), (243, 8, 12), (242, 8, 12), (241, 8, 12)]),
    20444: (11722, 11, [(125, 251, 300)] + CARACS(21, 30) + [(124, 31, 40), (115, 2, 3), (138, 21, 30), (128, 1, 1), (182, 1, 1),
                                                              (174, 301, 400), (112, 8, 12), (244, 8, 12), (240, 8, 12)]),
}
D3_ICONES = {CLEF: (84, 84715), 20440: (16, 16289), 20441: (17, 17214), 20442: (1, 1181), 20443: (10, 10191), 20444: (11, 11180)}
RES5 = lambda v: [(x, v, v) for x in (240, 241, 242, 243, 244)]
BONUS = {2: [(126, 20, 20), (123, 20, 20), (119, 20, 20), (176, 20, 20)],
         3: [(126, 20, 20), (123, 20, 20), (119, 20, 20), (176, 20, 20), (111, 1, 1)],
         4: [(126, 30, 30), (123, 30, 30), (119, 30, 30), (176, 20, 20)] + RES5(10) + [(111, 1, 1)],
         5: [(126, 40, 40), (123, 40, 40), (119, 40, 40), (176, 30, 30)] + RES5(15) + [(117, 1, 1), (111, 1, 1)]}

# id: (type, nom, niveau, icone, description, poids, effets, panoplie)
OBJETS = {CLEF: (84, d3(CLEF)['nom'], 190, ICONE, d3(CLEF)['desc'], 1, [], -1)}
# icones des ressources : images Dofus 3 (donnees\icones_ressources.json, extraites par donnees\icones_ress.py), numeros 920+
ICO_RESS_D3 = json.load(open(os.path.join(DON, 'icones_ressources.json')))
ICONE_RESS = {oid: 920 + k for k, oid in enumerate(sorted(RESS))}
for oid, (i, t, ico) in RESS.items(): OBJETS[oid] = (t, d3(i)['nom'], d3(i)['niv'], ICONE_RESS[oid], d3(i)['desc'], 2, [], -1)
for oid, (i, t, ef) in PANOPLIE.items(): OBJETS[oid] = (t, d3(i)['nom'], d3(i)['niv'], ICONE, d3(i)['desc'], 10, ef, PANO)

# butin (monstre, objet, %) = taux Dofus 3 : ressource commune 15 %, rare 2,44 % ; la panoplie ne tombe plus (elle se fabrique).
# La clef tombe encore un peu (ajout Retro, pas dans Dofus 3) et s'achete au gardien.
BUTIN = [(APE, 20421, 15), (APE, 20420, 2.44), (APE, CLEF, 1),
         (BOU, 20423, 15), (BOU, 20422, 2.44), (BOU, CLEF, 1),
         (GSA, 20425, 15), (GSA, 20424, 2.44), (GSA, CLEF, 1),
         (GMA, 20426, 15), (GMA, 20427, 2.44), (GMA, CLEF, 1),
         (GRA, 20429, 15), (GRA, 20428, 2.44), (GRA, CLEF, 1),
         (MEL, 20430, 15), (MEL, 20431, 2.44), (MEL, CLEF, 1),
         (GLE, 20432, 15), (GLE, 20433, 2.44), (GLE, CLEF, 3)]

# recettes Dofus 3. Ingredients absents de Retro remplaces par des ressources du donjon (comme pour le Kolosso) :
#   Substrat de Sylve, Corne de XLII, Ardonite -> Hamatum de Glourseleste (20433)
#   Tourmaline, Ambre de muldo, Etoffe Mysterieuse, Poudre glaciale -> Queue de Meliglours (20430)
#   Patte de Korriandre, Oeil du Pere Ver, Galet brasillant, Poils du Comte Razof, Braises bleutees -> Calcaneus de Meliglours (20431)
#   gardes : Peau de Bworker (9401), Griffe de Kolosso (11931, donjon du Kolosso)
HAM, QME, CME = 20433, 20430, 20431
RECETTES = {  # objet: (metier, skill, [(ingredient, quantite)])
    20440: (27, 63, [(20432, 2), (9401, 1), (HAM, 2), (20422, 8), (20421, 47), (20423, 51), (QME, 8)]),
    20441: (27, 64, [(20424, 9), (20427, 2), (20423, 54), (20432, 2), (CME, 3), (QME, 10), (HAM, 1)]),
    20442: (16, 12, [(20427, 2), (20425, 63), (20420, 8), (HAM, 2), (20432, 3), (CME, 5)]),
    20443: (15, 14, [(20422, 8), (20428, 8), (20427, 2), (11931, 3), (CME, 3), (20432, 2), (HAM, 1), (QME, 8)]),
    20444: (15, 13, [(CME, 3), (20427, 2), (HAM, 1), (11931, 3), (20432, 3), (20426, 12), (QME, 8), (20429, 50)]),
}

TXT = dict(
    pnj_n="Gardien de la Ruche",
    question="Bzzz... Halte ! Derrière moi commence l'Antichambre des Gloursons, et tout au fond dort le Glourséleste. \n \n"
             "Pour entrer, il te faut la Clef de l'Antichambre des Gloursons. Je peux t'en vendre une. \n \n"
             "Méfie-toi : le Glourséleste ramène ses Gloursons à la vie et plus il est blessé, plus il frappe fort !",
    rep_clef="Donner la Clef de l'Antichambre des Gloursons.",
)

# ================================================================= cartes (salles converties de Dofus 3)
G = '{1, 2, 3, 4, 5}'
SALLES = [  # id Retro, id Dofus 3, nom, x, y, groupe
    (16020, 62130696, "Première salle", -63, -75, [APE, BOU, GSA, GMA]),
    (16021, 62131720, "Deuxième salle", -63, -75, [APE, BOU, GSA, GRA, MEL]),
    (16022, 62132744, "Troisième salle", -63, -75, [BOU, GSA, GMA, GRA, MEL]),
    (16023, 62133768, "Quatrième salle", -63, -75, [APE, BOU, GSA, GMA, GRA, MEL]),
    (16024, 62134792, "Cinquième salle", -63, -75, [APE, APE, GSA, GMA, GRA, MEL]),
    (16025, 62135816, "Chambre du Glourséleste", -63, -75, [GLE, APE, BOU, GSA, GMA, MEL]),
]
ARRIVEE_ENTREE = __import__('json').load(open('C:/DofusLocal/creations/donjons/frigost/lieux_frigost.json'))['16018']['retour']    # carte Dofus 3 : cases ecrites par generer_cartes.py    # carte d'entree 16018 (generer_cartes.py, style 'entree') : PNJ en (15,3)
PNJ_CELLULE = __import__('json').load(open('C:/DofusLocal/creations/donjons/frigost/lieux_frigost.json'))['16018']['gardien']
CONV = {}; rapport = []
for mid, d3id, nom, x, y, gr in SALLES:
    t = json.load(open(os.path.join(DON, 'map_%d.json' % d3id), encoding='utf-8'))
    c = D.convertir(mid, t, 'neige'); CONV[mid] = c
    D.ecrire(mid, x, y, SA_SERVEUR, c, d3id, 'Antichambre des Gloursons, ' + nom, os.path.join(OUT, 'cartes'))
    assert len(c['p_m']) >= len(gr), 'pas assez de cases pour le groupe de %d' % mid
    rapport.append('%d <- D3 %d %-25s decalage %d, %3d cases marchables, placements %d/%d, equipes reliees : %s'
                   % (mid, d3id, nom, c['off'], len(c['walk']), len(c['p_j']), len(c['p_m']), 'oui' if c['relies'] else 'NON'))
def arrivee(mid): return CONV[mid]['p_j'][0]

# ================================================================= icones (Dofus 3 -> icone Retro vectorielle HD)
sys.path.append('C:/DofusLocal/outils/icones')
from icone_hd import icone_swf            # icone_swf(png, sortie)
for oid, (t, ico) in D3_ICONES.items():
    icone_swf(os.path.join(DON, 'icones', '%d_Sprite.png' % ico), os.path.join(OUT, 'clips', 'items', str(t), '%d.swf' % ICONE))
for oid, (i, t, ico) in RESS.items():
    icone_swf(os.path.join(DON, 'icones', '%d_Sprite.png' % ICO_RESS_D3[str(i)]), os.path.join(OUT, 'clips', 'items', str(t), '%d.swf' % ICONE_RESS[oid]))

# ================================================================= SQL
def q(s): return "'" + s.replace("\\", "\\\\").replace("'", "''") + "'"
def ascii_fr(s): return unicodedata.normalize('NFKD', s.replace('Œ', 'Oe').replace('œ', 'oe')).encode('ascii', 'ignore').decode()
def de(a, b):
    if b == -1 or b == a: return '0d0+%d' % a
    return '1d%d+%d' % (b - a + 1, a - 1)
def sql_effets(lst):
    if lst is None: return '-1'
    out = []
    for x in lst:
        p = x['p']; s = '%d;%d;%d;%d;%d;%d' % (x['e'], p[0], p[1], p[2], x['t'], x['ch'])
        if x['de']: s += ';' + de(p[0], p[1])
        out.append(s)
    return '|'.join(out)
def zones(s): return ''.join(x['zone'] for x in s['eff']) + ('' if s['crit'] is None else ''.join(x['zone'] for x in s['crit']))
def cibles(s): return ';'.join(str(x['cible']) for x in s['eff']) + ':' + ';'.join(str(x['cible']) for x in (s['crit'] or s['eff']))
def sql_niveau(s):
    cc = '%d, 100' % s['cc'] if s['crit'] is not None else '0, 100'
    return '%s,%s, %d, %d, %d, %s, %s, %s, %s, %s, 0, %d, %d, %d, %s,-1,18; 19; 3; 1; 41, 0, false' % (
        sql_effets(s['eff']), sql_effets(s['crit']), s['pa'], s['po'][0], s['po'][1], cc,
        str(s['ligne']).lower(), str(s['ldv']).lower(), str(s['libre']).lower(), str(s['modpo']).lower(),
        s['tour'], s['cible'], s['cd'], zones(s))
def stats_template(ef): return ','.join('%x#%x#%x#0#%s' % (e, a, b if b > a else 0, de(a, b)) for e, a, b in ef)

sql = ["-- Antichambre des Gloursons (genere par creations/donjons/frigost/glours/generer.py)", "SET NAMES utf8;"]
ids_m = ','.join(str(m['id']) for m in MONSTRES); ids_o = ','.join(str(i) for i in OBJETS)
sql += ["DELETE FROM sorts WHERE id BETWEEN 3820 AND 3849;", "DELETE FROM monsters WHERE id IN (%s);" % ids_m,
        "DELETE FROM drops WHERE monsterId IN (%s);" % ids_m, "DELETE FROM item_template WHERE id IN (%s);" % ids_o,
        "DELETE FROM itemsets WHERE id=%d;" % PANO, "DELETE FROM crafts WHERE id IN (%s);" % ','.join(str(i) for i in RECETTES)]
for s in SORTS:
    lv = [sql_niveau(s)] * 6
    sql.append("INSERT INTO sorts (id,nom,sprite,spriteInfos,lvl1,lvl2,lvl3,lvl4,lvl5,lvl6,effectTarget,type,duration,invalid_state,needed_state) VALUES "
               "(%d,%s,-1,'0,0,0',%s,%s,%d,300,'',%s);" % (s['id'], q(ascii_fr(s['n'])), ','.join(q(x) for x in lv), q(cibles(s)), s['type'], q(s['etat'])))
for m in MONSTRES:
    grades, stats = [], []
    for g in range(5):
        r, st = grade(m, g); grades.append('%d@%s' % (m['niv'][g], ';'.join(map(str, r)))); stats.append(','.join(map(str, st)))
    spells = '|'.join(';'.join('%d@%d' % (sid, g + 1) for sid in m['sorts']) for g in range(5))
    sql.append("INSERT INTO monsters (id,name,gfxID,align,grades,colors,stats,statsInfos,spells,pdvs,points,inits,minKamas,maxKamas,exps,AI_Type,capturable,type,aggroDistance,isBoss,isArchmonster) VALUES "
               "(%d,%s,%d,-1,%s,'-1,-1,-1',%s,%s,%s,%s,%s,%s,%d,%d,%s,3,%d,1,%d,%d,0);" % (
                   m['id'], q(ascii_fr(m['n'])), m['gfx'], q('|'.join(grades)), q('|'.join(stats)), q(m['infos']),
                   q(spells), q('|'.join(map(str, m['pdv']))), q('|'.join(['%d;%d' % m['pts']] * 5)),
                   q('|'.join(str(m['init'] + 200 * g) for g in range(5))), m['kamas'][0], m['kamas'][1],
                   q('|'.join(map(str, m['xp']))), 0 if m['boss'] else 1, 0, 1 if m['boss'] else 0))
for oid, (typ, nom, niv, ico, desc, pod, ef, pano) in OBJETS.items():
    prix = 20000 if oid == CLEF else (100 * niv if ef else 50 * niv)
    sql.append("INSERT INTO item_template (id,type,name,level,statsTemplate,pod,panoplie,prix,conditions,armesInfos,sold,avgPrice,points,exchangesObject,newPrice) VALUES "
               "(%d,%d,%s,%d,%s,%d,%d,%d,'','',0,0,0,0,0);" % (oid, typ, q(ascii_fr(nom)), niv, q(stats_template(ef)), pod, pano, prix))
bonus_sql = ';'.join(','.join('%d:%d' % (e, a) for e, a, b in BONUS[n]) for n in (2, 3, 4, 5)) + ';;;;'
sql.append("INSERT INTO itemsets VALUES (%d, %s, %s, %s);" % (PANO, q(ascii_fr(TXT_D3['set'])), q(', '.join(str(i) for i in PANOPLIE)), q(bonus_sql)))
nom_m = {m['id']: ascii_fr(m['n']) for m in MONSTRES}
for mid, oid, pc in BUTIN:
    sql.append("INSERT INTO drops (monsterName,monsterId,objectName,objectId,percentGrade1,percentGrade2,percentGrade3,percentGrade4,percentGrade5,ceil,action,level) VALUES "
               "(%s,%d,%s,%d,%s,%s,%s,%s,%s,0,'-1',-1);" % (q(nom_m[mid]), mid, q(ascii_fr(OBJETS[oid][1])), oid, *['%.3f' % (pc * (0.8 + 0.05 * g)) for g in range(5)]))
for oid, (job, sk, ing) in RECETTES.items():
    sql.append("INSERT INTO crafts (id,craft) VALUES (%d,%s);" % (oid, q(';'.join('%d*%d' % (i, n) for i, n in ing))))
    # visible dans le metier : ajoute l'objet en tete de la section "<skill>;" de jobs_data (une seule fois)
    sql.append("UPDATE jobs_data SET crafts=SUBSTRING(REPLACE(CONCAT('|',crafts),'|%d;','|%d;%d,'),2) WHERE id=%d "
               "AND CONCAT(',',REPLACE(REPLACE(crafts,';',','),'|',','),',') NOT LIKE '%%,%d,%%';" % (sk, sk, oid, job, oid))
open(os.path.join(OUT, 'glours.sql'), 'w', encoding='utf-8', newline='\n').write('\n'.join(sql) + '\n')

# ================================================================= Lua serveur (donjon)
def groupe(liste): return '{' + ', '.join('{%d, %s}' % (mid, G) for mid in liste) + '}'
lignes = []
for i, (mid, d3id, nom, x, y, gr) in enumerate(SALLES):
    suiv = (SALLES[i + 1][0], arrivee(SALLES[i + 1][0])) if i + 1 < len(SALLES) else (ENTREE_CARTE, ARRIVEE_ENTREE)
    lignes.append('    [%d] = {cell = %d, group = %s, winDest = {%d, %d}}, -- %s'
                  % (mid, CONV[mid]['p_m'][0], groupe(gr), suiv[0], suiv[1], ascii_fr(nom)))
lua = '''-- Frigost : donjon "Antichambre des Gloursons" (niveau 190) : 5 salles de Gloursons + le Glourseleste.
-- Genere par C:\\DofusLocal\\creations\\donjons\\frigost\\glours\\generer.py (ne pas modifier a la main).
-- Entree : PNJ "%(pnj_n)s" sur la carte %(e_map)d (Mont Torrideau, -63,-75), il vend la clef.
-- Apres le Glourseleste : retour sur la carte d'entree.
-- Pour annuler : retirer la ligne requireReload("data/AntichambreGloursons") de Data.lua.
require("./data/Dungeons")

local salles = {
%(salles)s
}

for mapId, s in pairs(salles) do
    local map = MAPS[mapId]
    if map then
        map.onFightEnd[PVMFightType] = fightEndTeleportWinnerPlayer(s.winDest[1], s.winDest[2])
        map.staticGroups = {
            {s.cell, s.group}
        }
    end
end

AntichambreGloursonsDungeon = Dungeon(%(clef)d, %(question)d, %(trousseau)d, %(rep)d, {%(t_map)d, %(t_cell)d})

local npc = Npc(%(pnj)d, %(pnj_gfx)d)
npc.sales = {
    {item = %(clef)d}
}

---@param p Player
---@param answer number
function npc:onTalk(p, answer)
    -- Avec une clef : on la prend et on teleporte tout de suite
    if answer == 0 and p:getItem(%(clef)d, 1) and p:consumeItem(%(clef)d, 1) then
        p:endDialog()
        p:teleport(%(t_map)d, %(t_cell)d)
        return
    end
    AntichambreGloursonsDungeon:onTalkToGateKeeper(p, answer)
end

RegisterNPCDef(npc)

local entree = MAPS[%(e_map)d]
if entree then
    entree.npcs[%(pnj)d] = {%(e_cell)d, 1}
end
''' % dict(pnj_n=ascii_fr(TXT['pnj_n']), e_map=ENTREE_CARTE, e_cell=PNJ_CELLULE, clef=CLEF, question=QUESTION,
           trousseau=REP_TROUSSEAU, rep=REP_CLEF, t_map=SALLES[0][0], t_cell=arrivee(SALLES[0][0]), pnj=PNJ, pnj_gfx=PNJ_GFX,
           salles='\n'.join(lignes))
open(os.path.join(OUT, 'AntichambreGloursons.lua'), 'w', encoding='utf-8', newline='\n').write(lua)

# ================================================================= AS2 client
def s_as(t): return '"' + t.replace('\\', '\\\\').replace('"', '\\"').replace("'", "\\'").replace('\n', '\\n') + '"'
I_SORT = '{up:-1,pc:[16777215,16777215,6573677,15921906],b:1,fc:[16777215,16777215,3677252,15527148],bc:[6972745,7105644,16777215,2039581]}'
def as_effets(lst):
    if lst is None: return 'null'
    out = []
    for x in lst:
        p = ['null' if v == -1 else str(v) for v in x['p']]
        s = '[%d,%s,%s,%s,%d,%d,""' % (x['e'], p[0], p[1], p[2], x['t'], x['ch'])
        s += ',true,"%s"]' % de(x['p'][0], x['p'][1]) if x['de'] else ',true]'
        out.append(s)
    return '[' + ','.join(out) + ']'
def as_niveau(s, nv):
    cc = '%d,100' % s['cc'] if s['crit'] is not None else '0,100'
    return '[%s,%s,%d,%d,%d,%s,%s,%s,%s,%s,0,%d,%d,%d,"%s",[],[1,3,18,19,41],0,false,%d]' % (
        as_effets(s['eff']), as_effets(s['crit']), s['pa'], s['po'][0], s['po'][1], cc,
        str(s['ligne']).lower(), str(s['ldv']).lower(), str(s['libre']).lower(), str(s['modpo']).lower(),
        s['tour'], s['cible'], s['cd'], zones(s), 900000 + (s['id'] - 3600) * 10 + nv)
lm = []
for m in MONSTRES:
    gs = []
    for g in range(5):
        r, st = grade(m, g)
        gs.append('g%d:{l:%d,r:[%s],e:true,lp:%d,ap:%d,mp:%d,i:%d,s:[%s]}' % (
            g + 1, m['niv'][g], ','.join(map(str, r)), m['pdv'][g], m['pts'][0], m['pts'][1], m['init'] + 200 * g,
            ','.join('{i:%d,l:%d}' % (sid, g + 1) for sid in m['sorts'])))
    lm.append('      M[%d] = {n:%s,nn:%s,g:%d,b:31,a:-1,k:false,d:%s,s:true,e:true,colors:{acc:"0,0,0,0",c1:-1,c2:-1,c3:-1},spawn:{a:[],sa:[]},%s};' % (
        m['id'], s_as(m['n']), s_as(m['n'].upper()), m['gfx'], 'true' if m['boss'] else 'false', ','.join(gs)))
ls = ['      S[%d] = {n:%s,d:%s,i:%s,p:false,g:false,b:0,t:0,o:0,c:0,%s};' % (
    s['id'], s_as(s['n']), s_as(s['d']), I_SORT, ','.join('l%d:%s' % (n, as_niveau(s, n)) for n in range(1, 7))) for s in SORTS]
li = []
for oid, (typ, nom, niv, ico, desc, pod, ef, pano) in OBJETS.items():
    drop = '[' + ','.join(str(m) for m, o, _ in BUTIN if o == oid) + ']'
    s_pano = ',s:%d' % pano if pano > 0 else ''
    li.append('            o.u[%d] = {n:%s,nn:%s,t:%d,d:%s,ep:1,g:%d,l:%d,wd:true,fm:true,es:true,w:%d,drop:%s%s,ef:{}};' % (
        oid, s_as(nom), s_as(nom.upper()), typ, s_as(desc), ico, niv, pod, drop, s_pano))
bonus_as = ','.join('e%d:"%s"' % (n, ','.join('%x#%x#0#0' % (e, a) for e, a, b in BONUS[n])) for n in (2, 3, 4, 5))
lc = ['      o.m[%d] = {x:%d,y:%d,sa:%d,p1:"%s",p2:"%s",o:true,ep:2};' % (mid, x, y, SA_CLIENT, D.code(CONV[mid]['p_j']), D.code(CONV[mid]['p_m']))
      for mid, d3id, nom, x, y, gr in SALLES]
AS = '''// Textes du client pour le donjon "Antichambre des Gloursons" (monstres, sorts, objets, panoplie, PNJ, dialogue, sous-zone, cartes).
// Genere par C:\\DofusLocal\\creations\\donjons\\frigost\\glours\\generer.py : ne pas modifier a la main.
// Appele par DofusTranslator.getValueFromSOXtra, a cote de LangPerso, LangFrigost et LangRoyalmouth.
class dofus.LangGlours
{
   function LangGlours()
   {
   }
   static function appliquer(sKey, o)
   {
      if(o == undefined || o == null)
      {
         return undefined;
      }
      switch(sKey)
      {
         case "M":
            if(o[%(m0)d] == undefined)
            {
               dofus.LangGlours.monstres(o);
            }
            break;
         case "S":
            if(o[%(s0)d] == undefined)
            {
               dofus.LangGlours.sorts(o);
            }
            break;
         case "I":
            if(o.u != undefined && o.u[%(clef)d] == undefined)
            {
%(objets)s
            }
            break;
         case "IS":
            if(o[%(pano)d] == undefined)
            {
               o[%(pano)d] = {n:%(pano_n)s,i:[%(pano_i)s],b:{%(bonus)s}};
            }
            break;
         case "CR":
%(cr)s
            break;
         case "SK":
%(sk)s
            break;
         case "N":
            if(o.d != undefined && o.d[%(pnj)d] == undefined)
            {
               o.d[%(pnj)d] = {n:%(pnj_n)s,a:[1,3]};
            }
            break;
         case "D":
            if(o.q != undefined && o.q[%(question)d] == undefined)
            {
               o.q[%(question)d] = %(question_t)s;
               o.a[%(rep)d] = %(rep_t)s;
            }
            break;
         case "MA":
            if(o.m != undefined && o.m[%(c0)d] == undefined)
            {
               dofus.LangGlours.cartes(o);
            }
      }
      return undefined;
   }
   static function contient(a, v)
   {
      var _loc3_ = 0;
      while(_loc3_ < a.length)
      {
         if(a[_loc3_] == v)
         {
            return true;
         }
         _loc3_ = _loc3_ + 1;
      }
      return false;
   }
   static function cartes(o)
   {
      o.sa[%(sa)d] = {n:%(sa_n)s,a:%(area)d,m:[128],v:[],tc:["708321","9dc7c8","6fa1a1","e6f4f5"],tt:"neige"};
%(cartes)s
   }
   static function monstres(M)
   {
%(monstres)s
   }
   static function sorts(S)
   {
%(sorts)s
   }
}
''' % dict(cr='\n'.join('            if(o[%d] == undefined)\n            {\n               o[%d] = [%s];\n            }' % (oid, oid, ','.join('[%d,%d]' % x for x in ing)) for oid, (j, sk, ing) in RECETTES.items()),
           sk='\n'.join('            if(o[%d] != undefined && o[%d].cl != undefined && !dofus.LangGlours.contient(o[%d].cl,%d))\n            {\n               o[%d].cl.push(%d);\n            }' % (sk, sk, sk, oid, sk, oid) for oid, (j, sk, ing) in RECETTES.items()),
           m0=MONSTRES[0]['id'], s0=SORTS[0]['id'], clef=CLEF, objets='\n'.join(li), pano=PANO, pano_n=s_as(TXT_D3['set']),
           pano_i=','.join(str(i) for i in PANOPLIE), bonus=bonus_as, pnj=PNJ, pnj_n=s_as(TXT['pnj_n']),
           question=QUESTION, question_t=s_as(TXT['question']), rep=REP_CLEF, rep_t=s_as(TXT['rep_clef']),
           c0=SALLES[0][0], sa=SA_CLIENT, sa_n=s_as(TXT_D3['sa752']), area=AREA_CLIENT, cartes='\n'.join(lc),
           monstres='\n'.join(lm), sorts='\n'.join(ls))
open(os.path.join(OUT, 'LangGlours.as'), 'w', encoding='utf-8', newline='\n').write(AS)

open(os.path.join(OUT, 'rapport_cartes.txt'), 'w', encoding='utf-8').write('\n'.join(rapport) + '\n')
print('\n'.join(rapport))
print('ok : %d lignes SQL, %d sorts, %d monstres, %d objets (dont %d de panoplie)' % (len(sql), len(SORTS), len(MONSTRES), len(OBJETS), len(PANOPLIE)))
