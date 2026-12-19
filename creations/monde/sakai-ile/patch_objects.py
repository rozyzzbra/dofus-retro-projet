"""Ajoute une bibliotheque de decors (clips/gfx/<nom>.swf, symbole [Link_<nom>-objects]) a clips/objects.swf.
python -I patch_objects.py <objects.swf source> <sortie> o13"""
import struct, sys, zlib
sys.path.insert(0, __import__('os').path.dirname(__import__('os').path.abspath(__file__)))
from swfinfo import tags
from conv import tag

src, dst, nom = sys.argv[1:4]; suffixe = sys.argv[4] if len(sys.argv) > 4 else 'objects'
d, t = tags(src)
lien = '[Link_%s-%s]' % (nom, suffixe)
assert not any(c == 57 and lien.encode() in b for c, b in t), 'deja present'
nid = 1 + max(struct.unpack_from('<H', b, len(b.split(b'\0')[0]) + 3)[0] for c, b in t if c == 57)
nid = max(nid, 1 + max(struct.unpack_from('<H', b)[0] for c, b in t if c == 39))
out = b''
for c, b in t:
    if c == 39:
        sid, nf = struct.unpack_from('<HH', b)
        corps = b[4:]
        # derniere pose avant le premier ShowFrame
        i = corps.index(struct.pack('<H', 1 << 6))
        poses, p = [], 0
        while p < i:
            h = struct.unpack_from('<H', corps, p)[0]; cc, ln = h >> 6, h & 63; q = p + 2
            if ln == 63: ln = struct.unpack_from('<I', corps, q)[0]; q += 4
            if cc == 26: poses.append(struct.unpack_from('<H', corps, q + 1)[0])
            p = q + ln
        neuf = tag(26, bytes([0x06]) + struct.pack('<HH', max(poses) + 1, nid) + b'\x00')
        b = struct.pack('<HH', sid, nf) + corps[:i] + neuf + corps[i:]
        out += tag(57, ('clips/gfx/%s.swf' % nom).encode() + b'\0' + struct.pack('<HH', 1, nid) + lien.encode() + b'\0')
    out += tag(c, b)
entete = d[8:8 + (5 + (d[8] >> 3) * 4 + 7) // 8 + 4]
corps = entete + out
open(dst, 'wb').write(b'CWS' + bytes([d[3]]) + struct.pack('<I', 8 + len(corps)) + zlib.compress(corps, 9))
print('ajoute', lien, 'id', nid)
