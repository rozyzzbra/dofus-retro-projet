# Rig + animations du Krabouilleur (krabouilleur.png = demi-taille de krab/detoure.png 840x907) : crabe-lanterne en cage, pattes en ancres.
import math
from moteur import mat, rot, trans, scale
FICHIER = 'krabouilleur.png'
F = 0.5
def _p(pts): return [(x * F, y * F) for x, y in pts]
def _q(x, y): return (x * F, y * F)
PIEDS = _q(420, 840)
PARTS = [
    dict(nom='cage',    z=3, pivot=_q(350, 465), parent='corps', poly=_p([(130,0),(565,0),(565,470),(130,470)])),
    dict(nom='griffes', z=4, pivot=_q(190, 500), parent='corps', poly=_p([(0,450),(200,450),(215,600),(190,815),(0,815)])),
    dict(nom='ancreD',  z=1, pivot=_q(580, 540), parent='corps', poly=_p([(565,490),(840,490),(840,765),(600,765),(565,620)])),
    dict(nom='ancreA',  z=5, pivot=_q(260, 665), parent='corps', poly=_p([(200,655),(400,655),(460,695),(565,695),(565,907),(200,907)])),
    dict(nom='corps',   z=2, pivot=_q(420, 600), poly=None),
]
PV = {p['nom']: p['pivot'] for p in PARTS}

def pose(anim, t, n):
    k = t / n; s = math.sin(2 * math.pi * k); c = math.cos(2 * math.pi * k)
    P = {}; teinte = None; alpha = 1.0; eclair = 0
    if anim == 'static':                     # la cage se balance, les pattes s'agitent un peu
        P['corps'] = trans(0, -2 * (0.5 - 0.5 * c))
        P['cage'] = rot(2.5 * s, *PV['cage']); P['griffes'] = rot(3 * s, *PV['griffes'])
        P['ancreD'] = rot(-3 * c, *PV['ancreD']); P['ancreA'] = rot(2 * c, *PV['ancreA'])
    elif anim in ('walk', 'run'):            # trottine de cote
        amp = 14 if anim == 'run' else 9
        P['griffes'] = rot(amp * s, *PV['griffes']); P['ancreD'] = rot(-amp * s, *PV['ancreD']); P['ancreA'] = rot(amp * c * 0.7, *PV['ancreA'])
        P['corps'] = trans(0, -5 * abs(s)); P['cage'] = rot(-4 * s, *PV['cage'])
    elif anim.startswith('anim'):            # coup de griffes en avant
        f = math.sin(math.pi * k)
        if k < 0.4: g = -25 * (k / 0.4)
        else: g = -25 + 60 * min(1, (k - 0.4) / 0.2) - 35 * max(0, (k - 0.7) / 0.3)
        P['griffes'] = rot(g, *PV['griffes']); P['corps'] = trans(-6 * f, -3 * f); P['cage'] = rot(-6 * f, *PV['cage'])
        P['ancreA'] = rot(-6 * f, *PV['ancreA'])
    elif anim == 'hit':
        a = 1 - k
        P['corps'] = trans(6 * a, 0); P['cage'] = rot(8 * a, *PV['cage']); teinte = (255, 40, 40, 0.32 * a)
    elif anim == 'bonus':
        a = math.sin(math.pi * k)
        P['racine'] = trans(0, -18 * a); P['griffes'] = rot(-20 * a, *PV['griffes']); P['ancreD'] = rot(20 * a, *PV['ancreD'])
    elif anim == 'die':                      # les pattes cedent, la cage tombe et s'eteint
        a = min(1, k * 1.5)
        P['griffes'] = rot(30 * a, *PV['griffes']); P['ancreD'] = rot(-25 * a, *PV['ancreD']); P['ancreA'] = rot(18 * a, *PV['ancreA'])
        P['corps'] = trans(0, 22 * a); P['cage'] = rot(-20 * max(0, k - 0.3) / 0.7, *PV['cage'])
        alpha = 1 if k < 0.7 else max(0, 1 - (k - 0.7) / 0.3)
    return P, teinte, alpha, eclair

ANIMS = [('static', 24), ('walk', 12), ('run', 10), ('anim0', 14), ('hit', 10), ('bonus', 12), ('die', 20)]
FIN_ACTION = {'anim0': 8}
