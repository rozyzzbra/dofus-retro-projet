# Client : les sorts de classe changes par sorts_classe.py (valeurs lues dans la base, apres installation) -> LangSortsClasse.as
#   python -I lang_sorts.py -> sortie/LangSortsClasse.as (copie dans C:\RetroClient\src\classes\dofus\ par l'appelant)
# Les effets gardent la forme du client (clone de l'effet existant du meme id) ; PA, portee, critique, relance et zones suivent le serveur.
import os, subprocess
ICI = os.path.dirname(os.path.abspath(__file__)).replace('\\', '/')
IDS = [12, 59, 89, 106, 145, 170, 441, 140, 138]
def sql(r):
    x = subprocess.run(['C:/DofusLocal/outils/mariadb/bin/mariadb.exe', '--defaults-extra-file=C:/DofusLocal/secrets/client-starloco.cnf', '--default-character-set=utf8', '-N', '-r', 'starloco_game', '-e', r], capture_output=True); assert x.returncode == 0, x.stderr
    return [l.rstrip('\r').split('\t') for l in x.stdout.decode('utf-8').split('\n') if l]
n = lambda v: 'null' if int(v) == -1 else str(int(v))
def effets(txt, ref):
    if txt.strip() == '-1': return 'null'
    out = []
    for e in txt.strip().split('|'):
        f = e.split(';'); de = f[6] if len(f) > 6 else ''
        out.append('dofus.LangSortsClasse.E(%s,%s,%s,%s,%s,%s,"%s")' % (ref, int(f[0]), n(f[1]), n(f[2]), n(f[3]), int(f[4]), de))
    return '[' + ','.join(out) + ']'
L = []
for sid in IDS:
    row = sql('select lvl1,lvl2,lvl3,lvl4,lvl5,lvl6 from sorts where id=%d' % sid)[0]
    L.append('            if(o[%d] != undefined)\n            {' % sid)
    for lv, t in enumerate(row, 1):
        if t in ('', '-1'): continue
        c = t.split(','); v = 'o[%d].l%d' % (sid, lv)
        L.append('               if(%s != undefined)\n               {' % v)
        L.append('                  %s[0] = %s;' % (v, effets(c[0], v + '[0]')))
        L.append('                  %s[1] = %s;' % (v, effets(c[1], v + '[1]')))
        for k in (2, 3, 4, 5, 14):
            L.append('                  %s[%d] = %d;' % (v, k, int(c[k])))
        L.append('                  %s[15] = "%s";' % (v, c[15].strip()))
        L.append('               }')
    L.append('            }')
AS = '''// Sorts de classe reequilibres comme Abrak (serveur : creations\\systemes\\abrak-contenu\\sorts_classe.py). Genere par lang_sorts.py : ne pas modifier a la main.
class dofus.LangSortsClasse
{
   static var _oFait = {};
   function LangSortsClasse()
   {
   }
   static function E(a, id, p1, p2, p3, t, de)
   {
      var _loc2_ = undefined;
      var _loc3_ = 0;
      while(a != undefined && a != null && _loc3_ < a.length)
      {
         if(a[_loc3_][0] == id)
         {
            _loc2_ = a[_loc3_].slice();
            break;
         }
         _loc3_ = _loc3_ + 1;
      }
      if(_loc2_ == undefined)
      {
         _loc2_ = [id,null,null,null,0,0,"",true,""];
      }
      _loc2_[0] = id;
      _loc2_[1] = p1;
      _loc2_[2] = p2;
      _loc2_[3] = p3;
      _loc2_[4] = t;
      if(de != "")
      {
         _loc2_[8] = de;
      }
      return _loc2_;
   }
   static function appliquer(sKey, o)
   {
      if(o == undefined || o == null || sKey != "S")
      {
         return undefined;
      }
      if(dofus.LangSortsClasse._oFait[sKey] == o)
      {
         return undefined;
      }
      dofus.LangSortsClasse._oFait[sKey] = o;
''' + '\n'.join(L) + '''
   }
}
'''
os.makedirs(ICI + '/sortie', exist_ok=True)
open(ICI + '/sortie/LangSortsClasse.as', 'w', encoding='utf-8', newline='\n').write(AS); print('ok', len(L), 'lignes')
