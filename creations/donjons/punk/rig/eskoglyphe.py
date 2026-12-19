# Rig + animations de l'Eskoglyphe (esko2.png, 157x387) - perso punk aux cheveux bleus.
import math
from moteur import mat, rot, trans, scale
FICHIER = 'esko2.png'
PIEDS = (78, 362)
PARTS = [
    dict(nom='arme',   z=5, pivot=(48, 150), parent='buste', poly=[(0,135),(58,135),(62,200),(55,250),(48,320),(0,320)]),
    dict(nom='bouclier', z=4, pivot=(110, 160), parent='buste', poly=[(104,150),(157,150),(157,262),(104,262)]),
    dict(nom='tete',   z=3, pivot=(78, 140), parent='buste', poly=[(15,0),(140,0),(140,118),(120,142),(45,142),(15,118)]),
    dict(nom='jambeG', z=1, pivot=(55, 290), poly=[(18,288),(80,284),(80,387),(10,387)]),
    dict(nom='jambeD', z=0, pivot=(100, 290), poly=[(80,284),(140,284),(150,387),(80,387)]),
    dict(nom='buste',  z=2, pivot=(78, 300), poly=None),
]
PV = {p['nom']: p['pivot'] for p in PARTS}

def pose(anim, t, n):
    k = t / n; s = math.sin(2 * math.pi * k)
    P = {}; teinte = None; alpha = 1.0; eclair = 0
    if anim == 'static':
        P['buste'] = trans(0, -2 * (0.5 - 0.5 * math.cos(2 * math.pi * k)))
        P['tete'] = rot(2 * s, *PV['tete']); P['arme'] = rot(-3 * s, *PV['arme']); P['bouclier'] = rot(2 * s, *PV['bouclier'])
    elif anim in ('walk', 'run'):
        amp = 18 if anim == 'run' else 12
        P['jambeG'] = rot(amp * s, *PV['jambeG']); P['jambeD'] = rot(-amp * s, *PV['jambeD'])
        P['buste'] = trans(0, -5 * abs(math.sin(2 * math.pi * k))) @ rot(2 * s, *PV['buste'])
        P['tete'] = rot(-2 * s, *PV['tete']); P['arme'] = rot(-10 * s, *PV['arme']); P['bouclier'] = rot(6 * s, *PV['bouclier'])
    elif anim.startswith('anim'):        # attaque : il leve l'arme et frappe, bouclier en avant
        if k < 0.45: a = k / 0.45; P['arme'] = rot(55 * a, *PV['arme'])
        else: a = max(0, 1 - (k - 0.45) / 0.35); P['arme'] = rot(55 * a - 30 * (1 - a), *PV['arme'])
        f = math.sin(math.pi * k)
        P['buste'] = rot(-5 * f, *PV['buste']); P['tete'] = rot(-4 * f, *PV['tete']); P['bouclier'] = trans(6 * f, 0)
    elif anim == 'hit':
        a = 1 - k
        P['buste'] = rot(-8 * a, *PV['buste']) @ trans(6 * a, 0); P['tete'] = rot(-6 * a, *PV['tete'])
        P['bouclier'] = rot(-10 * a, *PV['bouclier']); teinte = (255, 40, 40, 0.32 * a)
    elif anim == 'bonus':
        a = math.sin(math.pi * k)
        P['racine'] = trans(0, -20 * a); P['arme'] = rot(40 * a, *PV['arme'])
        P['jambeG'] = rot(-10 * a, *PV['jambeG']); P['jambeD'] = rot(10 * a, *PV['jambeD'])
    elif anim == 'die':
        a = min(1, k * 1.4)
        P['jambeG'] = rot(10 * a, *PV['jambeG']); P['jambeD'] = rot(-6 * a, *PV['jambeD'])
        P['buste'] = rot(-8 * a, *PV['buste']); P['tete'] = rot(-14 * a, *PV['tete']); P['arme'] = rot(-30 * a, *PV['arme'])
        P['racine'] = rot(70 * max(0, k - 0.25) / 0.75, *PIEDS) @ trans(0, 6 * a)
        alpha = 1 if k < 0.7 else max(0, 1 - (k - 0.7) / 0.3)
    return P, teinte, alpha, eclair

ANIMS = [('static', 24), ('walk', 12), ('run', 10), ('anim0', 14), ('hit', 10), ('bonus', 12), ('die', 20)]
FIN_ACTION = {'anim0': 7}
