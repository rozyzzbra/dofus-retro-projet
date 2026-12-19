# Rig + animations du Cyclophandre (cyclophandre.png = demi-taille de cyclo/detoure.png 613x810).
import math
from moteur import mat, rot, trans, scale
FICHIER = 'cyclophandre.png'
F = 0.5
def _p(pts): return [(x * F, y * F) for x, y in pts]
def _q(x, y): return (x * F, y * F)
PIEDS = _q(360, 790)
PARTS = [
    dict(nom='brasD',  z=1, pivot=_q(520, 220), parent='buste', poly=_p([(500,150),(613,150),(613,400),(510,400),(490,250)])),
    dict(nom='tete',   z=4, pivot=_q(400, 250), parent='buste', poly=_p([(270,0),(500,0),(515,150),(505,330),(470,372),(380,372),(330,300),(280,200)])),
    dict(nom='brasG',  z=5, pivot=_q(210, 240), parent='buste', poly=_p([(90,160),(270,160),(285,300),(190,335),(178,600),(0,600),(0,290)])),
    dict(nom='jambeG', z=2, pivot=_q(260, 580), poly=_p([(175,560),(330,560),(320,810),(175,810)])),
    dict(nom='jambeD', z=0, pivot=_q(440, 580), poly=_p([(330,560),(613,560),(613,730),(330,730)])),
    dict(nom='buste',  z=3, pivot=_q(350, 560), poly=None),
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
