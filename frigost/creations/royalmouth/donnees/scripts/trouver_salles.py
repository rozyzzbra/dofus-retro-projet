import os, json, glob, sys
sys.path.insert(0, "C:/Users/utilisateur/AppData/Local/Temp/claude/s/425531159272/scratchpad/pylib")
import UnityPy
UnityPy.config.FALLBACK_UNITY_VERSION = '2022.3.10f1'
import warnings
warnings.filterwarnings("ignore")

CIBLES = {55050242, 55052290, 55052288, 55050240, 55053312, 54176049, 54175024}
D = 'C:/Users/utilisateur/AppData/Local/Ankama/Games/dofus/Dofus_Data/StreamingAssets/Content/Map/Data/'
trouve = {}
for f in sorted(glob.glob(D + 'mapdata_assets_world_*.bundle')):
    try:
        env = UnityPy.load(f)
    except Exception as e:
        print('ERR', f, e, flush=True)
        continue
    for o in env.objects:
        if o.type.name != 'MonoBehaviour':
            continue
        try:
            t = o.read_typetree()
        except Exception:
            continue
        if not isinstance(t, dict):
            continue
        mid = t.get('id')
        if mid in CIBLES:
            trouve[str(mid)] = {'bundle': os.path.basename(f), 'pathid': o.path_id, 'keys': list(t.keys())}
            print('TROUVE', mid, os.path.basename(f), flush=True)
            # sauvegarde le contenu complet
            out = 'C:/Users/utilisateur/AppData/Local/Temp/claude/s/425531159272/scratchpad/map_%s.json' % mid
            json.dump(t, open(out, 'w', encoding='utf-8'), ensure_ascii=False, default=str)
    if len(trouve) == len(CIBLES):
        break
json.dump(trouve, open('C:/Users/utilisateur/AppData/Local/Temp/claude/s/425531159272/scratchpad/trouve_maps.json', 'w'), indent=1)
print('FIN', len(trouve), 'sur', len(CIBLES), flush=True)
