# Genere tout le donjon "La Casse Engloutie" depuis une seule description :
#   casse.sql            -> base starloco_game (monstres, sorts, clef, butin)
#   CasseEngloutie.lua   -> serveur (salles, groupes, PNJ gardien, clef)
#   LangPerso.as         -> client (noms et textes des monstres, sorts, clef, PNJ, dialogue)
# python generer.py   (ecrit les 3 fichiers a cote de ce script)
import os, json
ICI = os.path.dirname(os.path.abspath(__file__))

# ---------------------------------------------------------------- identifiants
RIV, BID, ROU, MOU, KRA, PIK = 3950, 3951, 3952, 3953, 3954, 3955
ETAT_MAREE = 120   # etat pose par Rage du Ferrailleur, requis par Electro-Aimant
CLEF = 20400
PNJ = 1600
QUESTION, REP_CLEF, REP_TROUSSEAU = 10200, 103100, 6602
CARTE_PNJ, CELLULE_PNJ = 7411, 392           # zaap d'Astrub
ENTREE = (10203, 332)
SORTIE = (10213, 452)                        # sortie des egouts de Bonta

# ---------------------------------------------------------------- sorts
# Mecaniques reprises du donjon de Merkator (Dofus 2), noms punks, degats mis a l'echelle Retro :
# degat vise (grade 3 du monstre) = degat Dofus 2 x 0.4 (un perso 200 Retro a ~2 000 PV contre ~5 000 en Dofus 2).
ECHELLE = 0.4
ECH_NIV = [0.75, 0.81, 0.87, 0.94, 1.0, 1.0]
# element -> index de la stat (force, sagesse, intelligence, chance, agilite)
STAT_ELEM = {97: 0, 92: 0, 100: 0, 95: 0, 99: 2, 94: 2, 96: 3, 91: 3, 98: 4, 93: 4}


def D(eid, d2, tours=0, zone='Pa', cible=0):
    """effet de degats : d2 = degat affiche dans Dofus 2 (mis a l'echelle)"""
    return dict(k='dmg', e=eid, T=d2 * ECHELLE, t=tours, zone=zone, cible=cible)


def R(eid, p1=-1, p2=-1, p3=-1, tours=0, de=False, zone='Pa', cible=0, ch=0):
    """effet brut (meme valeur a tous les niveaux) ; ch = % de chance (effets aleatoires)"""
    return dict(k='raw', e=eid, p=(p1, p2, p3), t=tours, de=de, zone=zone, cible=cible, ch=ch)


def S(id, n, d, eff, crit=None, pa=4, po=(1, 1), ligne=False, ldv=True, modpo=False, tour=0, cible=0, cd=0,
      type=0, lanceur=None, cache=False, cc=50, libre=False, etat=''):
    return dict(id=id, n=n, d=d, eff=eff, crit=crit, pa=pa, po=po, ligne=ligne, ldv=ldv, modpo=modpo, tour=tour,
                cible=cible, cd=cd, type=type, lanceur=lanceur, cache=cache, cc=cc, libre=libre, etat=etat)


def CRIT(eff):
    """coup critique : degats +25 %"""
    out = []
    for x in eff:
        y = dict(x)
        if y['k'] == 'dmg': y['T'] = y['T'] * 1.25
        out.append(y)
    return out


TOUS = 'TOUS'   # place-holder remplace par l'id du monstre lanceur plus bas


