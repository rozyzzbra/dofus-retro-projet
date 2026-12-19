"""Lecture seule : monstres Abrak absents chez moi -> candidats, sorts, sprites. python -I analyse.py"""
import json, csv, os, collections, unicodedata, re
R = 'C:/DofusLocal/travail/abrak-recuperation/textes/retro/'
L = lambda n: json.load(open(R + n, encoding='utf-8'))['_Data']
M = L('ANKXTRASO_0_M.json')['M']; MA = L('ANKXTRASO_0_MA.json')['MA']; S = L('ANKXTRASO_0_S.json')['S']
def norm(s): return re.sub(r'[^a-z0-9]', '', unicodedata.normalize('NFKD', s).encode('ascii', 'ignore').decode().lower().replace('?', ''))
tsv = lambda f: list(csv.reader(open('donnees/' + f, encoding='utf-8'), delimiter='\t'))[1:]
loc = {int(r[0]): r for r in tsv('monstres_locaux.tsv') if r and r[0].isdigit()}; noms = {norm(r[1]) for r in loc.values()}
sorts = {int(r[0]) for r in tsv('sorts_locaux.tsv') if r and r[0].isdigit()}
SPR = [p + '/resources/app/retroclient/clips/sprites/' for p in ('C:/RetroClient/overlay-local', 'C:/RetroClient/dist/windows')]
gfx_ok = {int(f[:-4]) for d in SPR for f in os.listdir(d) if f[:-4].isdigit()}
COMP = 'C:/extraction/abrak_brut/assets/sprites/compact/'
gfx_ab = {int(f) for f in os.listdir(COMP) if f.isdigit()}
EXCL = ('chocolat', 'kanniboul', 'kwakwa', 'pwak', 'maisonfantome')
def zone(m):
    a = list((m.get('spawn') or {}).get('a', {}).values())
    if not a: return ''
    s = MA['sa'].get(str(a[0]), {}); return '%s / %s' % (MA['a'].get(str(s.get('a')), {}).get('n', '?'), s.get('n', '?'))
grades = lambda m: [m[k] for k in ('g1', 'g2', 'g3', 'g4', 'g5', 'g6') if isinstance(m.get(k), dict)]
out = collections.defaultdict(list)
for i, m in M.items():
    i = int(i)
    if i in loc: continue
    z = zone(m); cle = norm(m['n'] + z)
    if any(e in cle for e in EXCL): out['exclu'].append(i); continue
    if norm(m['n']) in noms: out['doublon_nom'].append(i); continue
    if not grades(m) or 'lp' not in grades(m)[0]: out['stats_cachees'].append(i); continue
    out['ok'].append(i)
ok = out['ok']
sp = collections.Counter(s['i'] for i in ok for g in grades(M[str(i)]) for s in (g.get('s') or {}).values())
manq = [s for s in sp if s not in sorts]
print({k: len(v) for k, v in out.items()})
print('sorts utilises', len(sp), 'absents chez moi', len(manq), 'dont dans S Abrak', sum(1 for s in manq if str(s) in S))
g = collections.Counter('local' if M[str(i)]['g'] in gfx_ok else ('abrak' if M[str(i)]['g'] in gfx_ab else 'aucun') for i in ok)
print('sprites', g, 'gfx a convertir', len({M[str(i)]['g'] for i in ok if M[str(i)]['g'] not in gfx_ok and M[str(i)]['g'] in gfx_ab}))
print('sans sprite:', [(i, M[str(i)]['n'], M[str(i)]['g']) for i in ok if M[str(i)]['g'] not in gfx_ok and M[str(i)]['g'] not in gfx_ab][:30])
json.dump(out, open('donnees/tri.json', 'w'))
