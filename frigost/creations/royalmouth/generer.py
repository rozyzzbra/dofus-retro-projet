# Genere tout le donjon "Serre du Royalmouth" (Frigost I, niveau 120) depuis une seule description :
#   royalmouth.sql        -> base starloco_game (sorts, monstres, clef, ressources, butin)
#   SerreRoyalmouth.lua   -> serveur (groupes des salles, fin de combat, PNJ gardien sur 16002)
#   cartes/<id>_x_y.lua   -> serveur (MapDef des 5 salles + sortie, converties des cartes Dofus 3)
#   cartes/<id>_0706131721X.swf -> client (meme data chiffree)
#   LangRoyalmouth.as     -> client (noms : monstres, sorts, objets, PNJ, dialogue, sous-zone, cartes)
# python generer.py   (n'installe rien : voir installer.py)
# Valeurs : donnees Dofus 3 (donnees\RAPPORT.md), mises a l'echelle Retro (degats et PV x0,4).
import os, sys, json, random, struct, zlib, csv, unicodedata
from collections import deque
ICI = os.path.dirname(os.path.abspath(__file__))
FRIGOST = os.path.dirname(ICI)
sys.path.insert(0, FRIGOST)
from mapio import lire_lua, dechiffrer, chiffrer
from cellio import enc, xy, HASH
from swfmap import lire, pushes

OUT = os.path.join(ICI, 'sortie'); os.makedirs(os.path.join(OUT, 'cartes'), exist_ok=True)
DON = os.path.join(ICI, 'donnees')

# ---------------------------------------------------------------- identifiants
BOU, BGU, BLE, BTM, ROY = 2850, 2851, 2852, 2853, 2854
CLEF = 11174
PNJ, PNJ_GFX = 1601, 30
QUESTION, REP_CLEF, REP_TROUSSEAU = 10201, 103101, 6602
ENTREE_CARTE, PNJ_CELLULE = 16002, None     # PNJ sur la carte d'entree (Champs de glace, -84,-49)
SA_SERVEUR = 320                            # sous-zone serveur provisoire (Nowel), comme les Champs de glace
SA_CLIENT, AREA_CLIENT = 617, 52            # "Serre du Royalmouth" dans "Ile de Frigost"

# ---------------------------------------------------------------- sorts (Dofus 3 -> Retro)
# Jets de base Dofus 3 x 0,4 (les stats des monstres multiplient ensuite, comme en Dofus 3).
ECH = 0.4
def j(a, b): return max(1, int(round(a * ECH))), max(1, int(round(b * ECH)))

def R(eid, p1=-1, p2=-1, p3=-1, tours=0, de=False, zone='Pa', cible=0, ch=0):
    return dict(e=eid, p=(p1, p2, p3), t=tours, de=de, zone=zone, cible=cible, ch=ch)

def DMG(eid, a, b, zone='Pa', cible=0):
    x, y = j(a, b); return R(eid, x, y, de=True, zone=zone, cible=cible)

def S(id, n, d, eff, crit=None, pa=4, po=(1, 1), ligne=False, ldv=True, modpo=False, tour=0, cible=0, cd=0,
      type=0, cc=20, libre=False, etat=''):
    return dict(id=id, n=n, d=d, eff=eff, crit=crit, pa=pa, po=po, ligne=ligne, ldv=ldv, modpo=modpo, tour=tour,
                cible=cible, cd=cd, type=type, cc=cc, libre=libre, etat=etat)

ALLIE = 6     # effectTarget : allies seulement, sauf le lanceur (bits 2 + 4)
ALLIES = 4    # allies (lanceur compris)
ENNEMI = 1

