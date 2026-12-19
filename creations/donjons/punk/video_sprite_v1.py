# Detoure les images d'une video Canva (fond clair uni) -> PNG transparents alignes sur les pieds.
# python video_sprite.py <dossier_images> <sortie>
import sys, os, glob
import numpy as np, cv2
from PIL import Image, ImageFilter
src, dst = sys.argv[1], sys.argv[2]; os.makedirs(dst, exist_ok=True)
fichiers = sorted(glob.glob(os.path.join(src, '*.png'))); infos = []
for f in fichiers:
    a = cv2.cvtColor(cv2.imread(f), cv2.COLOR_BGR2RGB).astype(np.int16)
    mn, mx = a.min(axis=2), a.max(axis=2)
    clair = ((mn > 200) & ((mx - mn) < 20))
    # ombre grise sous les pieds : gris neutre assez clair, dans le bas de l'image
    H0 = a.shape[0]; bas = np.zeros_like(clair); bas[int(H0 * 0.72):] = True
    clair = (clair | (bas & (mn > 140) & ((mx - mn) < 14))).astype(np.uint8)
    n, lab = cv2.connectedComponents(clair, connectivity=4)
    bords = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
    fond = np.isin(lab, list(bords)) & (clair > 0)
    # garde la plus grosse composante "personnage" (+ eclairs proches)
    perso = (~fond).astype(np.uint8)
    n2, lab2, st, _ = cv2.connectedComponentsWithStats(perso, connectivity=8)
    if n2 > 1:
        garde = [i for i in range(1, n2) if st[i, cv2.CC_STAT_AREA] > 400]
        perso = np.isin(lab2, garde).astype(np.uint8)
    alpha = Image.fromarray(perso * 255).filter(ImageFilter.MinFilter(3)).filter(ImageFilter.GaussianBlur(0.7))
    im = Image.fromarray(a.astype(np.uint8)); im.putalpha(alpha)
    al = np.asarray(alpha) > 60; ys, xs = np.nonzero(al)
    if len(ys) == 0: infos.append(None); continue
    bas = ys.max(); pied = xs[ys > bas - 25]
    infos.append((im, int(np.median(pied)), int(bas), (xs.min(), ys.min(), xs.max(), ys.max())))
for f, inf in zip(fichiers, infos):
    if inf: inf[0].save(os.path.join(dst, os.path.basename(f)))
with open(os.path.join(dst, 'pieds.txt'), 'w') as o:
    for f, inf in zip(fichiers, infos):
        if inf: o.write('%s %d %d %d %d %d %d\n' % ((os.path.basename(f), inf[1], inf[2]) + tuple(int(v) for v in inf[3])))
print(len([i for i in infos if i]))
