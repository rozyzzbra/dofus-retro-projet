# Met l'encyclopedie du client en accord avec le SERVEUR, et verifie/repare les bonus de panoplie.
#   python -I generer.py  -> sortie\LangEncyclo.as (client) + sortie\panoplies.sql (base) + sortie\rapport.txt ; n'installe rien
#   installer.py --vraiment ensuite. A RELANCER apres chaque ajout de monstres / butin / objets / recettes.
# officiel\*.as = textes du client officiel 1.50 decompiles ; le reste est lu dans la base et dans les classes Lang*.as du client.
import re, glob, subprocess, os, sys
from collections import Counter
ICI = 'C:/DofusLocal/creations/extraction/encyclopedie/'; LANG = 'C:/RetroClient/src/classes/dofus/Lang*.as'
DB = ['C:/DofusLocal/outils/mariadb/bin/mariadb.exe', '--defaults-extra-file=C:/DofusLocal/secrets/client-starloco.cnf', '--default-character-set=utf8', '-N', 'starloco_game', '-e']
def sql(r):
    x = subprocess.run(DB + [r], capture_output=True); assert x.returncode == 0, x.stderr.decode()
    return [l.rstrip('\r').split('\t') for l in x.stdout.decode('utf-8', 'replace').split('\n') if l]
off = lambda n: open(ICI + 'officiel/%s.as' % n, encoding='utf-8').read()
perso = {os.path.basename(f): open(f, encoding='utf-8').read() for f in glob.glob(LANG.replace('\\', '/')) if 'LangEncyclo' not in f}
TP = '\n'.join(perso.values()); rap = []; h = lambda v: int(v, 16) if v else 0

# ---------------------------------------------------------------- panoplies : base <- client officiel
ANCIEN, GLOURS = 216, 323        # 216 = Panoplie Grobe dans le client officiel : le Glourseleste passe en 323
EQUIV = {110: 125}               # "vie" = vitalite
IGNORE = {10}                    # 10 = simple animation
IS = {}
for m in re.finditer(r'^IS\[(\d+)\] = \{n:"((?:[^"\\]|\\.)*)",?(.*)\};$', off('itemsets'), re.M):
    b = {int(a): [(int(x.split('#')[0], 16), max(h(x.split('#')[1]), h(x.split('#')[2]))) for x in s.split(',') if x]
         for a, s in re.findall(r'e(\d+):"([^"]*)"', m[3])}
    i = re.search(r'i:\[([\d,]*)\]', m[3])
    IS[int(m[1])] = (m[2].replace("\\'", "'"), {n: [(EQUIV.get(e, e), v) for e, v in l if e not in IGNORE] for n, l in b.items()}, [int(x) for x in i[1].split(',')] if i and i[1] else [], m[3])
BASE = {int(a): (n, it, b) for a, n, it, b in sql('select id,name,items,bonus from itemsets')}
def norme(l):
    d = Counter()
    for e, v in l: d[121 if e == 112 else e] += v
    return {k: v for k, v in d.items() if v}
def bonus_base(s):
    return {n + 2: [tuple(map(int, x.split(':'))) for x in p.split(',') if x] for n, p in enumerate(s.split(';')) if p}
import unicodedata
asc = lambda s: unicodedata.normalize('NFKD', s.replace('Œ', 'Oe').replace('œ', 'oe')).encode('ascii', 'ignore').decode()
q = lambda s: "'" + s.replace("\\", "\\\\").replace("'", "''") + "'"
S = ['SET NAMES utf8;']
glours = BASE.get(GLOURS) or BASE[ANCIEN]; assert '20440' in glours[1]
S += ['DELETE FROM itemsets WHERE id IN (%d,%d);' % (ANCIEN, GLOURS), 'INSERT INTO itemsets VALUES (%d,%s,%s,%s);' % (GLOURS, q(glours[0]), q(glours[1]), q(glours[2])),
      'UPDATE item_template SET panoplie=%d WHERE id IN (%s);' % (GLOURS, glours[1])]
