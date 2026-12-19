# GIF d'apercu d'un rig : python apercu_gif.py riveteur
import sys, os, importlib, math
from PIL import Image, ImageDraw, ImageFont, ImageFilter
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from moteur import decouper, rendre
R = importlib.import_module(sys.argv[1]); ici = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
img = Image.open(os.path.join(ici, R.FICHIER)).convert('RGBA'); mor = decouper(img, R.PARTS)
def f(s):
    try: return ImageFont.truetype('arialbd.ttf', s)
    except OSError: return ImageFont.load_default()
HT = int(sys.argv[2]) if len(sys.argv) > 2 else 260
ech = HT / img.height; W, H = 520, HT + 90
NOMS = {'static': 'Immobile', 'walk': 'Marche', 'run': 'Course', 'anim0': 'Attaque', 'anim1': 'Attaque 2', 'hit': 'Touche', 'bonus': 'Bonus', 'die': 'Mort'}
frames = []
for anim, n in R.ANIMS:
    for rep in range(2 if anim in ('walk', 'run') else 1):
        for t in range(n):
            P, te, al, ecl = R.pose(anim, t, n)
            bg = Image.new('RGBA', (W, H), (196, 170, 120, 255)); d = ImageDraw.Draw(bg)
            d.ellipse((W / 2 - 60, H - 62, W / 2 + 60, H - 38), fill=(150, 128, 88, 255))
            spr = rendre(mor, R.PARTS, P, (W, H - 40), ech, R.PIEDS, te, al)
            bg.alpha_composite(spr)
            if ecl > 0.2 and hasattr(R, 'BOUCHE'):
                bx = W / 2 + (R.BOUCHE[0] - R.PIEDS[0]) * ech; by = H - 52 + (R.BOUCHE[1] - R.PIEDS[1]) * ech
                d.ellipse((bx - 14 * ecl, by - 14 * ecl, bx + 14 * ecl, by + 14 * ecl), fill=(255, 230, 120, 255))
            d.text((12, 10), NOMS.get(anim, anim), font=f(20), fill=(81, 74, 60, 255))
            frames.append(bg.convert('RGB').quantize(255, method=Image.MEDIANCUT))
out = os.path.join(ici, sys.argv[1] + '-anim.gif')
frames[0].save(out, save_all=True, append_images=frames[1:], duration=60, loop=0); print(out, len(frames))