def sorts_definis():
    L = []
    # ---- Riveteur Creste-Rouge  <- Harpo (valeurs Retro exactes, captures de l'utilisateur)
    L.append(S(3600, "Riveteuse Plantée",
               "Augmente de 150 les dommages de base de Clou de Visée, le Riveteur perd 10 PM pendant 1 tour et repousse de 4 cases les ennemis autour de lui.",
               [R(293, 3601, -1, 150, tours=1, cible=32), R(169, 10, tours=1, de=True, cible=32),
                R(5, 4, zone='Cb', cible=1)],
               pa=4, po=(0, 0), ldv=False, tour=1, cd=3, lanceur=RIV))
    L.append(S(3601, "Clou de Visée", "Un clou tiré de très loin : dommages Eau et retire 3 PO pendant 2 tours.",
               [R(96, 30, 50, de=True), R(116, 3, tours=2, de=True)],
               [R(96, 36, 60, de=True), R(116, 3, tours=2, de=True)],
               pa=4, po=(5, 12), modpo=True, ldv=True, tour=2, cible=1, cc=20, lanceur=RIV))
    L.append(S(3602, "Tir Rivé", "Tir en ligne : dommages Terre et repousse la cible d'une case.",
               [R(97, 60, 80, de=True), R(5, 1)], [R(97, 72, 96, de=True), R(5, 1)],
               pa=4, po=(4, 6), ligne=True, ldv=True, tour=2, cible=1, cc=20, lanceur=RIV))
    # ---- Bidouilleur Anarchiste  <- Eskoglyphe (valeurs Retro exactes, captures de l'utilisateur)
    L.append(S(3605, "Bidouille Incendiaire",
               "Pose pendant 3 tours une mine de rang 1 autour du Bidouilleur et vole de la vie dans l'élément Feu autour de lui.",
               [R(401, 3606, 1, 0, tours=3, zone='Xg'), R(94, 35, 50, de=True, zone='Xg', cible=1)],
               pa=4, po=(0, 0), ldv=False, tour=1, lanceur=BID))
    L.append(S(3606, "Mine Rouillée",
               "Mine du Bidouilleur : tue les ennemis qui commencent leur tour dedans, blesse les monstres.",
               [R(141, cible=1), D(100, 420, cible=4)], pa=0, po=(0, 0), ldv=False, lanceur=BID, cache=True))
    L.append(S(3607, "Arnaque Joyeuse",
               "En ligne : vole de la vie dans l'élément Air, plus des dommages Terre égaux à 10 % de la vie manquante du Bidouilleur.",
               [R(93, 50, 70, de=True), R(276, 10, de=True)], [R(93, 60, 84, de=True), R(276, 10, de=True)],
               pa=4, po=(1, 3), ligne=True, ldv=False, tour=2, cible=1, cc=20, lanceur=BID))
    L.append(S(3608, "Turbo Bidouillé", "Le Bidouilleur gagne 2 PM pendant 1 tour.",
               [R(128, 2, tours=1, de=True, cible=32)], pa=4, po=(0, 0), ldv=False, cd=3, type=1, lanceur=BID))
    # ---- Mousse Pompiste  <- Cyclophandre (valeurs Retro exactes, captures de l'utilisateur)
    L.append(S(3611, "Plongée Crochue", "Coup au corps à corps : dommages Eau.",
               [R(96, 50, 60, de=True)], [R(96, 60, 72, de=True)], pa=4, po=(1, 1), ldv=False, tour=2, cible=1,
               cc=20, lanceur=MOU))
    L.append(S(3612, "Remous de Pompe",
               "En ligne : attire la cible de 4 cases, lui inflige 20 % de la vie du Mousse en dommages Feu, puis la repousse de 4 cases.",
               [R(6, 4), R(88, 20, de=True), R(5, 4)], pa=4, po=(1, 6), ligne=True, ldv=True, tour=2, cible=1,
               lanceur=MOU))
    L.append(S(3609, "Mousse Têtue",
               "Pendant 2 tours, le Mousse gagne jusqu'à 2 PM quand il reçoit des dommages.",
               [R(788, 128, 2, 2, tours=2, cible=32)], pa=4, po=(0, 0), ldv=False, cd=3, type=1, lanceur=MOU))
    # ---- Crabe Ferrailleur  <- Krabouilleur (valeurs Retro exactes, captures de l'utilisateur)
    L.append(S(3603, "Pince à Ferraille", "Vole de la vie dans l'élément Terre.",
               [R(92, 60, 70, de=True)], [R(92, 72, 84, de=True)],
               pa=4, po=(1, 3), ldv=True, tour=2, cible=1, cc=20, lanceur=KRA))
    L.append(S(3604, "Pince à Souder", "En ligne : attire la cible de 3 cases et lui inflige des dommages Feu.",
               [R(6, 3), R(99, 50, 60, de=True)], [R(6, 3), R(99, 60, 72, de=True)],
               pa=4, po=(2, 5), ligne=True, ldv=True, tour=2, cible=1, cc=20, lanceur=KRA))
    # ---- Piqueur Rouille  <- Pikoleur (valeurs Retro exactes, captures de l'utilisateur)
    L.append(S(3610, "Par Ici la Ferraille",
               "En ligne : échange de place avec la cible, l'attire de 9 cases, lui retire 4 PM pendant 1 tour et lui inflige des dommages Feu.",
               [R(8), R(6, 9), R(127, 4, tours=1, de=True), R(99, 30, 50, de=True)],
               pa=5, po=(1, 10), ligne=True, ldv=True, tour=1, cd=2, lanceur=PIK))
    L.append(S(3618, "Perçage", "Dommages Air égaux à 10 % de la vie du Piqueur, en cercle autour de lui.",
               [R(87, 10, de=True, zone='Ce')], [R(87, 12, de=True, zone='Ce')],
               pa=6, po=(0, 0), ldv=False, tour=1, cc=20, lanceur=PIK))
    # ---- Pepe Rouillard  <- Merkator (valeurs Retro exactes, captures de l'utilisateur)
    L.append(S(3613, "Casse Blindée",
               "Pour tout le combat : Pépé subit deux fois moins de dommages (+40 % de résistance à tous les éléments) et toute sa bande devient indéplaçable.",
               [R(950, -1, -1, 6, tours=99, zone='Cz', cible=4)] +
               [R(x, 40, tours=99, de=True, cible=32) for x in (210, 211, 212, 213, 214)],
               pa=1, po=(0, 0), ldv=False, tour=1, cd=99, type=1, lanceur=ROU))
    L.append(S(3614, "Rage du Ferrailleur",
               "Prépare l'Électro-Aimant pour le tour suivant et augmente de 90 les dommages de base de Barre à Mine.",
               [R(950, -1, -1, ETAT_MAREE, tours=2, cible=32), R(293, 3616, -1, 90, tours=2, cible=32)],
               pa=1, po=(0, 0), ldv=False, tour=1, cd=2, type=1, lanceur=ROU))
    L.append(S(3615, "Électro-Aimant",
               "Attire de 11 cases les ennemis en croix autour de Pépé et leur retire 4 PM. Seulement après Rage du Ferrailleur.",
               [R(6, 11, zone='Xl', cible=1), R(127, 4, tours=1, de=True, zone='Xl', cible=1)],
               pa=4, po=(0, 0), ldv=False, tour=1, type=1, etat=str(ETAT_MAREE), lanceur=ROU))
    L.append(S(3616, "Barre à Mine", "En ligne : dommages Terre sur 4 cases.",
               [R(97, 101, 120, de=True, zone='Ld')], [R(97, 121, 144, de=True, zone='Ld')],
               pa=5, po=(1, 3), ligne=True, ldv=True, tour=1, cc=20, lanceur=ROU))
    L.append(S(3617, "Torpille de Cambouis",
               "Au corps à corps : retire 250 à 500 de vitalité pendant 1 tour et inflige des dommages Eau.",
               [R(153, 250, 500, tours=1, de=True), R(96, 121, 140, de=True)],
               [R(153, 250, 500, tours=1, de=True), R(96, 145, 168, de=True)],
               pa=5, po=(1, 1), ldv=False, tour=2, cible=1, cc=20, lanceur=ROU))
    L.append(S(3619, "Réparation d'Urgence",
               "Pépé appelle un membre de sa bande au hasard : Mousse, Piqueur, Bidouilleur ou Crabe.",
               [R(181, m, 5, ch=25) for m in (MOU, PIK, BID, KRA)],
               pa=5, po=(1, 5), ldv=True, tour=1, cd=5, type=-1, libre=True, lanceur=ROU))
    return L


