# Sprites Retro des Boufmouths a partir des portraits Dofus 3 (une seule image animee par transformations).
# Utilise le moteur de C:\DofusLocal\creations\donjons\punk (swfgen + Rig de fabrique.py).
# python fabrique_royalmouth.py  -> <gfx>.swf ici + copie dans overlay-local\...\clips\sprites\
import os, sys, math, shutil
from PIL import Image
ICI = os.path.dirname(os.path.abspath(__file__))
PUNK = 'C:/DofusLocal/creations/donjons/punk'
sys.path.insert(0, ICI); sys.path.insert(0, os.path.join(PUNK, 'swf')); sys.path.insert(0, os.path.join(PUNK, 'rig'))
import fabrique
from moteur import mat, rot, trans, scale

VIS = 'C:/DofusLocal/creations/donjons/frigost/royalmouth/donnees/visuels/'
OVERLAY = 'C:/RetroClient/overlay-local/resources/app/retroclient/clips/sprites/'
# nom: (gfx Retro, image Dofus 3, hauteur en pixels de jeu)
MONSTRES = {
    'boufmouth': (9161, 771, 44),
    'boufmouth_guerre': (9162, 772, 46),
    'boufmouth_legendaire': (9163, 773, 46),
    'bouftonmouth': (9164, 774, 42),
    'royalmouth': (9165, 775, 60),
}

GABARIT = '''# rig genere par fabrique_royalmouth.py
import math
from moteur import mat, rot, trans, scale
FICHIER = %(fichier)r
PIEDS = %(pieds)r
PARTS = [dict(nom='corps', z=0, pivot=PIEDS, poly=None)]
def pose(anim, t, n):
    k = t / n; s = math.sin(2 * math.pi * k); px, py = PIEDS
    P = {}; teinte = None; alpha = 1.0
    if anim == 'static':
        b = 0.5 - 0.5 * math.cos(2 * math.pi * k)
        P['corps'] = scale(1 + 0.03 * b, 1 - 0.04 * b, px, py)
    elif anim in ('walk', 'run'):
        h = abs(math.sin(2 * math.pi * k)); amp = 9 if anim == 'run' else 6
        P['corps'] = trans(0, -amp * h) @ scale(1 - 0.04 * (1 - h), 1 + 0.05 * (1 - h) - 0.08 * (1 - h), px, py) @ rot(3 * s, px, py)
    elif anim.startswith('anim'):
        if k < 0.35:
            a = k / 0.35; P['corps'] = scale(1 + 0.06 * a, 1 - 0.1 * a, px, py) @ trans(-4 * a, 0)
        elif k < 0.6:
            a = (k - 0.35) / 0.25; P['corps'] = trans(16 * a, -6 * math.sin(math.pi * a)) @ rot(-8 * a, px, py)
        else:
            a = 1 - (k - 0.6) / 0.4; P['corps'] = trans(16 * a, 0) @ rot(-8 * a, px, py)
    elif anim == 'hit':
        a = 1 - k; P['corps'] = rot(-7 * a, px, py) @ trans(-5 * a + math.sin(t * 1.9) * 2 * a, 0); teinte = (255, 40, 40, 0.35 * a)
    elif anim == 'bonus':
        a = math.sin(math.pi * k); P['corps'] = trans(0, -14 * a) @ scale(1 + 0.05 * a, 1 + 0.05 * a, px, py)
    elif anim == 'die':
        a = min(1, k * 1.4); P['corps'] = rot(-75 * a, px, py) @ trans(-8 * a, 2 * a)
        alpha = 1 if k < 0.7 else max(0, 1 - (k - 0.7) / 0.3)
    return P, teinte, alpha, 0
ANIMS = [('static', 24), ('walk', 12), ('run', 10), ('anim0', 16), ('hit', 10), ('bonus', 12), ('die', 20)]
FIN_ACTION = {'anim0': 9}
'''

for nom, (gfx, img, haut) in MONSTRES.items():
    src = Image.open(VIS + 'Sprite_%d.png' % img).convert('RGBA')
    src = src.transpose(Image.FLIP_LEFT_RIGHT)   # les portraits regardent a gauche ; R = vers la droite
    src = src.resize((src.width * 3, src.height * 3), Image.LANCZOS)
    png = os.path.join(ICI, '%s.png' % nom); src.save(png)
    x0, y0, x1, y1 = src.getbbox()
    pieds = ((x0 + x1) / 2.0, y1 - 0.06 * (y1 - y0))
    open(os.path.join(ICI, 'rig_%s.py' % nom), 'w', encoding='utf-8').write(GABARIT % dict(fichier=png.replace('\\', '/'), pieds=pieds))
    fabrique.MONSTRES[nom] = dict(gfx=gfx, rig='rig_%s' % nom, hauteur=haut)
    fabrique.ICI = ICI
    fabrique.fabriquer(nom)
    shutil.copy(os.path.join(ICI, '%d.swf' % gfx), OVERLAY + '%d.swf' % gfx)
print('ok')