pano = {int(a): (int(p), n) for a, p, n in sql('select id,panoplie,name from item_template')}
faux = []
for i, (n, b, objs, _) in IS.items():
    txt = ';'.join(','.join('%d:%d' % ev for ev in b.get(k, [])) for k in range(2, 10))
    if i == ANCIEN: S.append('INSERT INTO itemsets VALUES (%d,%s,%s,%s);' % (i, q(asc(n)), q(', '.join(map(str, objs))), q(txt))); continue
    bb = bonus_base(BASE[i][2]) if i in BASE else {}
    mauvais = [k for k in range(2, 10) if norme(b.get(k, [])) != norme(bb.get(k, []))]
    if mauvais:
        faux.append('%d %s (%s objets)%s' % (i, n, '/'.join(map(str, mauvais)), ' : aucun bonus en base' if not bb else ''))
        S.append('UPDATE itemsets SET bonus=%s WHERE id=%d;' % (q(txt), i))
    for o in objs:
        if o in pano and pano[o][0] != i:
            rap.append('objet %d %s : panoplie %d -> %d' % (o, pano[o][1], pano[o][0], i)); S.append('UPDATE item_template SET panoplie=%d WHERE id=%d;' % (i, o))
rap = ['%d panoplies avec un bonus faux ou absent en base :' % len(faux)] + ['  ' + x for x in faux] + rap
# bonus affiches "0 a 100" dans le client officiel : valeur reelle du serveur
IS_AS = []
for i, (n, b, objs, brut) in IS.items():
    for k in b:
        x = re.search(r'e%d:"([^"]*)"' % k, brut)[1]
        if any(h(y.split('#')[2]) and not h(y.split('#')[1]) for y in x.split(',') if y and not y.startswith('a#')):
            IS_AS.append('            o[%d].b.e%d = "%s";' % (i, k, ','.join('%x#%x#0#0' % ev for ev in b[k])))
# panoplies de la base absentes du client (officiel et perso) : sans entree, le client ecrit "undefined" (nom et effets)
import json
def _ligne(b):
    try: return b.decode('utf-8')
    except UnicodeDecodeError: return b.decode('cp1252')
ABR = json.loads('\n'.join(_ligne(l) for l in open('C:/DofusLocal/travail/abrak-recuperation/textes/retro/ANKXTRASO_0_IS.json', 'rb').read().split(b'\n')))['_Data']['IS']
CONNUS = set(IS) | {int(x) for x in re.findall(r'\bo\[(\d+)\] = \{n:', TP)}
for i, (n, it, b) in sorted(BASE.items()):
    if i in CONNUS: continue
    nom = ABR[str(i)]['n'] if str(i) in ABR else n
    objs = ','.join(x.strip() for x in it.split(',') if x.strip())
    ef = ','.join('e%d:"%s"' % (k, ','.join('%x#%x#0#0' % ev for ev in l)) for k, l in sorted(bonus_base(b).items()) if l)
    IS_AS.append('            if(o[%d] == undefined)\n            {\n               o[%d] = {n:"%s",i:[%s],b:{%s}};\n            }' % (i, i, nom.replace('"', '\\"'), objs, ef))
    rap.append('panoplie %d %s ajoutee au client (absente) : %s' % (i, nom, 'avec bonus' if ef else 'sans bonus'))
# nos panoplies : client = base ?
for i, s in re.findall(r'\bo\[(\d+)\] = \{n:"[^"]*",i:\[[\d,]*\],b:\{(.*?)\}\}', TP):
    j = GLOURS if int(i) == ANCIEN else int(i); src = glours[2] if j == GLOURS else BASE.get(j, ('', '', ''))[2]; c = bonus_base(src)
    cl = {int(a): [(int(y.split('#')[0], 16), h(y.split('#')[1])) for y in x.split(',')] for a, x in re.findall(r'e(\d):"([^"]*)"', s)}
    ok = all(norme(cl.get(k, [])) == norme(c.get(k, [])) for k in range(2, 10)); rap.append('panoplie perso %d : client et base %s' % (j, 'identiques' if ok else 'DIFFERENTS %s / %s' % (cl, c)))

