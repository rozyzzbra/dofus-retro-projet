# COPIE de merkator\visuels\rendu_d3.py, sens de rotation corrige (Dofus 3 = sens horaire, PIL = antihoraire).
# Rendu d'une carte Dofus 3 (decor complet) en image, lecture seule du jeu.
# Copie de creations\donjons\frigost\visuels_d3\rendu_d3.py + calques de lumiere (displayBehaviour 1) en mode ADDITIF a 30 %
# (sinon ils cachent le sol, ex. salles 1-4 de l'Aquadome). Cache de sprites partage avec Frigost (lecture/ajout).
#   python -I rendu_d3.py <id_d3> <sortie.png> [--cases] [--sans-teinte]
import sys, os, json, warnings
warnings.filterwarnings('ignore')
sys.path.insert(0, 'C:/DofusLocal/outils/cartes'); sys.path.append('C:/DofusLocal/outils/d3/pylib')
import d3_carte as D
import UnityPy
from PIL import Image, ImageDraw, ImageChops
UnityPy.config.FALLBACK_UNITY_VERSION = '2022.3.10f1'
TEX = 'C:/Users/utilisateur/AppData/Local/Ankama/Games/dofus/Dofus_Data/StreamingAssets/Content/Map/Textures/1x/'
CACHE = 'C:/DofusLocal/creations/donjons/merkator/visuels/cache'; os.makedirs(CACHE, exist_ok=True)
_bundles = {}
LUMIERE = 30          # % d'intensite des calques de lumiere additifs (essai visuels\essai_lumieres.png : 30 = proche du jeu)

