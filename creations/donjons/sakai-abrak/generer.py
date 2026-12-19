"""Monstres de Sakai (4100-4107) alignes sur Abrak : resistances, esquive et initiative PAR GRADE.
Ecrit sakai-abrak.sql (installe par outils/installer.py) et annuler/annuler.sql (valeurs du donjon d'origine,
creations/donjons/sakai/sortie/sakai.sql). Niveaux, PV, PA/PM deja identiques ; sorts non touches (sorts Retro recrees)."""
import json, os, re
ICI = os.path.dirname(os.path.abspath(__file__))
M = json.load(open('C:/DofusLocal/travail/abrak-recuperation/textes/retro/ANKXTRASO_0_M.json', encoding='utf-8', errors='replace'))['_Data']['M']
LOCAL_ABRAK = {4100: 10197, 4101: 10198, 4102: 10199, 4103: 10200, 4104: 10201, 4105: 10202, 4106: 10204, 4107: 10203}
orig = open('C:/DofusLocal/creations/donjons/sakai/sortie/sakai.sql', encoding='utf-8').read()
maj, ann, rap = [], [], []
for loc, ab in LOCAL_ABRAK.items():
    m = re.search(r"VALUES \(%d,'[^']*',\d+,-?\d+,'([^']*)'" % loc, orig); grades0 = m.group(1)
    inits0 = re.search(r"VALUES \(%d,.*?'([\d|]+)',\d+,\d+,'[\d|]+',\d+" % loc, orig).group(1)
    g0 = grades0.split('|'); i0 = inits0.split('|')
    a = M[str(ab)]; ga = [a['g%d' % k] for k in range(1, 6) if a.get('g%d' % k)]
    if len(ga) == 1: ga = ga * len(g0)                      # boss : un seul grade chez Abrak
    assert len(ga) == len(g0), loc
    grades, inits = [], []
    for k, (gl, x) in enumerate(zip(g0, ga)):
        assert int(gl.split('@')[0]) == x['l'], (loc, k)
        r = x['r']; grades.append('%d@%s' % (x['l'], ';'.join(str(r[str(j)]) for j in range(7))))
        inits.append(str(x['i']))
    grades, inits = '|'.join(grades), '|'.join(inits)
    if (grades, inits) == (grades0, inits0): rap.append('%d %s : deja comme Abrak' % (loc, a['n'])); continue
    maj.append("UPDATE monsters SET grades='%s', inits='%s' WHERE id=%d;" % (grades, inits, loc))
    ann.append("UPDATE monsters SET grades='%s', inits='%s' WHERE id=%d;" % (grades0, inits0, loc))
    rap.append('%d : %s -> %s | init %s -> %s' % (loc, grades0, grades, inits0, inits))
open(ICI + '/sakai-abrak.sql', 'w', encoding='utf-8', newline='\n').write('-- Monstres de Sakai alignes sur Abrak (genere par generer.py)\n' + '\n'.join(maj) + '\n')
os.makedirs(ICI + '/annuler', exist_ok=True)
open(ICI + '/annuler/annuler.sql', 'w', encoding='utf-8', newline='\n').write('-- Remet les valeurs d\'origine du donjon Mine de Sakai\n' + '\n'.join(ann) + '\n')
open(ICI + '/RAPPORT.md', 'w', encoding='utf-8').write('# Sakai aligne sur Abrak\n\n' + '\n'.join('- ' + x for x in rap) + '\n')
print('\n'.join(rap))
