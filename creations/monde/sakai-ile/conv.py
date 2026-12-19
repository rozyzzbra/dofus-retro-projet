"""Convertit une bibliotheque de decors Abrak (.tvd vectoriel) en bibliotheque Flash pour le client 1.50.

python -I conv.py o16 o13 [--ids 9198,9199,...] [--sol]
  -> sortie/o13.swf : chaque decor exporte sous son numero + le symbole vide [Link_o13-objects]
     (--sol : [Link_o13-ground], pour une bibliotheque de sols chargee par ground.swf)
"""
import io, math, os, struct, sys, zlib
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import vec
from tester import charger
from compression import zstd
from PIL import Image

ICI = os.path.dirname(os.path.abspath(__file__))


# ------------------------------------------------------------------ bits SWF
class Bits:
    def __init__(self): self.t = []
    def u(self, v, n):
        if n: self.t.append(format(v, '0%db' % n))
    def s(self, v, n): self.u(v & ((1 << n) - 1), n)
    def bytes(self):
        t = ''.join(self.t); t += '0' * (-len(t) % 8)
        return int(t, 2).to_bytes(len(t) // 8, 'big') if t else b''


def nbs(*v): return max([(x if x >= 0 else ~x).bit_length() + 1 for x in v] + [1])
def nbu(*v): return max([x.bit_length() for x in v] + [1])


def rect(x0, x1, y0, y1):
    b = Bits(); n = nbs(x0, x1, y0, y1); b.u(n, 5)
    for v in (x0, x1, y0, y1): b.s(v, n)
    return b.bytes()


def tag(code, d):
    return (struct.pack('<HI', code << 6 | 63, len(d)) if len(d) >= 63 else struct.pack('<H', code << 6 | len(d))) + d


def matrice(m, b=None):
    """m = (a, b, tx, c, d, ty) en pixels ; x' = a x + b y + tx ; y' = c x + d y + ty."""
    a, bb, tx, c, d, ty = m
    out = b is None
    if out: b = Bits()
    fx = lambda v: int(round(v * 65536))
    if (a, d) != (1, 1):
        sa, sd = fx(a), fx(d); n = nbs(sa, sd); b.u(1, 1); b.u(n, 5); b.s(sa, n); b.s(sd, n)
    else:
        b.u(0, 1)
    if bb or c:
        r0, r1 = fx(c), fx(bb); n = nbs(r0, r1); b.u(1, 1); b.u(n, 5); b.s(r0, n); b.s(r1, n)
    else:
        b.u(0, 1)
    tx, ty = int(round(tx * 20)), int(round(ty * 20))
    n = nbs(tx, ty) if (tx or ty) else 0; b.u(n, 5)
    if n: b.s(tx, n); b.s(ty, n)
    return b.bytes() if out else None


def mul(m1, m2):
    """m1 apres m2 (m1 * m2)."""
    a1, b1, t1, c1, d1, u1 = m1; a2, b2, t2, c2, d2, u2 = m2
    return (a1 * a2 + b1 * c2, a1 * b2 + b1 * d2, a1 * t2 + b1 * u2 + t1,
            c1 * a2 + d1 * c2, c1 * b2 + d1 * d2, c1 * t2 + d1 * u2 + u1)


ID = (1.0, 0.0, 0.0, 0.0, 1.0, 0.0)


def app(m, p):
    return (m[0] * p[0] + m[1] * p[1] + m[2], m[3] * p[0] + m[4] * p[1] + m[5])


# ------------------------------------------------------------------ chemins
def cubique_en_quads(p0, c1, c2, p3, prof=0):
    """Approxime une cubique par des quadratiques (exact si c'est une quadratique elevee)."""
    q1 = ((3 * c1[0] - p0[0]) / 2, (3 * c1[1] - p0[1]) / 2)
    q2 = ((3 * c2[0] - p3[0]) / 2, (3 * c2[1] - p3[1]) / 2)
    if prof >= 4 or math.hypot(q1[0] - q2[0], q1[1] - q2[1]) < 0.3:
        return [(((q1[0] + q2[0]) / 2, (q1[1] + q2[1]) / 2), p3)]
    m = lambda a, b: ((a[0] + b[0]) / 2, (a[1] + b[1]) / 2)
    a, b, c = m(p0, c1), m(c1, c2), m(c2, p3); d, e = m(a, b), m(b, c); f = m(d, e)
    return cubique_en_quads(p0, a, d, f, prof + 1) + cubique_en_quads(f, e, c, p3, prof + 1)


def contours(ch, M):
    """Liste de contours [(depart, [(controle|None, fin)])] en pixels, matrice M appliquee."""
    out, cur, p, start, k = [], None, None, None, 0
    pts = [app(M, q) for q in ch['pts']]
    for c in ch['cmds']:
        if c == 1:
            p = start = pts[k]; k += 1; cur = (p, []); out.append(cur)
        elif c == 2:
            if cur is None: p = start = (0.0, 0.0); cur = (p, []); out.append(cur)
            cur[1].append((None, pts[k])); p = pts[k]; k += 1
        elif c == 4:
            cur[1].append((pts[k], pts[k + 1])); p = pts[k + 1]; k += 2
        elif c == 3:
            for q, r in cubique_en_quads(p, pts[k], pts[k + 1], pts[k + 2]):
                cur[1].append((q, r))
            p = pts[k + 2]; k += 3
        elif c == 0:
            if cur and start and p != start: cur[1].append((None, start)); p = start
    return out


# ------------------------------------------------------------------ styles
def couleur(c): return bytes(c[:3]) + bytes([c[3]])


def style_remplissage(rem, M, bitmaps):
    if rem is None: return None
    t = rem['type']
    if t == 'plein':
        return b'\x00' + couleur(rem['rgba'])
    if t in ('lineaire', 'radial'):
        G = mul(M, rem['m'])
        arr = rem['arrets']
        if len(arr) > 8:
            arr = [arr[round(i * (len(arr) - 1) / 7)] for i in range(8)]
        g = Bits(); g.u(0, 2); g.u(0, 2); g.u(len(arr), 4)
        out = bytes([0x10 if t == 'lineaire' else 0x12]) + matrice(G) + g.bytes()
        for pos, c in arr:
            out += bytes([max(0, min(255, int(round(pos * 255))))]) + couleur(c)
        return out
    if t == 'bitmap':
        G = mul(M, rem['m']); G = (G[0] * 20, G[1] * 20, G[2], G[3] * 20, G[4] * 20, G[5])
        return b'\x41' + struct.pack('<H', bitmaps[rem['page']]) + matrice(G)
    raise ValueError(t)


def style_trait(tr, M):
    if not tr: return None
    rem = tr['rem']
    c = rem['rgba'] if rem['type'] == 'plein' else rem['arrets'][0][1]
    ech = math.sqrt(abs(M[0] * M[4] - M[1] * M[3]))
    return struct.pack('<H', max(1, int(round(tr['larg'] * ech * 20)))) + couleur(c)


# ------------------------------------------------------------------ forme (plusieurs chemins, un jeu de styles chacun)
def forme(sid, elems):
    """elems = [(contours, fill_bytes|None, line_bytes|None)] dans l'ordre de dessin."""
    xs, ys = [], []
    for cs, _, ln in elems:
        marge = (struct.unpack('<H', ln[:2])[0] / 40) if ln else 0
        for dep, segs in cs:
            for p in [dep] + [q for s in segs for q in s if q is not None]:
                xs += [p[0] - marge, p[0] + marge]; ys += [p[1] - marge, p[1] + marge]
    if not xs: return None
    r = rect(int(math.floor(min(xs) * 20)), int(math.ceil(max(xs) * 20)), int(math.floor(min(ys) * 20)), int(math.ceil(max(ys) * 20)))
    def tableaux(f, l):
        return bytes([1 if f else 0]) + (f or b'') + bytes([1 if l else 0]) + (l or b'')
    out = struct.pack('<H', sid) + r
    f0, l0 = elems[0][1], elems[0][2]
    out += tableaux(f0, l0)
    b = Bits(); b.u(1, 4); b.u(1, 4)
    pos = None
    for k, (cs, f, l) in enumerate(elems):
        for j, (dep, segs) in enumerate(cs):
            neuf = k > 0 and j == 0
            dx, dy = int(round(dep[0] * 20)), int(round(dep[1] * 20))
            b.u(0, 1); b.u(int(neuf), 1); b.u(int(j == 0), 1); b.u(int(j == 0), 1); b.u(0, 1); b.u(1, 1)
            n = nbs(dx, dy); b.u(n, 5); b.s(dx, n); b.s(dy, n)
            if j == 0:
                b.u(1 if f else 0, 1)
                b.u(1 if l else 0, 1)
            if neuf:
                out += b.bytes() + tableaux(f, l); b = Bits(); b.u(1, 4); b.u(1, 4)
            pos = (dx, dy)
            for q, r_ in segs:
                fin = (int(round(r_[0] * 20)), int(round(r_[1] * 20)))
                if q is None:
                    ddx, ddy = fin[0] - pos[0], fin[1] - pos[1]
                    if ddx or ddy:
                        n = max(2, nbs(ddx, ddy)); b.u(3, 2); b.u(n - 2, 4); b.u(1, 1); b.s(ddx, n); b.s(ddy, n)
                else:
                    cq = (int(round(q[0] * 20)), int(round(q[1] * 20)))
                    d = (cq[0] - pos[0], cq[1] - pos[1], fin[0] - cq[0], fin[1] - cq[1])
                    if not any(d): continue
                    n = max(2, nbs(*d)); b.u(2, 2); b.u(n - 2, 4)
                    for v in d: b.s(v, n)
                pos = fin
    b.u(0, 6)
    return tag(32, out + b.bytes())


# ------------------------------------------------------------------ conversion d'un arbre
class Swf:
    def __init__(self):
        self.tags, self.nid = [], 1

    def id(self):
        i = self.nid; self.nid += 1
        if i > 65000: raise RuntimeError('trop de caracteres')
        return i


def place(depth, cid, clip=None, m=None):
    fl = 0x02 | 0x04 * (m is not None) | 0x40 * (clip is not None)
    d = bytes([fl]) + struct.pack('<HH', depth, cid)
    if m is not None: d += matrice(m)
    if clip is not None: d += struct.pack('<H', clip)
    return tag(26, d)


def sprite(swf, poses_par_image, actions=None):
    """poses_par_image : liste (une par image) de listes de (cid, clip|None) ; renvoie l'id du sprite."""
    sid = swf.id(); corps = b''
    prec = 0
    for i, poses in enumerate(poses_par_image):
        if poses is not None:
            for dpt in range(1, prec + 1): corps += tag(28, struct.pack('<H', dpt))
            for k, (cid, clip) in enumerate(poses):
                corps += place(k + 1, cid, clip)
            prec = len(poses)
        if actions and i in actions: corps += tag(12, b'\x07\x00')
        corps += tag(1, b'')
    swf.tags.append(tag(39, struct.pack('<HH', sid, len(poses_par_image)) + corps + tag(0, b'')))
    return sid


def aplatir(noeud, M, bitmaps, swf):
    """Renvoie une liste d'elements de dessin : ('c', contours, fill, line) ou ('id', cid)."""
    t = noeud['type']
    if t == 'chemin':
        cs = contours(noeud, M)
        f = style_remplissage(noeud['rem'], M, bitmaps) if noeud['rem'].get('a', 1) else None
        l = style_trait(noeud['fin'], M)
        if not cs or (f is None and l is None): return []
        return [('c', cs, f, l)]
    if t == 'image':
        G = mul(M, noeud['m'])
        w, h = noeud['w'], noeud['h']
        ch = dict(cmds=[1, 2, 2, 2, 0], pts=[(0, 0), (w, 0), (w, h), (0, h)])
        cs = contours(ch, G)
        f = style_remplissage(dict(type='bitmap', page=noeud['page'], m=ID), G, bitmaps)
        return [('c', cs, f, None)]
    if t == 'groupe':
        if 'matrice' in noeud: M = mul(M, noeud['matrice'])
        enf = []
        for e in noeud['enfants']: enf += aplatir(e, M, bitmaps, swf)
        if 'clip' in noeud and enf:
            masque = []
            for c in noeud['clip']:
                for el in aplatir(c, M, bitmaps, swf):
                    if el[0] == 'c': masque.append(('c', el[1], b'\x00\x00\x00\x00\xff', None))
            if masque:
                mid = emettre(masque, swf)
                ids = emettre_liste(enf, swf)
                poses = [(mid[0], len(ids) + 1)] + [(i, None) for i in ids] if len(mid) == 1 else None
                if poses is None:
                    return enf
                return [('id', sprite(swf, [poses]))]
        return enf
    raise ValueError(t)


def emettre_liste(elems, swf):
    """Regroupe les chemins consecutifs en formes ; renvoie la liste des ids a poser dans l'ordre."""
    ids, paquet = [], []
    def vider():
        if paquet:
            ids.extend(emettre(paquet, swf)); paquet.clear()
    for el in elems:
        if el[0] == 'id':
            vider(); ids.append(el[1])
        else:
            paquet.append(el)
            if len(paquet) >= 200: vider()
    vider()
    return ids


def emettre(paquet, swf):
    sid = swf.id()
    t = forme(sid, [(e[1], e[2], e[3]) for e in paquet])
    if t is None:
        swf.nid -= 1; return []
    swf.tags.append(t); return [sid]


def bitmap_tag(cid, png):
    im = Image.open(io.BytesIO(png)).convert('RGBA')
    w, h = im.size
    px = im.tobytes()
    out = bytearray(len(px))
    for i in range(0, len(px), 4):
        r, g, b, a = px[i], px[i + 1], px[i + 2], px[i + 3]
        out[i] = a; out[i + 1] = r * a // 255; out[i + 2] = g * a // 255; out[i + 3] = b * a // 255
    return tag(36, struct.pack('<HBHH', cid, 5, w, h) + zlib.compress(bytes(out), 9))


def trouver_records(recs, frames=None):
    """Table des images : idx -> (bloc, decalage, taille). Enregistrement = u32 bloc, u32 decalage, u32 taille,
    u8 type (7 = vecteur), f64 idx, x, y, w, h, ox, oy, u32 n, n x (f64, f64)."""
    res, p = {}, 0
    while p + 73 <= len(recs):
        bi, off, sz, typ = struct.unpack_from('<IIIB', recs, p)
        idx = struct.unpack_from('<7d', recs, p + 13)
        n = struct.unpack_from('<I', recs, p + 69)[0]
        if typ != 7: raise ValueError('enregistrement type %d a %d' % (typ, p))
        res[int(idx[0])] = (bi, off, sz)
        p += 73 + 16 * n
    return res


def convertir(lib, nom, ids=None, sol=False):
    d, j, pages, ents, recs, cnt = charger(lib)
    frames = j['frames']
    recmap = trouver_records(recs, frames)
    swf = Swf()
    bitmaps = {}
    for k, pg in enumerate(pages):
        cid = swf.id(); bitmaps[k] = cid
        swf.tags.append(bitmap_tag(cid, d[pg[1]:pg[1] + pg[2]]))
    blobs = {}
    cache_img = {}
    exports, erreurs = [], []
    syms = {k.strip(): v for k, v in j['symbols'].items()}
    for sym, liste in sorted(syms.items(), key=lambda x: int(x[0]) if x[0].isdigit() else 0):
        if ids and sym not in ids: continue
        images = []
        try:
            for fi in liste:
                if fi < 0: images.append(None); continue
                if fi in cache_img: images.append(cache_img[fi]); continue
                f = frames[fi]
                bi, off, sz = recmap[f[0]]
                if bi not in blobs:
                    e = ents[bi]; blobs[bi] = zstd.decompress(d[e[0]:e[0] + e[1]])
                L = vec.Lecteur(blobs[bi][off:off + sz]); arbre = L.noeud()
                Z = j.get('zoom', 2.0)
                M0 = (1 / Z, 0, f[5] / Z, 0, 1 / Z, f[6] / Z)
                elems = aplatir(arbre, M0, bitmaps, swf)
                cid = emettre_liste(elems, swf)
                cache_img[fi] = cid; images.append(cid)
        except Exception as e:
            erreurs.append((sym, repr(e)[:120])); continue
        if all(x is None for x in images): continue
        if images[0] is None: images[0] = []
        poses = [None if im is None else [(c, None) for c in im] for im in images]
        stops = set(j.get('stops', {}).get(sym, [])) if len(images) > 1 else None
        sid = sprite(swf, poses, stops)
        exports.append((sid, sym))
    lien = swf.id()
    swf.tags.append(tag(39, struct.pack('<HH', lien, 1) + tag(1, b'') + tag(0, b'')))
    exports.append((lien, '[Link_%s-%s]' % (nom, 'ground' if sol else 'objects')))
    exp = struct.pack('<H', len(exports)) + b''.join(struct.pack('<H', i) + s.encode() + b'\0' for i, s in exports)
    corps = rect(0, 742 * 20, 0, 432 * 20) + struct.pack('<HH', 24 << 8, 1)
    corps += tag(69, struct.pack('<I', 0)) + tag(9, b'\xff\xff\xff')
    corps += b''.join(swf.tags) + tag(56, exp) + tag(1, b'') + tag(0, b'')
    os.makedirs(os.path.join(ICI, 'sortie'), exist_ok=True)
    sortie = os.path.join(ICI, 'sortie', nom + '.swf')
    open(sortie, 'wb').write(b'CWS\x08' + struct.pack('<I', 8 + len(corps)) + zlib.compress(corps, 9))
    return sortie, len(exports) - 1, erreurs, swf.nid


if __name__ == '__main__':
    a = sys.argv[1:]
    ids = None
    if '--ids' in a:
        i = a.index('--ids'); ids = set(a[i + 1].split(',')); del a[i:i + 2]
    sol = '--sol' in a
    a = [x for x in a if x != '--sol']
    s, n, err, nid = convertir(a[0], a[1], ids, sol)
    print(s, 'symboles', n, 'caracteres', nid, 'taille', os.path.getsize(s))
    for e in err: print('ERREUR', e)
