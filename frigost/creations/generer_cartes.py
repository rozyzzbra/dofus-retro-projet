# generer_cartes.py : cartes enneigees de Frigost (tuiles de l'ile de Nowel, sans elements de Noel).
# Produit pour chaque carte : MapDef Lua (serveur), .swf de carte (client, overlay + dist), et LangFrigost.as (noms cote client).
# python -I C:/DofusLocal/creations/donjons/frigost/generer_cartes.py            (INSTALLE : serveur + client)
# python -I C:/DofusLocal/creations/donjons/frigost/generer_cartes.py --sortie D  (n'installe rien : tout est ecrit dans D)
import sys, random, struct, zlib, os, glob
from collections import deque
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
from mapio import lire_lua, dechiffrer, chiffrer
from cellio import enc, xy, HASH
from swfmap import lire, pushes

SRC_LUA = 'C:/DofusLocal/serveur/game/scripts/data/maps/nowel/9950_-63_-96.lua'
SRC_SWF = 'C:/RetroClient/dist/windows/resources/app/retroclient/data/maps/9950_0706131721X.swf'
DOS_LUA = 'C:/DofusLocal/serveur/game/scripts/data/maps/frigost/'
DOS_SWF = ['C:/RetroClient/overlay-local/resources/app/retroclient/data/maps/',
           'C:/RetroClient/dist/windows/resources/app/retroclient/data/maps/']
OUT_AS = 'C:/RetroClient/src/classes/dofus/LangFrigost.as'
OUT_ACCES = 'C:/DofusLocal/serveur/game/scripts/data/FrigostAcces.lua'
if '--sortie' in sys.argv:                  # essai : rien n'est installe
    _d = sys.argv[sys.argv.index('--sortie') + 1].replace('\\', '/').rstrip('/') + '/'
    DOS_LUA, DOS_SWF, OUT_AS, OUT_ACCES = _d + 'maps/frigost/', [_d + 'swf/'], _d + 'LangFrigost.as', _d + 'FrigostAcces.lua'
    for _x in DOS_SWF: os.makedirs(_x, exist_ok=True)
SA_SERVEUR = 320                      # sous-zone serveur (Nowel) tant qu'il n'y a pas de vraie sous-zone en base
AREA_CLIENT = 52                      # "Ile de Frigost" cote client
SOUSZONES = {602: "Champs de glace", 611: "Mont Torrideau", 608: "Crocs de verre", 600: "Port de givre"}  # ids de Dofus 2/3
RETOUR = (7411, 311)                  # Astrub, pour les sorties sans voisin prevu

# id, x, y, sous-zone, style. Les voisins sont trouves par coordonnees.
CARTES = [
    (16000, -84, -47, 602, 'champ'),
    (16001, -84, -48, 602, 'champ'),
    (16002, -84, -49, 602, 'entree'),  # entree de la Serre du Royalmouth
    # Mont Torrideau (Frigost II) : on arrive en bateau en bas (16016), l'Antichambre des Gloursons est en haut (16018)
    (16016, -64, -74, 611, 'champ'),
    (16017, -63, -74, 611, 'champ'),
    (16018, -63, -75, 611, 'entree2'),  # entree de l'Antichambre des Gloursons (PNJ en (15,3), arrivee (15,5))
    # Crocs de verre (Frigost II) : on arrive en bateau en bas (16026), les Cavernes du Kolosso sont en haut (16028)
    (16026, -61, -67, 608, 'champ'),
    (16027, -61, -68, 608, 'champ'),
    (16028, -61, -69, 608, 'entree2'),  # entree des Cavernes du Kolosso (PNJ en (15,3), arrivee (15,5))
    # Port de givre (Frigost I) : quai principal du bateau
    (16019, -81, -37, 600, 'port'),
]
# Cartes reprises de Dofus 3 : decor peint (fond clips/fonds/<id>.swf) + cases de Dofus 3 (visuels_d3\frigost_d3.py)
D3 = {16000: 54176047, 16001: 54176048, 16002: 54176049, 16016: 54165834, 16017: 54165322, 16018: 54165323,
      16026: 54164291, 16027: 54164292, 16028: 54164293, 16019: 54175012}
