"""Controle des SWF produits : exports, applyEnd dans les attaques, planche tiree des SWF eux-memes."""
import sys, glob, os, zlib, struct
from PIL import Image, ImageDraw
S = sys.argv[1]; G = [9600, 9601, 9602, 9606, 9607, 9608]
def tags(b, p):
    while p < len(b):
        h, = struct.unpack_from('<H', b, p); p += 2; c, n = h >> 6, h & 63
        if n == 63: n, = struct.unpack_from('<I', b, p); p += 4
        yield c, b[p:p + n]; p += n
        if c == 0: break
def enfant(w): return struct.unpack_from('<H', next(y for c, y in tags(w, 0) if c == 26), 3)[0]     # l'export est une enveloppe
planche = Image.new('RGB', (170 * 6, 190 * 4), (120, 140, 100)); d = ImageDraw.Draw(planche)
for i, g in enumerate(G):
    b = open('C:/DofusLocal/creations/donjons/merkator/sprites/%d.swf' % g, 'rb').read(); b = b[:8] + zlib.decompress(b[8:])
    nb = b[8] >> 3; p = 8 + (5 + 4 * nb + 7) // 8 + 4; exp = {}; clips = {}
    for c, x in tags(b, p):
        if c == 39: clips[struct.unpack_from('<H', x)[0]] = x[4:]
        if c == 56:
            j = 2
            for _ in range(struct.unpack_from('<H', x)[0]):
                cid, = struct.unpack_from('<H', x, j); k = x.index(0, j + 2); exp[x[j + 2:k].decode()] = cid; j = k + 1
    manquants = [a + c for a in ('static', 'walk', 'run', 'anim0', 'anim1', 'anim2', 'hit', 'die', 'bonus') for c in 'RL' if a + c not in exp]
    sans = [a for a in exp if a.startswith('anim') and not any(c == 12 and b'applyEnd' in x for c, x in tags(clips[enfant(clips[exp[a]])], 0))]
    print(g, len(exp), 'exports', 'manquants', manquants, 'attaques sans applyEnd', sans)
    for j, (nom, t) in enumerate((('staticR', 0), ('staticL', 0), ('anim0R', .5), ('walkR', .5))):
        f = sorted(glob.glob('%s/verif/%d/DefineSprite_%d*/*.png' % (S, g, exp[nom])), key=lambda q: int(os.path.basename(q)[:-4]))
        im = Image.open(f[int(t * (len(f) - 1))]).convert('RGBA'); bb = im.getbbox(); im = im.crop(bb)
        if im.width > 164 or im.height > 180: im.thumbnail((164, 180))
        planche.paste(im, (i * 170 + (170 - im.width) // 2, j * 190 + 185 - im.height), im); d.text((i * 170 + 3, j * 190 + 3), '%d %s' % (g, nom), fill=(0, 0, 0))
planche.save(S + '/verif.png')
