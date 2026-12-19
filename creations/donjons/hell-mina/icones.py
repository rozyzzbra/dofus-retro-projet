# Icones des objets d'Hell Mina : vecteurs du jeu Abrak (icons/items/<type>.tvd) -> sortie/clips/items/<type>/<g>.swf
#   python -I icones.py   (meme methode que creations\donjons\cochon-tot\icone.py, generalisee)
import sys, os, struct, zlib
sys.path.insert(0, 'C:/DofusLocal/creations/monde/sakai-ile'); import tvd, vec, conv
from tester import charger
from compression import zstd
ICI = os.path.dirname(os.path.abspath(__file__)).replace('\\', '/')
tvd.DOSSIER = 'C:/extraction/abrak_brut/assets/icons/items/'
# vec.py (Sakai) ne connait pas le drapeau de groupe 0x20 (1 octet apres la matrice, ignore ici) : lecture corrigee sans toucher a vec.py
_orig = vec.Lecteur.noeud
def _noeud(self, prof=0):
    if self.b[self.p] == 2 and self.b[self.p + 1] & 0x20:
        debut = self.p; self.p += 1; fl = self.u8(); g = dict(type='groupe', flags=fl & ~0x20)
        assert not fl & ~0x69, fl
        if fl & 1: g['matrice'] = self.f32(6)
        g['x20'] = self.u8()
        if fl & 0x40: g['cache'] = struct.unpack_from('<H', self.b, self.p)[0]; self.p += 2
        if fl & 8: g['clip'] = [self.noeud(prof + 1) for _ in range(self.u8())]
        g['enfants'] = [self.noeud(prof + 1) for _ in range(self.u32())]
        return g
    return _orig(self, prof)
vec.Lecteur.noeud = _noeud
ICONES = [(9, 9365), ((17, '17_7'), 17525), (4, 4142), (54, 54715), (84, 84789)]

def icone(typ, g):
    typ, atlas = typ if isinstance(typ, tuple) else (typ, str(typ))     # 17525 : alias vers l'atlas items/17_7
    d, j, pages, ents, recs, cnt = charger(atlas)
    p = 0; R = []
    while p + 65 <= len(recs) and len(R) < cnt:
        bi, off, sz, ty = struct.unpack_from('<IIIB', recs, p); n = struct.unpack_from('<I', recs, p + 61)[0]
        R.append((bi, off, sz)); p += 65 + 16 * n
    assert len(R) == cnt and p == len(recs), (typ, len(R), p, len(recs))
    bi, off, sz = R[j['names'][str(g)]]
    e = ents[bi]; blob = zstd.decompress(d[e[0]:e[0] + e[1]])
    arbre = vec.Lecteur(blob[off:off + sz]).noeud()
    def filets(n):
        if n['type'] == 'groupe': n['enfants'] = [e for e in n['enfants'] if not (e['type'] == 'chemin' and e['fin'] and e['fin']['rem'].get('rgba') == (0, 255, 0, 255))]; [filets(e) for e in n['enfants']]
        elif n.get('fin'): n['fin']['larg'] = 1.6
    filets(arbre)
    swf = conv.Swf(); el = conv.aplatir(arbre, conv.ID, {}, swf)
    pts = [q for x in el if x[0] == 'c' for dep, segs in x[1] for q in [dep] + [s[1] for s in segs]]
    x0, x1 = min(q[0] for q in pts), max(q[0] for q in pts); y0, y1 = min(q[1] for q in pts), max(q[1] for q in pts)
    E_ = 50 / max(x1 - x0, y1 - y0)
    M = (E_, 0, 27 - E_ * (x0 + x1) / 2, 0, E_, 27 - E_ * (y0 + y1) / 2)
    swf = conv.Swf(); ids = conv.emettre_liste(conv.aplatir(arbre, M, {}, swf), swf)
    corps = conv.rect(0, 54 * 20, 0, 54 * 20) + struct.pack('<HH', 24 << 8, 1) + conv.tag(9, b'\xff\xff\xff') + b''.join(swf.tags)
    corps += b''.join(conv.place(k + 1, i) for k, i in enumerate(ids)) + conv.tag(1, b'') + conv.tag(0, b'')
    s = '%s/sortie/clips/items/%d' % (ICI, typ); os.makedirs(s, exist_ok=True)
    f = '%s/%d.swf' % (s, g); open(f, 'wb').write(b'CWS\x08' + struct.pack('<I', 8 + len(corps)) + zlib.compress(corps, 9))
    print('icone', typ, g, len(el), 'formes', os.path.getsize(f), 'octets')

if __name__ == '__main__':
    for t, g in ICONES: icone(t, g)
