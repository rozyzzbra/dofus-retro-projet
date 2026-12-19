"""Apercu d'une carte (donnees Abrak ou Lua local) avec les graphismes du client 1.50 (+ sortie/o13.swf).

python -I apercu.py <id_carte> [--lua chemin] [--num] [--sortie fichier.png]
  --num : ecrit le numero des cases marchables (pour placer portes et sorties)
Les symboles sont rendus une fois par ffdec et gardes dans le cache (dossier scratchpad ou CACHE).
"""
import glob, json, os, re, struct, subprocess, sys
from PIL import Image, ImageDraw, ImageOps
sys.path.insert(0, 'C:/DofusLocal/creations/monde/cartes-abrak'); sys.path.insert(0, 'C:/DofusLocal/outils/cartes')
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import abrak as A, mapio
from swfinfo import tags

ICI = os.path.dirname(os.path.abspath(__file__))
CLIPS = 'C:/RetroClient/dist/windows/resources/app/retroclient/clips/gfx/'
CACHE = os.environ.get('APERCU_CACHE', 'C:/Users/utilisateur/AppData/Local/Temp/claude/s/809635609171/scratchpad/apercu_cache')
JAVA = 'C:/DofusLocal/outils/jdk/bin/java.exe'
FFDEC = 'C:/DofusLocal/outils/ffdec/ffdec.jar'
HASH = mapio.HASH


def libs():
    out = {}
    for f in [CLIPS + n for n in os.listdir(CLIPS) if re.match(r'[go]\d+\.swf$', n)] + glob.glob(ICI + '/sortie/o1[3-9].swf'):
        d, t = tags(f)
        for c, b in t:
            if c != 56: continue
            n = struct.unpack_from('<H', b)[0]; p = 2
            for _ in range(n):
                i = struct.unpack_from('<H', b, p)[0]; e = b.index(b'\0', p + 2); s = b[p + 2:e].decode('latin-1'); p = e + 1
                if s.isdigit():
                    cle = ('g' if os.path.basename(f).startswith('g') else 'o', int(s))
                    out.setdefault(cle, (f, i))
    return out


def rendre(besoins, index):
    """besoins : set de (g|o, id) -> dict (g|o, id) -> (image, x0, y0) ; cache disque."""
    os.makedirs(CACHE, exist_ok=True)
    res, manque = {}, {}
    for k in besoins:
        if k not in index: continue
        f, cid = index[k]
        png = '%s/%s_%s_%d.png' % (CACHE, os.path.basename(f)[:-4], k[0], k[1])
        if os.path.exists(png) and os.path.getmtime(png) > os.path.getmtime(f):
            res[k] = png
        else:
            manque.setdefault(f, []).append((k, cid, png))
    for f, l in manque.items():
        tmp = CACHE + '/_tmp'
        for fmt in ('png', 'svg'):
            subprocess.run([JAVA, '-jar', FFDEC, '-format', 'sprite:' + fmt, '-selectid', ','.join(str(c) for _, c, _ in l),
                            '-export', 'sprite', tmp + fmt, f], capture_output=True, timeout=1200)
        for k, cid, png in l:
            ds = glob.glob('%spng/DefineSprite_%d_*' % (tmp, cid)) or glob.glob('%spng/DefineSprite_%d' % (tmp, cid))
            ss = glob.glob('%ssvg/DefineSprite_%d_*' % (tmp, cid)) or glob.glob('%ssvg/DefineSprite_%d' % (tmp, cid))
            if not ds or not ss: continue
            sv = open(ss[0] + '/1.svg', encoding='utf-8').read(2000)
            m = re.search(r'<g transform="matrix\(1\.0, 0\.0, 0\.0, 1\.0, ([-\d.]+), ([-\d.]+)\)', sv)
            ox, oy = (float(m.group(1)), float(m.group(2))) if m else (0.0, 0.0)
            Image.open(ds[0] + '/1.png').save(png)
            json.dump([ox, oy], open(png[:-4] + '.json', 'w'))
            res[k] = png
        for fmt in ('png', 'svg'):
            subprocess.run(['cmd', '/c', 'rmdir', '/s', '/q', (tmp + fmt).replace('/', '\\')], capture_output=True)
    out = {}
    for k, png in res.items():
        ox, oy = json.load(open(png[:-4] + '.json'))
        out[k] = (Image.open(png).convert('RGBA'), ox, oy)
    return out


