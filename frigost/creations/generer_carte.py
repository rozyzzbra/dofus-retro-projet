# generer_carte.py : carte de test enneigee "Frigost" (tuiles de l'ile de Nowel, sans elements de Noel).
# Produit : la MapDef Lua (serveur), le .swf de carte (client) et LangFrigost.as (nom de zone cote client).
# python -I C:/DofusLocal/creations/donjons/frigost/generer_carte.py
import sys, random, struct, zlib, os
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
from mapio import lire_lua, dechiffrer, chiffrer
from cellio import dec, enc, xy, HASH
from swfmap import lire, pushes

MAP_ID, X, Y = 16000, -78, -40          # carte de test, coordonnees fictives de Frigost
SA_SERVEUR = 320                         # sous-zone serveur (celle de Nowel) en attendant une vraie sous-zone en base
SA_CLIENT, AREA_CLIENT = 600, 52         # "Champs de glace" / "Ile de Frigost" cote client (LangFrigost.as)
SRC_LUA = 'C:/DofusLocal/serveur/game/scripts/data/maps/nowel/9950_-63_-96.lua'
SRC_SWF = 'C:/RetroClient/dist/windows/resources/app/retroclient/data/maps/9950_0706131721X.swf'
OUT_LUA = 'C:/DofusLocal/serveur/game/scripts/data/maps/frigost/%d_%d_%d.lua' % (MAP_ID, X, Y)
OUT_SWF = ['C:/RetroClient/overlay-local/resources/app/retroclient/data/maps/%d_0706131721X.swf' % MAP_ID,
           'C:/RetroClient/dist/windows/resources/app/retroclient/data/maps/%d_0706131721X.swf' % MAP_ID]
OUT_AS = 'C:/RetroClient/src/classes/dofus/LangFrigost.as'

# Palette "Frigost Retro" (ids des bibliotheques g1 / o8), sans cadeaux, sapin decore, sucres d'orge, bonhomme de neige
SOL = 0                                  # comme Nowel : pas de dalle, le fond neigeux 341 fait le sol (groundSlope reste a 1)
SAPINS = [3399, 3400, 3401, 3402, 3403, 3404, 3405, 3406, 3407, 3408, 3409, 3410, 3411, 3412, 3413, 3414]
BLOCS_GLACE = [3340, 3341, 3342, 3343, 3344, 3346]
CRISTAUX = [3366, 3368, 3365, 3394, 3395, 3396, 3397]
NEIGE_SOL = [3335, 3336]                 # plaques de neige (calque 1)
FISSURES = []                            # 3348-3360 = bords de glace non marchables sur Nowel : pas en semis
PETITS = [3380, 3381, 3382, 3393, 3398, 3424, 3425, 3363, 3364]  # bosses de neige, plantes gelees, scintillements

R = random.Random(1600)
N = 479
def case(n):
    return dict(active=1, los=1, grot=0, level=7, mov=4, ground=SOL, slope=1, gflip=0,
                o1=0, o1rot=0, o1flip=0, o2flip=0, o2int=0, o2=0)
C = [case(n) for n in range(N)]
P = [xy(n) for n in range(N)]            # (x 0..28, y 0..33) en demi-cases
def bloque(n, obj):
    C[n]['o2'] = obj; C[n]['mov'] = 0; C[n]['los'] = 0

SORTIE = min(range(N), key=lambda n: abs(P[n][0] - 14) + abs(P[n][1] - 33))   # bas, au centre
ARRIVEE = min(range(N), key=lambda n: abs(P[n][0] - 14) + abs(P[n][1] - 17))  # centre
libre = set()
for n, (x, y) in enumerate(P):
    if abs(x - 14) <= 2 and y >= 27: libre.add(n)          # chemin vers la sortie
    if x >= 25 and 14 <= y <= 19: libre.add(n)             # ouverture a droite
    if abs(x - 14) + abs(y - 17) <= 3: libre.add(n)        # arrivee

# 1. Lisiere de sapins (haut, gauche, droite), plus clairsemee en bas
for n, (x, y) in enumerate(P):
    if n in libre: continue
    bord = min(x, 28 - x, y, 33 - y)
    proba = {0: .75, 1: .6, 2: .35}.get(bord, 0)
    if y >= 31: proba *= .4
    if R.random() < proba: bloque(n, R.choice(SAPINS))
# 2. Amas de blocs de glace (haut gauche) et cristaux isoles
for n, (x, y) in enumerate(P):
    if n in libre or C[n]['o2']: continue
    if (x - 8) ** 2 + ((y - 10) * .9) ** 2 <= 7 and R.random() < .7: bloque(n, R.choice(BLOCS_GLACE))
for cx, cy in [(21, 8), (5, 24), (23, 26), (17, 12)]:
    n = min(range(N), key=lambda n: abs(P[n][0] - cx) + abs(P[n][1] - cy))
    if n not in libre: bloque(n, R.choice(CRISTAUX))