SORTS = [
    # ---- Boufmouth
    S(3800, "Krouth", "Morsure au corps à corps : vole de la vie dans l'élément Terre.",
      [DMG(92, 31, 40)], [DMG(92, 41, 50)], pa=5, po=(1, 1), ldv=False, tour=2, cible=1),
    S(3801, "Klougmouth", "Dommages Eau à distance et retire 2 PO pendant 2 tours.",
      [DMG(96, 26, 35), R(116, 2, tours=2, de=True)], [DMG(96, 36, 45), R(116, 4, tours=2, de=True)],
      pa=5, po=(4, 6), tour=2, cible=1),
    S(3802, "Moumouth", "Un allié renvoie des dommages pendant 1 tour.",
      [R(107, 1, 20, tours=1, de=True, cible=ALLIE)], [R(107, 28, tours=1, de=True, cible=ALLIE)],
      pa=5, po=(1, 5), cd=3, type=1),
    # ---- Boufmouth de guerre
    S(3803, "Koudblouze", "Retire 50 % de résistance à tous les éléments pendant 1 tour.",
      [R(x, 50, tours=1, de=True) for x in (215, 216, 217, 218, 219)],
      [R(x, 60, tours=1, de=True) for x in (215, 216, 217, 218, 219)], pa=5, po=(1, 6), tour=1, type=2),
    S(3804, "Boufbaffe", "Dommages Neutre et vole 1 PM.",
      [DMG(100, 26, 35), R(77, 1, de=True)], [DMG(100, 36, 45), R(77, 2, de=True)], pa=5, po=(1, 7), tour=2, cible=1),
    S(3805, "Hubermouth", "Augmente les dommages des alliés autour du Boufmouth de guerre pendant 2 tours.",
      [R(112, *j(51, 60), tours=2, de=True, zone='Cc', cible=ALLIES)], [R(112, *j(61, 70), tours=2, de=True, zone='Cc', cible=ALLIES)],
      pa=5, po=(0, 0), ldv=False, cd=3, type=1),
    # ---- Boufmouth legendaire
    S(3806, "Koudkorn", "Coup de corne en T : dommages Eau et retire 2 PA pendant 1 tour.",
      [DMG(96, 41, 50, zone='Tb'), R(101, 2, tours=1, de=True, zone='Tb')],
      [DMG(96, 51, 60, zone='Tb'), R(101, 4, tours=1, de=True, zone='Tb')], pa=5, po=(1, 1), ldv=False, tour=2, cible=1),
    S(3807, "Moutharde", "Dommages Air et repousse la cible de 4 cases.",
      [DMG(98, 31, 40), R(5, 4)], [DMG(98, 41, 50), R(5, 4)], pa=5, po=(4, 5), tour=2, cible=1),
    S(3808, "Moubilité", "Un allié gagne 3 PM pendant 2 tours.",
      [R(128, 3, tours=2, de=True, cible=ALLIE)], [R(128, 6, tours=2, de=True, cible=ALLIE)], pa=5, po=(1, 5), cd=3, type=1),
    # ---- Bouftonmouth
    S(3809, "Moursure", "Morsure au corps à corps : dommages Air et vole 80 Agilité pendant 2 tours.",
      [DMG(98, 31, 40), R(268, 80, tours=2, de=True)], [DMG(98, 46, 55), R(268, 160, tours=2, de=True)],
      pa=4, po=(1, 1), ldv=False, tour=2, cible=1),
    S(3810, "Bizmouth", "Soigne un allié.",
      [R(108, *j(51, 60), de=True, cible=ALLIE)], [R(108, *j(51, 60), de=True, cible=ALLIE)], pa=4, po=(1, 6), cd=3, type=3),
    # ---- Royalmouth
    S(3811, "Regroupmouth", "Attire de 3 cases les ennemis en croix autour du Royalmouth, leur retire 1 PM et inflige des dommages Eau.",
      [R(6, 3, zone='Xd', cible=ENNEMI), R(127, 1, tours=1, de=True, zone='Xd', cible=ENNEMI), DMG(96, 57, 67, zone='Xd', cible=ENNEMI)],
      [R(6, 3, zone='Xd', cible=ENNEMI), R(127, 3, tours=1, de=True, zone='Xd', cible=ENNEMI), DMG(96, 69, 80, zone='Xd', cible=ENNEMI)],
      pa=5, po=(0, 0), ldv=False, cd=3, cc=7),
    S(3812, "Lichemouth", "Vole de la vie dans l'élément Feu autour du Royalmouth.",
      [DMG(94, 66, 75, zone='Xb', cible=ENNEMI)], [DMG(94, 76, 85, zone='Xb', cible=ENNEMI)],
      pa=5, po=(0, 0), ldv=False, tour=1, cc=7),
    S(3813, "Aléamouth", "Le Royalmouth appelle un Boufmouth au hasard.",
      [R(181, m, 3, ch=25) for m in (BOU, BGU, BLE, BTM)], pa=5, po=(1, 3), cd=3, type=-1, libre=True),
]
SPAR = {s['id']: s for s in SORTS}

