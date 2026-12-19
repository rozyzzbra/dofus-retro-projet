"""sorts_abrak.py : ajoute au serveur des sorts d'Abrak absents (table sorts) et les donne aux monstres comme chez Abrak.

Usage : python -I C:/DofusLocal/outils/donjons/sorts_abrak.py 4163 4167 4168 [--monstres 1072,1085,...] [--base starloco_game] [--essai]
  - sorts : convertis depuis travail/abrak-recuperation/textes/retro/ANKXTRASO_0_S.json (un sort deja present n'est pas touche)
  - --monstres : ajoute a ces monstres les sorts listes qu'Abrak leur donne (meme niveau par grade qu'Abrak)
  - --essai : affiche le SQL sans rien appliquer. Faire un dump avant (outils/base/dump.sh).
"""
import sys, json, subprocess
R = 'C:/DofusLocal/'
args = sys.argv[1:]
def opt(n, d=None): return args[args.index(n) + 1] if n in args else d
BASE = opt('--base', 'starloco_game'); ESSAI = '--essai' in args
MONS = [int(x) for x in (opt('--monstres') or '').split(',') if x]
IDS = [int(a) for a in args if a.isdigit() and a not in (opt('--monstres') or '', opt('--base') or '')]
def ab(n):
    d = json.load(open(R + 'travail/abrak-recuperation/textes/retro/ANKXTRASO_0_%s.json' % n, encoding='utf-8'))['_Data']; return d[next(iter(d))]
S, M = ab('S'), ab('M')
NOMS = {4163: 'Trêve', 4167: 'Attaque Nuageuse', 4168: 'Glyphe Enflammé'}   # accents perdus cote Abrak
def sql(r, lire=False):
    if ESSAI and not lire: print(r); return []
    x = subprocess.run([R + 'outils/mariadb/bin/mariadb.exe', '--defaults-extra-file=' + R + 'secrets/client-starloco.cnf',
                        '--default-character-set=utf8', '-N', BASE], input=r.encode('utf-8'), capture_output=True)
    if x.returncode: sys.exit(x.stderr.decode('utf-8', 'replace'))
    return [l.split('\t') for l in x.stdout.decode('utf-8').splitlines() if l]
q = lambda s: "'" + str(s).replace('\\', '\\\\').replace("'", "\\'") + "'"
v = lambda x: -1 if x is None else x
def effets(d):
    if not isinstance(d, dict) or not d: return '-1'
    out = []
    for e in d.values():
        f = [v(e.get(str(k))) for k in range(6)]
        out.append(';'.join(map(str, f)) + (';' + e['6'] if e.get('6') else ''))
    return '|'.join(out)
b = lambda x: 'true' if x else 'false'
etats = lambda d: '; '.join(str(x) for x in d.values()) if isinstance(d, dict) and d else '-1'
def niveau(l):
    if not l: return '-1'
    # meme format que les sorts du serveur : "effets,crit, PA, ..., relance, zones,etatsRequis,etatsInterdits, x, bool"
    milieu = ', '.join([effets(l.get('1'))] + [str(v(l.get(str(k)))) for k in range(2, 7)] +
                       [b(l.get(str(k))) for k in range(7, 11)] + [str(v(l.get(str(k)))) for k in range(11, 15)] + [l.get('15') or ''])
    return '%s,%s,%s,%s, %s, %s' % (effets(l.get('0')), milieu, etats(l.get('16')), etats(l.get('17')), v(l.get('18')), b(l.get('19')))
def type_ia(l):   # 0 attaque, 1 buff, 5 piege/glyphe, -1 invocation
    ids = [e['0'] for e in (l.get('0') or {}).values()]
    if any(i in (400, 401, 402) for i in ids): return 5   # piege / glyphe (IA2 : tryTrap)
    if any(i in (180, 181, 185, 405) for i in ids): return -1
    if any(91 <= i <= 100 or i in (82, 141) for i in ids): return 0
    return 1
for sid in IDS:
    if sql('SELECT id FROM sorts WHERE id=%d' % sid, True): print('sort %d deja present : pas touche' % sid); continue
    a = S[str(sid)]; lv = [niveau(a.get('l%d' % n)) for n in range(1, 7)]
    nom = NOMS.get(sid, a['n'].replace('\ufffd', 'e').strip())
    sql('INSERT INTO sorts (id,nom,sprite,spriteInfos,lvl1,lvl2,lvl3,lvl4,lvl5,lvl6,effectTarget,type,duration,invalid_state,needed_state) '
        'VALUES (%d,%s,-1,%s,%s,%s,%s,%s,%s,%s,%s,%d,0,%s,%s)' % (sid, q(nom), q('0,0,0'), *map(q, lv), q('0'),
                                                                    type_ia(a.get('l1') or {}), q(''), q('')))
    print('sort %d %s ajoute (type IA %d)' % (sid, nom, type_ia(a.get('l1') or {})))
for mid in MONS:
    r = sql('SELECT spells FROM monsters WHERE id=%d' % mid, True)
    if not r: print('monstre %d absent' % mid); continue
    grades = r[0][0].split('|'); am = M[str(mid)]; nv = []
    for g, txt in enumerate(grades):
        ag = am.get('g%d' % (g + 1)) or {}
        ajout = ['%d@%d' % (s['i'], s['l']) for s in (ag.get('s') or {}).values() if s['i'] in IDS and '%d@' % s['i'] not in txt]
        nv.append(';'.join([x for x in [txt] + ajout if x]))
    if nv != grades:
        sql('UPDATE monsters SET spells=%s WHERE id=%d' % (q('|'.join(nv)), mid)); print('monstre %d : %s' % (mid, nv[0]))