# ---------------------------------------------------------------- objets connus du client, stats, filtres
U = {int(x) for x in re.findall(r'^I(?:\.u|_u)?\[(\d+)\] = \{n:', off('items'), re.M)}; UP = {int(x) for x in re.findall(r'o\.u\[(\d+)\] = \{n:', TP)}
M = {int(x) for x in re.findall(r'^M\[(\d+)\] = ', off('monsters'), re.M)}; MP = {int(x) for x in re.findall(r'\b[Mo]\[(\d+)\] = \{n:"[^\n]*?spawn:', TP)}
EFF = {int(a): (int(c), o) for a, c, o in re.findall(r'^E\[(\d+)\] = \{[^\n]*?c:(-?\d+)[^\n]*?o:"([^"]*)"', off('effects'), re.M)}
ISTA = dict((int(a), b) for a, b in re.findall(r'^ISTA\[(\d+)\] = "([^"]*)";', off('itemstats'), re.M))
def eff(s):
    d = {}
    for x in (s or '').split(','):
        p = x.split('#')
        try: a = int(p[0], 16); mn, mx = h(p[1]), h(p[2])
        except (ValueError, IndexError): continue
        if EFF.get(a, (0, ''))[0] > 0 and a != 983 or 91 <= a <= 101: d[121 if a == 112 else a] = (mn, mx or mn)
    return d
def client(s):           # base "id#min#max#0#jet" -> client "id#min#max#jet"
    out = []
    for x in s.split(','):
        p = x.split('#')
        if len(p) > 2: out.append('%s#%s#%s#%s' % ('70' if p[0] == '79' else p[0], p[1], '' if p[2] in ('0', '-1') else p[2], p[4] if len(p) > 4 else (p[3] if 'd' in p[3] else '') if len(p) > 3 else ''))
    return ','.join(out)
ST, EF = [], []
for a, t, s in sql('select id,type,statsTemplate from item_template'):
    a = int(a)
    if a not in U | UP or not eff(s): continue
    if a in UP or a not in ISTA or eff(ISTA[a]) != eff(s):
        # runes, potions... : garder le texte officiel quand il existe
        if a in ISTA and a not in UP and (int(t) in (78, 26) or not eff(ISTA[a])): continue
        ST.append((a, client(s)))
    if a in UP:
        f = {}
        for e, (mn, mx) in eff(s).items():
            c, op = EFF.get(112 if e == 121 else e, (0, ''))
            if c > 0: f[c] = f.get(c, 0) + (-mx if op == '-' else mx)
        EF.append((a, f))

# ---------------------------------------------------------------- butin (taux du serveur ; seuil de prospection x rateProspectThreshold = 0)
seuil = float(re.search(r'rate\.dropThreshold[ =]+([\d.]+)', open('C:/DofusLocal/serveur/game/game.config.properties', encoding='utf-8', errors='replace').read())[1])
DROP, ignor = {}, Counter()
for r in sql('select monsterId,objectId,percentGrade1,percentGrade2,percentGrade3,percentGrade4,percentGrade5,ceil,action from drops order by monsterId,objectId'):
    m, o = int(r[0]), int(r[1])
    if m not in M | MP: ignor['monstre inconnu du client'] += 1; continue
    if o not in U | UP: ignor['objet inconnu du client'] += 1; continue
    t = ['%g' % round(min(100, float(x)), 3) for x in r[2:7]]; t = t[0] if len(set(t)) == 1 else '/'.join(t)
    DROP.setdefault(m, []).append('%d*%s*%g%s' % (o, t, float(r[7]) * seuil, '' if r[8] == '-1' else '*1'))
enbase = {int(r[0]) for r in sql('select id from monsters')}
vides = sorted({int(x) for x in re.findall(r'^MD\[(\d+)\] = new', off('monsterdrops'), re.M)} & enbase - set(DROP))
donnees = ['%d:%s' % (m, ','.join(l)) for m, l in sorted(DROP.items())] + ['%d:' % m for m in vides]
rap.append('butin : %d monstres, %d lignes ; ignores %s' % (len(DROP), sum(map(len, DROP.values())), dict(ignor)))
tombent = {int(x.split('*')[0]) for l in DROP.values() for x in l}
plus = sorted(int(a) for a in re.findall(r'^I\.u\[(\d+)\] = \{n:[^\n]*?drop:\[\d', off('items'), re.M) if int(a) not in tombent)

