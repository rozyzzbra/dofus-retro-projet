# Lecture seule de Dofus 3 : icones des 14 ressources du donjon -> icones\<icone>_Sprite.png
import sys, os, json, warnings; warnings.filterwarnings('ignore')
sys.path.insert(0, 'C:/DofusLocal/outils/d3/pylib'); sys.path.insert(0, 'C:/DofusLocal/outils/d3')
from d3 import T
import UnityPy; UnityPy.config.FALLBACK_UNITY_VERSION = '2022.3.10f1'
ICI = os.path.dirname(os.path.abspath(__file__))
D3 = list(range(11933, 11947))
it = T('items'); want = {str(it[str(i)]['iconId']): i for i in D3}
json.dump({i: it[str(i)]['iconId'] for i in D3}, open(os.path.join(ICI, 'icones_ressources.json'), 'w'))
B = 'C:/Users/utilisateur/AppData/Local/Ankama/Games/dofus/Dofus_Data/StreamingAssets/Content/Picto/Items/item_assets_2x.bundle'
for o in UnityPy.load(B).objects:
    if o.type.name != 'Sprite': continue
    d = o.read(); n = d.m_Name; k = n.split('_')[-1].lstrip('0')
    if k in want:
        d.image.save(os.path.join(ICI, 'icones', '%s_Sprite.png' % k)); print('icone', want[k], n, d.image.size)
