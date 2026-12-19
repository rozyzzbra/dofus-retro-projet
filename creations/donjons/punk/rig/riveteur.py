# Rig + animations du Riveteur Crete-Rouge (perso1.png, 436x962).
import math
from moteur import mat, rot, trans, scale
FICHIER = 'perso1.png'
PIEDS = (225, 950)
PARTS = [
    dict(nom='jambeG', z=1, pivot=(165, 575), poly=[(100,585),(230,565),(235,690),(205,790),(205,962),(30,962),(30,850),(85,770),(105,680)]),
    dict(nom='jambeD', z=0, pivot=(285, 575), poly=[(232,565),(330,575),(360,650),(330,720),(300,790),(415,835),(415,962),(215,962),(225,800),(245,700)]),
    dict(nom='tete',   z=3, pivot=(190, 235), parent='buste', poly=[(20,0),(290,0),(290,120),(275,210),(205,245),(130,220),(30,175)]),
    dict(nom='bras',   z=4, pivot=(295, 360), parent='buste', poly=[(275,375),(315,385),(350,345),(392,300),(400,250),(436,150),(436,80),(375,80),(285,185),(282,255),(272,300)]),
    dict(nom='buste',  z=2, pivot=(225, 560), poly=None),
]
PV = {p['nom']: p['pivot'] for p in PARTS}
BOUCHE = (420, 105)   # sortie du canon (eclair du tir)

def pose(anim, t, n):
    k = t / n; s = math.sin(2 * math.pi * k)
    P = {}; teinte = None; alpha = 1.0; eclair = 0
    if anim == 'static':
        P['buste'] = trans(0, -3 * (0.5 - 0.5 * math.cos(2 * math.pi * k)))
        P['tete'] = rot(1.5 * s, *PV['tete']); P['bras'] = rot(-2 * s, *PV['bras'])
    elif anim in ('walk', 'run'):
        v = 2 if anim == 'run' else 1; s = math.sin(2 * math.pi * k * 2 if False else 2 * math.pi * k)
        amp = 16 if anim == 'run' else 12
        P['jambeG'] = rot(amp * s, *PV['jambeG']); P['jambeD'] = rot(-amp * s, *PV['jambeD'])
        P['buste'] = trans(0, -5 * abs(math.sin(2 * math.pi * k))) @ rot(2 * s, *PV['buste'])
        P['tete'] = rot(-1.5 * s, *PV['tete']); P['bras'] = rot(-5 * s, *PV['bras'])
    elif anim.startswith('anim'):        # tir : on leve le canon, recul, eclair
        a = math.sin(math.pi * min(1, k * 1.6)) if k < 0.62 else 0
        recul = math.exp(-((t - 5) ** 2) / 2.0) if t >= 4 else 0
        P['bras'] = rot(-10 * a - 14 * recul, *PV['bras'])
        P['buste'] = rot(3 * recul, *PV['buste']) @ trans(-6 * recul, 0)
        P['tete'] = rot(2 * recul, *PV['tete']); eclair = recul
    elif anim == 'hit':
        a = 1 - k
        P['buste'] = rot(7 * a, *PV['buste']) @ trans(-8 * a, 0); P['tete'] = rot(5 * a, *PV['tete'])
        P['bras'] = rot(8 * a, *PV['bras']); teinte = (255, 40, 40, 0.32 * a)
    elif anim == 'bonus':
        a = math.sin(math.pi * k)
        P['racine'] = trans(0, -18 * a); P['bras'] = rot(-20 * a, *PV['bras'])
        P['jambeG'] = rot(-8 * a, *PV['jambeG']); P['jambeD'] = rot(8 * a, *PV['jambeD'])
    elif anim == 'die':
        a = min(1, k * 1.4)
        P['jambeG'] = rot(10 * a, *PV['jambeG']); P['jambeD'] = rot(-6 * a, *PV['jambeD'])
        P['buste'] = rot(8 * a, *PV['buste']); P['tete'] = rot(12 * a, *PV['tete']); P['bras'] = rot(35 * a, *PV['bras'])
        P['racine'] = rot(-70 * max(0, k - 0.25) / 0.75, *PIEDS) @ trans(0, 10 * a)
        alpha = 1 if k < 0.7 else max(0, 1 - (k - 0.7) / 0.3)
    return P, teinte, alpha, eclair

ANIMS = [('static', 24), ('walk', 16), ('run', 12), ('anim0', 14), ('hit', 10), ('bonus', 12), ('die', 20)]
FIN_ACTION = {'anim0': 6}     # image ou le sort "touche" (GAC.applyEnd)
