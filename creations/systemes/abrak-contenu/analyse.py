# Mesure ce qui manque (monstres, objets, sprites) : lecture seule.
import json, os, csv, collections, sys
csv.field_size_limit(10**9)
TX = 'C:/DofusLocal/travail/abrak-recuperation/textes/retro/'; T = 'C:/DofusLocal/travail/abrak-export-20261214/'
def ab(n):
    d = json.load(open(TX + n + '.json', encoding='utf-8'))['_Data']; return d[next(iter(d))]
def tsv(n):
    l = open(T + n + '.tsv', 'rb').read().decode('utf-8').split('\n'); h = l[0].rstrip('\r').split('\t')
    return [dict(zip(h, x.rstrip('\r').split('\t'))) for x in l[1:] if x.strip()]
I = ab('ANKXTRASO_0_I'); AU = {int(k): v for k, v in I['u'].items()}; ISTA = ab('ANKXTRASO_0_ISTA'); OFI = ab('TEMPANKXTRASO_ofc_I')
OFU = {int(k) for k in OFI['u']}
loc = {int(r['id']) for r in tsv('item_template')}
abs_ = sorted(set(AU) - loc)
CL = 'C:/RetroClient/dist/windows/resources/app/retroclient/'
ico = lambda v: os.path.exists(CL + 'clips/items/%s/%s.swf' % (v.get('t'), v.get('g')))
c = collections.Counter()
for i in abs_:
    v = AU[i]; c['total'] += 1; c['officiel' if i in OFU else 'abrak'] += 1
    c['stats' if str(i) in ISTA else 'sans_stats'] += 1; c['icone_ok' if ico(v) else 'icone_manque'] += 1
print('objets', dict(c))
tn = {int(k): v.get('n') for k, v in I['t'].items()}
print(collections.Counter(tn.get(AU[i].get('t')) for i in abs_ if i not in OFU).most_common(25))
M = {int(k): v for k, v in ab('ANKXTRASO_0_M').items()}; OM = {int(k) for k in ab('TEMPANKXTRASO_ofc_M')}
lm = {int(r['id']) for r in tsv('monsters')}
am = sorted(set(M) - lm); c = collections.Counter()
spr = lambda g: os.path.exists(CL + 'clips/sprites/%s.swf' % g)
for i in am:
    v = M[i]; c['total'] += 1; c['officiel' if i in OM else 'abrak'] += 1
    c['sprite_ok' if spr(v.get('g')) else 'sprite_manque'] += 1
    sp = v.get('spawn') or {}; c['zone' if (sp.get('sa') or sp.get('a') or sp.get('m')) else 'sans_zone'] += 1
    c['pv_ok' if (v.get('g1') or {}).get('lp') else 'pv_cache'] += 1
print('monstres', dict(c))
print('gfx manquants distincts', len({M[i].get('g') for i in am if not spr(M[i].get('g'))}))
print(collections.Counter(M[i]['n'].split(' ')[-1] for i in am).most_common(15))
