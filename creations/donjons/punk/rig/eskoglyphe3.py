# Rig + animations du nouvel Eskoglyphe (eskoglyphe3.png = demi-taille de esko3/detoure.png 533x873). Attaque : coup de griffes.
import math
from moteur import mat, rot, trans, scale
FICHIER = 'eskoglyphe3.png'
F = 0.5
def _p(pts): return [(x * F, y * F) for x, y in pts]
def _q(x, y): return (x * F, y * F)
PIEDS = _q(370, 860)
PARTS = [
    dict(nom='brasG',  z=5, pivot=_q(262, 360), parent='buste', poly=_p([(0,295),(272,295),(274,375),(262,462),(0,462)])),
    dict(nom='tete',   z=4, pivot=_q(370, 250), parent='buste', poly=_p([(250,0),(470,0),(478,200),(442,262),(330,262),(258,240)])),
    dict(nom='brasD',  z=1, pivot=_q(470, 300), parent='buste', poly=_p([(445,278),(533,278),(533,548),(440,548),(430,400)])),
    dict(nom='jambeG', z=2, pivot=_q(300, 630), poly=_p([(210,620),(375,620),(375,873),(210,873)])),
    dict(nom='jambeD', z=0, pivot=_q(440, 630), poly=_p([(375,620),(533,620),(533,873),(375,873)])),
    dict(nom='buste',  z=3, pivot=_q(370, 620), poly=None),
]
PV = {p['nom']: p['pivot'] for p in PARTS}

def pose(anim, t, n):
    k = t / n; s = math.sin(2 * math.pi * k)
    P = {}; teinte = None; alpha = 1.0; eclair = 0
    if anim == 'static':
        P['buste'] = trans(0, -3 * (0.5 - 0.5 * math.cos(2 * math.pi * k)))
        P['tete'] = rot(2 * s, *PV['tete']); P['brasG'] = rot(-3 * s, *PV['brasG']); P['brasD'] = rot(3 * s, *PV['brasD'])
    elif anim in ('walk', 'run'):
        amp = 14 if anim == 'run' else 10
        P['jambeG'] = rot(amp * s, *PV['jambeG']); P['jambeD'] = rot(-amp * s, *PV['jambeD'])
        P['buste'] = trans(0, -5 * abs(math.sin(2 * math.pi * k))) @ rot(2.5 * s, *PV['buste'])
        P['tete'] = rot(-2 * s, *PV['tete']); P['brasG'] = rot(10 * s, *PV['brasG']); P['brasD'] = rot(-8 * s, *PV['brasD'])
    elif anim.startswith('anim'):        # coup de poing (bras gauche) avec elan
        if k < 0.4: a = k / 0.4; P['brasG'] = rot(-30 * a, *PV['brasG'])
        else:
            a = min(1, (k - 0.4) / 0.2); b = max(0, (k - 0.7) / 0.3)
            P['brasG'] = rot(-30 + 70 * a - 40 * b, *PV['brasG']) @ trans(-10 * a * (1 - b), 0)
        f = math.sin(math.pi * k)
        P['buste'] = rot(4 * f, *PV['buste']); P['tete'] = rot(3 * f, *PV['tete']); P['brasD'] = rot(-10 * f, *PV['brasD'])
    elif anim == 'hit':
        a = 1 - k
        P['buste'] = rot(-6 * a, *PV['buste']) @ trans(5 * a, 0); P['tete'] = rot(-7 * a, *PV['tete'])
        P['brasG'] = rot(8 * a, *PV['brasG']); teinte = (255, 40, 40, 0.32 * a)
    elif anim == 'bonus':
        a = math.sin(math.pi * k)
        P['racine'] = trans(0, -16 * a); P['brasG'] = rot(30 * a, *PV['brasG']); P['brasD'] = rot(-30 * a, *PV['brasD'])
        P['jambeG'] = rot(-6 * a, *PV['jambeG']); P['jambeD'] = rot(6 * a, *PV['jambeD'])
    elif anim == 'die':
        a = min(1, k * 1.4)
        P['jambeG'] = rot(10 * a, *PV['jambeG']); P['jambeD'] = rot(-6 * a, *PV['jambeD'])
        P['buste'] = rot(-8 * a, *PV['buste']); P['tete'] = rot(-12 * a, *PV['tete']); P['brasG'] = rot(-25 * a, *PV['brasG'])
        P['racine'] = rot(70 * max(0, k - 0.25) / 0.75, *PIEDS) @ trans(0, 6 * a)
        alpha = 1 if k < 0.7 else max(0, 1 - (k - 0.7) / 0.3)
    return P, teinte, alpha, eclair

ANIMS = [('static', 24), ('walk', 12), ('run', 10), ('anim0', 14), ('hit', 10), ('bonus', 12), ('die', 20)]
FIN_ACTION = {'anim0': 8}
