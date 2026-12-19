# Lecture seule de Dofus 3 : morceau "Frigost" de la carte du monde (worldmap 1, echelle 1) -> frigost_d3.png
import sys, re, warnings, json
warnings.filterwarnings('ignore'); sys.path.append('C:/DofusLocal/outils/d3/pylib')
import UnityPy
from PIL import Image
UnityPy.config.FALLBACK_UNITY_VERSION = '2022.3.10f1'
W = 'C:/Users/utilisateur/AppData/Local/Ankama/Games/dofus/Dofus_Data/StreamingAssets/Content/Picto/Worldmaps/'
cat = open(W + 'catalog_1.0.bin', 'rb').read()
import struct
def _str(o):
    if not (4 <= o < len(cat) - 4): return None
    n = struct.unpack_from('<I', cat, o - 4)[0]
    if 0 < n < 200 and o + n <= len(cat):
        t = cat[o:o + n]
        if all(32 <= c < 127 for c in t): return t.decode()
chemin = {}
for m in re.finditer(rb'[0-9a-f]{32}', cat):
    G = m.start()
    if struct.unpack_from('<I', cat, G - 4)[0] != 32: continue
    for r in [x.start() for x in re.finditer(re.escape(struct.pack('<I', G)), cat)]:
        arr = struct.unpack_from('<I', cat, r - 4)[0] & 0x3FFFFFFF
        if 4 <= arr < len(cat) - 4:
            p = _str(struct.unpack_from('<I', cat, arr)[0] & 0x3FFFFFFF)
            if p and p.endswith('.jpg'): chemin[m.group().decode()] = p[:-4]; break
print('chemins', len(chemin))
env = UnityPy.load(W + 'worldmap_assets_.bundle')
wm = json.load(open('C:/DofusLocal/outils/d3/cache/worldmaps.json', encoding='utf-8'))['1']
X0, X1, Y0, Y1 = -90, -45, -90, -15          # zone de Frigost (coordonnees de carte, alignees sur les tuiles Retro de 15x15)
px = lambda x: wm['origineX'] + x * wm['mapWidth']; py = lambda y: wm['origineY'] + y * wm['mapHeight']
cols = -(-wm['totalWidth'] // 1024)
from collections import defaultdict
import numpy as np
cand = defaultdict(list)
for k, o in env.container.items():
    p = chemin.get(k)
    if p and o.type.name == 'Texture2D': cand[p].append(o)
# carte entiere a l'echelle 0.2 (4 tuiles, sans ambiguite) : sert de reference pour choisir les tuiles a l'echelle 1
ref = Image.new('RGB', (int(wm['totalWidth'] * .2), int(wm['totalHeight'] * .2)))
for n in range(1, 5):
    t = cand['0.2/%d' % n][0].read().image.convert('RGB'); ref.paste(t, (((n - 1) % 2) * 1024, ((n - 1) // 2) * 1024))
L, T, R, B = int(px(X0)), int(py(Y0)), int(px(X1)), int(py(Y1))
img = ref.resize((wm['totalWidth'], wm['totalHeight']), Image.BICUBIC).crop((L, T, R, B))   # fond flou si une tuile manque
choisies = 0
for n in range(1, cols * cols + 1):
    c, r = (n - 1) % cols, (n - 1) // cols
    x, y = c * 1024, r * 1024
    if x > R or y > B or x + 1024 < L or y + 1024 < T: continue
    meilleur = None
    for o in cand.get('1/%d' % n, []):
        t = o.read().image.convert('RGB')
        petit = np.asarray(t.resize((max(1, t.width // 5), max(1, t.height // 5)))).astype(float)
        zone = np.asarray(ref.crop((x // 5, y // 5, x // 5 + petit.shape[1], y // 5 + petit.shape[0]))).astype(float)
        e = ((petit - zone) ** 2).mean()
        if meilleur is None or e < meilleur[0]: meilleur = (e, t)
    if meilleur and meilleur[0] < 900:
        img.paste(meilleur[1], (x - L, y - T)); choisies += 1
img.save('frigost_d3.png'); print('tuiles choisies', choisies, img.size, (L, T, R, B))
