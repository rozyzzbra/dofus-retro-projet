# Genere tout le donjon "Cavernes du Kolosso" (Frigost II, niveau 190, boss Kolosso + Professeur Xa) et le craft du Baton Brageut :
#   sortie\kolosso.sql                -> base starloco_game (sorts, monstres, clef, ressources, Baton Brageut, recette, butin)
#   sortie\CavernesKolosso.lua        -> serveur (groupes des salles, fin de combat, PNJ gardien sur 16028)
#   sortie\cartes\<id>_x_y.lua        -> serveur (MapDef des 5 salles, converties des cartes Dofus 3)
#   sortie\cartes\<id>_0706131721X.swf -> client (meme data chiffree)
#   sortie\LangKolosso.as             -> client (monstres, sorts, objets, recette, PNJ, dialogue, sous-zone, cartes)
#   sortie\clips\items\<type>\<n>.swf -> client (icones de la clef, des ressources et du baton, converties de Dofus 3)
# python -I generer.py   (n'installe rien)
# Modele : creations\donjons\frigost\glours\generer.py. Donnees : donnees\ (lues dans Dofus 3 par donnees\extraire.py, lecture seule).
# Mise a l'echelle Retro : PV et degats des monstres x0,4 ; resistances, PA/PM, stats tels quels.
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
# ids Dofus 3 (2883-2886, 2965, 2966, 2986, 2992) deja pris dans la langue du client 1.50 (monstres d'Halouine) -> bloc libre 2865-2872
BLA, BLO, WOL, CRO, FLE, BLI, KOL, XA = 2865, 2866, 2867, 2868, 2869, 2870, 2871, 2872
CLEF = 11180                                # meme id que Dofus 3 (libre dans la base Retro)
BATON = 20445                               # Baton Brageut (11750 est deja pris dans Retro : Ecu-qui-pique)
GRIFFE_K, ETOFFE_K, POIL, OMOPLATE, MANUBRIUM, ETOFFE_C, OEIL, MOLAIRE = 11931, 11932, 11924, 11930, 11922, 11925, 11919, 11927
METIER, SKILL = 18, 17                      # Sculpteur de Batons, "Sculpter un baton"
PNJ, PNJ_GFX = 1612, 30                     # 1610 = Capitaine Ardier, 1611 = gardien des Gloursons
QUESTION, REP_CLEF, REP_TROUSSEAU = 10230, 103130, 6602
ENTREE_CARTE = 16028                        # Crocs de verre -61,-69 (generee par generer_cartes.py)
SA_SERVEUR = 320                            # sous-zone serveur provisoire (Nowel), comme les autres donjons Frigost
SA_CLIENT, AREA_CLIENT = 624, 52            # "Cavernes du Kolosso" dans "Ile de Frigost"
SORT_MIN, SORT_MAX = 3842, 3866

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