# ---------------------------------------------------------------- monstres
# res = neutre;terre;feu;eau;air ; stats = force,sagesse,intelligence,chance,agilite ; +pas par grade
MONSTRES = [
    dict(id=RIV, n="Riveteur Crête-Rouge", gfx=9150, niv=[190, 192, 194, 196, 198],
         res=[2, 11, -29, 36, 16], esq=90, res_fixes=True, stats=[350, 100, 60, 350, 60], pas=[35, 10, 5, 35, 5],
         pdv=[5600, 5700, 5800, 5900, 6000], pts=(12, 5), init=1500, xp=[52000, 60000, 68000, 76000, 84000],
         kamas=(60, 180), infos="20;20;0;0", sorts=[3600, 3601, 3602], boss=False),
    dict(id=BID, n="Bidouilleur Anarchiste", gfx=9151, niv=[189, 191, 193, 195, 197],
         res=[16, 2, 36, -29, 11], esq=120, res_fixes=True, stats=[60, 100, 350, 60, 350], pas=[5, 10, 35, 5, 35],
         pdv=[5600, 5700, 5800, 5900, 6000], pts=(12, 5), init=1700, xp=[54000, 62000, 70000, 78000, 86000],
         kamas=(60, 180), infos="20;20;0;0", sorts=[3607, 3605, 3608], boss=False),
    dict(id=MOU, n="Mousse Pompiste", gfx=9153, niv=[188, 190, 192, 194, 196],
         res=[40, -25, 20, 20, 20], esq=120, res_fixes=True, stats=[60, 100, 350, 350, 60], pas=[5, 10, 35, 35, 5],
         pdv=[5900, 6000, 6100, 6200, 6300], pts=(12, 5), init=1300, xp=[50000, 57500, 65000, 72500, 80000],
         kamas=(60, 180), infos="20;20;0;0", sorts=[3611, 3612, 3609], boss=False),
    dict(id=KRA, n="Crabe Ferrailleur", gfx=9153, niv=[185, 187, 189, 191, 193],
         res=[-29, 2, 11, 16, 36], esq=120, res_fixes=True, stats=[350, 100, 350, 60, 60], pas=[35, 10, 35, 5, 5],
         pdv=[5600, 5700, 5800, 5900, 6000], pts=(12, 5), init=1400, xp=[50000, 57500, 65000, 72500, 80000],
         kamas=(60, 180), infos="20;20;0;0", sorts=[3603, 3604], boss=False),
    dict(id=PIK, n="Piqueur Rouillé", gfx=9151, niv=[183, 185, 187, 189, 191],
         res=[16, 36, 2, 11, -29], esq=120, res_fixes=True, stats=[60, 100, 350, 60, 350], pas=[5, 10, 35, 5, 35],
         pdv=[5600, 5700, 5800, 5900, 6000], pts=(12, 3), init=1400, xp=[50000, 57500, 65000, 72500, 80000],
         kamas=(60, 180), infos="20;20;0;0", sorts=[3610, 3618], boss=False),
    dict(id=ROU, n="Pépé Rouillard", gfx=9152, niv=[500, 500, 500, 500, 500],
         res=[14, 27, 16, 22, 12], esq=70, res_fixes=True, stats=[400, 200, 60, 400, 60], pas=[0, 0, 0, 0, 0],
         pdv=[18000, 18000, 18000, 18000, 18000], pts=(20, 5), init=7800, xp=[300000, 350000, 400000, 450000, 500000],
         kamas=(800, 1500), infos="20;30;0;4", sorts=[3613, 3614, 3615, 3616, 3617, 3619], boss=True),
]
MPAR = {m['id']: m for m in MONSTRES}
SORTS = sorts_definis()
SPAR = {s['id']: s for s in SORTS}