# ---------------------------------------------------------------- monstres
def lire_monstres(chemin):
    L = []
    with open(chemin, encoding='utf-8-sig', newline='') as f:
        for r in csv.DictReader(f, delimiter=';'):
            li = lambda k: [int(x) for x in r[k].split('/')]
            m = dict(id=int(r['id']), n=r['nom'], gfx=int(r['sprite']), niv=li('niveaux'), res=li('res_neutre_terre_feu_eau_air'),
                     esq=int(r['esquive']), stats=li('stats_for_sag_int_cha_agi'), pas=li('pas_par_grade'), pdv=li('pdv'),
                     pts=(int(r['pa']), int(r['pm'])), init=int(r['initiative']), xp=li('xp'),
                     kamas=(int(r['kamas_min']), int(r['kamas_max'])), infos=r['infos'].replace('/', ';'), sorts=li('sorts'),
                     boss=r['boss'] == 'oui', res_fixes=r['res_fixes'] == 'oui')
            L.append(m)
    return L
MONSTRES = lire_monstres(os.path.join(ICI, 'monstres.csv'))
MPAR = {m['id']: m for m in MONSTRES}

def grade(m, g):
    if m['res_fixes']: return m['res'] + [m['esq'], m['esq']], [x + p * g for x, p in zip(m['stats'], m['pas'])]
    return [v + 2 * g for v in m['res']] + [m['esq'] + 10 * g] * 2, [s + p * g for s, p in zip(m['stats'], m['pas'])]

# ---------------------------------------------------------------- objets (clef + ressources, icones Retro existantes)
# id: (type, nom, niveau, icone, description)
OBJETS = {
    CLEF: (84, "Clef de la serre du Royalmouth", 120, 240,
           "Cette clef ouvre la Serre du Royalmouth, dans les Champs de glace de Frigost. Elle sera détruite après utilisation."),
    20410: (57, "Laine de Boufmouth", 112, 208, "Une laine épaisse qui protège les Boufmouths du froid de Frigost."),
    20411: (47, "Clavicule de Boufmouth", 112, 51, "Un os solide, poli par le vent glacé."),
    20412: (47, "Corne de Boufmouth de guerre", 112, 47, "Une corne cerclée d'or, arrachée à un Boufmouth de guerre."),
    20413: (109, "Œil de Boufmouth de guerre", 112, 500, "Il vous fixe encore d'un air menaçant."),
    20414: (57, "Laine de Boufmouth légendaire", 112, 209, "Une laine rare aux reflets bleutés."),
    20415: (65, "Queue du Boufmouth légendaire", 112, 503, "Une queue touffue, très recherchée des artisans."),
    20416: (106, "Oreille de Bouftonmouth", 112, 459, "Une petite oreille toute ronde."),
    20417: (56, "Cuir de Bouftonmouth", 112, 508, "Un cuir souple et chaud."),
    20418: (57, "Laine du Royalmouth", 120, 210, "La laine royale du maître de la Serre."),
    20419: (65, "Queue du Royalmouth", 120, 521, "La queue majestueuse du Royalmouth."),
}
# butin (monstre, objet, % Dofus 3) ; la clef s'ajoute en petite quantite (achetable au gardien)
BUTIN = [
    (BOU, 20410, 33), (BOU, 20411, 5.48), (BOU, CLEF, 1),
    (BGU, 20412, 31), (BGU, 20413, 5.16), (BGU, CLEF, 1),
    (BLE, 20414, 30), (BLE, 20415, 4.92), (BLE, CLEF, 1),
    (BTM, 20416, 36), (BTM, 20417, 5.96), (BTM, CLEF, 1),
    (ROY, 20418, 31), (ROY, 20419, 5.24), (ROY, CLEF, 5),
]