def cellules(data):
    out = []
    for i in range(0, len(data), 10):
        h = [HASH.index(ch) for ch in data[i:i + 10]]
        out.append(dict(active=bool(h[0] & 0x20), mov=(h[2] & 0x38) >> 3, level=h[1] & 15, grot=(h[1] & 0x30) >> 4,
                        ground=((h[0] & 0x18) << 6) + ((h[2] & 7) << 6) + h[3], gflip=bool(h[4] & 2), slope=(h[4] & 0x3C) >> 2,
                        o1=((h[0] & 4) << 11) + ((h[4] & 1) << 12) + (h[5] << 6) + h[6], o1rot=(h[7] & 0x30) >> 4,
                        o1flip=bool(h[7] & 8), o2flip=bool(h[7] & 4),
                        o2=((h[0] & 2) << 12) + ((h[7] & 1) << 12) + (h[8] << 6) + h[9]))
    return out


def poser(img, sym, x, y, flip=False, rot=0, dx=0, dy=0):
    im, ox, oy = sym
    if rot % 2:
        im = im.rotate(-90 * rot, expand=True); im = im.resize((max(1, int(im.width * 0.5185)), max(1, int(im.height * 1.9286))))
        ox, oy = im.width / 2, im.height / 2
    elif rot:
        im = im.rotate(-90 * rot, expand=True)
    if flip:
        im = ImageOps.mirror(im); ox = im.width - ox
    img.alpha_composite(im, (int(round(x - ox + dx)), int(round(y - oy + dy))))


def apercu(mid, data, w, h, sortie, num=False, marques=()):
    cs = cellules(data)
    besoins = set()
    for c in cs:
        if not c['active']: continue
        if c['ground']: besoins.add(('g', c['ground']))
        if c['o1']: besoins.add(('o', c['o1']))
        if c['o2']: besoins.add(('o', c['o2']))
    syms = rendre(besoins, libs())
    absents = sorted(k for k in besoins if k not in syms)
    MX, MY = 200, 300
    img = Image.new('RGBA', (int(53 * w) + 2 * MX, int(13.5 * (2 * h)) + 2 * MY), (30, 30, 30, 255))
    pos = []
    col, row, x0, last = -1, 0, 0, w - 1
    for n, c in enumerate(cs):
        if col == last:
            col = 0; row += 1
            if x0 == 0: x0 = 26.5; last -= 1
            else: x0 = 0; last += 1
        else:
            col += 1
        x = col * 53 + x0 + MX; y = row * 13.5 - 20 * (c['level'] - 7) + MY
        pos.append((x, y))
    for couche in ('ground', 'o1', 'o2'):
        for n, c in enumerate(cs):
            if not c['active'] or not c[couche]: continue
            k = ('g' if couche == 'ground' else 'o', c[couche])
            if k not in syms: continue
            x, y = pos[n]
            if couche == 'ground': poser(img, syms[k], x, y, c['gflip'], c['grot'])
            elif couche == 'o1': poser(img, syms[k], x, y, c['o1flip'], c['o1rot'] if c['slope'] == 1 else 0)
            else: poser(img, syms[k], x, y, c['o2flip'])
    d = ImageDraw.Draw(img)
    for n, c in enumerate(cs):
        x, y = pos[n]
        if num and c['active'] and c['mov'] > 0:
            d.text((x + 18, y + 8), str(n), fill=(255, 255, 0, 255), stroke_width=2, stroke_fill=(0, 0, 0, 255))
        if n in marques:
            d.ellipse((x + 16, y + 4, x + 36, y + 22), outline=(255, 0, 0, 255), width=3)
    img.crop((MX - 20, MY - 120, MX + int(53 * w) + 20, MY + int(27 * h) + 20)).save(sortie)
    return absents


if __name__ == '__main__':
    a = sys.argv[1:]
    mid = int(a[0]); num = '--num' in a
    sortie = a[a.index('--sortie') + 1] if '--sortie' in a else '%s/../apercu_%d.png' % (CACHE, mid)
    if '--lua' in a:
        _, _, cle, data = mapio.lire_lua(a[a.index('--lua') + 1]); w, h = 15, 17
        data = mapio.dechiffrer(data, cle) if all(ch in '0123456789abcdefABCDEF' for ch in data[:20]) else data
    else:
        dd = A.carte(mid); data, w, h = dd['mapData'], dd['width'], dd['height']
    ab = apercu(mid, data, w, h, sortie, num)
    print(sortie, 'absents :', ab[:20], len(ab))