def base_degats(x, lanceur):
    """jet de base (niveau 5) pour obtenir le degat vise au grade 3 du lanceur"""
    m = MPAR[lanceur]
    i = STAT_ELEM[x['e']]
    stat = m['stats'][i] + 2 * m['pas'][i]
    dom, perdom = [int(v) for v in m['infos'].split(';')[:2]]
    mult = (100 + stat + perdom) / 100.0
    return max(1.0, (x['T'] - dom) / (mult * ECH_NIV[2]))


def boost(sid):
    """valeur de bonus de base : Campeur +210 sur 550 (38 %), Baphe Thysca +150 sur 950 (16 %)"""
    s = SPAR[sid]; x = [e for e in s['eff'] if e['k'] == 'dmg'][0]
    return int(round(base_degats(x, s['lanceur']) * (0.38 if sid == 3601 else 0.16)))


def niveau(s, nv, crit=False):
    lst = s['crit'] if crit else s['eff']
    if lst is None: return None
    out = []
    for x in lst:
        if x['k'] == 'dmg':
            b = base_degats(x, s['lanceur']) * ECH_NIV[nv - 1]
            a, bb = max(1, int(round(b * 0.85))), max(1, int(round(b * 1.15)))
            out.append(dict(e=x['e'], p=(a, bb, -1), t=x['t'], de=(a, bb), zone=x['zone'], cible=x['cible']))
        else:
            p = tuple(boost(int(v[5:])) if isinstance(v, str) else v for v in x['p'])
            out.append(dict(e=x['e'], p=p, t=x['t'], de=(p[0], p[1] if p[1] != -1 else p[0]) if x['de'] else None,
                            zone=x['zone'], cible=x['cible'], ch=x.get('ch', 0)))
    return out