# Effets Dofus 3 sans equivalent Retro (retires ou remplaces, voir RAPPORT plus bas) :
#   Fuite (Xalactite), etats Affaibli (Carnage) et Insoignable (Illyana), "dommages finaux" (Baikal -> +% dommages),
#   sorts declencheurs 792 (Braise, Fugue, Iceberg, Kirbili -> sorts directs), teleportation de Detente, soin des ennemis de Kirbili.
SORTS = [
    # ---- Fleuro
    S(3842, "Pyro", "Dommages Feu à distance.",
      [DMG(99, 26, 35)], [DMG(99, 36, 45)], pa=4, po=(4, 6), tour=2, cible=1, cc=25),
    S(3843, "Braise", "Le Fleuro s'embrase : vole de la vie dans l'élément Feu aux ennemis autour de lui.",
      [DMG(94, 26, 35, zone='Cc', cible=ENNEMI)], [DMG(94, 36, 45, zone='Cc', cible=ENNEMI)], pa=4, po=(0, 0), ldv=False, cd=2),
    S(3844, "Charbon", "Dommages Terre au corps à corps et réduit les dommages de la cible pendant 1 tour.",
      [DMG(97, 46, 55), R(145, j(200, 200)[0], tours=1, de=True)], [DMG(97, 56, 65), R(145, j(250, 250)[0], tours=1, de=True)],
      pa=4, po=(1, 1), ldv=False, tour=2, cible=1),
    # ---- Blerom
    S(3845, "Carnage", "Vole de la vie dans l'élément Air au corps à corps.",
      [DMG(93, 66, 75)], [DMG(93, 76, 85)], pa=4, po=(1, 1), ldv=False, tour=2, cible=1),
    S(3846, "Toxin", "Le Blérom se soigne.",
      [R(108, j(500, 500)[0], de=True, cible=LANCEUR)], pa=4, po=(0, 0), ldv=False, cd=3, type=3, cc=0),
    S(3847, "Symbiote", "Le Blérom protège un allié : il prend les coups à sa place pendant 1 tour.",
      [R(765, tours=1, cible=ALLIE)], pa=4, po=(1, 6), cd=3, cible=1, type=1, cc=0),
    # ---- Wolvero
    S(3848, "Glouton", "Vole de la vie dans l'élément Air et attire la cible de 4 cases.",
      [DMG(93, 66, 75), R(6, 4)], [DMG(93, 76, 85), R(6, 4)], pa=4, po=(1, 5), ligne=True, tour=2, cible=1),
    S(3849, "Griffemort", "Dommages Eau égaux à 10 % de la vie qui manque au Wolvero.",
      [R(275, 10, de=True)], [R(275, 13, de=True)], pa=4, po=(1, 1), ldv=False, tour=2, cible=1),
    S(3850, "Mantium", "Le Wolvero se soigne.",
      [R(108, j(150, 150)[0], de=True, cible=LANCEUR)], [R(108, j(200, 200)[0], de=True, cible=LANCEUR)],
      pa=4, po=(0, 0), ldv=False, cd=2, type=3),
    # ---- Croleur
    S(3851, "Acrobatie", "Dommages Feu au corps à corps et échange de place avec la cible.",
      [DMG(99, 76, 85), R(8)], [DMG(99, 86, 95), R(8)], pa=4, po=(1, 1), ldv=False, tour=2, cible=1),
    S(3852, "Ombre", "Dommages Terre et vole 4 de portée pendant 2 tours.",
      [DMG(97, 46, 55), R(320, 4, tours=2, de=True)], [DMG(97, 56, 65), R(320, 4, tours=2, de=True)],
      pa=4, po=(1, 6), tour=2, cible=1),
    S(3853, "Fugue", "Le Croleur devient invisible et esquive les coups en reculant pendant 1 tour.",
      [R(150, tours=1, cible=LANCEUR), R(9, 100, 1, tours=1, cible=LANCEUR)], pa=4, po=(0, 0), ldv=False, cd=2, type=1, cc=0),
    # ---- Blerice
    S(3854, "Hydrokinésie", "Dommages Eau au corps à corps et repousse de 4 cases.",
      [DMG(96, 66, 75), R(5, 4)], [DMG(96, 76, 85), R(5, 4)], pa=4, po=(1, 1), ldv=False, tour=2, cible=1),
    S(3855, "Thermokinésie", "Dommages Feu et attire la cible de 7 cases.",
      [DMG(99, 46, 55), R(6, 7)], [DMG(99, 56, 65), R(6, 7)], pa=4, po=(4, 8), ligne=True, tour=2, cible=1),
    S(3856, "Iceberg", "Gèle les ennemis au contact : retire 4 PM (non esquivables) pendant 1 tour.",
      [R(169, 4, tours=1, de=True, zone='Cb', cible=ENNEMI)], pa=4, po=(0, 0), ldv=False, cd=2, cc=0),
    # ---- Blerauve
    S(3857, "Détente", "Dommages Air à distance et repousse d'une case.",
      [DMG(98, 76, 85), R(5, 1)], [DMG(98, 86, 95), R(5, 1)], pa=4, po=(3, 8), tour=1),
    S(3858, "Biste", "Dommages Neutre au corps à corps et vole 6 PM.",
      [DMG(100, 66, 75), R(77, 6, de=True)], [DMG(100, 76, 85), R(77, 6, de=True)], pa=4, po=(1, 1), ldv=False, tour=2, cible=1),
    S(3859, "Hanque", "Le Blérauve gagne de la vitalité pendant 4 tours.",
      [R(125, j(500, 500)[0], tours=4, de=True, cible=LANCEUR)], pa=4, po=(0, 0), ldv=False, cd=2, type=1),
    # ---- Kolosso
    S(3860, "Xalactite", "Vole de la vie dans l'élément Eau à distance.",
      [DMG(91, 37, 43)], [DMG(91, 44, 52)], pa=3, po=(1, 8), tour=2, cible=1, cc=30),
    S(3861, "Razepoutine", "Un coup terrible : dommages Terre au corps à corps.",
      [DMG(97, 86, 95)], [DMG(97, 96, 105)], pa=5, po=(1, 1), ldv=False, tour=1, cible=1),
    S(3862, "Baïkal", "Le Kolosso augmente ses dommages (en %) pendant 1 tour.",
      [R(138, 25, tours=1, de=True, cible=LANCEUR)], [R(138, 35, tours=1, de=True, cible=LANCEUR)],
      pa=5, po=(0, 0), ldv=False, cd=3, type=1),
    S(3863, "Illyana", "Soigne un allié dans l'élément Feu ; attire la cible de 2 cases.",
      [R(108, *j(86, 95), de=True, cible=ALLIE), R(6, 2)], [R(108, *j(96, 105), de=True, cible=ALLIE), R(6, 2)],
      pa=5, po=(2, 3), tour=2, cible=1, cc=20, type=3),
    # ---- Professeur Xa
    S(3864, "Kirbili", "Le Professeur Xa augmente ses dommages pendant 1 tour.",
      [R(112, j(100, 100)[0], tours=1, de=True, cible=LANCEUR)], pa=5, po=(0, 0), ldv=False, cd=2, type=1, cc=0),
    S(3865, "Acolyte", "Ramène à la vie le dernier allié tombé, avec 25 % de sa vie.",
      [R(780, 25, de=True)], pa=5, po=(1, 3), cd=3, type=-1, libre=True),
    S(3866, "Cerebro", "Dommages Feu au corps à corps et retire 4 PA pendant 1 tour.",
      [DMG(99, 66, 75), R(101, 4, tours=1, de=True)], [DMG(99, 76, 85), R(101, 4, tours=1, de=True)],
      pa=5, po=(1, 1), ldv=False, tour=1, cible=1),
]
assert all(SORT_MIN <= s['id'] <= SORT_MAX for s in SORTS) and len({s['id'] for s in SORTS}) == len(SORTS)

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
ids_sorts = {s['id'] for s in SORTS}
for m in MONSTRES: assert set(m['sorts']) <= ids_sorts, m['n']
def grade(m, g):
    if m['res_fixes']: return m['res'] + [m['esq'], m['esq']], [x + p * g for x, p in zip(m['stats'], m['pas'])]
    return [v + 2 * g for v in m['res']] + [m['esq'] + 10 * g] * 2, [s + p * g for s, p in zip(m['stats'], m['pas'])]