# 3. Decor au sol, marchable
for n in range(N):
    if C[n]['o2'] or n in (SORTIE, ARRIVEE): continue
    r = R.random()
    if r < .13: C[n]['o1'] = R.choice(NEIGE_SOL); C[n]['o1flip'] = R.randint(0, 1)
    elif r < .17 and FISSURES: C[n]['o1'] = R.choice(FISSURES); C[n]['o1flip'] = R.randint(0, 1)
    if R.random() < .06: C[n]['o2'] = R.choice(PETITS); C[n]['o2flip'] = R.randint(0, 1)

# 4. Cases de combat : equipe 0 en bas a gauche, equipe 1 en haut a droite
def places(cx, cy):
    ok = [n for n in range(N) if C[n]['mov'] == 4 and not C[n]['o2'] and n not in (SORTIE, ARRIVEE)]
    ok.sort(key=lambda n: (P[n][0] - cx) ** 2 + (P[n][1] - cy) ** 2)
    return sorted(ok[:8])
def code(lst): return ''.join(HASH[n >> 6] + HASH[n & 63] for n in lst)
P1, P2 = code(places(10, 22)), code(places(19, 12))

clair = ''.join(enc(c) for c in C); assert len(clair) == 4790
s, date, key, data_src = lire_lua(SRC_LUA)
data = chiffrer(clair, key).lower() if data_src.islower() else chiffrer(clair, key)
assert len(data) == len(data_src) and dechiffrer(data, key) == clair

os.makedirs(os.path.dirname(OUT_LUA), exist_ok=True)
open(OUT_LUA, 'w', encoding='utf-8', newline='\n').write('''-- Carte de test Frigost, generee par C:\\DofusLocal\\creations\\donjons\\frigost\\generer_carte.py
local map = MapDef(
        %d,
        "%s",
        "%s",
        "%s",
        15,
        17,
        %d,
        %d,
        %d
)

map.positions = "%s|%s"
map.capabilities = 98
map.mobGroupsCount = 0
map.mobGroupsMaxSize = 0

map.onMovementEnd = {
    [%d] = moveEndTeleport(7411, 311)
}
''' % (MAP_ID, date, key, data, X, Y, SA_SERVEUR, P1, P2, SORTIE))

# Swf client : copie d'une carte Nowel (fond de neige 341), nouvel id et nouvelle data (meme longueur)
u = bytearray(lire(SRC_SWF))
assert u.count(data_src.encode()) == 1
i = bytes(u).index(data_src.encode()); u[i:i + len(data)] = data.encode()
for _, vals in pushes(bytes(u)):
    if len(vals) == 2 and vals[0][1] == 'c8' and vals[0][2] == 5 and vals[1][1] == 'i':
        assert vals[1][2] == 9950; u[vals[1][0]:vals[1][0] + 4] = struct.pack('<i', MAP_ID)
b = bytes(u); swf = b'CWS' + b[3:4] + struct.pack('<I', len(b)) + zlib.compress(b[8:], 9)
for f in OUT_SWF: open(f, 'wb').write(swf)

open(OUT_AS, 'w', encoding='utf-8', newline='\n').write('''// Textes du client pour Frigost (zone, sous-zone, cartes).
// Genere par C:\\DofusLocal\\creations\\donjons\\frigost\\generer_carte.py : ne pas modifier a la main.
class dofus.LangFrigost
{
   function LangFrigost()
   {
   }
   static function appliquer(sKey, o)
   {
      if(sKey != "MA" || o == undefined || o == null || o.m == undefined || o.m[%(id)d] != undefined)
      {
         return undefined;
      }
      o.a[%(a)d] = {n:"Île de Frigost",sua:0};
      o.sa[%(sa)d] = {n:"Champs de glace",a:%(a)d,m:[128],v:[],tc:["708321","9dc7c8","6fa1a1","e6f4f5"],tt:"neige"};
      o.m[%(id)d] = {x:%(x)d,y:%(y)d,sa:%(sa)d,p1:"%(p1)s",p2:"%(p2)s",o:true,ep:2};
      return undefined;
   }
}
''' % dict(id=MAP_ID, a=AREA_CLIENT, sa=SA_CLIENT, x=X, y=Y, p1=P1, p2=P2))

bl = sum(1 for c in C if c['mov'] == 0)
print('carte', MAP_ID, 'bloquees', bl, 'arrivee', ARRIVEE, 'sortie', SORTIE, 'P1', P1, 'P2', P2)
for y in range(34):
    print(''.join(('T' if C[n]['o2'] in SAPINS else 'B' if C[n]['mov'] == 0 else 'A' if n == ARRIVEE else 'S' if n == SORTIE else
                   '1' if P1.find(HASH[n >> 6] + HASH[n & 63]) % 2 == 0 and (HASH[n >> 6] + HASH[n & 63]) in P1 else
                   '2' if (HASH[n >> 6] + HASH[n & 63]) in P2 and P2.find(HASH[n >> 6] + HASH[n & 63]) % 2 == 0 else
                   '*' if C[n]['o2'] else '.' if C[n]['o1'] else ' ') if (x, y) == P[n] else ''
                  for x in range(29) for n in [next((k for k in range(N) if P[k] == (x, y)), None)] if n is not None).rjust(0))