# points vises (x, y du repere Retro) pour les PNJ sur les cartes Dofus 3 : quai du capitaine, gardien devant la porte du donjon
QUAI_D3 = {16000: (15, 26), 16016: (12, 22), 16026: (12, 24), 16019: (12, 24)}
GARDIEN_D3 = {16002: (8, 24), 16018: (11, 9), 16028: (12, 9)}
DOS_FONDS = [d.replace('/data/maps/', '/clips/fonds/') for d in DOS_SWF]
SORTIES_EN_PLUS = {}                     # plus de sortie vers Astrub : on vient et on repart en bateau
# Bateau (PNJ Capitaine Ardier, script serveur data/FrigostAcces.lua) : quai en bas de la carte d'arrivee
QUAI = {16000: {'pnj': (15, 29), 'arrivee': (15, 27)}, 16016: {'pnj': (15, 29), 'arrivee': (15, 27)},
        16026: {'pnj': (15, 29), 'arrivee': (15, 27)}}
PNJ = {'id': 1610, 'nom': "Capitaine Ardier",
       'q_aller': 10210, 'r_aller': 103110, 'q_retour': 10211, 'r_retour': 103111, 'r_torrideau': 103112, 'r_crocs': 103113, 'r_port': 103114, 'prix': 500}

SAPINS = [3399, 3400, 3401, 3402, 3403, 3404, 3405, 3406, 3407, 3408, 3409, 3410, 3411, 3412, 3413, 3414]
BLOCS_GLACE = [3340, 3341, 3342, 3343, 3344, 3346]
CRISTAUX = [3366, 3368, 3365, 3394, 3395, 3396, 3397]
NEIGE_SOL = [3335, 3336]
PETITS = [3380, 3381, 3382, 3393, 3398, 3424, 3425, 3363, 3364]
N = 479
P = [xy(n) for n in range(N)]
CASE = {p: n for n, p in enumerate(P)}
def proche(cx, cy): return min(range(N), key=lambda n: abs(P[n][0] - cx) + abs(P[n][1] - cy))
def voisins4(n):
    x, y = P[n]
    return [CASE[q] for q in ((x+1, y+1), (x-1, y-1), (x+1, y-1), (x-1, y+1)) if q in CASE]

# Sorties : 4 cases par cote, a une case du bord ; arrivee 2 rangs plus loin vers l'interieur
SORTIES = {'haut':   [CASE[(x, 1)] for x in (11, 13, 15, 17)],
           'bas':    [CASE[(x, 31)] for x in (11, 13, 15, 17)],
           'gauche': [CASE[(1, y)] for y in (13, 15, 17, 19)],
           'droite': [CASE[(27, y)] for y in (13, 15, 17, 19)]}
ARRIVEES = {'haut': CASE[(15, 3)], 'bas': CASE[(15, 29)], 'gauche': CASE[(3, 17)], 'droite': CASE[(25, 17)]}
OPPOSE = {'haut': 'bas', 'bas': 'haut', 'gauche': 'droite', 'droite': 'gauche'}
DEPL = {'haut': (0, -1), 'bas': (0, 1), 'gauche': (-1, 0), 'droite': (1, 0)}