TXT = dict(
    pnj_n="Gardien de la Serre",
    question="Halte ! Derrière moi s'étend la Serre du Royalmouth, le domaine des Boufmouths. \n \nPour entrer, il te faut la Clef de la serre du Royalmouth. Je peux t'en vendre une. \n \nUn conseil : le Royalmouth n'aime pas être bousculé... et ses Boufmouths le rendent plus fort tant qu'ils sont debout !",
    rep_clef="Donner la Clef de la serre du Royalmouth.",
)

# ================================================================= cartes
SRC_LUA = 'C:/DofusLocal/serveur/game/scripts/data/maps/nowel/9950_-63_-96.lua'
SRC_SWF = 'C:/RetroClient/dist/windows/resources/app/retroclient/data/maps/9950_0706131721X.swf'
SAPINS = [3399, 3400, 3401, 3402, 3403, 3404, 3405, 3406, 3407, 3408, 3409, 3410, 3411, 3412, 3413, 3414]
BLOCS = [3340, 3341, 3342, 3343, 3344, 3346]
CRISTAUX = [3366, 3368, 3365, 3394, 3395, 3396, 3397]
NEIGE_SOL = [3335, 3336]
GLACE = 349
N = 479
P = [xy(n) for n in range(N)]
CASE = {p: n for n, p in enumerate(P)}
def v4(n):
    x, y = P[n]
    return [CASE[q] for q in ((x+1, y+1), (x-1, y-1), (x+1, y-1), (x-1, y+1)) if q in CASE]
def v8(n):
    x, y = P[n]
    return [CASE[q] for q in ((x+1, y+1), (x-1, y-1), (x+1, y-1), (x-1, y+1), (x+2, y), (x-2, y), (x, y+2), (x, y-2)) if q in CASE]
code = lambda l: ''.join(HASH[n >> 6] + HASH[n & 63] for n in l)

def d3_vers_retro(d3, off):
    """case Dofus 3 (14 x 40) -> case Retro (15 x 17) ; None si hors fenetre"""
    r, c = divmod(d3, 14); I, J = 2 * c + (r % 2), r - off
    return CASE.get((I, J))

