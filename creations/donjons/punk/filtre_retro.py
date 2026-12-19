# Filtre "Retro" : aplats (moins de texture), couleurs reduites, contour sombre net, puis demi-taille.
import sys, cv2, numpy as np
from PIL import Image
from scipy import ndimage as ndi
src, dst = sys.argv[1], sys.argv[2]
a = np.asarray(Image.open(src).convert('RGBA'))
rgb = a[..., :3].copy(); al = a[..., 3].astype(np.float32) / 255
inside = al > 0.5
rgb = cv2.inpaint(rgb, (~inside).astype(np.uint8) * 255, 3, cv2.INPAINT_TELEA)
# 1. lisse la texture (rouille, taches) en gardant les bords
for _ in range(6): rgb = cv2.bilateralFilter(rgb, 13, 80, 11)
rgb = cv2.pyrMeanShiftFiltering(rgb, 22, 55)
# 2. couleurs reduites (aplats)
lab = cv2.cvtColor(rgb, cv2.COLOR_RGB2LAB).reshape(-1, 3).astype(np.float32)
sel = inside.reshape(-1); K = 11
_, lbl, cen = cv2.kmeans(lab[sel], K, None, (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 25, 0.5), 3, cv2.KMEANS_PP_CENTERS)
L = np.full(sel.shape, -1, np.int32); L[sel] = lbl[:, 0]; L = L.reshape(inside.shape)
L = ndi.median_filter(L, size=11); L[~inside] = -1
cr = cv2.cvtColor(cen.reshape(1, K, 3).astype(np.uint8), cv2.COLOR_LAB2RGB)[0].astype(np.float32)
# un peu plus vif
hsv = cv2.cvtColor(cr.reshape(1, K, 3).astype(np.uint8), cv2.COLOR_RGB2HSV).astype(np.float32)
hsv[..., 1] = np.clip(hsv[..., 1] * 1.6, 0, 255); hsv[..., 2] = np.clip(hsv[..., 2] * 1.15 + 12, 0, 255); cr = cv2.cvtColor(hsv.astype(np.uint8), cv2.COLOR_HSV2RGB)[0].astype(np.float32)
col = np.zeros((*L.shape, 3), np.float32); col[inside] = cr[np.clip(L[inside], 0, K - 1)]
# 3. on garde les traits sombres d'origine (lignes de dessin)
lum0 = a[..., :3].astype(np.float32).mean(2)
trait = (lum0 < 40) & inside & (ndi.uniform_filter((lum0 < 40).astype(float), 7) < 0.45)
col[trait] = col[trait] * 0.25 + np.array([30, 22, 20]) * 0.75
# 4. contour exterieur net
ext = inside & ~ndi.binary_erosion(inside, iterations=5)
# traits interieurs entre zones de couleurs tres differentes
Lc = np.clip(L, 0, K - 1); lumc = cen[:, 0]
d = np.zeros(L.shape, bool)
for sh in ((0, 1), (1, 0)):
    B = np.roll(Lc, (-sh[0], -sh[1]), (0, 1)); d |= inside & (Lc != B) & (np.abs(lumc[Lc] - lumc[B]) > 35)
d = ndi.binary_dilation(d, iterations=1)
col[d] = col[d] * 0.3 + np.array([30, 22, 20]) * 0.7
col[ext] = [28, 20, 18]
out = np.dstack([col.clip(0, 255).astype(np.uint8), a[..., 3]])
im = Image.fromarray(out); im = im.resize((im.width // 2, im.height // 2), Image.LANCZOS)
im.save(dst)
