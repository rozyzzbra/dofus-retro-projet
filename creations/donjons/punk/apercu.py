# Apercu "en jeu" des 4 personnages sur un sol isometrique facon Retro.
import os
from PIL import Image, ImageDraw, ImageFont, ImageFilter
ici = os.path.dirname(os.path.abspath(__file__))
def f(s):
    for n in ("arialbd.ttf", "arial.ttf"):
        try: return ImageFont.truetype(n, s)
        except OSError: pass
    return ImageFont.load_default()
W, H = 900, 560
img = Image.new('RGBA', (W, H), (20, 18, 15, 255)); d = ImageDraw.Draw(img)
cw, ch = 86, 43  # cellule (zoom x1.6 d'une cellule Retro 53x27)
ox, oy = W // 2, 70
for r in range(14):
    for c in range(14):
        x = ox + (c - r) * cw // 2; y = oy + (c + r) * ch // 2
        poly = [(x, y), (x + cw // 2, y + ch // 2), (x, y + ch), (x - cw // 2, y + ch // 2)]
        col = (196, 170, 120) if (r + c) % 2 else (186, 160, 112)
        d.polygon(poly, fill=col, outline=(160, 136, 92))
persos = [  # fichier, hauteur a l'ecran, position (cellule), nom, role
    ('perso1.png', 125, (2, 9), 'Riveteur Crete-Rouge', 'Tireur a distance'),
    ('perso2.png', 125, (4, 7), 'Bidouilleur Anarchiste', 'Pieges et poison'),
    ('perso3.png', 185, (7, 5), 'BOSS : Pepe Rouillard', 'Niv. 200'),
    ('perso4.png', 88, (9, 2), 'Mousse Pompiste', 'Soigne et protege'),
]
for fn, h, (c, r), nom, role in persos:
    p = Image.open(os.path.join(ici, fn)); p = p.resize((round(p.width * h / p.height), h), Image.LANCZOS)
    x = ox + (c - r) * cw // 2; y = oy + (c + r) * ch // 2 + ch // 2
    ombre = Image.new('RGBA', (W, H), (0, 0, 0, 0)); od = ImageDraw.Draw(ombre)
    od.ellipse((x - p.width * 0.32, y - 12, x + p.width * 0.32, y + 12), fill=(0, 0, 0, 90))
    img.alpha_composite(ombre.filter(ImageFilter.GaussianBlur(3)))
    img.alpha_composite(p, (x - p.width // 2, y - h + 6))
    tw = d.textlength(nom, font=f(15))
    d.rounded_rectangle((x - tw / 2 - 8, y + 14, x + tw / 2 + 8, y + 52), 8, fill=(81, 74, 60, 230), outline=(255, 255, 255, 255), width=2)
    d.text((x - tw / 2, y + 17), nom, font=f(15), fill=(255, 242, 200, 255))
    rw = d.textlength(role, font=f(12)); d.text((x - rw / 2, y + 35), role, font=f(12), fill=(255, 160, 60, 255))
d.text((20, 18), "La Casse Engloutie - apercu en jeu (tes dessins, taille Retro)", font=f(20), fill=(255, 242, 200, 255))
img.save(os.path.join(ici, 'apercu-en-jeu.png')); print('ok')
