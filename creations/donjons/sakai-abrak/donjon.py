"""Branche le donjon Mine de Sakai (MineSakai.lua) sur les 5 salles d'Abrak 32385-32389 (au lieu de 16040-16044).
Meme groupes, meme boss ; arrivee = 1re case de depart joueurs, groupe = 1re case de depart monstres (champ positions d'Abrak).
A relancer apres une reinstallation de creations/donjons/sakai (qui remet 16040-16044).
python -I donjon.py <MineSakai.lua>"""
import re, sys, glob
B64 = 'abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789-_'
def cases(s): return [B64.index(s[i]) * 64 + B64.index(s[i + 1]) for i in range(0, len(s), 2)]
f = sys.argv[1]; s = open(f, encoding='utf-8').read()
anc, neuf = [16040, 16041, 16042, 16043, 16044], [32385, 32386, 32387, 32388, 32389]
pos = {}
for m in neuf:
    l = open(glob.glob('C:/DofusLocal/serveur/game/scripts/data/maps/abrak-sakai/%d_*.lua' % m)[0], encoding='utf-8').read()
    p0, p1 = re.search(r'map\.positions = "([^|]*)\|([^"]*)"', l).groups()
    pos[m] = (cases(p0)[0], cases(p1)[0])
for a, n in zip(anc, neuf):
    s = re.sub(r'\[%d\] = \{cell = \d+,' % a, '[%d] = {cell = %d,' % (n, pos[n][1]), s)
for i, a in enumerate(anc[1:]):
    s = re.sub(r'winDest = \{%d, \d+\}' % a, 'winDest = {%d, %d}' % (neuf[i + 1], pos[neuf[i + 1]][0]), s)
s = re.sub(r'\{16040, \d+\}', '{32385, %d}' % pos[32385][0], s)
s = re.sub(r'p:teleport\(16040, \d+\)', 'p:teleport(32385, %d)' % pos[32385][0], s)
assert '1604' not in s.split('require')[1], 'reste un 1604x'
s = s.replace('-- Donjon "Mine de Sakai" : 5 salles.', '-- Donjon "Mine de Sakai" : 5 salles (cartes d\'Abrak 32385-32389, branchees par creations/donjons/sakai-abrak/donjon.py).')
open(f, 'w', encoding='utf-8', newline='\n').write(s)
print(pos)
