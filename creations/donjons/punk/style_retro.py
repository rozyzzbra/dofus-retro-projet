# Version "style Retro" : aplats de couleur, moins de texture, contour sombre epais.
import os
import numpy as np
from PIL import Image, ImageFilter
ici = os.path.dirname(os.path.abspath(__file__))
for i in range(1, 5):
    p = Image.open(os.path.join(ici, f'perso{i}.png')).convert('RGBA')
    a = p.getchannel('A')
    rgb = p.convert('RGB').filter(ImageFilter.MedianFilter(7)).filter(ImageFilter.MedianFilter(5))
    q = rgb.quantize(colors=22, method=Image.MEDIANCUT, dither=Image.Dither.NONE).convert('RGB')
    q = q.filter(ImageFilter.ModeFilter(5))
    # traits interieurs : bords entre zones de couleur tres differentes
    g = np.asarray(q.convert('L')).astype(int)
    e = (np.abs(np.diff(g, axis=0, prepend=g[:1])) + np.abs(np.diff(g, axis=1, prepend=g[:, :1]))) > 38
    e = np.asarray(Image.fromarray((e * 255).astype(np.uint8)).filter(ImageFilter.MaxFilter(3))) > 0
    arr = np.asarray(q).copy(); arr[e] = (arr[e] * 0.35).astype(np.uint8)
    corps = Image.fromarray(arr); corps.putalpha(a.point(lambda v: 255 if v > 110 else 0))
    # contour exterieur sombre
    bord = a.point(lambda v: 255 if v > 40 else 0).filter(ImageFilter.MaxFilter(9)).filter(ImageFilter.GaussianBlur(1))
    out = Image.new('RGBA', p.size, (40, 26, 16, 0)); out.putalpha(bord)
    out.alpha_composite(corps)
    out.save(os.path.join(ici, f'retro{i}.png')); print(i)
