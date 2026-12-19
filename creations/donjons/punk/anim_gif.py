# Apercu anime (GIF) des animations prevues : respire, marche, attaque, touche, mort.
import os, math
from PIL import Image, ImageDraw, ImageFont, ImageFilter, ImageEnhance
ici = os.path.dirname(os.path.abspath(__file__))
def f(s):
    for n in ("arialbd.ttf", "arial.ttf"):
        try: return ImageFont.truetype(n, s)
        except OSError: pass
    return ImageFont.load_default()
W, H = 960, 430
fond = Image.new('RGBA', (W, H), (20, 18, 15, 255)); d = ImageDraw.Draw(fond)
cw, ch = 86, 43; ox, oy = W // 2, -40
for r in range(16):
    for c in range(16):
        x = ox + (c - r) * cw // 2; y = oy + (c + r) * ch // 2
        d.polygon([(x, y), (x + cw // 2, y + ch // 2), (x, y + ch), (x - cw // 2, y + ch // 2)],
                  fill=(196, 170, 120) if (r + c) % 2 else (186, 160, 112), outline=(160, 136, 92))
persos = [('perso1.png', 156, 140, 'Riveteur'), ('perso2.png', 156, 360, 'Bidouilleur'),
          ('perso3.png', 230, 600, 'Pepe Rouillard'), ('perso4.png', 110, 830, 'Mousse')]
imgs = []
for fn, h, x, nom in persos:
    p = Image.open(os.path.join(ici, fn)); imgs.append((p.resize((round(p.width * h / p.height), h), Image.LANCZOS), x, nom))
PIED = 330
# (nom, nb images) ; chaque etat -> (dx, dy, sx, sy, angle, rouge, alpha)
def etat(anim, t, n):
    k = t / (n - 1)
    if anim == 'Immobile':  s = math.sin(k * 2 * math.pi); return 0, 0, 1 - 0.01 * s, 1 + 0.025 * s, 0, 0, 1
    if anim == 'Marche':    s = math.sin(k * 4 * math.pi); return -30 + 60 * k, -abs(s) * 6, 1, 1, 3 * s, 0, 1
    if anim == 'Attaque':
        a = math.sin(min(k, 1) * math.pi); return 18 * a, -4 * a, 1 + 0.04 * a, 1 - 0.03 * a, -9 * a, 0, 1
    if anim == 'Touche':    a = 1 - k; return -8 * a * (1 if t % 2 else -0.4), 0, 1, 1, 4 * a, a, 1
    if anim == 'Mort':      return -6 * k, 10 * k, 1, 1 - 0.25 * k, 20 * k, 0, 1 - k
ANIMS = [('Immobile', 16), ('Marche', 16), ('Attaque', 12), ('Touche', 10), ('Mort', 16)]
frames = []
for anim, n in ANIMS:
    for t in range(n):
        im = fond.copy(); dr = ImageDraw.Draw(im)
        dr.text((20, 14), 'La Casse Engloutie - animation : ' + anim, font=f(20), fill=(255, 242, 200, 255))
        for p, x, nom in imgs:
            dx, dy, sx, sy, ang, rouge, al = etat(anim, t, n)
            q = p.resize((max(1, round(p.width * sx)), max(1, round(p.height * sy))), Image.LANCZOS)
            if rouge:
                r = Image.new('RGBA', q.size, (255, 40, 40, 0)); r.putalpha(q.getchannel('A').point(lambda v: int(v * 0.55 * rouge)))
                q = Image.alpha_composite(q, r)
            if al < 1: q.putalpha(q.getchannel('A').point(lambda v: int(v * al)))
            # rotation autour des pieds
            big = Image.new('RGBA', (q.width * 3, q.height * 2), (0, 0, 0, 0)); big.alpha_composite(q, (q.width, 0))
            big = big.rotate(ang, resample=Image.BICUBIC, center=(q.width * 1.5, q.height))
            cx, cy = x + dx, PIED + dy
            sh = Image.new('RGBA', (W, H), (0, 0, 0, 0)); ImageDraw.Draw(sh).ellipse((cx - q.width * .3, PIED - 9, cx + q.width * .3, PIED + 9), fill=(0, 0, 0, int(90 * al)))
            im.alpha_composite(sh.filter(ImageFilter.GaussianBlur(3)))
            im.alpha_composite(big, (int(cx - q.width * 1.5), int(cy - q.height)))
            tw = dr.textlength(nom, font=f(14)); dr.text((x - tw / 2, PIED + 22), nom, font=f(14), fill=(255, 242, 200, 255))
        frames.append(im.convert('RGB').quantize(colors=255, method=Image.MEDIANCUT))
frames[0].save(os.path.join(ici, 'animations.gif'), save_all=True, append_images=frames[1:], duration=70, loop=0)
print(len(frames))