# ---------------------------------------------------------------- objets
def d3(i): return TXT_D3[str(i)]
RESSOURCES = [GRIFFE_K, ETOFFE_K, POIL, OMOPLATE, MANUBRIUM, ETOFFE_C, OEIL, MOLAIRE]
# Baton Brageut : effets Dofus 3 sans equivalent Retro retires (Retrait PA, Fuite, Resistance poussee) ;
# dommages Neutre et Feu -> dommages (une seule fois). Degats de l'arme et stats tels quels (comme la panoplie des Gloursons).
EFFETS_BATON = [(100, 15, 23), (99, 12, 18), (94, 5, 8),          # neutre, feu, vol de vie feu
                (125, 301, 400), (126, 31, 50), (124, 31, 50), (115, 4, 5), (138, 16, 25),
                (174, 301, 400), (176, 16, 25), (112, 8, 12)]
ARME = dict(pa=4, po_min=1, po_max=2, cc=40, ec=50, bonus_cc=4, deux_mains=True, ligne=False, ldv=True)  # CC 20 % (Dofus 3) -> 1/40
COND_BATON = 'CI>399'                                     # Intelligence > 399, comme Dofus 3
RECETTE = [(GRIFFE_K, 2), (ETOFFE_K, 1), (POIL, 10), (OMOPLATE, 10), (MANUBRIUM, 10), (ETOFFE_C, 8), (OEIL, 5), (MOLAIRE, 3)]

