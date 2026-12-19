# Effets des objets et bonus de panoplie (resolution des rid), + 2 cartes manquantes. Lecture seule.
import sys, json, warnings, glob, os
sys.path.insert(0, "C:/Users/utilisateur/AppData/Local/Temp/claude/s/425531159272/scratchpad/pylib")
sys.path.insert(0, "C:/Users/utilisateur/AppData/Local/Temp/claude/s/425531159272/scratchpad")
warnings.filterwarnings("ignore")
import UnityPy
UnityPy.config.FALLBACK_UNITY_VERSION = '2022.3.10f1'
from extraire_royalmouth import fr, lire_bundle
S = 'C:/Users/utilisateur/AppData/Local/Temp/claude/s/425531159272/scratchpad/'
F = S + 'fouille/'
CONTENT = 'C:/Users/utilisateur/AppData/Local/Ankama/Games/dofus/Dofus_Data/StreamingAssets/Content/'

OBJ = [11571, 11575, 11582, 11584, 12084, 12085, 12086, 12087, 31439, 33734, 11174]
txt_eff = {}
for r in lire_bundle('data_assets_effectsdataroot.asset.bundle'):
    d = r.get('data')
    if isinstance(d, dict) and 'id' in d:
        txt_eff[d['id']] = fr(d['descriptionId']) if d.get('descriptionId') else ''

def un_effet(e):
    a = e.get('effectId', e.get('actionId'))
    t = (txt_eff.get(a) or '').replace('\n', ' ')
    return '%s [%s] %s..%s val %s' % (t[:45], a, e.get('diceNum'), e.get('diceSide'), e.get('value'))

L = ['## Effets des objets']
refs = lire_bundle('data_assets_itemsdataroot.asset.bundle')
par_rid = {r['rid']: r.get('data') for r in refs}
objets = {}
for r in refs:
    d = r.get('data')
    if isinstance(d, dict) and d.get('id') in OBJ and 'possibleEffects' in d:
        effs = [par_rid.get(x['rid']) for x in d['possibleEffects'] if isinstance(x, dict) and 'rid' in x]
        objets[d['id']] = {'nom': fr(d['nameId']), 'niveau': d['level'], 'conditions': d.get('criterions'), 'effets': effs}
        L.append('\n### %d %s (niv %s) %s' % (d['id'], fr(d['nameId']), d['level'], ('conditions : ' + d['criterions']) if d.get('criterions') else ''))
        for e in effs:
            if isinstance(e, dict): L.append('- ' + un_effet(e))

L.append('\n## Bonus de panoplie')
refs = lire_bundle('data_assets_itemsetsdataroot.asset.bundle')
par_rid = {r['rid']: r.get('data') for r in refs}
for r in refs:
    d = r.get('data')
    if isinstance(d, dict) and d.get('id') in (176, 205):
        L.append('\n### %d %s : objets %s' % (d['id'], fr(d['nameId']), d.get('items')))
        for n, b in enumerate(d.get('effects') or d.get('bonuses') or []):
            vals = b.get('values') if isinstance(b, dict) else b
            effs = [par_rid.get(x['rid']) for x in vals or [] if isinstance(x, dict) and 'rid' in x]
            if effs:
                L.append('- %d objets : %s' % (n + 1, ' ; '.join(un_effet(e) for e in effs if isinstance(e, dict))))
json.dump(objets, open(F + 'objets_effets.json', 'w', encoding='utf-8'), ensure_ascii=False, default=str, indent=1)

# cartes 5e salle (54175536) et sortie (55054336)
MANQ = {54175536, 55054336}
for f in [CONTENT + 'Map/Data/mapdata_assets_world_206.bundle', CONTENT + 'Map/Data/mapdata_assets_world_210.bundle']:
    env = UnityPy.load(f)
    for o in env.objects:
        if o.type.name != 'MonoBehaviour':
            continue
        try:
            t = o.read_typetree()
        except Exception:
            continue
        if isinstance(t, dict) and t.get('id') in MANQ:
            json.dump(t, open(S + 'map_%d.json' % t['id'], 'w', encoding='utf-8'), ensure_ascii=False, default=str)
            MANQ.discard(t['id'])
            print('carte', t['id'], 'trouvee', flush=True)
L.append('\nCartes non trouvees dans world_206/210 : %s' % sorted(MANQ))
open(F + 'fouille3_rapport.md', 'w', encoding='utf-8').write('\n'.join(L))
print('ok objets', len(objets), 'manquantes', sorted(MANQ), flush=True)
