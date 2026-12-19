"""Decor vectoriel d'Abrak (o17.tvd) : table des images -> contours colores."""
import struct, importlib.util
sp = importlib.util.spec_from_file_location('tvd', 'C:/extraction/outils/tvd.py'); tvd = importlib.util.module_from_spec(sp); sp.loader.exec_module(tvd)
t = tvd.lire('C:/extraction/recup/_formats_abrak/assets/map_tiles/o17.tvd'); I = t['info']; m = t['reste_meta']
V = [tvd.vecteur(t, b) for b in t['vecteurs']]
NB = {0: 0, 1: 1, 2: 1, 3: 3, 4: 0}

def chemin(v, p, fin):
    if p + 4 > fin: return None
    n, = struct.unpack_from('<I', v, p)
    if not 2 <= n < 60000 or p + 8 + n > fin or v[p + 4] != 1: return None
    vb = v[p + 4:p + 4 + n]
    if any(b > 4 for b in vb): return None
    k, = struct.unpack_from('<I', v, p + 4 + n)
    if k != sum(NB[b] for b in vb) or p + 8 + n + 8 * k > fin: return None
    return vb, struct.unpack_from('<%df' % (2 * k), v, p + 8 + n), p + 8 + n + 8 * k

def enregistrements():
    r, p, bout = [], 4, {}
    while p + 16 < len(m):
        b, a, z, k = struct.unpack_from('<4I', m, p)
        if b < len(V) and 0 < z and a + z <= len(V[b]) and k < 16 and a == bout.get(b, 0): r.append((b, a, a + z)); bout[b] = a + z; p += 16       # (fichier, debut, longueur)
        else: p += 1
    return r


def noeud(v, p):
    """-> (noeud, fin). noeud = dict(m=matrice 3x3, masques=[...], enfants=[...]) ou dict(vb, pts, rgba)"""
    typ, drap = v[p], v[p + 1]; p += 2
    n = {'m': None, 'masques': []}
    if typ not in (1, 2) or drap & ~9: raise ValueError('noeud %d drapeaux %d a %d : %s' % (typ, drap, p - 2, v[p - 20:p + 20].hex(' ')))
    if drap & 1:
        a, c, x, b, d, y = struct.unpack_from('<6f', v, p); n['m'] = (a, c, x, b, d, y); p += 24
    if drap & 8:
        k = v[p]; p += 1
        for _ in range(k): e, p = noeud(v, p); n['masques'].append(e)
    if typ == 2:
        k, = struct.unpack_from('<I', v, p); p += 4; n['enfants'] = []
        for _ in range(k): e, p = noeud(v, p); n['enfants'].append(e)
    else:
        c = chemin(v, p, len(v))
        if not c: raise ValueError('chemin illisible a %d : %s' % (p, v[p - 20:p + 30].hex(' ')))
        n['vb'], n['pts'], p = c
        if v[p] == 0 and v[p + 3:p + 8] == b'\0' * 5 and v[p + 8] == 2: f, q = p + 13, p + 32
        else: f, q = p + 3, p + 9
        n['rgba'] = (v[f], v[f + 1], v[f + 2], v[f + 4]); p = q
    return n, p

def image(g):
    """(noeud racine, largeur, hauteur, ox, oy) de l'objet g"""
    fr = I['frames'][I['symbols'][str(g)][0]]; b, a, z = enregistrements()[fr[0]]
    n, p = noeud(V[b], a)
    if p != z: raise ValueError('reste %d octets : %s' % (z - p, V[b][p:p + 40].hex(' ')))
    return n, fr[3], fr[4], fr[5], fr[6]