# icones converties de Dofus 3 : numero unique par objet (le dossier client est celui du type)
ICONES = {oid: 901 + k for k, oid in enumerate([CLEF, BATON] + RESSOURCES)}

# id: (type, nom, niveau, icone, description, poids, effets, conditions)
OBJETS = {CLEF: (84, d3(CLEF)['nom'], 190, ICONES[CLEF], d3(CLEF)['desc'], 1, [], '')}
for oid in RESSOURCES:
    OBJETS[oid] = (d3(oid)['type'], d3(oid)['nom'], d3(oid)['niv'], ICONES[oid], d3(oid)['desc'], 2, [], '')
OBJETS[BATON] = (4, d3(11750)['nom'], 195, ICONES[BATON], d3(11750)['desc'], 10, EFFETS_BATON, COND_BATON)
D3_ICONE = {oid: d3(11750 if oid == BATON else oid)['icone'] for oid in OBJETS}

# butin (monstre, objet, % de base) ; la clef tombe un peu partout (et s'achete au gardien)
BUTIN = [(BLA, POIL, 30), (BLA, CLEF, 1), (BLO, OMOPLATE, 30), (BLO, CLEF, 1), (WOL, MANUBRIUM, 30), (WOL, CLEF, 1),
         (CRO, ETOFFE_C, 30), (CRO, CLEF, 1), (FLE, OEIL, 30), (FLE, CLEF, 1), (BLI, MOLAIRE, 30), (BLI, CLEF, 1),
         (KOL, GRIFFE_K, 30), (KOL, ETOFFE_K, 30), (KOL, CLEF, 3), (XA, ETOFFE_K, 10), (XA, CLEF, 3)]

TXT = dict(
    pnj_n="Gardien des Cavernes",
    question="Halte, voyageur ! Ces cavernes sont le repaire du Kolosso, et le Professeur Xa ne le quitte jamais. \n \n"
             "Pour entrer, il te faut la Clef des cavernes du Kolosso. Je peux t'en vendre une. \n \n"
             "Méfie-toi : le Professeur Xa ramène les créatures tombées à la vie !",
    rep_clef="Donner la Clef des cavernes du Kolosso.",
)

