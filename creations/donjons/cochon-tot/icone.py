# Icone 802 (Clef du Dragon Cochon) : vecteur du jeu Abrak (icons/items/84.tvd) -> sortie/clips/items/84/802.swf
#   python -I icone.py   (Python 3.14 : zstd)
import sys, os, struct, zlib
sys.path.insert(0, 'C:/DofusLocal/creations/monde/sakai-ile'); import tvd, vec, conv
from tester import charger
from compression import zstd
ICI = os.path.dirname(os.path.abspath(__file__)).replace('\\', '/')
tvd.DOSSIER = 'C:/extraction/abrak_brut/assets/icons/items/'
d, j, pages, ents, recs, cnt = charger('84')
p = 0; R = []                                                # u32 bloc, decalage, taille, u8 type, 6 f64, u32 n, n x 2 f64
while p + 65 <= len(recs) and len(R) < cnt:
    bi, off, sz, typ = struct.unpack_from('<IIIB', recs, p); v = struct.unpack_from('<6d', recs, p + 13); n = struct.unpack_from('<I', recs, p + 61)[0]
    R.append((bi, off, sz, typ, v)); p += 65 + 16 * n
assert len(R) == cnt and p == len(recs), (len(R), p, len(recs))
bi, off, sz, typ, boite = R[j['names']['802']]; print('type', typ, 'boite', boite)
e = ents[bi]; blob = zstd.decompress(d[e[0]:e[0] + e[1]])
arbre = vec.Lecteur(blob[off:off + sz]).noeud()
def filets(n):                                              # traits de 4 = filets de 1 px agrandis par Abrak ; le point vert est un reste de leur dessin
    if n['type'] == 'groupe': n['enfants'] = [e for e in n['enfants'] if not (e['type'] == 'chemin' and e['fin'] and e['fin']['rem'].get('rgba') == (0, 255, 0, 255))]; [filets(e) for e in n['enfants']]
    elif n.get('fin'): n['fin']['larg'] = 1.6
filets(arbre)
swf = conv.Swf(); el = conv.aplatir(arbre, conv.ID, {}, swf)
pts = [q for x in el if x[0] == 'c' for dep, segs in x[1] for q in [dep] + [s[1] for s in segs]]
x0, x1 = min(q[0] for q in pts), max(q[0] for q in pts); y0, y1 = min(q[1] for q in pts), max(q[1] for q in pts)
print('dessin', [round(v, 1) for v in (x0, y0, x1, y1)], 'formes', len(el))
E_ = 50 / max(x1 - x0, y1 - y0)                              # 50 px centres dans 54 x 54, comme les autres icones ajoutees
M = (E_, 0, 27 - E_ * (x0 + x1) / 2, 0, E_, 27 - E_ * (y0 + y1) / 2)
swf = conv.Swf(); ids = conv.emettre_liste(conv.aplatir(arbre, M, {}, swf), swf)
corps = conv.rect(0, 54 * 20, 0, 54 * 20) + struct.pack('<HH', 24 << 8, 1) + conv.tag(9, b'\xff\xff\xff') + b''.join(swf.tags)
corps += b''.join(conv.place(k + 1, i) for k, i in enumerate(ids)) + conv.tag(1, b'') + conv.tag(0, b'')
s = ICI + '/sortie/clips/items/84'; os.makedirs(s, exist_ok=True)
open(s + '/802.swf', 'wb').write(b'CWS\x08' + struct.pack('<I', 8 + len(corps)) + zlib.compress(corps, 9)); print('ok', os.path.getsize(s + '/802.swf'))
