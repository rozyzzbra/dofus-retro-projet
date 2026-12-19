import cv2, numpy as np
from scipy import ndimage as ndi
from PIL import Image
im = cv2.imread('C:/DofusLocal/creations/donjons/punk/esko/source2.webp')
x0,y0,x1,y1 = 115,325,272,712
c = im[y0:y1, x0:x1].copy()
hsv = cv2.cvtColor(c, cv2.COLOR_BGR2HSV)
sat = hsv[...,1].astype(int); val = hsv[...,2].astype(int)
m = np.full(c.shape[:2], cv2.GC_PR_BGD, np.uint8)
m[sat > 90] = cv2.GC_PR_FGD
m[(sat > 130)] = cv2.GC_FGD
m[(sat < 35) & (val > 120)] = cv2.GC_BGD
m[:, :3] = cv2.GC_BGD; m[:, -3:] = cv2.GC_BGD; m[:3, :] = cv2.GC_BGD
bg = np.zeros((1,65)); fg = np.zeros((1,65))
cv2.grabCut(c, m, None, bg, fg, 8, cv2.GC_INIT_WITH_MASK)
fgm = (m == cv2.GC_FGD) | (m == cv2.GC_PR_FGD)
fgm = ndi.binary_opening(fgm, iterations=1)
lab, n = ndi.label(fgm); sz = ndi.sum(fgm, lab, range(1, n+1))
fgm = lab == (np.argmax(sz) + 1)
fgm = ndi.binary_fill_holes(fgm)
ys, xs = np.where(fgm); print('bbox', xs.min(), xs.max(), ys.min(), ys.max())
rgba = np.dstack([c[..., ::-1], (fgm*255).astype(np.uint8)])
Image.fromarray(rgba).save('C:/DofusLocal/creations/donjons/punk/esko/detoure2.png')
a = Image.fromarray(rgba); p = Image.new('RGBA', a.size, (255,0,255,255)); p.alpha_composite(a)
p.resize((a.width*3, a.height*3), Image.NEAREST).convert('RGB').save('C:/DofusLocal/creations/donjons/punk/esko/apercu2.png')