# ================================================================= cartes (salles converties de Dofus 3)
G = '{1, 2, 3, 4, 5}'
SALLES = [  # id Retro, id Dofus 3, nom, x, y, groupe
    (16030, 61865984, "Première salle", -61, -69, [BLA, BLO, WOL, CRO]),
    (16031, 61867008, "Deuxième salle", -61, -69, [FLE, BLI, BLA, BLO, WOL]),
    (16032, 61868032, "Troisième salle", -61, -69, [CRO, FLE, BLI, BLA, BLO]),
    (16033, 61868034, "Quatrième salle", -61, -69, [WOL, CRO, FLE, BLI, BLA, BLO]),
    (16034, 61868036, "Cinquième salle", -61, -69, [KOL, XA, WOL, CRO, FLE, BLI]),
]
ARRIVEE_ENTREE = __import__('json').load(open('C:/DofusLocal/creations/donjons/frigost/lieux_frigost.json'))['16028']['retour']    # carte Dofus 3 : cases ecrites par generer_cartes.py    # carte d'entree 16028 (generer_cartes.py, style 'entree2') : PNJ en (15,3)
PNJ_CELLULE = __import__('json').load(open('C:/DofusLocal/creations/donjons/frigost/lieux_frigost.json'))['16028']['gardien']
CONV = {}; rapport = []
for mid, d3id, nom, x, y, gr in SALLES:
    t = json.load(open(os.path.join(DON, 'map_%d.json' % d3id), encoding='utf-8'))
    c = D.convertir(mid, t, 'neige'); CONV[mid] = c
    # garde seulement les cases de depart de la plus grande zone marchable (16031 : la case 210 est isolee)
    zones_m, reste = [], set(c['walk'])
    while reste:
        z = {reste.pop()}; f = list(z)
        while f:
            for v in D.v4(f.pop()):
                if v in reste: reste.discard(v); z.add(v); f.append(v)
        zones_m.append(z)
    grande = max(zones_m, key=len)
    for k in ('p_j', 'p_m'):
        hors = [n for n in c[k] if n not in grande]
        if hors: rapport.append('%d : cases de depart isolees retirees (%s) : %s' % (mid, k, hors))
        c[k] = [n for n in c[k] if n in grande]
    D.ecrire(mid, x, y, SA_SERVEUR, c, d3id, 'Cavernes du Kolosso, ' + nom, os.path.join(OUT, 'cartes'))
    assert len(c['p_m']) >= len(gr), 'pas assez de cases pour le groupe de %d' % mid
    rapport.append('%d <- D3 %d %-25s decalage %d, %3d cases marchables, placements %d/%d, equipes reliees : %s'
                   % (mid, d3id, nom, c['off'], len(c['walk']), len(c['p_j']), len(c['p_m']), 'oui' if c['relies'] else 'NON'))
def arrivee(mid): return CONV[mid]['p_j'][0]

# ================================================================= icones (Dofus 3 -> icone Retro vectorielle HD)
sys.path.append('C:/DofusLocal/outils/icones')
from icone_hd import icone_swf            # icone_swf(png, sortie)
for oid, (typ, nom, niv, ico, desc, pod, ef, cond) in OBJETS.items():
    icone_swf(os.path.join(DON, 'icones', '%d_Sprite.png' % D3_ICONE[oid]), os.path.join(OUT, 'clips', 'items', str(typ), '%d.swf' % ico))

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
armes_sql = '%d;%d;%d;%d;%d;%d;%d' % (ARME['pa'], ARME['po_min'], ARME['po_max'], ARME['cc'], ARME['ec'], ARME['bonus_cc'],
                                       1 if ARME['deux_mains'] else 0)
recette_sql = ';'.join('%d*%d' % (i, n) for i, n in RECETTE)

sql = ["-- Cavernes du Kolosso + craft du Baton Brageut (genere par creations/donjons/frigost/kolosso/generer.py)", "SET NAMES utf8;"]
ids_m = ','.join(str(m['id']) for m in MONSTRES); ids_o = ','.join(str(i) for i in OBJETS)
sql += ["DELETE FROM sorts WHERE id BETWEEN %d AND %d;" % (SORT_MIN, SORT_MAX), "DELETE FROM monsters WHERE id IN (%s);" % ids_m,
        "DELETE FROM drops WHERE monsterId IN (%s);" % ids_m, "DELETE FROM item_template WHERE id IN (%s);" % ids_o,
        "DELETE FROM crafts WHERE id=%d;" % BATON]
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
for oid, (typ, nom, niv, ico, desc, pod, ef, cond) in OBJETS.items():
    prix = 20000 if oid == CLEF else (100 * niv if ef else 50 * niv)
    sql.append("INSERT INTO item_template (id,type,name,level,statsTemplate,pod,panoplie,prix,conditions,armesInfos,sold,avgPrice,points,exchangesObject,newPrice) VALUES "
               "(%d,%d,%s,%d,%s,%d,-1,%d,%s,%s,0,0,0,0,0);" % (oid, typ, q(ascii_fr(nom)), niv, q(stats_template(ef)), pod, prix,
                                                                q(cond), q(armes_sql if oid == BATON else '')))