def carte(mid, mx, my, style, cotes):
    R = random.Random(mid)
    C = [dict(active=1, los=1, grot=0, level=7, mov=4, ground=0, slope=1, gflip=0,
              o1=0, o1rot=0, o1flip=0, o2flip=0, o2int=0, o2=0) for _ in range(N)]
    def bloque(n, obj): C[n]['o2'] = obj; C[n]['mov'] = 0; C[n]['los'] = 0
    centre = CASE[(15, 17)]
    libre = {centre} | {n for n in range(N) if abs(P[n][0] - 15) + abs(P[n][1] - 17) <= 3}
    for c in cotes:
        for n in SORTIES[c] + [ARRIVEES[c]]:
            libre |= {n} | set(voisins4(n))
    if style == 'entree2':
        for n, (x, y) in enumerate(P):
            if abs(x - 15) <= 1 and 3 <= y <= 17: libre.add(n)
    q = QUAI.get(mid)
    if q:  # quai : zone degagee autour du PNJ et de la case d'arrivee, reliee au centre
        for n, (x, y) in enumerate(P):
            if abs(x - q['pnj'][0]) + abs(y - q['pnj'][1]) <= 4 or (abs(x - 15) <= 1 and y >= 17): libre.add(n)
    # 1. lisiere : foret dense sur les cotes fermes, clairsemee sur les cotes ouverts
    for n, (x, y) in enumerate(P):
        if n in libre: continue
        d = {'haut': y, 'bas': 32 - y, 'gauche': x, 'droite': 28 - x}
        cote = min(d, key=d.get); bord = d[cote]
        dense = cote not in cotes
        proba = ({0: .9, 1: .85, 2: .6, 3: .3} if dense else {0: .5, 1: .35, 2: .15}).get(bord, 0)
        if style == 'champ': proba *= .85
        if R.random() < proba: bloque(n, R.choice(SAPINS))
    # 2. amas de blocs de glace et cristaux
    for _ in range(R.randint(1, 2)):
        ax, ay = R.randint(6, 22), R.randint(6, 26)
        for n, (x, y) in enumerate(P):
            if n not in libre and not C[n]['o2'] and (x - ax) ** 2 + (y - ay) ** 2 * .8 <= 6 and R.random() < .65:
                bloque(n, R.choice(BLOCS_GLACE))
    for _ in range(R.randint(3, 5)):
        n = proche(R.randint(4, 24), R.randint(4, 28))
        if n not in libre and not C[n]['o2']: bloque(n, R.choice(CRISTAUX))
    if style in ('entree', 'entree2'):  # entree du donjon : passage en haut encadre de gros cristaux
        for x, y in ((11, 3), (19, 3), (10, 6), (20, 6)):
            n = CASE[(x, y)]; libre.discard(n); bloque(n, R.choice([3365, 3395, 3394]))
    # 3. chemins : toutes les sorties doivent rester joignables depuis le centre
    def joignables():
        vu = {centre}; f = deque([centre])
        while f:
            for v in voisins4(f.popleft()):
                if v not in vu and C[v]['mov']: vu.add(v); f.append(v)
        return vu
    for c in cotes:
        for s in SORTIES[c][1:3]:
            while s not in joignables():
                # retire l'obstacle le plus proche de la ligne centre -> sortie
                bl = [n for n in range(N) if not C[n]['mov']]
                (sx, sy), (cx, cy) = P[s], P[centre]
                def dist(n):
                    x, y = P[n]; t = max(0, min(1, ((x-cx)*(sx-cx)+(y-cy)*(sy-cy)) / ((sx-cx)**2+(sy-cy)**2)))
                    return (x-cx-t*(sx-cx))**2 + (y-cy-t*(sy-cy))**2 + t*.01
                n = min(bl, key=dist); C[n]['o2'] = 0; C[n]['mov'] = 4; C[n]['los'] = 1
    # 4. decor au sol, marchable
    for n in range(N):
        if C[n]['o2']: continue
        if R.random() < .13: C[n]['o1'] = R.choice(NEIGE_SOL); C[n]['o1flip'] = R.randint(0, 1)
        if n not in libre and R.random() < .06: C[n]['o2'] = R.choice(PETITS); C[n]['o2flip'] = R.randint(0, 1)
    # 5. cases de combat : 8 par equipe, de part et d'autre du centre
    if q:
        for k in ('pnj', 'arrivee'):
            n = CASE[q[k]]; C[n]['o2'] = 0; C[n]['o1'] = 0; C[n]['mov'] = 4; C[n]['los'] = 1
    acc = joignables()
    if q: assert CASE[q['arrivee']] in acc, 'quai injoignable'
    ok = [n for n in acc if not C[n]['o2'] and n not in sum(SORTIES.values(), [])
          and not (q and n in (CASE[q['pnj']], CASE[q['arrivee']]))]
    def places(cx, cy):
        return sorted(sorted(ok, key=lambda n: (P[n][0] - cx) ** 2 + (P[n][1] - cy) ** 2)[:8])
    p1, p2 = places(10, 22), places(20, 11)
    code = lambda l: ''.join(HASH[n >> 6] + HASH[n & 63] for n in l)
    return C, code(p1), code(p2), acc

