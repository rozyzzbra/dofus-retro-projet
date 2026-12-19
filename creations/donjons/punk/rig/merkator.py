# Rig + animations du Merkator (merkator_boss.png = boss punk vieilli, demi-taille de detoure.png 655x824).
import math
from moteur import mat, rot, trans, scale
FICHIER = 'merkator_boss.png'
F = 0.5
def _p(pts): return [(x * F, y * F) for x, y in pts]
def _q(x, y): return (x * F, y * F)
PIEDS = _q(300, 805)
PARTS = [
    dict(nom='crochet', z=5, pivot=_q(450, 260), parent='buste', poly=_p([(420,200),(510,215),(655,380),(655,824),(540,824),(500,640),(470,560),(415,500)])),
    dict(nom='poing',   z=4, pivot=_q(110, 360), parent='buste', poly=_p([(0,325),(165,330),(200,420),(195,645),(0,645)])),
    dict(nom='tete',    z=3, pivot=_q(320, 270), parent='buste', poly=_p([(215,0),(420,0),(420,150),(398,282),(330,292),(248,262),(226,150)])),
    dict(nom='jambeG',  z=1, pivot=_q(230, 590), poly=_p([(150,575),(300,565),(300,824),(140,824)])),
    dict(nom='jambeD',  z=0, pivot=_q(390, 570), poly=_p([(300,545),(470,545),(505,650),(540,824),(300,824)])),
    dict(nom='buste',   z=2, pivot=_q(320, 560), poly=None),
]
PV = {p['nom']: p['pivot'] for p in PARTS}

def pose(anim, t, n):
    k = t / n; s = math.sin(2 * math.pi * k)
    P = {}; teinte = None; alpha = 1.0; eclair = 0
    if anim == 'static':                       # respiration lourde, crochet qui se balance
        P['buste'] = trans(0, -3 * (0.5 - 0.5 * math.cos(2 * math.pi * k)))
        P['tete'] = rot(1.5 * s, *PV['tete']); P['crochet'] = rot(3 * s, *PV['crochet']); P['poing'] = rot(-2 * s, *PV['poing'])
    elif anim in ('walk', 'run'):              # pas lourds
        amp = 14 if anim == 'run' else 10
        P['jambeG'] = rot(amp * s, *PV['jambeG']); P['jambeD'] = rot(-amp * s, *PV['jambeD'])
        P['buste'] = trans(0, -5 * abs(math.sin(2 * math.pi * k))) @ rot(2.5 * s, *PV['buste'])
        P['tete'] = rot(-1.5 * s, *PV['tete']); P['crochet'] = rot(-7 * s, *PV['crochet']); P['poing'] = rot(8 * s, *PV['poing'])
    elif anim.startswith('anim'):              # attaque : il arme le crochet en arriere puis l'abat
        if k < 0.45: a = k / 0.45; P['crochet'] = rot(-40 * a, *PV['crochet'])
        else:
            a = min(1, (k - 0.45) / 0.2); b = max(0, (k - 0.75) / 0.25)
            P['crochet'] = rot(-40 + 75 * a - 35 * b, *PV['crochet'])
        f = math.sin(math.pi * k)
        P['buste'] = rot(-5 * f, *PV['buste']) @ trans(0, -4 * f); P['tete'] = rot(-3 * f, *PV['tete'])
        P['poing'] = rot(10 * f, *PV['poing'])
    elif anim == 'hit':
        a = 1 - k
        P['buste'] = rot(-6 * a, *PV['buste']) @ trans(5 * a, 0); P['tete'] = rot(-6 * a, *PV['tete'])
        P['crochet'] = rot(8 * a, *PV['crochet']); teinte = (255, 40, 40, 0.32 * a)
    elif anim == 'bonus':                      # il leve le crochet et le poing
        a = math.sin(math.pi * k)
        P['racine'] = trans(0, -14 * a); P['crochet'] = rot(-35 * a, *PV['crochet']); P['poing'] = rot(30 * a, *PV['poing'])
        P['jambeG'] = rot(-6 * a, *PV['jambeG']); P['jambeD'] = rot(6 * a, *PV['jambeD'])
    elif anim == 'die':
        a = min(1, k * 1.4)
        P['jambeG'] = rot(10 * a, *PV['jambeG']); P['jambeD'] = rot(-6 * a, *PV['jambeD'])
        P['buste'] = rot(-8 * a, *PV['buste']); P['tete'] = rot(-12 * a, *PV['tete']); P['crochet'] = rot(25 * a, *PV['crochet'])
        P['racine'] = rot(70 * max(0, k - 0.25) / 0.75, *PIEDS) @ trans(0, 6 * a)
        alpha = 1 if k < 0.7 else max(0, 1 - (k - 0.7) / 0.3)
    return P, teinte, alpha, eclair

ANIMS = [('static', 24), ('walk', 12), ('run', 10), ('anim0', 16), ('hit', 10), ('bonus', 12), ('die', 20)]
FIN_ACTION = {'anim0': 9}