sql.append("INSERT INTO crafts (id,craft) VALUES (%d,%s);" % (BATON, q(recette_sql)))
# recette visible dans le metier : ajoute le baton a la liste du skill 17 (une seule section "17;..." pour le job 18)
sql.append("UPDATE jobs_data SET crafts=CONCAT(crafts, ',%d') WHERE id=%d AND crafts LIKE '%d;%%' AND crafts NOT LIKE '%%|%%' "
           "AND CONCAT(crafts, ',') NOT LIKE '%%,%d,%%';" % (BATON, METIER, SKILL, BATON))
nom_m = {m['id']: ascii_fr(m['n']) for m in MONSTRES}
for mid, oid, pc in BUTIN:
    sql.append("INSERT INTO drops (monsterName,monsterId,objectName,objectId,percentGrade1,percentGrade2,percentGrade3,percentGrade4,percentGrade5,ceil,action,level) VALUES "
               "(%s,%d,%s,%d,%s,%s,%s,%s,%s,0,'-1',-1);" % (q(nom_m[mid]), mid, q(ascii_fr(OBJETS[oid][1])), oid, *['%.3f' % (pc * (0.8 + 0.05 * g)) for g in range(5)]))
open(os.path.join(OUT, 'kolosso.sql'), 'w', encoding='utf-8', newline='\n').write('\n'.join(sql) + '\n')

# ================================================================= Lua serveur (donjon)
def groupe(liste): return '{' + ', '.join('{%d, %s}' % (mid, G) for mid in liste) + '}'
lignes = []
for i, (mid, d3id, nom, x, y, gr) in enumerate(SALLES):
    suiv = (SALLES[i + 1][0], arrivee(SALLES[i + 1][0])) if i + 1 < len(SALLES) else (ENTREE_CARTE, ARRIVEE_ENTREE)
    lignes.append('    [%d] = {cell = %d, group = %s, winDest = {%d, %d}}, -- %s'
                  % (mid, CONV[mid]['p_m'][0], groupe(gr), suiv[0], suiv[1], ascii_fr(nom)))
lua = '''-- Frigost : donjon "Cavernes du Kolosso" (niveau 190) : 4 salles de monstres des cavernes + le Kolosso et le Professeur Xa.
-- Genere par C:\\DofusLocal\\creations\\donjons\\frigost\\kolosso\\generer.py (ne pas modifier a la main).
-- Entree : PNJ "%(pnj_n)s" sur la carte %(e_map)d (Crocs de verre, -61,-69), il vend la clef.
-- Apres le Kolosso : retour sur la carte d'entree.
-- Pour annuler : retirer la ligne requireReload("data/CavernesKolosso") de Data.lua.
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

CavernesKolossoDungeon = Dungeon(%(clef)d, %(question)d, %(trousseau)d, %(rep)d, {%(t_map)d, %(t_cell)d})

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
    CavernesKolossoDungeon:onTalkToGateKeeper(p, answer)
end

RegisterNPCDef(npc)

local entree = MAPS[%(e_map)d]
if entree then
    entree.npcs[%(pnj)d] = {%(e_cell)d, 1}
end
''' % dict(pnj_n=ascii_fr(TXT['pnj_n']), e_map=ENTREE_CARTE, e_cell=PNJ_CELLULE, clef=CLEF, question=QUESTION,
           trousseau=REP_TROUSSEAU, rep=REP_CLEF, t_map=SALLES[0][0], t_cell=arrivee(SALLES[0][0]), pnj=PNJ, pnj_gfx=PNJ_GFX,
           salles='\n'.join(lignes))
