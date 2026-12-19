# frigost_d3.py : cartes de Frigost reprises de Dofus 3 (decor peint + cases), pour generer_cartes.py.
#   carte_d3(d3id)            -> cases Retro (C), cases marchables, image du fond (742 x 460, repere Retro)
#   sorties(...)              -> cases de sortie d'un cote (bits mapChangeData de Dofus 3, sinon bord le plus proche)
#   fond_swf(img, chemin)     -> swf du fond (JPEG), charge par le client dans clips/fonds/<id>.swf (hook MapHandler.as)
import os, sys, io, struct, zlib
from collections import deque
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
sys.argv = sys.argv[:1] if __name__ != '__main__' else sys.argv
import rendu_d3 as R
D = R.D
P, CASE, N = D.P, D.CASE, D.N
sys.path.insert(0, 'C:/DofusLocal/creations/donjons/punk/swf')
from swfgen import Bits, nbs, rect, matrix, tag

# bits mapChangeData (Dofus 3, verifie sur les cartes) : 1 droite, 4 bas, 16 gauche, 64 haut (2, 8, 32, 128 = coins, ignores)
BITS = {'droite': 1, 'bas': 4, 'gauche': 16, 'haut': 64}
_cache = {}


def carte_d3(d3id):
    if d3id in _cache: return _cache[d3id]
    t = D.charger_d3(d3id)
    conv = D.convertir(0, t, theme='tactique')
    img, manque = R.rendre(t)
    fond = R.vers_retro(img, conv['off']).convert('RGB')
    C = conv['C']
    walk = set(conv['walk'])
    # composante principale (4-voisins) : on ne garde marchable que ce qui est relie
    reste, comps = set(walk), []
    while reste:
        s = reste.pop(); vu = {s}; f = deque([s])
        while f:
            for v in D.v4(f.popleft()):
                if v in reste: reste.discard(v); vu.add(v); f.append(v)
        comps.append(vu)
    princ = max(comps, key=len)
    for k in walk - princ: C[k].update(mov=0)
    # sorties d'apres Dofus 3
    bits = {}
    for c in t['cellsData']:
        k = D.d3_vers_retro(c['cellNumber'], conv['off'])
        if k is not None and c.get('mapChangeData'): bits[k] = c['mapChangeData']
    r = dict(C=C, walk=princ, off=conv['off'], fond=fond, bits=bits, manque=manque)
    _cache[d3id] = r
    return r


def sorties(cd, cote, nb=4):
    """cases de sortie d'un cote : celles marquees par Dofus 3 dans la fenetre Retro, sinon les plus proches du bord"""
    w = cd['walk']
    marq = [k for k, b in cd['bits'].items() if b & BITS[cote] and k in w]
    bord = {'haut': lambda k: P[k][1], 'bas': lambda k: -P[k][1], 'gauche': lambda k: P[k][0], 'droite': lambda k: -P[k][0]}[cote]
    if len(marq) >= 2: return sorted(marq)
    return sorted(sorted(w, key=bord)[:nb])


def proche(cd, x, y, exclus=()):
    return min((k for k in cd['walk'] if k not in exclus), key=lambda k: (P[k][0] - x) ** 2 + (P[k][1] - y) ** 2)


def arrivee(cd, cote, exclus):
    """case d'arrivee quand on entre par ce cote : 2 rangs vers l'interieur depuis les sorties"""
    s = sorties(cd, cote)
    cx = sum(P[k][0] for k in s) / len(s); cy = sum(P[k][1] for k in s) / len(s)
    dx, dy = {'haut': (0, 3), 'bas': (0, -3), 'gauche': (3, 0), 'droite': (-3, 0)}[cote]
    return proche(cd, cx + dx, cy + dy, set(exclus) | set(s))


def joignables(cd, depart):
    vu = {depart}; f = deque([depart])
    while f:
        for v in D.v4(f.popleft()):
            if v in cd['walk'] and v not in vu: vu.add(v); f.append(v)
    return vu


def fond_swf(img, chemin, qualite=88):
    """swf (version 7) : une image JPEG posee en (0,0), a l'echelle 1 ; le client la charge comme fond de carte"""
    buf = io.BytesIO(); img.convert('RGB').save(buf, 'JPEG', quality=qualite); jpg = buf.getvalue()
    w, h = img.size
    tags = [tag(21, struct.pack('<H', 1) + jpg, long=True)]
    X1, Y1 = w * 20, h * 20
    out = bytearray(struct.pack('<H', 2)) + rect(0, X1, 0, Y1)
    out += bytes([1, 0x41]) + struct.pack('<H', 1) + matrix(20, 0, 0, 20, 0, 0)
    out += bytes([0])
    b = Bits(); b.u(1, 4); b.u(0, 4)
    b.u(0, 1); b.u(0, 1); b.u(0, 1); b.u(1, 1); b.u(0, 1); b.u(1, 1)
    n = nbs(0, 0); b.u(max(n, 1), 5); b.s(0, max(n, 1)); b.s(0, max(n, 1)); b.u(1, 1)
    for dx, dy in ((X1, 0), (0, Y1), (-X1, 0), (0, -Y1)):
        n = max(nbs(dx if dx else dy), 2)
        b.u(1, 1); b.u(1, 1); b.u(n - 2, 4); b.u(0, 1)
        if dx: b.u(0, 1); b.s(dx, n)
        else: b.u(1, 1); b.s(dy, n)
    b.u(0, 6)
    out += b.bytes()
    tags.append(tag(32, bytes(out)))
    tags.append(tag(26, struct.pack('<BHH', 0x06, 1, 2) + bytes([0])))   # PlaceObject2 : forme 2 en profondeur 1
    body = rect(0, X1, 0, Y1) + struct.pack('<HH', 24 << 8, 1) + b''.join(tags) + tag(1, b'') + tag(0, b'')
    os.makedirs(os.path.dirname(chemin), exist_ok=True)
    open(chemin, 'wb').write(b'CWS' + bytes([7]) + struct.pack('<I', 8 + len(body)) + zlib.compress(body, 9))
    return len(jpg)