def convertir(mid_retro, d3id):
    t = json.load(open(os.path.join(DON, 'map_%d.json' % d3id), encoding='utf-8'))
    cells = {c['cellNumber']: c for c in t['cellsData']}
    marche = {n for n, c in cells.items() if c.get('mov', 0) > 0}
    rouges = [n for n, c in cells.items() if c.get('red')]; bleus = [n for n, c in cells.items() if c.get('blue')]
    # fenetre : decalage vertical pair qui garde le plus de cases marchables et de placements
    def score(off):
        ok = lambda l: sum(1 for n in l if d3_vers_retro(n, off) is not None)
        return ok(marche) + 10 * (ok(rouges) + ok(bleus))
    off = max(range(0, 8, 2), key=score)
    R_ = random.Random(mid_retro)
    C = [dict(active=0, los=1, grot=0, level=7, mov=0, ground=0, slope=1, gflip=0,
              o1=0, o1rot=0, o1flip=0, o2flip=0, o2int=0, o2=0) for _ in range(N)]
    src = {}
    for n, c in cells.items():
        k = d3_vers_retro(n, off)
        if k is not None: src[k] = c
    walk = {k for k, c in src.items() if c.get('mov', 0) > 0}
    # 1. cases marchables
    for k in walk:
        C[k].update(active=1, mov=4, los=1)
        if R_.random() < .12: C[k]['o1'] = R_.choice(NEIGE_SOL); C[k]['o1flip'] = R_.randint(0, 1)
    # 2. premier anneau : obstacles (ligne de vue bloquee) ou glace (trou, ligne de vue libre)
    anneau1 = {v for k in walk for v in v8(k)} - walk
    for k in anneau1:
        c = src.get(k, {})
        C[k]['active'] = 1
        if c and c.get('los'):
            C[k].update(ground=GLACE, los=1, mov=0)
        else:
            C[k].update(los=0, mov=0, o2=R_.choice(CRISTAUX if R_.random() < .5 else SAPINS), o2flip=R_.randint(0, 1))
    # 3. second anneau : foret clairsemee, quelques gros blocs de glace
    anneau2 = {v for k in anneau1 for v in v8(k)} - walk - anneau1
    for k in anneau2:
        x = R_.random()
        if x < .06:
            C[k].update(active=1, los=0, mov=0, o2=R_.choice(BLOCS), o2flip=R_.randint(0, 1))
        elif x < .5:
            C[k].update(active=1, los=0, mov=0, o2=R_.choice(SAPINS), o2flip=R_.randint(0, 1))
    # 4. placements
    def places(liste, autres):
        out = sorted({d3_vers_retro(n, off) for n in liste} - {None})
        out = [k for k in out if k in walk]
        if len(out) < 8 and out:
            cx = sum(P[k][0] for k in out) / len(out); cy = sum(P[k][1] for k in out) / len(out)
            for k in sorted(walk - set(out) - set(autres), key=lambda k: (P[k][0] - cx) ** 2 + (P[k][1] - cy) ** 2):
                if len(out) >= 8: break
                out.append(k)
        return sorted(out)
    p_j = places(rouges, []); p_m = places(bleus, p_j)
    p_m = [k for k in p_m if k not in p_j]
    # 5. verification : les deux equipes se rejoignent
    vu = {p_j[0]} if p_j else set(); f = deque(vu)
    while f:
        for v in v4(f.popleft()):
            if v in walk and v not in vu: vu.add(v); f.append(v)
    relies = all(k in vu for k in p_m)
    return dict(C=C, walk=walk, p_j=p_j, p_m=p_m, off=off, relies=relies, d3=d3id)

# salles : id Retro, id Dofus 3, nom, x, y, groupe (cle monstre, grades)
G = '{1, 2, 3, 4, 5}'
SALLES = [
    (16010, 55050240, "Première salle", -84, -49, [(BOU, G), (BGU, G), (BLE, G), (BTM, G)]),
    (16011, 55050242, "Deuxième salle", -84, -49, [(BOU, G), (BOU, G), (BGU, G), (BLE, G), (BTM, G)]),
    (16012, 55052290, "Troisième salle", -83, -48, [(BOU, G), (BGU, G), (BLE, G), (BTM, G), (BTM, G)]),
    (16013, 55052288, "Quatrième salle", -83, -48, [(BOU, G), (BGU, G), (BGU, G), (BLE, G), (BLE, G), (BTM, G)]),
    (16014, 55053312, "Salle du Royalmouth", -82, -48, [(ROY, G), (BOU, G), (BGU, G), (BLE, G), (BTM, G)]),
]
SORTIE = (16015, 55054336, "Sortie", -82, -48)

s0, date, key, data_src = lire_lua(SRC_LUA)
swf_src = lire(SRC_SWF); assert swf_src.count(data_src.encode()) == 1