# ---------------------------------------------------------------- recettes du serveur inconnues du client
CR = {int(x) for x in re.findall(r'^CR\[(\d+)\] = ', off('crafts'), re.M)} | {int(x) for x in re.findall(r'o\[(\d+)\] = \[\[', TP)}
faisable = ','.join(r[0] for r in sql('select crafts from jobs_data')).replace(';', ',').replace('|', ','); faisable = {int(x) for x in re.findall(r'\d+', faisable)}
REC = []
for a, c in sql('select id,craft from crafts'):
    ing = [tuple(map(int, x.split('*'))) for x in c.split(';') if re.fullmatch(r'\d+\*\d+', x)]
    if int(a) not in CR and int(a) in U | UP and int(a) in faisable and ing and all(i in U | UP for i, _ in ing): REC.append((int(a), ing))

# ---------------------------------------------------------------- zone des monstres des donjons ajoutes (onglet zones + bouton carte)
SPAWN = {}
for nom, t in perso.items():
    sa = re.findall(r'o\.m\[16\d+\] = \{[^\n]*?sa:(\d+)', t)
    if sa:
        for x in re.findall(r'\b[Mo]\[(\d+)\] = \{n:"[^\n]*?spawn:', t): SPAWN[int(x)] = int(Counter(sa).most_common(1)[0][0])
rap.append('objets : %d fiches de stats, %d filtres ; recettes ajoutees %d ; zones de monstres %d ; butin retire de %d objets' % (len(ST), len(EF), len(REC), len(SPAWN), len(plus)))

# ---------------------------------------------------------------- classe ActionScript
def morceaux(l, sep, taille=20000):
    out, cur = [], ''
    for x in l:
        if len(cur) + len(x) > taille: out.append(cur); cur = ''
        cur += (sep if cur else '') + x
    return out + ([cur] if cur else [])
def fonctions(nom, l, sep):
    p = morceaux(l, sep); assert all('"' not in x and '\\' not in x for x in p)
    return ['   static function %s%d()\n   {\n      return "%s";\n   }' % (nom, i, x) for i, x in enumerate(p)], ['dofus.LangEncyclo.%s%d()' % (nom, i) for i in range(len(p))]