s0, date, key, data_src = lire_lua(SRC_LUA)
swf_src = lire(SRC_SWF); assert swf_src.count(data_src.encode()) == 1
par_coord = {(x, y): mid for mid, x, y, sa, st in CARTES}
os.makedirs(DOS_LUA, exist_ok=True)
for f in glob.glob(DOS_LUA + '16000_*.lua'): os.remove(f)  # ancienne carte de test (16000 a -78,-40)
for f in glob.glob(DOS_LUA + '16016_*.lua'): os.remove(f)  # 16016 a change de coordonnees (-63,-73 -> -64,-74)
if D3:
    sys.path.insert(0, os.path.join(ICI, 'visuels_d3')); import frigost_d3 as F3
CD = {mid: F3.carte_d3(D3[mid]) for mid in D3}
VOIS = {}
for mid, mx, my, sa, style in CARTES:
    VOIS[mid] = {c: par_coord[(mx + dx, my + dy)] for c, (dx, dy) in DEPL.items() if (mx + dx, my + dy) in par_coord}
# liens sans voisin direct : le Port de givre (-81,-37) mene aux Champs de glace (-84,-47), a pied
LIENS = {16019: {'droite': 16000}, 16000: {'bas': 16019}}
for m, l in LIENS.items(): VOIS[m].update(l)
# cases speciales des cartes Dofus 3 : sorties, arrivees, quai (capitaine) et gardien de donjon
SORT3, ARR3, QCELL, LIEUX = {}, {}, {}, {}
for mid in D3:
    cd = CD[mid]; pris = set()
    SORT3[mid] = {c: F3.sorties(cd, c) for c in VOIS[mid]}
    for l in SORT3[mid].values(): pris |= set(l)
    ARR3[mid] = {}
    for c in VOIS[mid]:
        ARR3[mid][c] = F3.arrivee(cd, c, pris); pris.add(ARR3[mid][c])
    if mid in QUAI_D3:
        pn = F3.proche(cd, *QUAI_D3[mid], exclus=pris); pris.add(pn)
        ar = min((v for v in F3.D.v8(pn) if v in cd['walk'] and v not in pris), key=lambda v: abs(P[v][1] - P[pn][1] + 2))
        pris.add(ar); QCELL[mid] = (pn, ar)
    if mid in GARDIEN_D3:
        g = F3.proche(cd, *GARDIEN_D3[mid], exclus=pris); pris.add(g)
        r = min((v for v in cd['walk'] if v not in pris), key=lambda v: (P[v][0] - P[g][0]) ** 2 + (P[v][1] - P[g][1] - 2) ** 2)
        pris.add(r); LIEUX[mid] = {'gardien': g, 'retour': r}
    acc = F3.joignables(cd, next(iter(pris)) if pris else min(cd['walk']))
    for k in pris:
        if k not in acc: print('  attention : case', k, 'injoignable sur', mid)