open(os.path.join(OUT, 'CavernesKolosso.lua'), 'w', encoding='utf-8', newline='\n').write(lua)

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
for oid, (typ, nom, niv, ico, desc, pod, ef, cond) in OBJETS.items():
    drop = '[' + ','.join(str(m) for m, o, _ in BUTIN if o == oid) + ']'
    arme = ''
    if oid == BATON:
        arme = ',e:[%d,%d,%d,%d,%d,%d,%s,%s],tw:%s' % (ARME['bonus_cc'], ARME['pa'], ARME['po_min'], ARME['po_max'], ARME['cc'], ARME['ec'],
                                                     str(ARME['ligne']).lower(), str(ARME['ldv']).lower(), str(ARME['deux_mains']).lower())
    c_as = ',c:%s' % s_as(cond) if cond else ''
    li.append('               o.u[%d] = {n:%s,nn:%s,t:%d,d:%s,ep:1,g:%d,l:%d,wd:true,fm:true,es:true,w:%d,drop:%s%s%s,ef:{}};' % (
        oid, s_as(nom), s_as(nom.upper()), typ, s_as(desc), ico, niv, pod, drop, arme, c_as))
lc = ['      o.m[%d] = {x:%d,y:%d,sa:%d,p1:"%s",p2:"%s",o:true,ep:2};' % (mid, x, y, SA_CLIENT, D.code(CONV[mid]['p_j']), D.code(CONV[mid]['p_m']))
      for mid, d3id, nom, x, y, gr in SALLES]
AS = '''// Textes du client pour le donjon "Cavernes du Kolosso" et le craft du Baton Brageut
// (monstres, sorts, objets, recette, PNJ, dialogue, sous-zone, cartes).
// Genere par C:\\DofusLocal\\creations\\donjons\\frigost\\kolosso\\generer.py : ne pas modifier a la main.
// Appele par DofusTranslator.getValueFromSOXtra, a cote de LangPerso, LangFrigost, LangRoyalmouth et LangGlours.
class dofus.LangKolosso
{
   function LangKolosso()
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
               dofus.LangKolosso.monstres(o);
            }
            break;
         case "S":
            if(o[%(s0)d] == undefined)
            {
               dofus.LangKolosso.sorts(o);
            }
            break;
         case "I":
            if(o.u != undefined && o.u[%(baton)d] == undefined)
            {
               dofus.LangKolosso.objets(o);
            }
            break;
         case "CR":
            if(o[%(baton)d] == undefined)
            {
               o[%(baton)d] = [%(recette)s];
            }
            break;
         case "SK":
            if(o[%(skill)d] != undefined && o[%(skill)d].cl != undefined && !dofus.LangKolosso.contient(o[%(skill)d].cl,%(baton)d))
            {
               o[%(skill)d].cl.push(%(baton)d);
            }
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
               dofus.LangKolosso.cartes(o);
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
   static function objets(o)
   {
%(objets)s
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
''' % dict(m0=MONSTRES[0]['id'], s0=SORTS[0]['id'], clef=CLEF, baton=BATON, skill=SKILL,
           recette=','.join('[%d,%d]' % (i, n) for i, n in RECETTE), objets='\n'.join(l.replace('               o.', '      o.') for l in li),
           pnj=PNJ, pnj_n=s_as(TXT['pnj_n']), question=QUESTION, question_t=s_as(TXT['question']), rep=REP_CLEF, rep_t=s_as(TXT['rep_clef']),
           c0=SALLES[0][0], sa=SA_CLIENT, sa_n=s_as(TXT_D3['sa624']), area=AREA_CLIENT, cartes='\n'.join(lc),
           monstres='\n'.join(lm), sorts='\n'.join(ls))
open(os.path.join(OUT, 'LangKolosso.as'), 'w', encoding='utf-8', newline='\n').write(AS)

open(os.path.join(OUT, 'rapport_cartes.txt'), 'w', encoding='utf-8').write('\n'.join(rapport) + '\n')
print('\n'.join(rapport))
print('ok : %d lignes SQL, %d sorts, %d monstres, %d objets (dont le baton %d), recette %s'
      % (len(sql), len(SORTS), len(MONSTRES), len(OBJETS), BATON, recette_sql))
