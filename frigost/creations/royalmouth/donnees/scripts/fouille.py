# Fouille en lecture seule de toutes les donnees Dofus 3 liees a la Serre du Royalmouth.
import sys, os, glob, json, re, warnings, time
sys.path.insert(0, "C:/Users/utilisateur/AppData/Local/Temp/claude/s/425531159272/scratchpad/pylib")
sys.path.insert(0, "C:/Users/utilisateur/AppData/Local/Temp/claude/s/425531159272/scratchpad")
warnings.filterwarnings("ignore")
import UnityPy
UnityPy.config.FALLBACK_UNITY_VERSION = '2022.3.10f1'
from extraire_royalmouth import fr, b as FRBIN, recs as FRRECS

S = 'C:/Users/utilisateur/AppData/Local/Temp/claude/s/425531159272/scratchpad/fouille/'
os.makedirs(S, exist_ok=True)
DATA = 'C:/Users/utilisateur/AppData/Local/Ankama/Games/dofus/Dofus_Data/StreamingAssets/Content/Data/'

IDS = {2850, 2851, 2852, 2853, 2854,
       55050242, 55052290, 55052288, 55050240, 55053312, 54176049, 54175024,
       11174, 2229, 2356, 32603, 2355, 2230, 2231,
       11571, 11575, 11582, 11584, 11219, 11221, 11182, 11697, 33734, 31439}
CLES_MOTS = re.compile(r'kama|initiative|xp|esquive|dodge', re.I)

def marcher(x, chemin, trouves, cles):
    if isinstance(x, dict):
        for k, v in x.items():
            if isinstance(k, str) and CLES_MOTS.search(k):
                cles.add(k)
            marcher(v, chemin + '.' + str(k), trouves, cles)
    elif isinstance(x, list):
        for i, v in enumerate(x):
            marcher(v, chemin + '[%d]' % i, trouves, cles)
    elif isinstance(x, int) and not isinstance(x, bool) and x in IDS:
        trouves.append((chemin, x))

resultats = {}
cles_par_classe = {}
debut = time.time()
for f in sorted(glob.glob(DATA + 'data_assets_*.bundle')):
    nom = os.path.basename(f).replace('data_assets_', '').replace('dataroot.asset.bundle', '')
    try:
        env = UnityPy.load(f)
        objs = [o for o in env.objects if o.type.name == 'MonoBehaviour']
    except Exception as e:
        print('ERR', nom, e, flush=True)
        continue
    for o in objs:
        try:
            t = o.read_typetree()
        except Exception:
            continue
        if not isinstance(t, dict):
            continue
        refs = t.get('references', {}).get('RefIds', []) if isinstance(t.get('references'), dict) else []
        if not refs:
            refs = [{'type': {'class': 'racine'}, 'data': t}]
        for r in refs:
            d = r.get('data')
            classe = (r.get('type') or {}).get('class', '?')
            if not isinstance(d, (dict, list)):
                continue
            trouves, cles = [], set()
            marcher(d, '', trouves, cles)
            if cles:
                cles_par_classe.setdefault(nom + ':' + classe, set()).update(cles)
            if trouves:
                resultats.setdefault(nom, []).append({'classe': classe, 'id': d.get('id') if isinstance(d, dict) else None,
                                                     'trouves': trouves[:20], 'data': d})
    if nom in resultats:
        print('OK', nom, len(resultats[nom]), 'objets', flush=True)

# sauvegarde
for nom, L in resultats.items():
    json.dump(L, open(S + 'ref_%s.json' % nom, 'w', encoding='utf-8'), ensure_ascii=False, default=str)
json.dump({k: sorted(v) for k, v in cles_par_classe.items()}, open(S + 'cles_kamas_init_xp.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

# textes FR contenant les mots du donjon
mots = [w.encode() for w in ['mouth', 'Serre du Royal', 'Royalmouth']]
offs = sorted(set(o for _, o in FRRECS))
import bisect
textes = {}
for i, o in FRRECS:
    j = bisect.bisect_right(offs, o)
    fin = offs[j] if j < len(offs) else o + 500
    s = FRBIN[o:min(fin, o + 3000)]
    if any(m in s for m in mots):
        textes[i] = s.decode('utf-8', 'replace')
json.dump(textes, open(S + 'textes_fr.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('textes', len(textes), flush=True)
print('FIN', round(time.time() - debut), 's', flush=True)