lang_m = []
for mid, mx, my, sa, style in CARTES:
    if mid in D3:
        cd = CD[mid]; C = cd['C']
        retour = lambda c, v: next((c2 for c2, w in VOIS[v].items() if w == mid), OPPOSE[c])   # cote d'arrivee chez le voisin
        dest = {c: (v, ARR3[v][retour(c, v)] if v in D3 else ARRIVEES[OPPOSE[c]]) for c, v in VOIS[mid].items()}
        sorties_c = SORT3[mid]
        libres = sorted(cd['walk'] - set(sum(sorties_c.values(), [])) - set(QCELL.get(mid, ())) - set(LIEUX.get(mid, {}).values()))
        xs = sorted(P[k][0] for k in libres); ys = sorted(P[k][1] for k in libres)
        cx, cy = xs[len(xs) // 2], ys[len(ys) // 2]
        def places(px, py): return sorted(sorted(libres, key=lambda n: (P[n][0] - px) ** 2 + (P[n][1] - py) ** 2)[:8])
        e1 = places(cx - 4, cy + 3); e2 = [k for k in places(cx + 4, cy - 3) if k not in e1]
        code = lambda l: ''.join(HASH[n >> 6] + HASH[n & 63] for n in l)
        p1, p2 = code(e1), code(e2)
        fond = mid
        for d in DOS_FONDS: F3.fond_swf(cd['fond'], d + '%d.swf' % mid)
    else:
        dest = {}
        for c, (dx, dy) in DEPL.items():
            v = par_coord.get((mx + dx, my + dy))
            if v: dest[c] = (v, ARRIVEES[OPPOSE[c]])
        dest.update(SORTIES_EN_PLUS.get(mid, {}))
        C, p1, p2, acc = carte(mid, mx, my, style, set(dest))
        sorties_c = {c: SORTIES[c] for c in dest}
        for c in dest:
            for s_ in SORTIES[c]:
                if s_ not in acc: print('  attention : sortie', c, s_, 'injoignable sur', mid)
        fond = None
    clair = ''.join(enc(c) for c in C); assert len(clair) == 4790
    data = chiffrer(clair, key).lower(); assert dechiffrer(data, key) == clair and len(data) == len(data_src)
    trig = ',\n'.join('    [%d] = moveEndTeleport(%d, %d)' % (s_, dest[c][0], dest[c][1]) for c in sorted(dest) for s_ in sorties_c[c])
    open(DOS_LUA + '%d_%d_%d.lua' % (mid, mx, my), 'w', encoding='utf-8', newline='\n').write(
        '-- Frigost, %s : generee par C:\\DofusLocal\\creations\\donjons\\frigost\\generer_cartes.py%s\n'
        'local map = MapDef(\n        %d,\n        "%s",\n        "%s",\n        "%s",\n        15,\n        17,\n        %d,\n        %d,\n        %d\n'
        ')\n\nmap.positions = "%s|%s"\nmap.capabilities = 98\nmap.mobGroupsCount = 0\nmap.mobGroupsMaxSize = 0\n\n'
        'map.onMovementEnd = {\n%s\n}\n' % (SOUSZONES[sa], ', decor et cases repris de la carte Dofus 3 %d' % D3[mid] if mid in D3 else '',
                                           mid, date, key, data, mx, my, SA_SERVEUR, p1, p2, trig))
    u = bytearray(swf_src); i = bytes(u).index(data_src.encode()); u[i:i + len(data)] = data.encode()
    for _, vals in pushes(bytes(u)):
        if len(vals) == 2 and vals[0][1] == 'c8' and vals[0][2] == 5 and vals[1][1] == 'i':
            assert vals[1][2] == 9950; u[vals[1][0]:vals[1][0] + 4] = struct.pack('<i', mid)
        if fond and len(vals) == 2 and vals[0][1] == 'c8' and vals[0][2] == 8 and vals[1][1] == 'i':
            assert vals[1][2] == 341; u[vals[1][0]:vals[1][0] + 4] = struct.pack('<i', fond)   # backgroundNum -> fond Dofus 3
    b = bytes(u); swf = b'CWS' + b[3:4] + struct.pack('<I', len(b)) + zlib.compress(b[8:], 9)
    for d in DOS_SWF: open(d + '%d_0706131721X.swf' % mid, 'wb').write(swf)
    lang_m.append('      o.m[%d] = {x:%d,y:%d,sa:%d,p1:"%s",p2:"%s",o:true,ep:2};' % (mid, mx, my, sa, p1, p2))
    print(mid, (mx, my), 'D3 %d' % D3[mid] if mid in D3 else style, 'sorties', {c: v[0] for c, v in dest.items()},
          'quai %s' % (QCELL[mid],) if mid in QCELL else '', 'gardien %s' % LIEUX[mid] if mid in LIEUX else '')

lang_sa = '\n'.join('      o.sa[%d] = {n:"%s",a:%d,m:[128],v:[],tc:["708321","9dc7c8","6fa1a1","e6f4f5"],tt:"neige"};' % (k, v, AREA_CLIENT)
                    for k, v in SOUSZONES.items())
T = PNJ
txt_aller = ("Ahoy ! Je suis le Capitaine Ardier. Mon navire brise-glace fait la traversée jusqu\\'à l\\'île de Frigost, "
             "une terre gelée où règne un froid mordant. \\n \\nLa traversée coûte %d kamas. Couvre-toi bien, moussaillon !" % T['prix'])
txt_retour = ("Le continent te manque déjà ? Je peux te ramener à la Baie de Cania, ou te déposer ailleurs sur l\\'île. "
              "\\n \\nChaque traversée coûte %d kamas." % T['prix'])
open(OUT_AS, 'w', encoding='utf-8', newline='\n').write('''// Textes du client pour Frigost (zone, sous-zones, cartes, PNJ du bateau).
// Genere par C:\\DofusLocal\\creations\\donjons\\frigost\\generer_cartes.py : ne pas modifier a la main.
class dofus.LangFrigost
{
   function LangFrigost()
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
         case "MA":
            if(o.m != undefined && o.m[%d] == undefined)
            {
               o.a[%d] = {n:"Île de Frigost",sua:52};
               o.sua[52] = "Île de Frigost";
%s
%s
            }
            break;
         case "N":
            if(o.d != undefined && o.d[%d] == undefined)
            {
               o.d[%d] = {n:"%s",a:[3]};
            }
            break;
         case "D":
            if(o.q != undefined && o.q[%d] == undefined)
            {
               o.q[%d] = "%s";
               o.q[%d] = "%s";
               o.a[%d] = "Aller aux Champs de glace, sur l\\'île de Frigost (%d kamas).";
               o.a[%d] = "Retourner à la Baie de Cania (%d kamas).";
               o.a[%d] = "Aller au Mont Torrideau, sur l\\'île de Frigost (%d kamas).";
               o.a[%d] = "Aller aux Crocs de verre, sur l\\'île de Frigost (%d kamas).";
               o.a[%d] = "Aller au Port de givre, sur l\\'île de Frigost (%d kamas).";
            }
      }
      return undefined;
   }
}
''' % (CARTES[0][0], AREA_CLIENT, lang_sa.replace('      o.', '               o.'), '\n'.join(l.replace('      o.', '               o.') for l in lang_m),
       T['id'], T['id'], T['nom'], T['q_aller'], T['q_aller'], txt_aller, T['q_retour'], txt_retour,
       T['r_aller'], T['prix'], T['r_retour'], T['prix'], T['r_torrideau'], T['prix'], T['r_crocs'], T['prix'], T['r_port'], T['prix']))

# Script serveur du PNJ (bateau Baie de Cania <-> Frigost : Champs de glace, Mont Torrideau et Crocs de verre)
def qc(m): return QCELL[m] if m in QCELL else (CASE[QUAI[m]['pnj']], CASE[QUAI[m]['arrivee']])
open(OUT_ACCES, 'w', encoding='utf-8', newline='\n').write('''-- Frigost : Capitaine Ardier, bateau Baie de Cania <-> ile de Frigost (comme Dofus 3).
-- Genere par C:\\DofusLocal\\creations\\donjons\\frigost\\generer_cartes.py : ne pas modifier a la main.
-- Quatre quais : Baie de Cania, Champs de glace (Frigost I), Mont Torrideau et Crocs de verre (Frigost II).
local CANIA = {map = 9866, pnj = 341, arrivee = 327}
local CHAMPS = {map = %d, pnj = %d, arrivee = %d}
local TORRIDEAU = {map = %d, pnj = %d, arrivee = %d}
local CROCS = {map = %d, pnj = %d, arrivee = %d}
local PORT = {map = %d, pnj = %d, arrivee = %d}
local PRIX = %d
local Q_ALLER, Q_RETOUR = %d, %d
local R_CHAMPS, R_CANIA, R_TORRIDEAU, R_CROCS, R_PORT = %d, %d, %d, %d, %d
local DESTINATIONS = {[R_CHAMPS] = CHAMPS, [R_CANIA] = CANIA, [R_TORRIDEAU] = TORRIDEAU, [R_CROCS] = CROCS, [R_PORT] = PORT}

local npc = Npc(%d, 9045)
npc.colors = {2899536, 14935011, 7039851}

---@param p Player
---@param answer number
function npc:onTalk(p, answer)
    local ici = p:mapID()
    if answer == 0 then
        local reponses = {}
        if p:kamas() >= PRIX then
            for _, r in ipairs({R_PORT, R_CHAMPS, R_TORRIDEAU, R_CROCS, R_CANIA}) do
                if DESTINATIONS[r].map ~= ici then table.insert(reponses, r) end
            end
        end
        p:ask(ici == CANIA.map and Q_ALLER or Q_RETOUR, reponses)
    elseif DESTINATIONS[answer] then
        local dest = DESTINATIONS[answer]
        if dest.map ~= ici and p:modKamas(-PRIX) then
            p:teleport(dest.map, dest.arrivee)
        end
        p:endDialog()
    end
end

RegisterNPCDef(npc)

for _, lieu in ipairs({CANIA, PORT, CHAMPS, TORRIDEAU, CROCS}) do
    local m = MAPS[lieu.map]
    if m then m.npcs[%d] = {lieu.pnj, 1} end
end
''' % ((16000,) + qc(16000) + (16016,) + qc(16016) + (16026,) + qc(16026) + (16019,) + qc(16019) + (T['prix'],
       T['q_aller'], T['q_retour'], T['r_aller'], T['r_retour'], T['r_torrideau'], T['r_crocs'], T['r_port'], T['id'], T['id'])))

# Entrees des donjons sur les cartes Dofus 3 : gardien (PNJ qui vend la clef) et case de retour apres le boss.
# Les scripts des donjons (generes par royalmouth/glours/kolosso\generer.py) lisent ces cases dans lieux_frigost.json ;
# on met aussi a jour les fichiers deja installes.
import json, re
json.dump({str(k): v for k, v in LIEUX.items()}, open(os.path.join(ICI, 'lieux_frigost.json'), 'w'), indent=1)
if '--sortie' not in sys.argv:
    SCR = 'C:/DofusLocal/serveur/game/scripts/data/'
    def patch(chemin, motif, rempl):
        t = open(chemin, encoding='utf-8', newline='').read(); t2, n = re.subn(motif, rempl, t)
        if n == 0: print('  attention : rien a remplacer dans', chemin, motif)
        open(chemin, 'w', encoding='utf-8', newline='').write(t2)
    patch(SCR + 'SerreRoyalmouth.lua', r'entree\.npcs\[1601\] = \{\d+, 1\}', 'entree.npcs[1601] = {%d, 1}' % LIEUX[16002]['gardien'])
    for f in glob.glob(DOS_LUA + '16015_*.lua'):
        patch(f, r'moveEndTeleport\(16002, \d+\)', 'moveEndTeleport(16002, %d)' % LIEUX[16002]['retour'])
    patch(SCR + 'AntichambreGloursons.lua', r'entree\.npcs\[1611\] = \{\d+, 1\}', 'entree.npcs[1611] = {%d, 1}' % LIEUX[16018]['gardien'])
    patch(SCR + 'AntichambreGloursons.lua', r'winDest = \{16018, \d+\}', 'winDest = {16018, %d}' % LIEUX[16018]['retour'])
    patch(SCR + 'CavernesKolosso.lua', r'entree\.npcs\[1612\] = \{\d+, 1\}', 'entree.npcs[1612] = {%d, 1}' % LIEUX[16028]['gardien'])
    patch(SCR + 'CavernesKolosso.lua', r'winDest = \{16028, \d+\}', 'winDest = {16028, %d}' % LIEUX[16028]['retour'])
print('lieux', LIEUX)
