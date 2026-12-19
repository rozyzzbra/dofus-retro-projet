import cv2, numpy as np
from PIL import Image
a = np.asarray(Image.open('C:/DofusLocal/creations/donjons/punk/esko/detoure2.png').convert('RGBA')).astype(np.float32)
H, W = a.shape[:2]; F = 4; S = (W*F, H*F)
al = a[..., 3] / 255
# remplit la couleur hors silhouette (inpainting simple) pour pas de bord rose/gris
rgb = a[..., :3].astype(np.uint8)
rgb = cv2.inpaint(rgb, ((al < 0.5)*255).astype(np.uint8), 5, cv2.INPAINT_TELEA)
big = cv2.resize(rgb, S, interpolation=cv2.INTER_CUBIC)
big = cv2.GaussianBlur(big, (0,0), 4.5)
big = cv2.pyrMeanShiftFiltering(big, 8, 22)
blur = cv2.GaussianBlur(big, (0,0), 2); big = cv2.addWeighted(big, 1.5, blur, -0.5, 0)   # un peu de nettete
ba = cv2.GaussianBlur(cv2.resize(al, S, interpolation=cv2.INTER_LINEAR), (0,0), 5)
alpha = np.clip((ba - 0.5) * 10 + 0.5, 0, 1)
# contour sombre facon Dofus
inner = np.clip((ba - 0.62) * 10 + 0.5, 0, 1)
ol = (alpha - inner).clip(0, 1)[..., None]
col = big.astype(np.float32) * (1 - ol) + np.array([30, 22, 18], np.float32) * ol
out = np.dstack([col.clip(0,255).astype(np.uint8), (alpha*255).astype(np.uint8)])
big_im = Image.fromarray(out)
big_im.resize((W, H), Image.LANCZOS).save('C:/DofusLocal/creations/donjons/punk/esko2.png')
p = Image.new('RGBA', (W*3, H*3), (255,0,255,255)); p.alpha_composite(big_im.resize((W*3,H*3), Image.LANCZOS))
g = Image.new('RGBA', (W, H), (196,170,120,255)); g.alpha_composite(big_im.resize((W, H), Image.LANCZOS))
p.paste(g.resize((W, H)), (0, 0))
p.convert('RGB').save('C:/DofusLocal/creations/donjons/punk/esko/apercu_lisse.png')
