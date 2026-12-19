# Sorts de monstres sans cibles pour le coup critique (effectTarget sans ':') : le serveur prend alors 0 = tout le monde,
# le lanceur se tape lui-meme en critique (ex. Destinos du Minotot). On recopie les cibles normales pour le critique,
# seulement si le critique a autant d'effets que le normal a chaque niveau. python -I generer.py -> sortie\cibles-cc.sql + rapport.txt
import os, re, subprocess
ICI = os.path.dirname(os.path.abspath(__file__)); S = ICI + '/sortie'; os.makedirs(S, exist_ok=True)
def sql(r):
    x = subprocess.run(['C:/DofusLocal/outils/mariadb/bin/mariadb.exe', '--defaults-extra-file=C:/DofusLocal/secrets/client-starloco.cnf', '--default-character-set=utf8', '-N', 'starloco_game', '-e', r], capture_output=True); assert x.returncode == 0, x.stderr
    return [l.rstrip('\r').split('\t') for l in x.stdout.decode('utf-8', 'replace').split('\n') if l]
mobs = {}
for mid, nom, sp in sql('select id,name,spells from monsters'):
    for y in re.split('[;|]', sp or ''):
        if '@' in y: mobs.setdefault(int(y.split('@')[0]), set()).add(nom)
SQ, rap, saut = ['SET NAMES utf8;', 'START TRANSACTION;'], [], []
for row in sql('select id,nom,effectTarget,lvl1,lvl2,lvl3,lvl4,lvl5,lvl6 from sorts'):
    i, nom, et = int(row[0]), row[1], row[2].strip()
    if i not in mobs or ':' in et or not et or all(x in ('0', '') for x in et.split(';')): continue
    ok, crit = True, False
    for lv in row[3:]:
        if not lv or lv.strip() == '-1': continue
        p = lv.split(','); n = [e for e in p[0].split('|') if e.strip()]; c = [e for e in p[1].split('|') if e.strip() and e.strip() != '-1']
        if c: crit = True
        if c and len(c) != len(n): ok = False
    if not crit: continue
    if not ok and len(set(et.split(';'))) == 1:      # meme cible pour tous les effets : on la repete pour les effets du critique
        nc = max(len([e for e in lv.split(',')[1].split('|') if e.strip() and e.strip() != '-1']) for lv in row[3:] if lv and lv.strip() != '-1')
        neuf = et + ':' + ';'.join([et] * nc); SQ.append("UPDATE sorts SET effectTarget='%s' WHERE id=%d AND effectTarget='%s';" % (neuf, i, et))
        rap.append('%d %s : %s -> %s  (%s)' % (i, nom, et, neuf, ', '.join(sorted(mobs[i]))[:120])); continue
    if not ok: saut.append('%d %s : critique avec un autre nombre d effets, non touche (%s)' % (i, nom, et)); continue
    neuf = et + ':' + et; SQ.append("UPDATE sorts SET effectTarget='%s' WHERE id=%d AND effectTarget='%s';" % (neuf, i, et))
    rap.append('%d %s : %s -> %s  (%s)' % (i, nom, et, neuf, ', '.join(sorted(mobs[i]))[:120]))
SQ.append('COMMIT;'); open(S + '/cibles-cc.sql', 'w', encoding='utf-8', newline='\n').write('\n'.join(SQ) + '\n')
open(S + '/rapport.txt', 'w', encoding='utf-8', newline='\n').write('\n'.join(rap + ['', 'NON TOUCHES :'] + saut) + '\n')
print(len(rap), 'corriges,', len(saut), 'non touches')