def ecrire_carte(mid, x, y, conv, nom, trig=''):
    clair = ''.join(enc(c) for c in conv['C']); assert len(clair) == 4790
    data = chiffrer(clair, key).lower(); assert dechiffrer(data, key) == clair and len(data) == len(data_src)
    lua = ('-- Serre du Royalmouth, %s : generee par C:\\DofusLocal\\creations\\donjons\\frigost\\royalmouth\\generer.py\n'
           '-- convertie de la carte Dofus 3 %d\n'
           'local map = MapDef(\n        %d,\n        "%s",\n        "%s",\n        "%s",\n        15,\n        17,\n        %d,\n        %d,\n        %d\n'
           ')\n\nmap.positions = "%s|%s"\nmap.capabilities = 98\nmap.mobGroupsCount = 0\nmap.mobGroupsMaxSize = 0\n'
           % (nom, conv['d3'], mid, date, key, data, x, y, SA_SERVEUR, code(conv['p_j']), code(conv['p_m'])))
    if trig: lua += '\nmap.onMovementEnd = {\n%s\n}\n' % trig
    open(os.path.join(OUT, 'cartes', '%d_%d_%d.lua' % (mid, x, y)), 'w', encoding='utf-8', newline='\n').write(lua)
    u = bytearray(swf_src); i = bytes(u).index(data_src.encode()); u[i:i + len(data)] = data.encode()
    for _, vals in pushes(bytes(u)):
        if len(vals) == 2 and vals[0][1] == 'c8' and vals[0][2] == 5 and vals[1][1] == 'i':
            assert vals[1][2] == 9950; u[vals[1][0]:vals[1][0] + 4] = struct.pack('<i', mid)
    b = bytes(u); swf = b'CWS' + b[3:4] + struct.pack('<I', len(b)) + zlib.compress(b[8:], 9)
    open(os.path.join(OUT, 'cartes', '%d_0706131721X.swf' % mid), 'wb').write(swf)

CONV = {}
rapport = []
for mid, d3, nom, x, y, gr in SALLES:
    CONV[mid] = convertir(mid, d3)
conv_s = convertir(SORTIE[0], SORTIE[1]); CONV[SORTIE[0]] = conv_s

# entree d'une carte = premier placement des joueurs ; groupe de monstres = premier placement des monstres
def arrivee(mid): return CONV[mid]['p_j'][0]
# entree du donjon (PNJ sur 16002, en haut, entre les cristaux)
PNJ_CELLULE = __import__('json').load(open('C:/DofusLocal/creations/donjons/frigost/lieux_frigost.json'))['16002']['gardien']
ARRIVEE_16002 = __import__('json').load(open('C:/DofusLocal/creations/donjons/frigost/lieux_frigost.json'))['16002']['retour']    # carte Dofus 3 : cases ecrites par generer_cartes.py

for i, (mid, d3, nom, x, y, gr) in enumerate(SALLES):
    ecrire_carte(mid, x, y, CONV[mid], nom)
    c = CONV[mid]
    rapport.append('%d <- D3 %d %-20s decalage %d, %3d cases marchables, placements %d/%d, equipes reliees : %s'
                   % (mid, d3, nom, c['off'], len(c['walk']), len(c['p_j']), len(c['p_m']), 'oui' if c['relies'] else 'NON'))
# sortie : 4 cases du bas ramenent aux Champs de glace
bas = sorted(conv_s['walk'], key=lambda k: (-P[k][1], abs(P[k][0] - 15)))[:4]
trig = ',\n'.join('    [%d] = moveEndTeleport(%d, %d)' % (k, ENTREE_CARTE, ARRIVEE_16002) for k in sorted(bas))
ecrire_carte(SORTIE[0], SORTIE[3], SORTIE[4], conv_s, SORTIE[2], trig)
rapport.append('%d <- D3 %d %-20s %3d cases marchables, sorties vers %d : %s'
               % (SORTIE[0], SORTIE[1], SORTIE[2], len(conv_s['walk']), ENTREE_CARTE, sorted(bas)))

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
def zones(s):
    return ''.join(x['zone'] for x in s['eff']) + ('' if s['crit'] is None else ''.join(x['zone'] for x in s['crit']))
def cibles(s):
    return ';'.join(str(x['cible']) for x in s['eff']) + ':' + ';'.join(str(x['cible']) for x in (s['crit'] or s['eff']))