f1, a1 = fonctions('butin', donnees, ';'); f2, a2 = fonctions('stats', ['%d:%s' % x for x in ST], ';'); f3, a3 = fonctions('recettes', ['%d:%s' % (a, ','.join('%d*%d' % x for x in i)) for a, i in REC], ';')
f4, a4 = fonctions('sansButin', [str(x) for x in plus], ',')
AS = '''// Encyclopedie : butin, stats d'objets, filtres, recettes et zones tels que dans la base du serveur.
// Genere par C:\\\\DofusLocal\\\\creations\\\\encyclopedie\\\\generer.py : ne pas modifier a la main. Appele en DERNIER par DofusTranslator.getValueFromSOXtra.
class dofus.LangEncyclo
{
   static var _oFait = {};
   static var _oButin;
   static var _oTombe;
   function LangEncyclo()
   {
   }
   static function appliquer(sKey, o)
   {
      if(o == undefined || o == null)
      {
         return undefined;
      }
      if(dofus.LangEncyclo._oFait[sKey] == o)
      {
         return undefined;
      }
      dofus.LangEncyclo._oFait[sKey] = o;
      switch(sKey)
      {
         case "MD":
            dofus.LangEncyclo.lireButin();
            for(var k in dofus.LangEncyclo._oButin)
            {
               o[k] = dofus.LangEncyclo._oButin[k];
            }
            break;
         case "I":
            if(o.u != undefined)
            {
               dofus.LangEncyclo.objets(o.u);
            }
            break;
         case "ISTA":
            dofus.LangEncyclo.ista(o);
            break;
         case "IS":
%(is)s
            break;
         case "CR":
            dofus.LangEncyclo.cr(o);
            break;
         case "M":
            dofus.LangEncyclo.zones(o);
      }
      return undefined;
   }
   static function lireButin()
   {
      if(dofus.LangEncyclo._oButin != undefined)
      {
         return undefined;
      }
      var oButin = {};
      var oTombe = {};
      var aParts = [%(a1)s];
      var p = 0;
      while(p < aParts.length)
      {
         var aM = aParts[p].split(";");
         var i = 0;
         while(i < aM.length)
         {
            var aC = aM[i].split(":");
            var nM = Number(aC[0]);
            var oD = {};
            if(aC[1].length > 0)
            {
               var aD = aC[1].split(",");
               var j = 0;
               while(j < aD.length)
               {
                  var aV = aD[j].split("*");
                  var aT = aV[1].split("/");
                  var n = Number(aT[0]);
                  var aTaux = [n,n,n,n,n];
                  if(aT.length > 1)
                  {
                     aTaux = [n,Number(aT[1]),Number(aT[2]),Number(aT[3]),Number(aT[4])];
                  }
                  oD[aV[0]] = {t:aTaux,pp:Number(aV[2]),c:aV[3] == "1"};
                  if(oTombe[aV[0]] == undefined)
                  {
                     oTombe[aV[0]] = [];
                  }
                  oTombe[aV[0]].push(nM);
                  j = j + 1;
               }
            }
            oButin[aC[0]] = oD;
            i = i + 1;
         }
         p = p + 1;
      }
      dofus.LangEncyclo._oButin = oButin;
      dofus.LangEncyclo._oTombe = oTombe;
      return undefined;
   }
   static function objets(u)
   {
      dofus.LangEncyclo.lireButin();
      var aV = [%(a4)s].join(",").split(",");
      var i = 0;
      while(i < aV.length)
      {
         if(u[aV[i]] != undefined)
         {
            u[aV[i]].drop = [];
         }
         i = i + 1;
      }
      for(var k in dofus.LangEncyclo._oTombe)
      {
         if(u[k] != undefined)
         {
            u[k].drop = dofus.LangEncyclo._oTombe[k];
         }
      }
%(ef)s
      return undefined;
   }
   static function ista(o)
   {
      var a = [%(a2)s].join(";").split(";");
      var i = 0;
      while(i < a.length)
      {
         var c = a[i].split(":");
         o[Number(c[0])] = c[1];
         i = i + 1;
      }
      return undefined;
   }
   static function cr(o)
   {
      var a = [%(a3)s].join(";").split(";");
      var i = 0;
      while(i < a.length)
      {
         var c = a[i].split(":");
         if(o[Number(c[0])] == undefined)
         {
            var aI = c[1].split(",");
            var aR = [];
            var j = 0;
            while(j < aI.length)
            {
               var v = aI[j].split("*");
               aR.push([Number(v[0]),Number(v[1])]);
               j = j + 1;
            }
            o[Number(c[0])] = aR;
         }
         i = i + 1;
      }
      return undefined;
   }
   static function zones(o)
   {
      var a = "%(zones)s".split(",");
      var i = 0;
      while(i < a.length)
      {
         var c = a[i].split(":");
         if(o[c[0]] != undefined)
         {
            o[c[0]].spawn = {a:[Number(c[1])],sa:[]};
         }
         i = i + 1;
      }
      return undefined;
   }
%(fn)s
}
''' % dict(a1=','.join(a1), a2=','.join(a2), a3=','.join(a3), a4=','.join(a4), fn='\n'.join(f1 + f2 + f3 + f4), zones=','.join('%d:%d' % x for x in sorted(SPAWN.items())),
           **{'is': '\n'.join(IS_AS) or '            ;'}, ef='\n'.join('      u[%d].ef = {%s};' % (a, ','.join('c%d:%d' % x for x in sorted(f.items()))) for a, f in EF if f))
os.makedirs(ICI + 'sortie', exist_ok=True)
open(ICI + 'sortie/LangEncyclo.as', 'w', encoding='utf-8', newline='\n').write(AS.replace('\\\\', '\\'))
open(ICI + 'sortie/panoplies.sql', 'w', encoding='utf-8', newline='\n').write('\n'.join(S) + '\n')
open(ICI + 'sortie/rapport.txt', 'w', encoding='utf-8', newline='\n').write('\n'.join(rap) + '\n'); print('\n'.join(rap))
