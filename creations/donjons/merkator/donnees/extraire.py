# Lecture seule de Dofus 3 -> donnees\ du donjon (a relancer seulement apres une maj du jeu).
#   textes.json  : objets (nom, desc, type, niveau, icone, effets resolus), panoplies (nom, objets, bonus), butin des monstres
#   icones\<icone>_Sprite.png : icones des objets
# Reutilisable : changer seulement le bloc PARAMETRES.
# python -I extraire.py
import sys, os, json, warnings; warnings.filterwarnings('ignore')
sys.path.insert(0, 'C:/DofusLocal/outils/d3/pylib'); sys.path.insert(0, 'C:/DofusLocal/outils/d3')
from d3 import T, fr
import UnityPy; UnityPy.config.FALLBACK_UNITY_VERSION = '2022.3.10f1'
ICI = os.path.dirname(os.path.abspath(__file__))

# ---------------------------------------------------------------- PARAMETRES
MONSTRES = [3534, 3535, 3538, 3539, 3540, 3541, 3542, 3543, 3544]
PANOPLIES = [318, 319, 320]
OBJETS_EN_PLUS = [14870, 14818, 17801, 20162, 18043]   # clef, ressource commune du donjon, bouclier du boss
SOUS_ZONE = 807
# ----------------------------------------------------------------

CONTENT = 'C:/Users/utilisateur/AppData/Local/Ankama/Games/dofus/Dofus_Data/StreamingAssets/Content/'
def refs(nom):
    env = UnityPy.load(CONTENT + 'Data/' + nom)
    t = [o for o in env.objects if o.type.name == 'MonoBehaviour'][0].read_typetree()
    return {r['rid']: r.get('data') for r in t['references']['RefIds']}
def eff(e): return dict(id=e.get('effectId', e.get('actionId')), min=e.get('diceNum'), max=e.get('diceSide'), val=e.get('value'))

it, se, mo, rc = T('items'), T('itemsets'), T('monsters'), T('recipes')
out = dict(objets={}, panoplies={}, butin={}, monstres={}, sous_zone=fr(T('subareas')[str(SOUS_ZONE)]['nameId']))

ids = set(OBJETS_EN_PLUS)
for sid in PANOPLIES: ids |= set(se[str(sid)]['items'])
for m in MONSTRES:
    out['monstres'][m] = fr(mo[str(m)]['nameId'])
    out['butin'][m] = [dict(objet=d['objectId'], pc=d['percentDropsForGrades'], nom=fr(it[str(d['objectId'])]['nameId']))
                       for d in mo[str(m)]['drops']]
    ids |= {d['objectId'] for d in mo[str(m)]['drops']}
recettes = {r['resultId']: r for r in rc.values()}
for r in list(recettes.values()):
    if r['resultId'] in ids: ids |= set(r['ingredientIds'])

R_IT = refs('data_assets_itemsdataroot.asset.bundle')
for i in sorted(ids):
    d = it[str(i)]
    r = recettes.get(i)
    out['objets'][i] = dict(nom=fr(d['nameId']), desc=fr(d['descriptionId']) or '', type=d['typeId'], niv=d['level'],
                            poids=d['realWeight'], icone=d['iconId'], pano=d.get('itemSetId', -1),
                            effets=[eff(R_IT[x['rid']]) for x in d.get('possibleEffects') or [] if R_IT.get(x.get('rid'))],
                            recette=None if not r else dict(metier=r['jobId'], skill=r['skillId'],
                                                            ing=list(zip(r['ingredientIds'], r['quantities']))))
R_SE = refs('data_assets_itemsetsdataroot.asset.bundle')
for sid in PANOPLIES:
    s = se[str(sid)]
    out['panoplies'][sid] = dict(nom=fr(s['nameId']), objets=s['items'],
                                 bonus=[[eff(R_SE[x['rid']]) for x in b.get('values') or [] if R_SE.get(x.get('rid'))] for b in s['effects']])
json.dump(out, open(os.path.join(ICI, 'textes.json'), 'w', encoding='utf-8'), ensure_ascii=False, indent=1)

# icones
os.makedirs(os.path.join(ICI, 'icones'), exist_ok=True)
want = {str(o['icone']) for o in out['objets'].values()}
B = CONTENT + 'Picto/Items/item_assets_2x.bundle'
n = 0
for o in UnityPy.load(B).objects:
    if o.type.name != 'Sprite': continue
    d = o.read(); k = d.m_Name.split('_')[-1].lstrip('0')
    if k in want:
        d.image.save(os.path.join(ICI, 'icones', '%s_Sprite.png' % k)); n += 1
print('ok : %d objets, %d panoplies, %d icones' % (len(out['objets']), len(out['panoplies']), n))
