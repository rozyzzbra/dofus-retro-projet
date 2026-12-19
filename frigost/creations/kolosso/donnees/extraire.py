# Lecture seule de Dofus 3 pour le donjon "Cavernes du Kolosso" : textes FR, cartes des salles, icones.
#   python -I extraire.py   -> donnees\textes.json, donnees\map_<id>.json, donnees\icones\<icone>_Sprite.png
import os, sys, json, warnings
warnings.filterwarnings('ignore')
ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, 'C:/DofusLocal/outils/cartes'); sys.path.append('C:/DofusLocal/outils/d3/pylib')
import d3_carte as D
C = 'C:/DofusLocal/outils/d3/cache/'
def T(n): return json.load(open(C + n + '.json', encoding='utf-8'))
fr = T('fr'); F = lambda i: fr.get(str(i), '') if i is not None else ''

MONSTRES = [2883, 2884, 2885, 2886, 2965, 2966, 2986, 2992]
OBJETS = [11180, 11750, 11931, 11932, 11924, 11930, 11922, 11925, 11919, 11927]
SALLES = [61865984, 61867008, 61868032, 61868034, 61868036]
SOUSZONES = [608, 624]

txt = {}
mo = T('monsters'); it = T('items'); sa = T('subareas'); dj = T('dungeons')
for m in MONSTRES: txt['m%d' % m] = F(mo[str(m)]['nameId'])
for o in OBJETS:
    d = it[str(o)]
    txt[str(o)] = dict(nom=F(d['nameId']), desc=F(d.get('descriptionId')), niv=d['level'], type=d['typeId'], icone=d['iconId'])
for s in SOUSZONES: txt['sa%d' % s] = F(sa[str(s)]['nameId'])
txt['donjon'] = F(dj['60']['nameId'])
json.dump(txt, open(os.path.join(ICI, 'textes.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
print('textes', len(txt))

for m in SALLES:
    p = os.path.join(ICI, 'map_%d.json' % m)
    if not os.path.exists(p):
        json.dump(D.charger_d3(m), open(p, 'w', encoding='utf-8'), ensure_ascii=False, default=str)
    print('carte', m)

import UnityPy
UnityPy.config.FALLBACK_UNITY_VERSION = '2022.3.10f1'
B = 'C:/Users/utilisateur/AppData/Local/Ankama/Games/dofus/Dofus_Data/StreamingAssets/Content/Picto/Items/item_assets_2x.bundle'
out = os.path.join(ICI, 'icones'); os.makedirs(out, exist_ok=True)
want = {str(txt[str(o)]['icone']) for o in OBJETS}
for o in UnityPy.load(B).objects:
    if o.type.name != 'Sprite': continue
    d = o.read(); n = d.m_Name
    if n in want or n.split('_')[-1] in want or n.lstrip('0') in want:
        d.image.save(os.path.join(out, '%s_Sprite.png' % n.split('_')[-1].lstrip('0'))); print('icone', n, d.image.size)