def de(a, b):
    if b == -1 or b == a: return '0d0+%d' % a
    return '1d%d+%d' % (b - a + 1, a - 1)


def sql_effets(lst):
    if lst is None: return '-1'
    parts = []
    for x in lst:
        p = x['p']
        s = '%d;%d;%d;%d;%d;%d' % (x['e'], p[0], p[1], p[2], x['t'], x.get('ch', 0))
        if x['de']: s += ';' + de(*x['de'])
        parts.append(s)
    return '|'.join(parts)


def zones(s, nv):
    e, c = niveau(s, nv), niveau(s, nv, True)
    return ''.join(x['zone'] for x in e) + ('' if c is None else ''.join(x['zone'] for x in c))


def cibles(s):
    e = ';'.join(str(x['cible']) for x in s['eff'])
    c = ';'.join(str(x['cible']) for x in (s['crit'] or s['eff']))
    return e + ':' + c


def sql_niveau(s, nv):
    e, c = niveau(s, nv), niveau(s, nv, True)
    cc = '%d, 100' % s['cc'] if c is not None else '0, 100'
    return '%s,%s, %d, %d, %d, %s, %s, %s, %s, %s, 0, %d, %d, %d, %s,-1,18; 19; 3; 1; 41, 0, false' % (
        sql_effets(e), sql_effets(c), s['pa'], s['po'][0], s['po'][1], cc,
        str(s['ligne']).lower(), str(s['ldv']).lower(), str(s['libre']).lower(), str(s['modpo']).lower(),
        s['tour'], s['cible'], s['cd'], zones(s, nv))


def as_effets(lst):
    if lst is None: return 'null'
    parts = []
    for x in lst:
        p = ['null' if v == -1 else str(v) for v in x['p']]
        s = '[%d,%s,%s,%s,%d,%d,""' % (x['e'], p[0], p[1], p[2], x['t'], x.get('ch', 0))
        s += ',true,"%s"]' % de(*x['de']) if x['de'] else ',true]'
        parts.append(s)
    return '[' + ','.join(parts) + ']'


def as_niveau(s, nv):
    e, c = niveau(s, nv), niveau(s, nv, True)
    cc = '%d,100' % s['cc'] if c is not None else '0,100'
    return '[%s,%s,%d,%d,%d,%s,%s,%s,%s,%s,0,%d,%d,%d,"%s",[],[1,3,18,19,41],0,false,%d]' % (
        as_effets(e), as_effets(c), s['pa'], s['po'][0], s['po'][1], cc,
        str(s['ligne']).lower(), str(s['ldv']).lower(), str(s['libre']).lower(), str(s['modpo']).lower(),
        s['tour'], s['cible'], s['cd'], zones(s, nv), 900000 + (s['id'] - 3600) * 10 + nv)


