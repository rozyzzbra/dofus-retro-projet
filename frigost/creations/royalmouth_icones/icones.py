# Icones Dofus 3 (converties en icones Retro HD) pour la clef et les 10 ressources de la Serre du Royalmouth.
# Ne modifie pas royalmouth/generer.py : surcharge g: cote client via dofus.LangIconesRoyalmouth (branchee en dernier dans DofusTranslator).
#   python -I icones.py --essai  -> extrait + convertit dans sortie\ + planche.png, n'installe rien
#   python -I icones.py          -> sauvegarde puis installe (clips overlay + dist, .as, branchement)
import sys, os, json, shutil, datetime, warnings; warnings.filterwarnings('ignore')
sys.path.insert(0, 'C:/DofusLocal/outils/d3/pylib'); sys.path.insert(0, 'C:/DofusLocal/outils/d3'); sys.path.append('C:/DofusLocal/outils/icones')
from d3 import T
from icone_hd import icone_swf
import UnityPy; UnityPy.config.FALLBACK_UNITY_VERSION = '2022.3.10f1'
from PIL import Image
ESSAI = '--essai' in sys.argv
ICI = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(ICI, 'sortie'); PNG = os.path.join(ICI, 'png')
CLIENTS = ['C:/RetroClient/overlay-local/resources/app/retroclient/', 'C:/RetroClient/dist/windows/resources/app/retroclient/']
AS = 'C:/RetroClient/src/classes/dofus/LangIconesRoyalmouth.as'
TR = 'C:/RetroClient/src/classes/dofus/utils/DofusTranslator.as'
# id Retro : (id Dofus 3, type Retro)
OBJ = {11174: (11174, 84), 20410: (11117, 57), 20411: (11118, 47), 20412: (11122, 47), 20413: (11121, 109), 20414: (11136, 57),
       20415: (11135, 65), 20416: (11119, 106), 20417: (11120, 56), 20418: (11221, 57), 20419: (11219, 65)}
ICONE = {oid: 980 + k for k, oid in enumerate(sorted(OBJ))}
for oid, (d3, t) in OBJ.items():
    for c in CLIENTS:
        assert not os.path.exists(c + 'clips/items/%d/%d.swf' % (t, ICONE[oid])) or not ESSAI and os.path.exists(os.path.join(OUT, 'clips/items/%d/%d.swf' % (t, ICONE[oid]))), ('icone deja prise', t, ICONE[oid])
it = T('items'); want = {str(it[str(d3)]['iconId']): oid for oid, (d3, t) in OBJ.items()}
os.makedirs(PNG, exist_ok=True)
B = 'C:/Users/utilisateur/AppData/Local/Ankama/Games/dofus/Dofus_Data/StreamingAssets/Content/Picto/Items/item_assets_2x.bundle'
trouve = {}
for o in UnityPy.load(B).objects:
    if o.type.name != 'Sprite': continue
    d = o.read(); k = d.m_Name.split('_')[-1].lstrip('0')
    if k in want and want[k] not in trouve:
        p = os.path.join(PNG, '%d.png' % want[k]); d.image.save(p); trouve[want[k]] = p
manque = sorted(set(OBJ) - set(trouve)); assert not manque, ('icones Dofus 3 introuvables', manque)
planche = Image.new('RGBA', (len(OBJ) * 100, 100), (40, 40, 40, 255))
for i, oid in enumerate(sorted(OBJ)):
    t = OBJ[oid][1]; d = os.path.join(OUT, 'clips', 'items', str(t)); os.makedirs(d, exist_ok=True)
    icone_swf(trouve[oid], os.path.join(d, '%d.swf' % ICONE[oid]))
    im = Image.open(trouve[oid]).convert('RGBA'); im.thumbnail((96, 96)); planche.paste(im, (i * 100 + 2, 2), im)
    print(oid, 'D3', OBJ[oid][0], '-> clips/items/%d/%d.swf' % (t, ICONE[oid]))
planche.save(os.path.join(ICI, 'planche.png'))
lignes = '\n'.join('               if(o.u[%d] != undefined)\n               {\n                  o.u[%d].g = %d;\n               }' % (oid, oid, ICONE[oid]) for oid in sorted(OBJ))
src = '''// Icones Dofus 3 de la clef et des ressources de la Serre du Royalmouth (surcharge g: de LangRoyalmouth).
// Genere par C:\\\\DofusLocal\\\\creations\\\\frigost\\\\royalmouth_icones\\\\icones.py : ne pas modifier a la main.
class dofus.LangIconesRoyalmouth
{
   function LangIconesRoyalmouth()
   {
   }
   static function appliquer(sKey, o)
   {
      if(o == undefined || o == null)
      {
         return undefined;
      }
      if(sKey == "I")
      {
         if(o.u != undefined)
         {
%s
         }
      }
   }
}
''' % lignes
open(os.path.join(OUT, 'LangIconesRoyalmouth.as'), 'w', encoding='utf-8', newline='\n').write(src)
if ESSAI: print('ESSAI : rien installe ->', OUT); sys.exit()
SV = 'C:/DofusLocal/sauvegardes/installs/' + datetime.datetime.now().strftime('%Y%m%d-%H%M%S') + '-icones-royalmouth/'
os.makedirs(SV); shutil.copy2(TR, SV)
for oid, (d3, t) in OBJ.items():
    for c in CLIENTS:
        dd = c + 'clips/items/%d/' % t; os.makedirs(dd, exist_ok=True)
        shutil.copy2(os.path.join(OUT, 'clips/items/%d/%d.swf' % (t, ICONE[oid])), dd)
shutil.copy2(os.path.join(OUT, 'LangIconesRoyalmouth.as'), AS)
t = open(TR, 'rb').read()
if b'LangIconesRoyalmouth' not in t:
    a = b'      dofus.LangObjetsAbrak.appliquer(sKey,_loc7_);\n'; assert t.count(a) == 1
    t = t.replace(a, a + b'      dofus.LangIconesRoyalmouth.appliquer(sKey,_loc7_);\n'); open(TR, 'wb').write(t)
print('installe ; sauvegarde', SV)
