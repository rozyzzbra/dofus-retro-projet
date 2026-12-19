"""d3cache.py : construit une fois le cache local des donnees Dofus 3 (LECTURE SEULE du dossier du jeu).

  python -I d3cache.py            tables + textes FR (rapide)
  python -I d3cache.py --cartes   + index des cartes (id carte -> bundle), long (~535 Mo a lire)

Sortie : C:\\DofusLocal\\outils\\d3\\cache\\ (<table>.json = {id: donnees}, fr.json = {id texte: texte},
cartes_index.json = {id carte: [bundle, path_id]}). N'affiche que des compteurs.
"""
import sys, os, json, struct, bisect, glob, warnings, time
ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.append(os.path.join(ICI, 'pylib'))
warnings.filterwarnings('ignore')
import UnityPy
UnityPy.config.FALLBACK_UNITY_VERSION = '2022.3.10f1'

JEU = 'C:/Users/utilisateur/AppData/Local/Ankama/Games/dofus/Dofus_Data/StreamingAssets/Content/'
CACHE = os.path.join(ICI, 'cache'); os.makedirs(CACHE, exist_ok=True)
TABLES = ['monsters', 'monsterraces', 'monstersuperraces', 'monsterminibosses', 'spells', 'spelllevels', 'spellstates',
          'spelltypes', 'spellvariants', 'spellscripts', 'effects', 'items', 'itemsets', 'itemtypes', 'itemsupertypes',
          'recipes', 'dungeons', 'mapsinformation', 'mapscoordinates', 'mapreferences', 'subareas', 'areas', 'superareas',
          'npcs', 'npcactions', 'npcmessages', 'quests', 'queststeps', 'questobjectives', 'jobs', 'skills', 'interactives',
          'characteristics', 'randomdropgroups', 'luaformulas', 'appearances']


def textes_fr():
    b = open(JEU + 'I18n/fr.bin', 'rb').read(); N = len(b); recs = []; p = 7
    while p + 8 <= N:
        i, o = struct.unpack_from('<II', b, p)
        if o >= N or o < 7: break
        recs.append((i, o)); p += 8
    out = {}
    for i, o in recs:
        if str(i) in out: continue
        n, sh, q = 0, 0, o
        while True:
            c = b[q]; q += 1; n |= (c & 0x7f) << sh
            if c < 0x80: break
            sh += 7
        out[str(i)] = b[q:q + n].decode('utf-8', 'replace')
    return out


def table(nom):
    env = UnityPy.load(JEU + 'Data/data_assets_%sdataroot.asset.bundle' % nom)
    t = [o for o in env.objects if o.type.name == 'MonoBehaviour'][0].read_typetree()
    out, liste = {}, []
    for r in t['references']['RefIds']:
        d = r.get('data')
        if not isinstance(d, dict): continue
        if 'id' in d: out[str(d['id'])] = d
        else: liste.append(d)
    return out if out else {str(i): d for i, d in enumerate(liste)}


def ecrire(nom, obj):
    with open(os.path.join(CACHE, nom + '.json'), 'w', encoding='utf-8') as f:
        json.dump(obj, f, ensure_ascii=False, default=str, separators=(',', ':'))


if __name__ == '__main__':
    t0 = time.time()
    fr = textes_fr(); ecrire('fr', fr); print('fr', len(fr), 'textes', flush=True)
    for nom in TABLES:
        try:
            d = table(nom); ecrire(nom, d); print(nom, len(d), flush=True)
        except Exception as e:
            print(nom, 'ERREUR', e, flush=True)
    if '--cartes' in sys.argv:
        index = {}
        fichiers = sorted(glob.glob(JEU + 'Map/Data/mapdata_assets_world_*.bundle'))
        for k, f in enumerate(fichiers):
            try:
                env = UnityPy.load(f)
                for o in env.objects:
                    if o.type.name != 'MonoBehaviour': continue
                    try: t = o.read_typetree()
                    except Exception: continue
                    if isinstance(t, dict) and isinstance(t.get('id'), int) and 'cellsData' in t:
                        index[str(t['id'])] = [os.path.basename(f), o.path_id]
            except Exception as e:
                print('ERREUR', os.path.basename(f), e, flush=True)
            if k % 50 == 0: print('cartes', k, '/', len(fichiers), len(index), flush=True)
        ecrire('cartes_index', index); print('cartes_index', len(index), flush=True)
    print('fini en %d s' % (time.time() - t0))