def sql_niveau(s):
    cc = '%d, 100' % s['cc'] if s['crit'] is not None else '0, 100'
    return '%s,%s, %d, %d, %d, %s, %s, %s, %s, %s, 0, %d, %d, %d, %s,-1,18; 19; 3; 1; 41, 0, false' % (
        sql_effets(s['eff']), sql_effets(s['crit']), s['pa'], s['po'][0], s['po'][1], cc,
        str(s['ligne']).lower(), str(s['ldv']).lower(), str(s['libre']).lower(), str(s['modpo']).lower(),
        s['tour'], s['cible'], s['cd'], zones(s))

sql = ["-- Serre du Royalmouth (genere par creations/donjons/frigost/royalmouth/generer.py)", "SET NAMES utf8;"]
ids_m = ','.join(str(m['id']) for m in MONSTRES); ids_o = ','.join(str(i) for i in OBJETS)
sql += ["DELETE FROM sorts WHERE id BETWEEN 3800 AND 3815;", "DELETE FROM monsters WHERE id IN (%s);" % ids_m,
        "DELETE FROM drops WHERE monsterId IN (%s);" % ids_m, "DELETE FROM item_template WHERE id IN (%s);" % ids_o]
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
for oid, (typ, nom, niv, ico, desc) in OBJETS.items():
    prix = 10000 if oid == CLEF else 50 * niv
    sql.append("INSERT INTO item_template (id,type,name,level,statsTemplate,pod,panoplie,prix,conditions,armesInfos,sold,avgPrice,points,exchangesObject,newPrice) VALUES "
               "(%d,%d,%s,%d,'',%d,-1,%d,'','',0,0,0,0,0);" % (oid, typ, q(ascii_fr(nom)), niv, 1 if oid == CLEF else 2, prix))
nom_m = {m['id']: ascii_fr(m['n']) for m in MONSTRES}
for mid, oid, pc in BUTIN:
    sql.append("INSERT INTO drops (monsterName,monsterId,objectName,objectId,percentGrade1,percentGrade2,percentGrade3,percentGrade4,percentGrade5,ceil,action,level) VALUES "
               "(%s,%d,%s,%d,%s,%s,%s,%s,%s,0,'-1',-1);" % (q(nom_m[mid]), mid, q(ascii_fr(OBJETS[oid][1])), oid, *['%.3f' % (pc * (0.8 + 0.05 * g)) for g in range(5)]))
open(os.path.join(OUT, 'royalmouth.sql'), 'w', encoding='utf-8', newline='\n').write('\n'.join(sql) + '\n')

# ================================================================= Lua serveur (donjon)
def groupe(liste): return '{' + ', '.join('{%d, %s}' % (mid, gr) for mid, gr in liste) + '}'
lignes = []
for i, (mid, d3, nom, x, y, gr) in enumerate(SALLES):
    suiv = SALLES[i + 1][0] if i + 1 < len(SALLES) else SORTIE[0]
    lignes.append('    [%d] = {cell = %d, group = %s, winDest = {%d, %d}}, -- %s'
                  % (mid, CONV[mid]['p_m'][0], groupe(gr), suiv, arrivee(suiv), nom))
lua = '''-- Frigost : donjon "Serre du Royalmouth" (niveau 120) : 4 salles de Boufmouths + Royalmouth, puis la sortie.
-- Genere par C:\\DofusLocal\\creations\\donjons\\frigost\\royalmouth\\generer.py (ne pas modifier a la main).
-- Entree : PNJ "%(pnj_n)s" sur la carte %(e_map)d (Champs de glace, -84,-49), il vend la clef.
-- Pour annuler : retirer la ligne requireReload("data/SerreRoyalmouth") de Data.lua.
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

SerreRoyalmouthDungeon = Dungeon(%(clef)d, %(question)d, %(trousseau)d, %(rep)d, {%(t_map)d, %(t_cell)d})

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
    SerreRoyalmouthDungeon:onTalkToGateKeeper(p, answer)
end

RegisterNPCDef(npc)

local entree = MAPS[%(e_map)d]
if entree then
    entree.npcs[%(pnj)d] = {%(e_cell)d, 1}
end
''' % dict(pnj_n=ascii_fr(TXT['pnj_n']), e_map=ENTREE_CARTE, e_cell=PNJ_CELLULE, clef=CLEF, question=QUESTION,
           trousseau=REP_TROUSSEAU, rep=REP_CLEF, t_map=SALLES[0][0], t_cell=arrivee(SALLES[0][0]), pnj=PNJ, pnj_gfx=PNJ_GFX,
           salles='\n'.join(lignes))