def sprite(gfx):
    p = os.path.join(CACHE, '%d.png' % gfx); pj = p + '.json'
    if os.path.exists(p): return Image.open(p).convert('RGBA'), json.load(open(pj))
    b = TEX + 'mapgfx_1x_%d_assets_all.bundle' % (gfx // 100 * 100)
    if not os.path.exists(b): return None, None
    if b not in _bundles:
        env = UnityPy.load(b); _bundles[b] = {}
        for o in env.objects:
            if o.type.name == 'Sprite':
                d = o.read(); _bundles[b][d.m_Name] = d
    s = _bundles[b].get(str(gfx))
    if s is None: return None, None
    im = s.image.convert('RGBA')
    info = dict(px=s.m_Pivot.x, py=s.m_Pivot.y, ppu=s.m_PixelsToUnits, w=im.width, h=im.height)
    im.save(p); json.dump(info, open(pj, 'w'))
    return im, info

def couches(t):
    R = {r['rid']: r for r in t['references']['RefIds']}
    out = []
    for nom in ('backgroundMapElements', 'middlegroundMapElements', 'foregroundMapElements'):
        for grp in t[nom]:
            for e in grp['mapElements']:
                r = R.get(e['rid'])
                if r and r['type']['class'].startswith('Client') and 'data' in r and 'gfxId' in r['data']:
                    out.append((nom, r['data']))
    return out

def rendre(t, teinte=True, W=2400, H=1600):
    img = Image.new('RGBA', (W, H), (0, 0, 0, 255))
    manque = 0
    for nom, d in couches(t):
        im, inf = sprite(d['gfxId'])
        if im is None: manque += 1; continue
        if inf['w'] >= 2000 and (d['color']['value'] >> 24) < 255: continue
        sx, sy = d['scale']['x'], d['scale']['y']
        if sx < 0: im = im.transpose(Image.FLIP_LEFT_RIGHT)
        if sy < 0: im = im.transpose(Image.FLIP_TOP_BOTTOM)
        w, h = int(round(im.width * abs(sx))), int(round(im.height * abs(sy)))
        if (w, h) != im.size and w > 0 and h > 0: im = im.resize((w, h), Image.LANCZOS)
        if d.get('rotation'): im = im.rotate(-d['rotation'], expand=True, resample=Image.BICUBIC)
        if teinte:
            c = d['color']['value']; a, r, g, b = c >> 24 & 255, c >> 16 & 255, c >> 8 & 255, c & 255
            if a < 255:
                al = im.split()[3].point(lambda v: v * a // 255); im.putalpha(al)
            if (r, g, b) != (255, 255, 255):
                # couleur Dofus 2 : 0x7f = neutre (multiplicateur 1), comme les transformations de couleur Flash
                k = [v / 127.0 for v in (r, g, b)]
                ch = im.split()
                im = Image.merge('RGBA', [ch[i].point(lambda v, f=k[i]: min(255, int(v * f))) for i in range(3)] + [ch[3]])
        px = inf['px'] if sx >= 0 else 1 - inf['px']
        py = inf['py'] if sy >= 0 else 1 - inf['py']
        x = W / 2 + d['position']['x'] - px * im.width
        y = H / 2 - d['position']['y'] - (1 - py) * im.height
        if d.get('displayBehaviour') == 1:      # lumiere : addition (couleur x alpha)
            calque = Image.new('RGBA', (W, H), (0, 0, 0, 0)); calque.paste(im, (int(round(x)), int(round(y))), im)
            a = calque.split()[3].point(lambda v: v * LUMIERE // 100); rgb = Image.composite(calque.convert('RGB'), Image.new('RGB', (W, H)), a)
            img = Image.merge('RGBA', (*ImageChops.add(img.convert('RGB'), rgb).split(), img.split()[3]))
            continue
        img.alpha_composite(im, (int(round(x)), int(round(y)))) if x >= 0 and y >= 0 else img.paste(im, (int(round(x)), int(round(y))), im)
    return img, manque

# ---------- image au format Retro : case Retro (I,J) centree en (I*26.5, J*13.5)
DX, DY = 623, 504.5        # coin haut-gauche de la grille Dofus 3 ; 440 chez Merkator : grille 3 rangees trop basse (cale sur les braseros de 57938689)
RW, RH = 742, 460
def vers_retro(img, off, W=2400, H=1600):
    """deforme l'image monde Dofus 3 vers le repere Retro (decalage de lignes off choisi par d3_carte.convertir)"""
    sx, sy = 26.5 / 43, 13.5 / 21.5
    gx0, gy0 = W / 2 - DX, H / 2 - DY          # origine de la grille D3 dans l'image monde
    # X = (gx - 43) * sx  -> gx = X / sx + 43 ; Y = (gy - 21.5 - off*21.5) * sy -> gy = Y / sy + 21.5 + off*21.5
    box = (gx0 + 43, gy0 + 21.5 + off * 21.5, gx0 + 43 + RW / sx, gy0 + 21.5 + off * 21.5 + RH / sy)
    return img.crop(tuple(int(round(v)) for v in box)).resize((RW, RH), Image.LANCZOS)

if __name__ == '__main__':
    d3id = int(sys.argv[1]); out = sys.argv[2]
    t = D.charger_d3(d3id)
    img, manque = rendre(t, teinte='--sans-teinte' not in sys.argv)
    DX = float(os.environ.get('DX', 623)); DY = float(os.environ.get("DY", 504.5))
    if '--cases' in sys.argv and '--retro' not in sys.argv:
        dr = ImageDraw.Draw(img)
        for c in t['cellsData']:
            n = c['cellNumber']; r, col = divmod(n, 14)
            cx = img.width / 2 + col * 86 + (r % 2) * 43 + 43 - DX; cy = img.height / 2 + r * 21.5 + 21.5 - DY
            if c.get('mov'): dr.polygon([(cx - 43, cy), (cx, cy - 21.5), (cx + 43, cy), (cx, cy + 21.5)], outline=(255, 0, 0, 255))
    if '--retro' in sys.argv:
        conv = D.convertir(0, t, theme='tactique'); img = vers_retro(img, conv['off']).convert('RGB')
        if '--cases' in sys.argv:
            dr = ImageDraw.Draw(img)
            for k in conv['walk']:
                X, Y = D.P[k][0] * 26.5, D.P[k][1] * 13.5
                dr.polygon([(X - 26.5, Y), (X, Y - 13.5), (X + 26.5, Y), (X, Y + 13.5)], outline=(255, 0, 0))
    img.save(out); print('elements manquants', manque, img.size)

