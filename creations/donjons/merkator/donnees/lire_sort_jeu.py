# Lecture seule : un sort directement dans les bundles du jeu (meme s'il manque au cache d3).
# python -I lire_sort_jeu.py 21491 [autres ids]   -> sort, niveaux, effets (rid resolus), scripts lies
import sys, json, warnings; warnings.filterwarnings('ignore')
sys.path.insert(0, 'C:/DofusLocal/outils/d3/pylib'); sys.path.insert(0, 'C:/DofusLocal/outils/d3')
from d3 import fr
import UnityPy; UnityPy.config.FALLBACK_UNITY_VERSION = '2022.3.10f1'
CONTENT = 'C:/Users/utilisateur/AppData/Local/Ankama/Games/dofus/Dofus_Data/StreamingAssets/Content/Data/'
def charger(nom):
    env = UnityPy.load(CONTENT + nom)
    t = [o for o in env.objects if o.type.name == 'MonoBehaviour'][0].read_typetree()
    refs = {r['rid']: r.get('data') for r in t['references']['RefIds']}
    return refs
def resoudre(v, refs, prof=0):
    if prof > 6: return v
    if isinstance(v, dict):
        if set(v) == {'rid'} and v['rid'] in refs: return resoudre(refs[v['rid']], refs, prof + 1)
        return {k: resoudre(x, refs, prof + 1) for k, x in v.items()}
    if isinstance(v, list): return [resoudre(x, refs, prof + 1) for x in v]
    return v
ids = [int(x) for x in sys.argv[1:]]
SP = charger('data_assets_spellsdataroot.asset.bundle')
LV = charger('data_assets_spelllevelsdataroot.asset.bundle')
SC = charger('data_assets_spellscriptsdataroot.asset.bundle')
out = {}
for d in SP.values():
    if isinstance(d, dict) and d.get('id') in ids:
        s = resoudre(d, SP); s['nom'] = fr(d['nameId']) if d.get('nameId') else None
        s['desc'] = fr(d['descriptionId']) if d.get('descriptionId') else None
        s['niveaux'] = [resoudre(x, LV) for x in LV.values() if isinstance(x, dict) and x.get('spellId') == d['id']]
        out[d['id']] = s
scr = [x for x in SC.values() if isinstance(x, dict) and any(str(i) in json.dumps(x) for i in ids)]
json.dump(dict(sorts=out, scripts=scr), open('sort_jeu_%s.json' % '_'.join(map(str, ids)), 'w', encoding='utf-8'), ensure_ascii=False, indent=1, default=str)
for i, s in out.items(): print(i, s['nom'], '|', s['desc'], '| niveaux', len(s['niveaux']))
print('scripts lies :', len(scr))