open(os.path.join(OUT, 'SerreRoyalmouth.lua'), 'w', encoding='utf-8', newline='\n').write(lua)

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
for oid, (typ, nom, niv, ico, desc) in OBJETS.items():
    drop = '[' + ','.join(str(m) for m, o, _ in BUTIN if o == oid) + ']'
    li.append('            o.u[%d] = {n:%s,nn:%s,t:%d,d:%s,ep:1,g:%d,l:%d,wd:true,fm:true,es:true,w:%d,drop:%s,ef:{}};' % (
        oid, s_as(nom), s_as(nom.upper()), typ, s_as(desc), ico, niv, 1 if oid == CLEF else 2, drop))
lc = ['      o.m[%d] = {x:%d,y:%d,sa:%d,p1:"%s",p2:"%s",o:true,ep:2};' % (mid, x, y, SA_CLIENT, code(CONV[mid]['p_j']), code(CONV[mid]['p_m']))
      for mid, d3, nom, x, y, gr in SALLES]
lc.append('      o.m[%d] = {x:%d,y:%d,sa:%d,p1:"%s",p2:"%s",o:true,ep:2};' % (SORTIE[0], SORTIE[3], SORTIE[4], SA_CLIENT,
                                                                           code(conv_s['p_j']), code(conv_s['p_m'])))
AS = '''// Textes du client pour le donjon "Serre du Royalmouth" (monstres, sorts, objets, PNJ, dialogue, sous-zone, cartes).
// Genere par C:\\DofusLocal\\creations\\donjons\\frigost\\royalmouth\\generer.py : ne pas modifier a la main.
// Appele par DofusTranslator.getValueFromSOXtra, a cote de LangPerso et LangFrigost.
class dofus.LangRoyalmouth
{
   function LangRoyalmouth()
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
               dofus.LangRoyalmouth.monstres(o);
            }
            break;
         case "S":
            if(o[%(s0)d] == undefined)
            {
               dofus.LangRoyalmouth.sorts(o);
            }
            break;
         case "I":
            if(o.u != undefined && o.u[%(clef)d] == undefined)
            {
%(objets)s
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
               dofus.LangRoyalmouth.cartes(o);
            }
      }
      return undefined;
   }
   static function cartes(o)
   {
      o.sa[%(sa)d] = {n:"Serre du Royalmouth",a:%(area)d,m:[128],v:[],tc:["708321","9dc7c8","6fa1a1","e6f4f5"],tt:"neige"};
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
''' % dict(m0=MONSTRES[0]['id'], s0=SORTS[0]['id'], clef=CLEF, objets='\n'.join(li), pnj=PNJ, pnj_n=s_as(TXT['pnj_n']),
           question=QUESTION, question_t=s_as(TXT['question']), rep=REP_CLEF, rep_t=s_as(TXT['rep_clef']),
           c0=SALLES[0][0], sa=SA_CLIENT, area=AREA_CLIENT, cartes='\n'.join(lc), monstres='\n'.join(lm), sorts='\n'.join(ls))
open(os.path.join(OUT, 'LangRoyalmouth.as'), 'w', encoding='utf-8', newline='\n').write(AS)

open(os.path.join(OUT, 'rapport_cartes.txt'), 'w', encoding='utf-8').write('\n'.join(rapport) + '\n')
print('\n'.join(rapport))
print('ok : %d lignes SQL, %d sorts, %d monstres, %d objets' % (len(sql), len(SORTS), len(MONSTRES), len(OBJETS)))
