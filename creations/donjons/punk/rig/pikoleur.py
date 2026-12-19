# Rig + animations du Pikoleur (pikoleur.png = demi-taille de piko/detoure.png 697x873) : mine marine qui flotte.
import math
from moteur import mat, rot, trans, scale
FICHIER = 'pikoleur.png'
F = 0.5
def _p(pts): return [(x * F, y * F) for x, y in pts]
def _q(x, y): return (x * F, y * F)
PIEDS = _q(360, 800)
PARTS = [
    dict(nom='chaine', z=0, pivot=_q(362, 668), parent='mine', poly=_p([(300,668),(430,668),(430,873),(300,873)])),
    dict(nom='mine',   z=1, pivot=_q(350, 400), poly=None),
]
PV = {p['nom']: p['pivot'] for p in PARTS}

def pose(anim, t, n):
    k = t / n; s = math.sin(2 * math.pi * k); c = math.cos(2 * math.pi * k)
    P = {}; teinte = None; alpha = 1.0; eclair = 0
    if anim == 'static':                     # flotte et tourne doucement
        P['mine'] = trans(0, -8 * (0.5 - 0.5 * c)) @ rot(3 * s, *PV['mine'])
        P['chaine'] = rot(-8 * s, *PV['chaine'])
    elif anim in ('walk', 'run'):            # roule en l'air
        r = 12 if anim == 'run' else 7
        P['mine'] = trans(0, -6 * abs(s)) @ rot(r * s, *PV['mine']); P['chaine'] = rot(-18 * s, *PV['chaine'])
    elif anim.startswith('anim'):            # se gonfle, devient rouge et fonce
        f = math.sin(math.pi * k)
        g = 1 + 0.12 * f
        P['mine'] = trans(-14 * f, -6 * f) @ scale(g, g, *PV['mine']) @ rot(-10 * f, *PV['mine'])
        P['chaine'] = rot(25 * f, *PV['chaine']); teinte = (255, 70, 30, 0.35 * f)
    elif anim == 'hit':
        a = 1 - k
        P['mine'] = trans(8 * a, 0) @ rot(10 * a, *PV['mine']); teinte = (255, 40, 40, 0.32 * a)
    elif anim == 'bonus':
        a = math.sin(math.pi * k)
        P['racine'] = trans(0, -20 * a); P['mine'] = rot(360 * k, *PV['mine'])
    elif anim == 'die':                      # gonfle, flash puis disparait
        g = 1 + 0.35 * k
        P['mine'] = scale(g, g, *PV['mine']) @ rot(20 * k, *PV['mine'])
        teinte = (255, 200, 80, min(0.7, k * 1.2)); alpha = 1 if k < 0.6 else max(0, 1 - (k - 0.6) / 0.4)
    return P, teinte, alpha, eclair

ANIMS = [('static', 24), ('walk', 12), ('run', 10), ('anim0', 14), ('hit', 10), ('bonus', 12), ('die', 20)]
FIN_ACTION = {'anim0': 8}
