# Rig + animations du Harpo (harpo.png = demi-taille de harpo/detoure.png 682x894). brasD = bras + fusil-harpon.
import math
from moteur import mat, rot, trans, scale
FICHIER = 'harpo.png'
F = 0.5
def _p(pts): return [(x * F, y * F) for x, y in pts]
def _q(x, y): return (x * F, y * F)
PIEDS = _q(220, 880)
PARTS = [
    dict(nom='brasD',  z=5, pivot=_q(300, 300), parent='buste', poly=_p([(290,250),(682,185),(682,305),(440,385),(320,412),(280,380)])),
    dict(nom='tete',   z=4, pivot=_q(220, 250), parent='buste', poly=_p([(118,0),(312,0),(314,250),(200,264),(116,222)])),
    dict(nom='brasG',  z=1, pivot=_q(110, 330), parent='buste', poly=_p([(0,320),(140,320),(132,605),(0,605)])),
    dict(nom='jambeG', z=2, pivot=_q(160, 650), poly=_p([(80,640),(215,640),(215,894),(80,894)])),
    dict(nom='jambeD', z=0, pivot=_q(290, 620), poly=_p([(215,600),(385,600),(385,785),(215,785)])),
    dict(nom='buste',  z=3, pivot=_q(230, 620), poly=None),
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
    elif anim.startswith('anim'):        # tir : il vise, recul, puis revient
        if k < 0.4: a = k / 0.4; P['brasD'] = rot(-6 * a, *PV['brasD'])
        else:
            r = max(0, 1 - (k - 0.4) / 0.45)
            P['brasD'] = rot(-6 * r - 10 * r * r, *PV['brasD']) @ trans(-14 * r * r, 0)
        f = math.sin(math.pi * k)
        P['buste'] = rot(-3 * f, *PV['buste']) @ trans(-4 * f, 0); P['tete'] = rot(-3 * f, *PV['tete'])
    elif anim == 'hit':
        a = 1 - k
        P['buste'] = rot(-6 * a, *PV['buste']) @ trans(5 * a, 0); P['tete'] = rot(-7 * a, *PV['tete'])
        P['brasD'] = rot(8 * a, *PV['brasD']); teinte = (255, 40, 40, 0.32 * a)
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