def grade(m, g):
    if m.get('res_fixes'): return m['res'] + [m['esq'], m['esq']], [x + p * g for x, p in zip(m['stats'], m['pas'])]
    r = [v + 2 * g for v in m['res']] + [m['esq'] + 10 * g, m['esq'] + 10 * g]
    st = [s + p * g for s, p in zip(m['stats'], m['pas'])]
    return r, st

# ---------------------------------------------------------------- butin (monstre, objet, % par grade)
BUTIN = [
    (RIV, 312, 20), (RIV, 441, 15), (RIV, 442, 10), (RIV, CLEF, 2),
    (BID, 443, 15), (BID, 444, 12), (BID, 445, 12), (BID, CLEF, 2),
    (MOU, 350, 12), (MOU, 446, 10), (MOU, 7032, 8), (MOU, CLEF, 2),
    (KRA, 312, 15), (KRA, 444, 12), (KRA, 7032, 8), (KRA, CLEF, 2),
    (PIK, 441, 15), (PIK, 445, 12), (PIK, 7032, 8), (PIK, CLEF, 2),
    (ROU, 313, 60), (ROU, 7033, 40), (ROU, 7032, 40), (ROU, CLEF, 10),
]
NOMS_OBJETS = {312: "Fer", 441: "Cuivre", 442: "Bronze", 443: "Kobalte", 444: "Etain", 445: "Manganese",
               350: "Argent", 446: "Bauxite", 7032: "Silicate", 313: "Or", 7033: "Dolomite", CLEF: "Clef de la Casse Engloutie"}

TXT = dict(
    clef_n="Clef de la Casse Engloutie",
    clef_d="Une grosse clef rouillée qui ouvre la bouche d'égout menant à la Casse Engloutie, le repaire de Pépé Rouillard. Elle sera détruite après utilisation.",
    pnj_n="Gardien de la Casse",
    question="Psst ! Sous cette bouche d'égout s'étend la Casse Engloutie, le repaire de Pépé Rouillard et de sa bande de punks. \n \nPour passer, il te faut la Clef de la Casse. Je peux t'en vendre une, si t'as les kamas... Et méfie-toi du vieux : sa bande ne bouge pas d'un poil, et son aimant te ramène au contact !",
    rep_clef="Donner la Clef de la Casse Engloutie.",
)

# ================================================================= SQL
def q(s): return "'" + s.replace("\\", "\\\\").replace("'", "''") + "'"

def ascii_fr(s):
    import unicodedata
    return unicodedata.normalize('NFKD', s).encode('ascii', 'ignore').decode()

sql = ["-- La Casse Engloutie (genere par creations/donjons/punk/donjon/generer.py)", "SET NAMES utf8;"]
ids_s = ','.join(str(s['id']) for s in SORTS); ids_m = ','.join(str(m['id']) for m in MONSTRES)
sql += ["DELETE FROM sorts WHERE id BETWEEN 3600 AND 3619;", "DELETE FROM monsters WHERE id IN (%s);" % ids_m,
        "DELETE FROM drops WHERE monsterId IN (%s);" % ids_m, "DELETE FROM item_template WHERE id=%d;" % CLEF]
for s in SORTS:
    lv = [sql_niveau(s, n) for n in range(1, 7)]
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
sql.append("INSERT INTO item_template (id,type,name,level,statsTemplate,pod,panoplie,prix,conditions,armesInfos,sold,avgPrice,points,exchangesObject,newPrice) VALUES "
           "(%d,84,%s,150,'',1,-1,15000,'','',0,0,0,0,0);" % (CLEF, q(TXT['clef_n'])))
