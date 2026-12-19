import struct, json, sys, warnings, glob, os
sys.path.insert(0, "C:/Users/utilisateur/AppData/Local/Temp/claude/s/425531159272/scratchpad/pylib")
warnings.filterwarnings("ignore")
import UnityPy
UnityPy.config.FALLBACK_UNITY_VERSION = '2022.3.10f1'
S = 'C:/Users/utilisateur/AppData/Local/Temp/claude/s/425531159272/scratchpad/'
DATA = 'C:/Users/utilisateur/AppData/Local/Ankama/Games/dofus/Dofus_Data/StreamingAssets/Content/'

# ---- I18n fr
b = open(DATA + 'I18n/fr.bin', 'rb').read()
N = len(b)
recs = []
p = 7
while p + 8 <= N:
    i, o = struct.unpack_from('<II', b, p)
    if o >= N or o < 7:
        break
    recs.append((i, o)); p += 8
tab = {}
for i, o in recs:
    tab.setdefault(i, o)
offs = sorted(set(o for _, o in recs))
import bisect
def fr(k):
    o = tab.get(k)
    if o is None:
        return None
    j = bisect.bisect_right(offs, o)
    end = offs[j] if j < len(offs) else o + 500
    # chaque texte commence par sa longueur (varint), puis l'UTF-8
    n, sh, p = 0, 0, o
    while True:
        c = b[p]; p += 1
        n |= (c & 0x7f) << sh
        if c < 0x80:
            break
        sh += 7
    return b[p:p + n].decode('utf-8', 'replace')

def lire_bundle(nom, cle_script=None):
    env = UnityPy.load(DATA + 'Data/' + nom)
    t = [o for o in env.objects if o.type.name == 'MonoBehaviour'][0].read_typetree()
    return t['references']['RefIds']

if __name__ == '__main__':
    out = {}
    # objets (items) : ids demandes
    ids_objets = set()
    m = json.load(open(S + 'monstres_2850_2854.json', encoding='utf-8'))
    for k in m:
        for d in m[k]['drops']:
            ids_objets.add(d['objectId'])
        for g in m[k]['globalDrops']:
            ids_objets.add(g['objectId'])
        for s in m[k]['souls']:
            ids_objets.add(s['objectId'])
    ids_objets.add(11174)
    items = {}
    for r in lire_bundle('data_assets_itemsdataroot.asset.bundle'):
        d = r.get('data')
        if isinstance(d, dict) and d.get('id') in ids_objets:
            items[d['id']] = d
    res = {}
    for oid in sorted(ids_objets):
        d = items.get(oid, {})
        nid = d.get('nameId')
        res[oid] = {'nom': fr(nid) if nid else None, 'type': d.get('typeId'), 'niveau': d.get('level'), 'panoplie': d.get('panoplyId')}
    json.dump(res, open(S + 'objets_royalmouth.json', 'w', encoding='utf-8'), ensure_ascii=False, indent=1, default=str)
    print('objets', len(res), 'trouves', len(items), flush=True)
    for oid, v in res.items():
        print(' ', oid, v['nom'], 'type', v['type'], 'niv', v['niveau'], 'pan', v['panoplie'], flush=True)
