# Carte du monde + apercu (mini-carte) de Frigost pour le client Retro 1.50.
# Entree : frigost_d3.png (extraire_frigost.py, lecture seule de Dofus 3), zone X -90..-45, Y -90..-15.
# Sortie : 52.swf (tuiles "c_r" de 15x15 cartes, 40x23 px par carte, comme clips/maps/0.swf) + apercu.png
import sys, io, os, struct, zlib, re
sys.path.insert(0, 'C:/DofusLocal/creations/donjons/punk/swf')
from swfgen import tag, rect, matrix, nbs, Bits
from PIL import Image, ImageDraw
ICI = os.path.dirname(os.path.abspath(__file__)).replace('\\', '/')
SUA = 52                                   # numero de "continent" (superarea) de Frigost
X0, X1, Y0, Y1 = -90, -45, -90, -15
TW, TH = 40, 23
img = Image.open(ICI + '/frigost_d3.png').convert('RGB').resize(((X1 - X0) * TW, (Y1 - Y0) * TH), Image.LANCZOS)

def forme(sid, bid, w, h):
    X, Y = w * 20, h * 20
    out = bytearray(struct.pack('<H', sid)) + rect(0, X, 0, Y)
    out += bytes([1, 0x41]) + struct.pack('<H', bid) + matrix(20, 0, 0, 20, 0, 0) + bytes([0])
    b = Bits(); b.u(1, 4); b.u(0, 4)
    b.u(0, 1); b.u(0, 1); b.u(0, 1); b.u(1, 1); b.u(0, 1); b.u(1, 1)
    b.u(1, 5); b.s(0, 1); b.s(0, 1); b.u(1, 1)
    for dx, dy in ((X, 0), (0, Y), (-X, 0), (0, -Y)):
        n = max(nbs(dx if dx else dy), 2)
        b.u(1, 1); b.u(1, 1); b.u(n - 2, 4); b.u(0, 1)
        if dx: b.u(0, 1); b.s(dx, n)
        else: b.u(1, 1); b.s(dy, n)
    b.u(0, 6)
    return tag(32, bytes(out + b.bytes()))

tags = [tag(9, bytes([0x9d, 0xc7, 0xc8]))]
nid = 1
for c in range(X0 // 15, -(-X1 // 15)):
    for r in range(Y0 // 15, -(-Y1 // 15)):
        t = img.crop(((c * 15 - X0) * TW, (r * 15 - Y0) * TH, (c * 15 - X0 + 15) * TW, (r * 15 - Y0 + 15) * TH))
        buf = io.BytesIO(); t.save(buf, 'JPEG', quality=85)
        bid, sid, spr = nid, nid + 1, nid + 2; nid += 3
        tags.append(tag(21, struct.pack('<H', bid) + buf.getvalue(), long=True))
        tags.append(forme(sid, bid, 600, 345))
        tags.append(tag(39, struct.pack('<HH', spr, 1) + tag(26, struct.pack('<BHH', 0x06, 1, sid) + bytes([0])) + tag(1, b'') + tag(0, b'')))
        nom = '%d_%d' % (c, r)
        tags.append(tag(56, struct.pack('<HH', 1, spr) + nom.encode() + b'\0'))
W, H = 600 * 20, 345 * 20
body = rect(0, W, 0, H) + struct.pack('<HH', 24 << 8, 1) + b''.join(tags) + tag(1, b'') + tag(0, b'')
open(ICI + '/%d.swf' % SUA, 'wb').write(b'CWS' + bytes([7]) + struct.pack('<I', 8 + len(body)) + zlib.compress(body, 9))
print('%d.swf' % SUA, (nid - 1) // 3, 'tuiles')

# apercu : les cartes Frigost du serveur posees sur l'image
lang = open('C:/RetroClient/src/classes/dofus/LangFrigost.as', encoding='utf-8').read()
ap = img.copy(); d = ImageDraw.Draw(ap)
for mid, x, y in re.findall(r'o\.m\[(\d+)\] = \{x:(-?\d+),y:(-?\d+)', lang):
    x, y = int(x) - X0, int(y) - Y0
    d.rectangle((x * TW, y * TH, x * TW + TW - 1, y * TH + TH - 1), outline=(220, 0, 0), width=3)
ap.save(ICI + '/apercu.png'); print('apercu.png')
