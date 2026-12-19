# Aspect "Dofus Retro" : aplats de couleur, bords lisses, traits sombres (exterieur epais, interieur fin).
import cv2, numpy as np
from PIL import Image
from scipy import ndimage as ndi
a = np.asarray(Image.open('C:/DofusLocal/creations/donjons/punk/esko/detoure2.png').convert('RGBA')).astype(np.float32)
H, W = a.shape[:2]; F = 4; S = (W*F, H*F)
al = a[..., 3] / 255
rgb = cv2.inpaint(a[..., :3].astype(np.uint8), ((al < 0.5)*255).astype(np.uint8), 5, cv2.INPAINT_TELEA)
big = cv2.resize(rgb, S, interpolation=cv2.INTER_CUBIC)
big = cv2.GaussianBlur(big, (0,0), 2.2)
big = cv2.pyrMeanShiftFiltering(big, 6, 16)
ba = cv2.GaussianBlur(cv2.resize(al, S, interpolation=cv2.INTER_LINEAR), (0,0), 5)
inside = ba > 0.5
# aplats : k-means en Lab
lab = cv2.cvtColor(big, cv2.COLOR_RGB2LAB).reshape(-1, 3).astype(np.float32)
sel = inside.reshape(-1)
K = 22
_, lbl, cen = cv2.kmeans(lab[sel], K, None, (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 30, 0.5), 4, cv2.KMEANS_PP_CENTERS)
L = np.full(sel.shape, -1, np.int32); L[sel] = lbl[:, 0]; L = L.reshape(inside.shape)
# lissage des frontieres : vote majoritaire flou par couleur
votes = np.stack([cv2.GaussianBlur((L == k).astype(np.float32), (0,0), 2.0) for k in range(K)])
L = np.argmax(votes, 0); L[~inside] = -1
# petites zones -> fusion
for k in range(K):
    lb, n = ndi.label(L == k)
    if n == 0: continue
    sz = ndi.sum(np.ones_like(lb), lb, range(1, n+1))
    for i in np.where(sz < 70)[0]:
        m = lb == i + 1; ring = ndi.binary_dilation(m, iterations=2) & ~m & inside
        if ring.any(): L[m] = np.bincount(L[ring][L[ring] >= 0]).argmax()
cenrgb = cv2.cvtColor(cen.reshape(1, K, 3).astype(np.uint8), cv2.COLOR_LAB2RGB)[0].astype(np.float32)
col = np.zeros((*L.shape, 3), np.float32); col[inside] = cenrgb[L[inside]]
# ombre douce (cel) : plus sombre vers le bas/gauche, reflet en haut
yy = np.linspace(0, 1, L.shape[0])[:, None]; col *= (1.06 - 0.12 * yy)[..., None]
# traits interieurs : frontiere entre couleurs bien differentes
lum = cen[:, 0]
d = np.zeros(L.shape, bool)
for dy, dx in ((0,1),(1,0)):
    A = L; B = np.roll(L, (-dy, -dx), (0, 1))
    ok = (A >= 0) & (B >= 0) & (A != B)
    diff = np.zeros(L.shape); diff[ok] = np.abs(lum[A[ok]] - lum[B[ok]]) + 0.4*np.linalg.norm(cen[A[ok]][:,1:] - cen[B[ok]][:,1:], axis=1)
    d |= diff > 48
d = cv2.GaussianBlur(d.astype(np.float32), (0,0), 1.1) * 1.6
INK = np.array([38, 26, 22], np.float32)
col = col * (1 - d.clip(0, .85)[..., None]) + INK * d.clip(0, .85)[..., None]
# contour exterieur epais
alpha = np.clip((ba - 0.5) * 10 + 0.5, 0, 1)
inner = np.clip((ba - 0.66) * 10 + 0.5, 0, 1)
ol = (alpha - inner).clip(0, 1)[..., None]
col = col * (1 - ol) + INK * ol
out = Image.fromarray(np.dstack([col.clip(0,255).astype(np.uint8), (alpha*255).astype(np.uint8)]))
out.resize((W, H), Image.LANCZOS).save('C:/DofusLocal/creations/donjons/punk/esko2.png')
p = Image.new('RGBA', (W*4, H*3), (196,170,120,255))
p.alpha_composite(out.resize((W*3, H*3), Image.LANCZOS), (W, 0))
p.alpha_composite(out.resize((W, H), Image.LANCZOS), (0, H*2))
p.convert('RGB').save('C:/DofusLocal/creations/donjons/punk/esko/apercu_retro.png')
