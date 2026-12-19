# Sorts de classe comme Abrak (comparatif 13/12 : sorts-de-classe-differents.csv ; valeurs = sorts du client Abrak, ANKXTRASO_0_S).
#   python -I sorts_classe.py -> sortie/sorts-classe.sql + sortie/sorts-classe.txt (n'installe rien)
# Repris : les vrais reequilibrages. Laisses : ecarts d'ecriture sans effet en jeu (meme effet coupe en deux, effet vide 666,
# id de monstre du Double, relance 63/99 = une fois par combat) et l'effet 788 de Chatiment Vitalesque (125 -> 108 casserait
# le code du serveur, qui reconnait Chatiment Vitalesque a son 125) ; seule sa relance change.
import json, os, subprocess
ICI = os.path.dirname(os.path.abspath(__file__)).replace('\\', '/'); os.makedirs(ICI + '/sortie', exist_ok=True)
S = json.load(open('C:/DofusLocal/travail/abrak-recuperation/textes/retro/ANKXTRASO_0_S.json', encoding='utf-8'))['_Data']['S']
def sql(r):
    x = subprocess.run(['C:/DofusLocal/outils/mariadb/bin/mariadb.exe', '--defaults-extra-file=C:/DofusLocal/secrets/client-starloco.cnf', '--default-character-set=utf8', '-N', '-r', 'starloco_game', '-e', r], capture_output=True); assert x.returncode == 0, x.stderr
    return [l.rstrip('\r').split('\t') for l in x.stdout.decode('utf-8').split('\n') if l]
q = lambda s: "'" + s.replace('\\', '\\\\').replace("'", "''") + "'"
def de(a, b): return '0d0+%d' % a if b in (-1, a, None) else '1d%d+%d' % (b - a + 1, a - 1)

def eff_ab(lst):            # effets Abrak -> [(id, p1, p2, p3, tours)]
    if not lst: return []
    return [(e['0'], -1 if e['1'] is None else e['1'], -1 if e['2'] is None else e['2'], -1 if e['3'] is None else e['3'], e['4'])
            for _, e in sorted(lst.items(), key=lambda k: int(k[0]))]
def ecrire(e, garde=None):  # effet local ; garde = ancien texte (garde chance et forme du de si les valeurs n'ont pas change)
    i, a, b, c, t = e
    if garde:
        f = garde.split(';')
        if (int(f[0]), int(f[1]), int(f[2]), int(f[3])) == (i, a, b, c):
            f[4] = str(t); return ';'.join(f)
        ch = f[5] if len(f) > 5 else '0'
    else: ch = '0'
    s = '%d;%d;%d;%d;%d;%s' % (i, a, b, c, t, ch)
    return s + (';' + de(a, b) if a != -1 and i not in (401, 950, 140, 180, 181, 666) else '')

def maj(champs, n, ab, rap, garder_788=False):
    """champs = niveau local coupe sur ','. n = 0 effets / 1 critiques. Meme nombre d'effets : valeurs d'Abrak, ordre local."""
    loc = [] if champs[n].strip() == '-1' else champs[n].split('|'); abe = eff_ab(ab)
    if len(loc) != len(abe): return False
    neuf = []
    for x, e in zip(loc, abe):
        f = x.split(';')
        if int(f[0]) != e[0]: return False
        if garder_788 and e[0] == 788: e = (e[0], int(f[1])) + e[2:]
        neuf.append(ecrire(e, x))
    if neuf != loc: rap.append('    %s : %s -> %s' % ('effets' if n == 0 else 'critiques', champs[n], '|'.join(neuf))); champs[n] = '|'.join(neuf)
    return True

PLAN = {12: 'auto', 59: 'auto', 89: 'auto', 106: 'auto', 145: 'auto', 170: 'auto', 441: 'relance', 140: 'tout', 138: 'silence'}
SQ = ['SET NAMES utf8;', 'START TRANSACTION;']; rap = []; annule = ['SET NAMES utf8;']
for sid, mode in PLAN.items():
    row = sql('select nom,lvl1,lvl2,lvl3,lvl4,lvl5,lvl6 from sorts where id=%d' % sid)[0]; rap.append('%d %s' % (sid, row[0]))
    annule.append('UPDATE sorts SET %s WHERE id=%d;' % (','.join('lvl%d=%s' % (k, q(row[k])) for k in range(1, 7)), sid))
    for lv in range(1, 7):
        old = row[lv]; ab = S[str(sid)].get('l%d' % lv)
        if old in ('', '-1') or not ab: continue
        c = old.split(',')
        if mode in ('auto', 'relance'):
            if mode == 'auto':
                assert maj(c, 0, ab['0'], rap) and maj(c, 1, ab['1'], rap), (sid, lv)
            if int(c[14]) != ab['14']: rap.append('    niveau %d relance %s -> %d' % (lv, c[14].strip(), ab['14'])); c[14] = ' %d' % ab['14']
        elif mode == 'tout':         # Mot de Reconstitution : effets, critiques, PA, portee, critique, relance d'Abrak
            if not (maj(c, 0, ab['0'], rap) and maj(c, 1, ab['1'], rap)):
                c[0] = '|'.join(ecrire(e) for e in eff_ab(ab['0'])); c[1] = '|'.join(ecrire(e) for e in eff_ab(ab['1'])) or '-1'
                c[15] = ' ' + 'Pa' * (len(eff_ab(ab['0'])) + len(eff_ab(ab['1'])))
                rap.append('    niveau %d : effets %s ; critiques %s ; zones%s' % (lv, c[0], c[1], c[15]))
            for k, a in ((2, 2), (3, 3), (4, 4), (5, 5), (14, 14)):
                if int(c[k]) != ab[str(a)] if isinstance(ab, dict) and str(a) in ab else int(c[k]) != ab[a]:
                    v = ab[str(a)] if str(a) in ab else ab[a]; rap.append('    niveau %d champ %d : %s -> %d' % (lv, k, c[k].strip(), v)); c[k] = ' %d' % v
        elif mode == 'silence':      # Mot de Silence : -PA tout de suite ET au tour suivant (2 effets chez Abrak)
            for n in (0, 1):
                loc = c[n].split('|'); abe = eff_ab(ab[str(n)])
                if len(loc) == 1 and len(abe) == 2:
                    f = loc[0].split(';'); deux = [';'.join(f[:4] + [str(e[4])] + f[5:]) for e in abe]
                    assert all(int(f[0]) == e[0] and int(f[1]) == e[1] for e in abe), (sid, lv, abe)
                    rap.append('    niveau %d %s : %s -> %s' % (lv, 'effets' if n == 0 else 'critiques', c[n], '|'.join(deux))); c[n] = '|'.join(deux)
            z = c[15].strip(); assert len(z) == 4, z; c[15] = ' ' + z[:2] * 2 + z[2:] * 2
        neuf = ','.join(c)
        if neuf != old: SQ.append('UPDATE sorts SET lvl%d=%s WHERE id=%d;' % (lv, q(neuf), sid))
SQ.append('COMMIT;')
open(ICI + '/sortie/sorts-classe.sql', 'w', encoding='utf-8', newline='\n').write('\n'.join(SQ) + '\n')
open(ICI + '/sortie/sorts-classe-annuler.sql', 'w', encoding='utf-8', newline='\n').write('\n'.join(annule) + '\n')
open(ICI + '/sortie/sorts-classe.txt', 'w', encoding='utf-8').write('\n'.join(rap) + '\n'); print('\n'.join(rap)); print(len(SQ) - 3, 'niveaux changes')
