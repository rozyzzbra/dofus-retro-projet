"""Convertit des documents Abrak (json) en documents du client Retro (fr_<id>_<date>.swf).

Usage : python -I docs_abrak.py [--essai] id1 id2 ...
Modele : un document existant du client, dont on remplace le script de la frame 1 (ffdec).
Installe dans overlay-local et dist (data/docs). N'ecrase jamais un fichier existant.
"""
import glob, json, os, re, struct, subprocess, sys, tempfile, zlib

ABRAK = r'C:/extraction/abrak_brut/assets/docs/fr'
DIST = r'C:/RetroClient/dist/windows/resources/app/retroclient/data/docs'
OVER = r'C:/RetroClient/overlay-local/resources/app/retroclient/data/docs'
MODELE = DIST + '/fr_102_0604261732.swf'
JAVA = r'C:/DofusLocal/outils/jdk/bin/java.exe'
FFDEC = r'C:/DofusLocal/outils/ffdec/ffdec.jar'


def chaine(s):
    s = str(s).replace('\\', '\\\\').replace('"', '\\"').replace("'", "\\'")
    return '"' + s.replace('\r', '').replace('\n', '\\n') + '"'


def script(d):
    l = ['this.type = %s;' % chaine(d.get('type', 'parchment')),
         'this.title = %s;' % chaine(d.get('title', '')),
         'this.subtitle = %s;' % chaine(d.get('subtitle', '')),
         'this.author = %s;' % chaine(d.get('author', '')),
         'this.style = %d;' % int(d.get('style', 1)),
         'this.pages = new Array();']
    for i, p in enumerate(d.get('pages', [])):
        l.append('this.pages[%d] = %s;' % (i, chaine(p)))
    l.append('this.chapters = new Array();')
    for i, c in enumerate(d.get('chapters') or []):
        l.append('this.chapters[%d] = [%s,%d,%s,%s];' % (
            i, chaine(c[0]), int(c[1]), 'true' if c[2] else 'false', 'true' if c[3] else 'false'))
    return '\n'.join(l) + '\n'


IMG_ABRAK = r'C:/extraction/recup/assets/docs/img'


class Bits:
    def __init__(self):
        self.b = []

    def u(self, v, n):
        for i in range(n - 1, -1, -1):
            self.b.append((v >> i) & 1)

    def s(self, v, n):
        self.u(v & ((1 << n) - 1), n)

    def octets(self):
        b = self.b + [0] * (-len(self.b) % 8)
        return bytes(int(''.join(map(str, b[i:i + 8])), 2) for i in range(0, len(b), 8))


def nb(*vals):
    return max(max(abs(v).bit_length() + 1 for v in vals), 2)


def rect(x0, x1, y0, y1):
    b = Bits(); n = nb(x0, x1, y0, y1)
    b.u(n, 5)
    for v in (x0, x1, y0, y1):
        b.s(v, n)
    return b.octets()


def tag(code, data):
    if len(data) < 63:
        return struct.pack('<H', (code << 6) | len(data)) + data
    return struct.pack('<HI', (code << 6) | 63, len(data)) + data