nom_m = {m['id']: ascii_fr(m['n']) for m in MONSTRES}
for mid, oid, pc in BUTIN:
    sql.append("INSERT INTO drops (monsterName,monsterId,objectName,objectId,percentGrade1,percentGrade2,percentGrade3,percentGrade4,percentGrade5,ceil,action,level) VALUES "
               "(%s,%d,%s,%d,%s,%s,%s,%s,%s,0,'-1',-1);" % (q(nom_m[mid]), mid, q(NOMS_OBJETS[oid]), oid, *['%.3f' % (pc * (0.8 + 0.05 * g)) for g in range(5)]))
open(os.path.join(ICI, 'casse.sql'), 'w', encoding='utf-8', newline='\n').write('\n'.join(sql) + '\n')

# ================================================================= Lua serveur
G = '{1, 2, 3, 4, 5}'
def groupe(liste):
    return '{' + ', '.join('{%s, %s}' % (mid, gr) for mid, gr in liste) + '}'
R, B, M_, P, K, PI = 'RIVETEUR', 'BIDOUILLEUR', 'MOUSSE', 'ROUILLARD', 'CRABE', 'PIQUEUR'
SALLES = [
    (10203, 252, [(R, G), (R, G), (B, G), (K, G), (M_, G)], (10204, 176)),
    (10204, 268, [(R, G), (PI, G), (B, G), (B, G), (K, G), (M_, G)], (10205, 165)),
    (10205, 269, [(R, G), (PI, G), (B, G), (B, G), (K, G), (K, G), (M_, G)], (10211, 165)),
    (10211, 269, [(P, '{5}'), (R, G), (PI, G), (B, G), (K, G), (M_, G)], SORTIE),
]
lua = '''-- Abrak : donjon "La Casse Engloutie" (niveau 150-200) : 3 salles + Pepe Rouillard.
-- Genere par C:\\DofusLocal\\creations\\donjons\\punk\\donjon\\generer.py (ne pas modifier a la main).
-- Salles reprises des egouts de Bonta (salles 4, 5, 6 et 8, que les raccourcis Abrak ne visitent plus).
-- Entree : PNJ "%(pnj_n)s" au zaap d'Astrub (il vend la clef). Pour annuler : retirer la ligne
-- requireReload("data/CasseEngloutie") de Data.lua.
require("./data/Dungeons")

local RIVETEUR, BIDOUILLEUR, ROUILLARD, MOUSSE, CRABE, PIQUEUR = %(riv)d, %(bid)d, %(rou)d, %(mou)d, %(kra)d, %(pik)d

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

CasseEngloutieDungeon = Dungeon(%(clef)d, %(question)d, %(trousseau)d, %(rep)d, {%(e_map)d, %(e_cell)d})

local npc = Npc(%(pnj)d, %(pnj_gfx)d)
npc.sales = {
    {item = %(clef)d}
}

---@param p Player
---@param answer number
function npc:onTalk(p, answer)
    -- Avec une clef : on la prend et on teleporte tout de suite (pas besoin de choisir la reponse)
    if answer == 0 and p:getItem(%(clef)d, 1) and p:consumeItem(%(clef)d, 1) then
        p:endDialog()
        p:teleport(%(e_map)d, %(e_cell)d)
        return
    end
    CasseEngloutieDungeon:onTalkToGateKeeper(p, answer)
end

RegisterNPCDef(npc)

local zaap = MAPS[%(c_map)d]
if zaap then
    zaap.npcs[%(pnj)d] = {%(c_cell)d, 1}
end
''' % dict(pnj_n=ascii_fr(TXT['pnj_n']), riv=RIV, bid=BID, rou=ROU, mou=MOU, kra=KRA, pik=PIK, clef=CLEF, question=QUESTION,
           trousseau=REP_TROUSSEAU, rep=REP_CLEF, e_map=ENTREE[0], e_cell=ENTREE[1], pnj=PNJ, pnj_gfx=9153,
           c_map=CARTE_PNJ, c_cell=CELLULE_PNJ,
           salles='\n'.join('    [%d] = {cell = %d, group = %s, winDest = {%d, %d}},' % (mid, cell, groupe(gr), wd[0], wd[1]) for mid, cell, gr, wd in SALLES))
