"""aligner.py : aligne des monstres et des sorts du serveur sur Abrak (reference). Faire un dump avant.

  python -I C:/DofusLocal/outils/donjons/aligner.py --monstres 862,259 [--sorts 1053,512] [--base starloco_game] [--essai]
  --monstres : les sorts de chaque grade deviennent exactement ceux d'Abrak (id@niveau). Un sort d'Abrak absent du
               serveur est d'abord cree avec sorts_abrak.py.
  --sorts    : pour chaque niveau, recopie depuis Abrak PA, PO, crit/echec, ligne, LdV, case libre, PO modifiable,
               lancers/tour, /cible, relance, zones, et les parametres des effets (p1 p2 p3 tours) quand la liste
               d'effets a les memes ids dans le meme ordre. Les chances et les des du serveur sont gardes.
"""
import sys, json, subprocess
R = 'C:/DofusLocal/'
args = sys.argv[1:]
def opt(n, d=None): return args[args.index(n) + 1] if n in args else d
BASE = opt('--base', 'starloco_game'); ESSAI = '--essai' in args
MONS = [int(x) for x in (opt('--monstres') or '').split(',') if x]
SORTS = [int(x) for x in (opt('--sorts') or '').split(',') if x]
def ab(n):
    d = json.load(open(R + 'travail/abrak-recuperation/textes/retro/ANKXTRASO_0_%s.json' % n, encoding='utf-8'))['_Data']; return d[next(iter(d))]
S, M = ab('S'), ab('M')
def sql(r, lire=False):
    if ESSAI and not lire: print(r[:300]); return []
    x = subprocess.run([R + 'outils/mariadb/bin/mariadb.exe', '--defaults-extra-file=' + R + 'secrets/client-starloco.cnf',
                        '--default-character-set=utf8', '-N', BASE], input=r.encode('utf-8'), capture_output=True)
    if x.returncode: sys.exit(x.stderr.decode('utf-8', 'replace'))
    return [l.split('\t') for l in x.stdout.decode('utf-8').splitlines() if l]
q = lambda s: "'" + str(s).replace('\\', '\\\\').replace("'", "\\'") + "'"
# ---------------------------------------------------------------- monstres
manquants = set()
for mid in MONS:
    am = M[str(mid)]
    for g in range(1, 13):
        for s in ((am.get('g%d' % g) or {}).get('s') or {}).values():
            if not sql('SELECT id FROM sorts WHERE id=%d' % s['i'], True): manquants.add(s['i'])
if manquants:
    print('sorts Abrak a creer :', sorted(manquants))
    cmd = [sys.executable, '-I', R + 'outils/donjons/sorts_abrak.py'] + [str(x) for x in sorted(manquants)] + ['--base', BASE] + (['--essai'] if ESSAI else [])
    print(subprocess.run(cmd, capture_output=True, text=True).stdout.strip())
for mid in MONS:
    r = sql('SELECT spells FROM monsters WHERE id=%d' % mid, True)
    if not r: print('monstre %d absent du serveur' % mid); continue
    grades = r[0][0].split('|'); am = M[str(mid)]; nv = []
    for g in range(len(grades)):
        ag = am.get('g%d' % (g + 1)) or am.get('g%d' % len([k for k in am if k.startswith('g') and k[1:].isdigit()]))
        nv.append(';'.join('%d@%d' % (s['i'], s['l']) for s in (ag.get('s') or {}).values()))
    if nv != grades:
        sql('UPDATE monsters SET spells=%s WHERE id=%d' % (q('|'.join(nv)), mid)); print('monstre %d : %s -> %s' % (mid, grades[0], nv[0]))
# ---------------------------------------------------------------- sorts (champs)
B = lambda x: 'true' if x else 'false'
for sid in SORTS:
    r = sql('SELECT lvl1,lvl2,lvl3,lvl4,lvl5,lvl6 FROM sorts WHERE id=%d' % sid, True)
    if not r: print('sort %d absent' % sid); continue
    sets = []
    for n, txt in enumerate(r[0], 1):
        a = (S.get(str(sid)) or {}).get('l%d' % n)
        if not a or not txt or txt == '-1': continue
        f = txt.split(',')
        for k in range(2, 15):
            if k == 11 or k >= len(f) or a.get(str(k)) is None: continue
            val = B(a[str(k)]) if isinstance(a[str(k)], bool) else str(a[str(k)])
            f[k] = ' ' + val
        if len(f) > 15 and a.get('15'): f[15] = ' ' + a['15']
        for k in (0, 1):                                   # effets : memes ids dans le meme ordre -> p1 p2 p3 tours d'Abrak
            ae = [e for e in (a.get(str(k)) or {}).values()] if isinstance(a.get(str(k)), dict) else []
            se = f[k].strip().split('|') if f[k].strip() not in ('', '-1') else []
            if ae and len(ae) == len(se) and all(int(x.split(';')[0]) == e['0'] for x, e in zip(se, ae)):
                out = []
                for x, e in zip(se, ae):
                    p = x.split(';')
                    for j in range(1, 5):
                        if j < len(p): p[j] = str(-1 if e.get(str(j)) is None else e[str(j)])
                    out.append(';'.join(p))
                f[k] = ('' if k == 0 else '') + '|'.join(out)
        nt = ','.join(f)
        if nt != txt: sets.append('lvl%d=%s' % (n, q(nt)))
    if sets:
        sql('UPDATE sorts SET %s WHERE id=%d' % (', '.join(sets), sid)); print('sort %d : %d niveau(x) aligne(s)' % (sid, len(sets)))