def image_swf(png, out, echelle=0.5):
    """Bitmap haute definition affiche a echelle (Abrak = 2x Retro) dans un swf v8 transparent."""
    from PIL import Image
    im = Image.open(png).convert('RGBA')
    w, h = im.size
    px = bytearray()
    for r, g, b, a in im.getdata():
        px += bytes((a, r * a // 255, g * a // 255, b * a // 255))
    bits = struct.pack('<HBHH', 1, 5, w, h) + zlib.compress(bytes(px), 9)
    W, H = round(w * echelle * 20), round(h * echelle * 20)
    # matrice de remplissage : 1 px bitmap = echelle*20 twips
    m = Bits(); sc = round(echelle * 20 * 65536); n = nb(sc)
    m.u(1, 1); m.u(n, 5); m.s(sc, n); m.s(sc, n); m.u(0, 1); m.u(0, 5)
    shp = Bits()
    shp.u(1, 4); shp.u(0, 4)                       # 1 bit de remplissage, 0 de ligne
    shp.u(0, 1); shp.u(0, 1); shp.u(0, 1); shp.u(0, 1); shp.u(1, 1); shp.u(1, 1)
    shp.u(2, 5); shp.s(0, 2); shp.s(0, 2)           # moveTo 0,0
    shp.u(1, 1)                                    # fillStyle0 = 1
    for dx, dy in ((W, 0), (0, H), (-W, 0), (0, -H)):
        n = nb(dx, dy)
        shp.u(1, 1); shp.u(1, 1); shp.u(n - 2, 4); shp.u(0, 1)
        if dx:
            shp.u(0, 1); shp.s(dx, n)
        else:
            shp.u(1, 1); shp.s(dy, n)
    shp.u(0, 6)
    shape = struct.pack('<H', 2) + rect(0, W, 0, H) + bytes([1, 0x41]) + struct.pack('<H', 1) \
        + m.octets() + bytes([0]) + shp.octets()
    corps = rect(0, W, 0, H) + struct.pack('<HH', 12 << 8, 1) \
        + tag(36, bits) + tag(32, shape) + tag(26, bytes([0x02]) + struct.pack('<HH', 1, 2)) \
        + tag(1, b'') + tag(0, b'')
    with open(out, 'wb') as f:
        f.write(b'FWS' + bytes([8]) + struct.pack('<I', 8 + len(corps)) + corps)


def images(ids_docs, essai):
    """Installe les images ##swf,N## utilisees par ces documents et absentes du client."""
    vus = set()
    for i in ids_docs:
        for src in glob.glob('%s/%s_*.json' % (ABRAK, i)):
            vus |= set(re.findall(r'##swf,(\d+)##', open(src, encoding='utf-8').read()))
    for n in sorted(vus, key=int):
        nom = '%s.swf' % n
        if os.path.exists(os.path.join(DIST, 'swf', nom)):
            continue
        png = '%s/swf_%s.png' % (IMG_ABRAK, n)
        if not os.path.exists(png):
            print('image', n, ': pas de png Abrak'); continue
        if essai:
            print('image', nom, ': a creer'); continue
        tmp = os.path.join(tempfile.gettempdir(), 'docimg_' + nom)
        image_swf(png, tmp)
        for dst in (DIST, OVER):
            os.makedirs(os.path.join(dst, 'swf'), exist_ok=True)
            with open(tmp, 'rb') as a, open(os.path.join(dst, 'swf', nom), 'wb') as b:
                b.write(a.read())
        print('image', nom, ': installee')


def main():
    args = sys.argv[1:]
    essai = '--essai' in args
    ids = [a for a in args if a != '--essai']
    tmp = tempfile.mkdtemp(prefix='docs_abrak_')
    erreurs = 0
    for i in ids:
        src = sorted(glob.glob('%s/%s_*.json' % (ABRAK, i)))
        if not src:
            print(i, ': pas de json Abrak'); erreurs += 1; continue
        src = src[-1]
        base = os.path.basename(src)[:-5]  # <id>_<date>
        nom = 'fr_%s.swf' % base
        if os.path.exists(os.path.join(DIST, nom)):
            print(nom, ': deja present, ignore'); continue
        d = json.load(open(src, encoding='utf-8'))
        if essai:
            print(nom, ':', d.get('title'), '-', len(d.get('pages', [])), 'page(s)'); continue
        asf = os.path.join(tmp, base + '.as')
        with open(asf, 'w', encoding='utf-8') as f:
            f.write(script(d))
        out = os.path.join(tmp, nom)
        r = subprocess.run([JAVA, '-jar', FFDEC, '-replace', MODELE, out, '\\frame_1\\DoAction', asf],
                           capture_output=True, text=True)
        if r.returncode != 0 or not os.path.exists(out):
            print(nom, ': ECHEC ffdec', (r.stdout + r.stderr)[-300:]); erreurs += 1; continue
        os.makedirs(OVER, exist_ok=True)
        for dst in (DIST, OVER):
            with open(out, 'rb') as a, open(os.path.join(dst, nom), 'wb') as b:
                b.write(a.read())
        print(nom, ': installe -', d.get('title'))
    images(ids, essai)
    sys.exit(1 if erreurs else 0)


if __name__ == '__main__':
    main()