open(os.path.join(ICI, 'CasseEngloutie.lua'), 'w', encoding='utf-8', newline='\n').write(lua)

# ================================================================= AS2 client
def s_as(t): return '"' + t.replace('\\', '\\\\').replace('"', '\\"').replace("'", "\\'").replace('\n', '\\n') + '"'
I_SORT = '{up:-1,pc:[16777215,16777215,6573677,15921906],b:1,fc:[16777215,16777215,3677252,15527148],bc:[6972745,7105644,16777215,2039581]}'
lignes_m = []
for m in MONSTRES:
    gs = []
    for g in range(5):
        r, st = grade(m, g)
        gs.append('g%d:{l:%d,r:[%s],e:true,lp:%d,ap:%d,mp:%d,i:%d,s:[%s]}' % (
            g + 1, m['niv'][g], ','.join(map(str, r)), m['pdv'][g], m['pts'][0], m['pts'][1], m['init'] + 200 * g,
            ','.join('{i:%d,l:%d}' % (sid, g + 1) for sid in m['sorts'])))
    lignes_m.append('      M[%d] = {n:%s,nn:%s,g:%d,b:31,a:-1,k:false,d:%s,s:true,e:true,colors:{acc:"0,0,0,0",c1:-1,c2:-1,c3:-1},spawn:{a:[],sa:[]},%s};' % (
        m['id'], s_as(m['n']), s_as(m['n'].upper()), m['gfx'], 'true' if m['boss'] else 'false', ','.join(gs)))
lignes_s = []
for s in SORTS:
    lv = ','.join('l%d:%s' % (n, as_niveau(s, n)) for n in range(1, 7))
    lignes_s.append('      S[%d] = {n:%s,d:%s,i:%s,p:false,g:false,b:0,t:0,o:0,c:0,%s};' % (s['id'], s_as(s['n']), s_as(s['d']), I_SORT, lv))
drop_clef = '[' + ','.join(str(m['id']) for m in MONSTRES) + ']'
AS = '''// Textes du client pour le donjon "La Casse Engloutie" (monstres, sorts, clef, PNJ, dialogue).
// Genere par C:\\DofusLocal\\creations\\donjons\\punk\\donjon\\generer.py : ne pas modifier a la main.
// Ajoute en memoire aux donnees de langue (DofusTranslator.getValueFromSOXtra), une seule fois par donnee.
class dofus.LangPerso
{
   function LangPerso()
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
            if(o[%(riv)d] == undefined)
            {
               dofus.LangPerso.monstres(o);
            }
            break;
         case "S":
            if(o[%(s0)d] == undefined)
            {
               dofus.LangPerso.sorts(o);
            }
            break;
         case "I":
            if(o.u != undefined && o.u[%(clef)d] == undefined)
            {
               o.u[%(clef)d] = {n:%(clef_n)s,nn:%(clef_nn)s,t:84,d:%(clef_d)s,ep:1,g:239,l:150,wd:true,fm:true,es:true,w:1,drop:%(drop)s,ef:{}};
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
      }
      return undefined;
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
''' % dict(riv=RIV, s0=SORTS[0]['id'], clef=CLEF, clef_n=s_as(TXT['clef_n']), clef_nn=s_as(TXT['clef_n'].upper()),
           clef_d=s_as(TXT['clef_d']), drop=drop_clef, pnj=PNJ, pnj_n=s_as(TXT['pnj_n']), question=QUESTION,
           question_t=s_as(TXT['question']), rep=REP_CLEF, rep_t=s_as(TXT['rep_clef']),
           monstres='\n'.join(lignes_m), sorts='\n'.join(lignes_s))
open(os.path.join(ICI, 'LangPerso.as'), 'w', encoding='utf-8', newline='\r\n').write(AS)
print('ok', len(sql), 'lignes SQL')
