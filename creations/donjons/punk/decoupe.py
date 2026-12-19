# Decoupe les personnages de source.webp (fond blanc) en PNG transparents.
import sys, os
import numpy as np
from collections import deque
from PIL import Image, ImageFilter
ici = os.path.dirname(os.path.abspath(__file__))
im = Image.open(os.path.join(ici, 'source.webp')).convert('RGB')
a = np.asarray(im).astype(int)
H, W, _ = a.shape
# fond = pixels quasi blancs relies au bord
blanc = (a.min(axis=2) > 232) & ((a.max(axis=2) - a.min(axis=2)) < 22)
fond = np.zeros((H, W), bool)
q = deque()
for x in range(W):
    for y in (0, H - 1):
        if blanc[y, x] and not fond[y, x]: fond[y, x] = True; q.append((y, x))
for y in range(H):
    for x in (0, W - 1):
        if blanc[y, x] and not fond[y, x]: fond[y, x] = True; q.append((y, x))
while q:
    y, x = q.popleft()
    for dy, dx in ((1,0),(-1,0),(0,1),(0,-1)):
        ny, nx = y + dy, x + dx
        if 0 <= ny < H and 0 <= nx < W and blanc[ny, nx] and not fond[ny, nx]:
            fond[ny, nx] = True; q.append((ny, nx))
alpha = Image.fromarray(np.where(fond, 0, 255).astype(np.uint8))
alpha = alpha.filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(0.8))
rgba = im.copy(); rgba.putalpha(alpha)
al = np.asarray(alpha) > 40
# composantes connexes (8-voisins) sur le masque
lab = np.zeros((H, W), np.int32); n = 0; tailles = {}
for y0 in range(0, H, 2):
    for x0 in range(0, W, 2):
        if al[y0, x0] and not lab[y0, x0]:
            n += 1; lab[y0, x0] = n; q = deque([(y0, x0)]); t = 0
            while q:
                y, x = q.popleft(); t += 1
                for dy in (-1, 0, 1):
                    for dx in (-1, 0, 1):
                        ny, nx = y + dy, x + dx
                        if 0 <= ny < H and 0 <= nx < W and al[ny, nx] and not lab[ny, nx]:
                            lab[ny, nx] = n; q.append((ny, nx))
            tailles[n] = t
gros = sorted(tailles, key=lambda k: -tailles[k])[:4]
print('composantes', len(tailles), [tailles[k] for k in gros])
# petits morceaux -> rattaches a la plus proche grande composante (par centre)
centres = {k: np.argwhere(lab == k).mean(axis=0) for k in gros}
garde = np.zeros((H, W), np.int32)
for k in tailles:
    m = lab == k
    if k in gros: cible = k
    else:
        c = np.argwhere(m).mean(axis=0)
        cible = min(gros, key=lambda g: np.hypot(*(centres[g] - c)))
        if tailles[k] < 30: continue
    garde[m] = cible
ordre = sorted(gros, key=lambda k: centres[k][1])
arr = np.asarray(rgba).copy()
for i, k in enumerate(ordre, 1):
    m = garde == k
    m = np.asarray(Image.fromarray((m * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(5))) > 0
    a2 = arr.copy(); a2[..., 3] = np.where(m, a2[..., 3], 0)
    c = Image.fromarray(a2); c = c.crop(c.getbbox())
    c.save(os.path.join(ici, f'perso{i}.png')); print(i, c.size)

# trous de fond blanc enfermes (entre bras et arme, sous la crete...) -> transparents
for i in range(1, len(ordre) + 1):
    fn = os.path.join(ici, f'perso{i}.png'); im = Image.open(fn); a = np.asarray(im).copy(); h, w, _ = a.shape
    wb = (a[..., :3].min(axis=2) >= 244) & (a[..., 3] > 0)
    vu = np.zeros((h, w), bool); trou = np.zeros((h, w), bool)
    for y in range(h):
        for x in range(w):
            if wb[y, x] and not vu[y, x]:
                q = deque([(y, x)]); vu[y, x] = True; pts = []
                while q:
                    cy, cx = q.popleft(); pts.append((cy, cx))
                    for dy, dx in ((1,0),(-1,0),(0,1),(0,-1)):
                        ny, nx = cy + dy, cx + dx
                        if 0 <= ny < h and 0 <= nx < w and wb[ny, nx] and not vu[ny, nx]: vu[ny, nx] = True; q.append((ny, nx))
                if len(pts) >= 250:
                    for p in pts: trou[p] = True
    if trou.any():
        m = Image.fromarray((trou * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(5)).filter(ImageFilter.GaussianBlur(0.8))
        a[..., 3] = (a[..., 3] * (1 - np.asarray(m) / 255.0)).astype(np.uint8)
        Image.fromarray(a).save(fn); print('trous retires', i, int(trou.sum()))
