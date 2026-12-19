# Lecture minimale de SWF (tags, sprites, placements, cadres des formes) pour caler les accessoires.
import zlib, struct
def ouvrir(p):
    b = open(p, 'rb').read()
    return b[:8] + (zlib.decompress(b[8:]) if b[:1] == b'C' else b[8:])
class BR:
    def __init__(s, d, p): s.d = d; s.p = p * 8
    def u(s, n):
        v = 0
        for _ in range(n): v = (v << 1) | ((s.d[s.p >> 3] >> (7 - (s.p & 7))) & 1); s.p += 1
        return v
    def s(s, n):
        v = s.u(n); return v - (1 << n) if n and v >> (n - 1) else v
    def align(s): s.p = (s.p + 7) & ~7
def rect(d, p):
    r = BR(d, p); n = r.u(5); v = [r.s(n) for _ in range(4)]; r.align(); return v, r.p >> 3
def matrix(d, p):
    r = BR(d, p); a = dd = 1.0; b = c = 0.0
    if r.u(1): n = r.u(5); a = r.s(n) / 65536; dd = r.s(n) / 65536
    if r.u(1): n = r.u(5); b = r.s(n) / 65536; c = r.s(n) / 65536
    n = r.u(5); tx = r.s(n); ty = r.s(n); r.align()
    return (a, b, c, dd, tx, ty), r.p >> 3
def tags(d, p, fin):
    while p < fin:
        h = struct.unpack_from('<H', d, p)[0]; p += 2; code, L = h >> 6, h & 63
        if L == 63: L = struct.unpack_from('<I', d, p)[0]; p += 4
        yield code, p, L; p += L
        if code == 0: break
def debut(d):
    _, p = rect(d, 8); return p + 4
def charger(p):
    d = ouvrir(p); defs = {}; exports = {}
    for code, q, L in tags(d, debut(d), len(d)):
        if code in (2, 22, 32, 83):
            cid = struct.unpack_from('<H', d, q)[0]; r, _ = rect(d, q + 2); defs[cid] = ('forme', r)
        elif code == 39:
            cid, nf = struct.unpack_from('<HH', d, q); frames = []; cur = {}; lab = None; k = 0
            for c2, q2, L2 in tags(d, q + 4, q + L):
                if c2 == 43: lab = d[q2:q2 + L2 - 1].decode('latin-1')
                elif c2 == 26:
                    fl = d[q2]; dep = struct.unpack_from('<H', d, q2 + 1)[0]; x = q2 + 3
                    e = dict(cur.get(dep, {}))
                    if fl & 2: e['id'] = struct.unpack_from('<H', d, x)[0]; x += 2
                    if fl & 4: e['m'], x = matrix(d, x)
                    cur[dep] = e
                elif c2 == 28: cur.pop(struct.unpack_from('<H', d, q2)[0], None)
                elif c2 == 1: frames.append((lab, {k_: dict(v) for k_, v in cur.items()})); lab = None
            defs[cid] = ('sprite', frames)
        elif code == 56:
            n = struct.unpack_from('<H', d, q)[0]; x = q + 2
            for _ in range(n):
                cid = struct.unpack_from('<H', d, x)[0]; e = d.index(b'\0', x + 2); exports[d[x + 2:e].decode('latin-1')] = cid; x = e + 1
    return defs, exports
def cadre(defs, cid, m=(1, 0, 0, 1, 0, 0), frame=0):
    """cadre (x0,x1,y0,y1) en twips d'un symbole a une image donnee"""
    t = defs.get(cid)
    if not t: return None
    if t[0] == 'forme':
        x0, x1, y0, y1 = t[1]; a, b, c, d, tx, ty = m
        pts = [(a * x + c * y + tx, b * x + d * y + ty) for x in (x0, x1) for y in (y0, y1)]
        xs, ys = [p[0] for p in pts], [p[1] for p in pts]; return [min(xs), max(xs), min(ys), max(ys)]
    fr = t[1]
    if not fr: return None
    _, objs = fr[min(frame, len(fr) - 1)]; R = None
    for dep, e in objs.items():
        if 'id' not in e: continue
        a, b, c, d, tx, ty = e.get('m', (1, 0, 0, 1, 0, 0)); A, B, C, Dd, TX, TY = m
        mm = (A * a + C * b, B * a + Dd * b, A * c + C * d, B * c + Dd * d, A * tx + C * ty + TX, B * tx + Dd * ty + TY)
        r = cadre(defs, e['id'], mm, 0)
        if r: R = r if R is None else [min(R[0], r[0]), max(R[1], r[1]), min(R[2], r[2]), max(R[3], r[3])]
    return R
