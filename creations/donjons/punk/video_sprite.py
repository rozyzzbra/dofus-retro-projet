# Detoure les images d'une video Canva (fond clair uni) -> PNG transparents + pieds.txt
# python video_sprite.py <dossier_images> <sortie>
# v2 : trous de fond enfermes retires, effets detaches (eclair, fiole, poussiere) rendus semi-transparents.
import sys, os, glob
import numpy as np, cv2
from PIL import Image, ImageFilter
src, dst = sys.argv[1], sys.argv[2]; os.makedirs(dst, exist_ok=True)
fichiers = sorted(glob.glob(os.path.join(src, '*.png'))); infos = []
for f in fichiers:
    a = cv2.cvtColor(cv2.imread(f), cv2.COLOR_BGR2RGB).astype(np.int16)
    mn, mx = a.min(axis=2), a.max(axis=2)
    clair = ((mn > 200) & ((mx - mn) < 20))
    H0 = a.shape[0]; bas = np.zeros_like(clair); bas[int(H0 * 0.72):] = True
    clair = (clair | (bas & (mn > 140) & ((mx - mn) < 14))).astype(np.uint8)
    n, lab, stc, _ = cv2.connectedComponentsWithStats(clair, connectivity=4)
    bords = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
    fond = np.isin(lab, list(bords)) & (clair > 0)
    # couleur du fond, puis trous enfermes de la meme couleur, unie
    bg = np.median(a[fond], axis=0) if fond.any() else np.array([245, 245, 245])
    trous = []
    for i in range(1, n):
        if i in bords or stc[i, cv2.CC_STAT_AREA] < 120: continue
        px = a[lab == i]
        d = np.abs(px - bg).max(axis=1)
        if (d < 10).mean() >= 0.5 and np.abs(px.mean(axis=0) - bg).max() < 13: trous.append(i)
    if trous: fond |= np.isin(lab, trous)
    perso = (~fond).astype(np.uint8)
    n2, lab2, st, _ = cv2.connectedComponentsWithStats(perso, connectivity=8)
    effets = np.zeros(perso.shape, bool)
    if n2 > 1:
        garde = [i for i in range(1, n2) if st[i, cv2.CC_STAT_AREA] > 400]
        corps = max(garde, key=lambda i: st[i, cv2.CC_STAT_AREA]) if garde else None
        perso = np.isin(lab2, garde).astype(np.uint8)
        effets = np.isin(lab2, [i for i in garde if i != corps])
    alpha = np.asarray(Image.fromarray(perso * 255).filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(0.7))).astype(np.float32) / 255
    rgb = a.astype(np.float32)
    if effets.any():
        # "couleur vers alpha" contre le fond : la lueur blanche devient transparente
        eff = cv2.dilate(effets.astype(np.uint8), np.ones((5, 5), np.uint8)) > 0
        B = np.maximum(bg.astype(np.float32), 1)
        k = np.clip((B - rgb) / B, 0, 1).max(axis=2)
        k = np.clip(k * 2.5, 0, 1)  # garde un coeur bien visible
        fg = B - (B - rgb) / np.maximum(k, 1e-3)[..., None]
        rgb = np.where(eff[..., None], np.clip(fg, 0, 255), rgb)
        alpha = np.where(eff, alpha * k, alpha)
    im = Image.fromarray(np.dstack([rgb, alpha * 255]).astype(np.uint8), 'RGBA')
    al = alpha > 0.25; al &= ~effets; ys, xs = np.nonzero(al)
    if len(ys) == 0: infos.append(None); continue
    b0 = ys.max(); pied = xs[ys > b0 - 25]
    infos.append((im, int(np.median(pied)), int(b0), (xs.min(), ys.min(), xs.max(), ys.max())))
for f, inf in zip(fichiers, infos):
    if inf: inf[0].save(os.path.join(dst, os.path.basename(f)))
with open(os.path.join(dst, 'pieds.txt'), 'w') as o:
    for f, inf in zip(fichiers, infos):
        if inf: o.write('%s %d %d %d %d %d %d\n' % ((os.path.basename(f), inf[1], inf[2]) + tuple(int(v) for v in inf[3])))
print(len([i for i in infos if i]))
