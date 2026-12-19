"""d3_monstres.py : monstres Dofus 3 -> lignes au format monstres.csv (generateurs de donjon Retro).

  python -I d3_monstres.py 2850-2854 [--boss 2854] [--sortie monstres.csv] [--echelle 0.4]

Mise a l'echelle : PV x echelle (0.4 par defaut : perso 200 ~2 000 PV Retro contre ~5 000 en Dofus 3).
Repris tels quels : niveaux, PA/PM, resistances % (neutre/terre/feu/eau/air), stats (for/sag/int/cha/agi), xp.
pas_par_grade = (stat grade 5 - grade 1) / 4. res_fixes = oui si les res sont identiques a tous les grades.
A VALIDER (absents de Dofus 3, mis par defaut et signales) : sprite (0 = a choisir), esquive, initiative, kamas,
infos (dom/perdom). Colonne sorts = ids des sorts DOFUS 3 (a convertir en sorts Retro).
"""
import sys, os, csv, argparse
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from d3 import T, fr

ap = argparse.ArgumentParser()
ap.add_argument('ids'); ap.add_argument('--boss', default=''); ap.add_argument('--sortie')
ap.add_argument('--echelle', type=float, default=0.4)
a = ap.parse_args()
ids = []
for p in a.ids.split(','):
    if '-' in p: x, y = map(int, p.split('-')); ids += range(x, y + 1)
    else: ids.append(int(p))
boss = {int(x) for x in a.boss.split(',') if x}
COL = ['cle', 'id', 'nom', 'sprite', 'niveaux', 'pdv', 'res_neutre_terre_feu_eau_air', 'esquive', 'res_fixes',
       'stats_for_sag_int_cha_agi', 'pas_par_grade', 'pa', 'pm', 'initiative', 'xp', 'kamas_min', 'kamas_max', 'infos', 'sorts', 'boss']
j = lambda v: '/'.join(str(int(x)) for x in v)
lignes = []
for i in ids:
    m = T('monsters').get(str(i))
    if not m: print('ABSENT', i); continue
    g = sorted(m['grades'], key=lambda x: x['grade'])[:5]
    while len(g) < 5: g.append(g[-1])
    res = lambda x: [x['reductionNeutral'], x['reductionEarth'], x['reductionFire'], x['reductionWater'], x['reductionAir']]
    st = lambda x: [x['strength'], x['wisdom'], x['intelligence'], x['chance'], x['agility']]
    b = i in boss
    lignes.append(dict(cle='M%d' % i, id=i, nom=fr(m['nameId']), sprite=0, niveaux=j(x['level'] for x in g),
                       pdv=j(round(x['lifePoints'] * a.echelle) for x in g), res_neutre_terre_feu_eau_air=j(res(g[0])),
                       esquive=120 if b else 90, res_fixes='oui' if all(res(x) == res(g[0]) for x in g) else 'non',
                       stats_for_sag_int_cha_agi=j(st(g[0])),
                       pas_par_grade=j(round((u - v) / 4) for u, v in zip(st(g[4]), st(g[0]))),
                       pa=g[0]['actionPoints'], pm=g[0]['movementPoints'], initiative=3000 if b else 1500, xp=j(x['xp'] for x in g),
                       kamas_min=800 if b else 60, kamas_max=1500 if b else 180, infos='20/30/0/4' if b else '20/20/0/0',
                       sorts=j(m.get('spells', [])), boss='oui' if b else 'non'))
    print('%d %-28s niv %s PV %s PA/PM %d/%d sorts D3 %s' % (i, fr(m['nameId']), lignes[-1]['niveaux'], lignes[-1]['pdv'],
                                                          lignes[-1]['pa'], lignes[-1]['pm'], lignes[-1]['sorts']))
print('A VALIDER : sprite (0), esquive, initiative, kamas, infos = valeurs par defaut ; sorts = ids Dofus 3 a recreer en sorts Retro, sans les effets propres a Dofus 3.')
if a.sortie:
    with open(a.sortie, 'w', encoding='utf-8-sig', newline='') as f:
        w = csv.DictWriter(f, COL, delimiter=';', lineterminator='\r\n'); w.writeheader(); w.writerows(lignes)
    print('ecrit', a.sortie)
