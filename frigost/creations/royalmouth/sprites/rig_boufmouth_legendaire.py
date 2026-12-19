# rig genere par fabrique_royalmouth.py
import math
from moteur import mat, rot, trans, scale
FICHIER = 'C:/DofusLocal/creations/donjons/frigost/royalmouth/sprites/boufmouth_legendaire.png'
PIEDS = (166.5, 318.66)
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
