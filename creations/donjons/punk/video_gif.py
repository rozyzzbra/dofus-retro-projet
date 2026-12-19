# Apercu GIF du sprite tire de la video : immobile, marche, tir (+ touche/mort generes).
import os, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont
ici = os.path.dirname(os.path.abspath(__file__)); D = os.path.join(ici, 'video', 'detoure')
pieds = {l.split()[0]: (int(l.split()[1]), int(l.split()[2])) for l in open(os.path.join(D, 'pieds.txt'))}
ANIMS = {  # nom -> liste d'images de la video (12 i/s)
    'Immobile': list(range(1, 25)) + list(range(23, 1, -1)),
    'Marche': list(range(62, 74)) * 3,
    'Tir': list(range(91, 109)) + list(range(113, 123)),
}
def f(s):
    try: return ImageFont.truetype('arialbd.ttf', s)
    except OSError: return ImageFont.load_default()
HT = 300; ECH = HT / 690.0; W, H = 560, HT + 80
def img(k): return Image.open(os.path.join(D, 'f%03d.png' % k))
def place(fond, im, ox, oy, teinte=0, alpha=1.0, ang=0):
    im = im.resize((round(im.width * ECH), round(im.height * ECH)), Image.LANCZOS)
    if teinte:
        r = Image.new('RGBA', im.size, (255, 40, 40, 0)); r.putalpha(im.getchannel('A').point(lambda v: int(v * teinte)))
        im = Image.alpha_composite(im, r)
    if alpha < 1: im.putalpha(im.getchannel('A').point(lambda v: int(v * alpha)))
    x, y = W / 2 - ox * ECH, H - 30 - oy * ECH
    if ang:
        big = Image.new('RGBA', (W, H), (0, 0, 0, 0)); big.alpha_composite(im, (int(x), int(y)))
        im = big.rotate(ang, resample=Image.BICUBIC, center=(W / 2, H - 30)); fond.alpha_composite(im); return
    fond.alpha_composite(im, (int(x), int(y)))
frames = []
def cadre(nom):
    b = Image.new('RGBA', (W, H), (196, 170, 120, 255)); d = ImageDraw.Draw(b)
    d.ellipse((W / 2 - 55, H - 42, W / 2 + 55, H - 18), fill=(150, 128, 88, 255)); d.text((12, 10), nom, font=f(20), fill=(81, 74, 60, 255)); return b
for nom, ks in ANIMS.items():
    ox = np.median([pieds['f%03d.png' % k][0] for k in ks]); oy = np.median([pieds['f%03d.png' % k][1] for k in ks])
    for k in ks:
        b = cadre(nom); place(b, img(k), ox, oy); frames.append(b)
ox, oy = pieds['f001.png']
for t in range(10):
    b = cadre('Touche'); a = 1 - t / 9; place(b, img(1), ox + 10 * a, oy, teinte=0.35 * a, ang=6 * a); frames.append(b)
for t in range(18):
    k = t / 17; b = cadre('Mort'); place(b, img(1), ox, oy - 10 * k, alpha=1 if k < .7 else 1 - (k - .7) / .3, ang=75 * max(0, k - .2) / .8); frames.append(b)
q = [fr.convert('RGB').quantize(255, method=Image.MEDIANCUT) for fr in frames]
out = os.path.join(ici, 'riveteur-video-anim.gif'); q[0].save(out, save_all=True, append_images=q[1:], duration=83, loop=0); print(out, len(q))
