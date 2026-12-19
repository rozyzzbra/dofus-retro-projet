# Rig + animations du Mousse Pompiste (perso4.png, 304x651) - decoupe facon Retro.
import math
from moteur import mat, rot, trans, scale
FICHIER = 'perso4.png'
PIEDS = (165, 645)
PARTS = [
    dict(nom='jambeG', z=1, pivot=(110, 505), poly=[(55,505),(155,500),(160,560),(165,651),(25,651),(30,590),(50,560)]),
    dict(nom='jambeD', z=0, pivot=(215, 510), poly=[(165,510),(260,505),(270,560),(304,600),(304,651),(170,651),(175,570)]),
    dict(nom='tete',   z=3, pivot=(170, 215), parent='buste', poly=[(30,0),(262,0),(262,120),(250,200),(200,214),(120,214),(60,180),(40,120)]),
    dict(nom='bras',   z=4, pivot=(245, 262), parent='buste', poly=[(225,240),(304,240),(304,330),(262,345),(230,320)]),
    dict(nom='buste',  z=2, pivot=(165, 500), poly=None),
]
PV = {p['nom']: p['pivot'] for p in PARTS}

def pose(anim, t, n):
    k = t / n; s = math.sin(2 * math.pi * k)
    P = {}; teinte = None; alpha = 1.0; eclair = 0
    if anim == 'static':
        P['buste'] = trans(0, -3 * (0.5 - 0.5 * math.cos(2 * math.pi * k)))
        P['tete'] = rot(2 * s, *PV['tete']); P['bras'] = rot(-3 * s, *PV['bras'])
    elif anim in ('walk', 'run'):
        amp = 18 if anim == 'run' else 13
        P['jambeG'] = rot(amp * s, *PV['jambeG']); P['jambeD'] = rot(-amp * s, *PV['jambeD'])
        P['buste'] = trans(0, -6 * abs(math.sin(2 * math.pi * k))) @ rot(3 * s, *PV['buste'])
        P['tete'] = rot(-2 * s, *PV['tete']); P['bras'] = rot(-8 * s, *PV['bras'])
    elif anim.startswith('anim'):        # soin : il tend le bras, rebondit
        a = math.sin(math.pi * k)
        P['bras'] = rot(-35 * a, *PV['bras']); P['buste'] = rot(-4 * a, *PV['buste']) @ trans(0, -8 * a)
        P['tete'] = rot(-4 * a, *PV['tete'])
    elif anim == 'hit':
        a = 1 - k
        P['buste'] = rot(8 * a, *PV['buste']) @ trans(-8 * a, 0); P['tete'] = rot(6 * a, *PV['tete'])
        P['bras'] = rot(10 * a, *PV['bras']); teinte = (255, 40, 40, 0.32 * a)
    elif anim == 'bonus':
        a = math.sin(math.pi * k)
        P['racine'] = trans(0, -22 * a); P['bras'] = rot(-30 * a, *PV['bras'])
        P['jambeG'] = rot(-10 * a, *PV['jambeG']); P['jambeD'] = rot(10 * a, *PV['jambeD'])
    elif anim == 'die':
        a = min(1, k * 1.4)
        P['jambeG'] = rot(10 * a, *PV['jambeG']); P['jambeD'] = rot(-6 * a, *PV['jambeD'])
        P['buste'] = rot(8 * a, *PV['buste']); P['tete'] = rot(14 * a, *PV['tete']); P['bras'] = rot(30 * a, *PV['bras'])
        P['racine'] = rot(-70 * max(0, k - 0.25) / 0.75, *PIEDS) @ trans(0, 8 * a)
        alpha = 1 if k < 0.7 else max(0, 1 - (k - 0.7) / 0.3)
    return P, teinte, alpha, eclair

ANIMS = [('static', 24), ('walk', 12), ('run', 10), ('anim0', 14), ('hit', 10), ('bonus', 12), ('die', 20)]
FIN_ACTION = {'anim0': 7}
