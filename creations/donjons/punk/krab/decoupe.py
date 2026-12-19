import cv2, numpy as np
from scipy import ndimage as ndi
from PIL import Image
im = np.asarray(Image.open('C:/DofusLocal/creations/donjons/punk/krab/source.webp').convert('RGB')).astype(int)
hsv = cv2.cvtColor(im.astype(np.uint8), cv2.COLOR_RGB2HSV)
lum = im.mean(2); sat = hsv[..., 1]
clair = (lum > 150) & (sat < 40)                  # fond blanc + ombre grise
lab, n = ndi.label(clair)
bords = set(np.unique(np.r_[lab[0], lab[-1], lab[:, 0], lab[:, -1]])) - {0}
fond = np.isin(lab, list(bords))
# l'ombre ellipse : grise uniforme, connectee au fond via le blanc ? sinon on l'ajoute
ombre = (lum > 170) & (lum < 215) & (sat < 25)
lo, no = ndi.label(ombre); sz = ndi.sum(ombre, lo, range(1, no + 1))
for i in np.where(sz > 20000)[0]: fond |= lo == i + 1
perso = ~fond
lab2, n2 = ndi.label(perso); s2 = ndi.sum(perso, lab2, range(1, n2 + 1))
perso = lab2 == np.argmax(s2) + 1
perso = ndi.binary_fill_holes(perso)
# trous legitimes (entre crochet et bras) : zones claires enfermees et assez grandes
pur = (lum > 246) & (sat < 12)
lc, nc = ndi.label(pur & perso)
for i, s in enumerate(ndi.sum(pur & perso, lc, range(1, nc + 1))):
    if s > 200: print('trou', s); perso[ndi.binary_dilation(lc == i + 1, iterations=1)] = False
gr = (lum > 150) & (lum < 232) & (sat < 14) & perso
lg, ng = ndi.label(gr)
for i, sz2 in enumerate(ndi.sum(gr, lg, range(1, ng + 1))):
    if sz2 > 1500: print('ombre', sz2); perso[ndi.binary_dilation(lg == i + 1, iterations=1)] = False
a = cv2.GaussianBlur(perso.astype(np.float32), (0, 0), 0.8)
ys, xs = np.where(perso); print('bbox', xs.min(), xs.max(), ys.min(), ys.max())
x0, x1, y0, y1 = xs.min() - 4, xs.max() + 5, ys.min() - 4, ys.max() + 5
rgba = np.dstack([im.astype(np.uint8), (a * 255).astype(np.uint8)])[y0:y1, x0:x1]
out = Image.fromarray(rgba); print(out.size)
out.save('C:/DofusLocal/creations/donjons/punk/krab/detoure.png')
p = Image.new('RGBA', out.size, (255, 0, 255, 255)); p.alpha_composite(out); p.convert('RGB').save('C:/DofusLocal/creations/donjons/punk/krab/apercu_decoupe.png')
