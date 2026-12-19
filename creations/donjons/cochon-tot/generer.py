# Minotoror / Minotot et Dragon Cochon comme Abrak (2026-12-13).
#   python -I generer.py -> sortie\ ; n'installe rien. Ensuite ..\donjons-abrak\generer.py (enchainements, PNJ), puis installer.py
#   - 4 salles d'Abrak 21210-21213 (decor d'origine) : Lua serveur + swf client + entree "MA" du client
#   - Clef du Dragon Cochon (44649) : objet, recette Bricoleur, icone (icone.py), textes de Fwoued et Lorkos
#   - sorts et recettes des deux donjons alignes
import os, sys, json, subprocess
ICI = os.path.dirname(os.path.abspath(__file__)).replace('\\', '/'); S = ICI + '/sortie'
sys.path[:0] = ['C:/DofusLocal/creations/monde/cartes-abrak', 'C:/DofusLocal/outils/cartes']
import abrak as A, mapio
import importlib.util as U
sp = U.spec_from_file_location('cartes_abrak_gen', 'C:/DofusLocal/creations/monde/cartes-abrak/generer.py'); G = U.module_from_spec(sp); sp.loader.exec_module(G)
P = 'C:/DofusLocal/travail/abrak-recuperation/textes/retro/ANKXTRASO_0_%s.json'
ab = lambda n: json.load(open(P % n, encoding='utf-8'))['_Data'][n]
def sql(r):
    x = subprocess.run(['C:/DofusLocal/outils/mariadb/bin/mariadb.exe', '--defaults-extra-file=C:/DofusLocal/secrets/client-starloco.cnf', '--default-character-set=utf8', '-N', 'starloco_game', '-e', r], capture_output=True); assert x.returncode == 0, x.stderr
    return [l.rstrip('\r').split('\t') for l in x.stdout.decode('utf-8', 'replace').split('\n') if l]
w = lambda n, t: open(S + '/' + n, 'w', encoding='utf-8', newline='\n').write(t)
esc = lambda s: s.replace('\u2019', "'").replace('\\', '\\\\').replace('"', '\\"').replace("'", "\\'").replace('\r', '').replace('\n', '\\n')
os.makedirs(S + '/cartes', exist_ok=True)

# ---------------------------------------------------------------- cartes
LORKOS = {21210: 120, 21211: 133, 21212: 90, 21213: 320}       # sortie possible dans chaque salle, comme avant (Abrak : inconnu)
AJOUTS = {21213: ([212], [253, 283])}                          # p1 d'Abrak : une case dans un mur, p2 : deux cases deja dans p1
MA = A.ma()['m']; _, _, CLE, _ = mapio.lire_lua(G.CLE_SOURCE); lang_ma = []
for mid, pnj in LORKOS.items():
    d = A.carte(mid); cs = A.infos(d['mapData']); m = MA[str(mid)]; assert (d['width'], d['height'], len(cs)) == (15, 17, 479)
    a = [n for n in mapio.decoder_pos(m['p1']) if A.libre(cs[n])]; b = [n for n in mapio.decoder_pos(m['p2']) if A.libre(cs[n]) and n not in a]
    a += AJOUTS.get(mid, ([], []))[0]; b += AJOUTS.get(mid, ([], []))[1]
    assert len(a) == len(b) == 8 and len(set(a + b)) == 16 and all(A.libre(cs[n]) for n in a + b + [pnj]) and pnj not in a + b, (mid, a, b)
    p1, p2 = mapio.coder_pos(a), mapio.coder_pos(b); hexa = mapio.chiffrer(d['mapData'], CLE).lower(); assert mapio.dechiffrer(hexa, CLE) == d['mapData']
    w('cartes/%d_Minotoror_%d.lua' % (mid, mid - 21209), '''-- Labyrinthe du Minotoror, salle %d : carte reprise du jeu Abrak, version %s.
-- Generee par C:\\DofusLocal\\creations\\donjons\\cochon-tot\\generer.py : ne pas modifier a la main. Groupe et suite : data/AbrakDonjons.lua
local map = MapDef(
        %d,
        "%s",
        "%s",
        "%s",
        15,
        17,
        %d,
        %d,
        %d
)

map.positions = "%s|%s"
map.capabilities = 46
map.mobGroupsCount = 0
map.mobGroupsMaxSize = 0
map.npcs = {
    [783] = {%d, 1}
}
''' % (mid - 21209, d['version_abrak'], mid, d['date'], CLE, hexa, m['x'], m['y'], m['sa'], p1, p2, pnj))
    open(S + '/cartes/%d_%sX.swf' % (mid, d['date']), 'wb').write(G.swf(mid, 15, 17, d['backgroundNum'], d['ambianceId'], d['musicId'], d['bOutdoor'], 46, hexa, d['canAggro']))
    lang_ma.append('               o.m[%d] = {x:%d,y:%d,sa:%d,d:4,p1:"%s",p2:"%s",ep:2};' % (mid, m['x'], m['y'], m['sa'], p1, p2))

# ---------------------------------------------------------------- objet, recettes, sorts
CLEF = 44649; I = ab('I')['u']; CR = ab('CR'); M = ab('M'); D = ab('D')
q = lambda s: "'" + s.replace('\\', '\\\\').replace("'", "''") + "'"
rec = lambda o: [(int(x['0']), int(x['1'])) for _, x in sorted(CR[str(o)].items(), key=lambda k: int(k[0]))]
noms = {int(a): b for a, b in sql('select id,name from item_template')}
ob = I[str(CLEF)]; SQ = ['SET NAMES utf8;', 'START TRANSACTION;']; rap = []
for o in (CLEF, 8320):
    for i, _ in rec(o): assert i == 8320 or i in noms, i
assert CLEF not in noms or noms[CLEF] == ob['n']
SQ += ['DELETE FROM item_template WHERE id=%d;' % CLEF,       # meme ligne que la Clef de l'antre (8320), autre id / nom
       'INSERT INTO item_template (id,type,name,level,statsTemplate,pod,panoplie,prix,conditions,armesInfos,sold,avgPrice,points,exchangesObject,newPrice) VALUES (%d,84,%s,%d,\'\',%d,-1,2000,\'\',\'\',0,0,0,0,0);' % (CLEF, q(ob['n']), ob['l'], ob['w'])]
for o in (CLEF, 8320):
    t = ';'.join('%d*%d' % x for x in rec(o)); SQ += ['DELETE FROM crafts WHERE id=%d;' % o, 'INSERT INTO crafts (id,craft) VALUES (%d,%s);' % (o, q(t))]
    rap.append('recette %d : %s' % (o, t))
c = sql('select crafts from jobs_data where id=65')[0][0]; assert c.count('182;') == 1
if str(CLEF) not in c: SQ.append('UPDATE jobs_data SET crafts=%s WHERE id=65;' % q(c.replace('182;', '182;%d,' % CLEF)))
for m, s in sql('select id,spells from monsters where id in (113,121,123,600,601,603,668,827,829,830,831,832,834,835,836,2432)'):
    gr = s.split('|'); neuf = []
    for n, g in enumerate(gr[:5]):
        x = M[m].get('g%d' % (n + 1), {}).get('s') or {}
        av = {tuple(map(int, y.split('@'))) for y in g.split(';') if y}; ap = {(y['i'], y['l']) for y in x.values()}
        neuf.append(g if av == ap or not ap else ';'.join('%d@%d' % y for y in sorted(ap)))
    neuf += gr[5:]
    if neuf != gr: rap.append('sorts %s %s : %s -> %s' % (m, M[m]['n'], s, '|'.join(neuf))); SQ.append('UPDATE monsters SET spells=%s WHERE id=%s;' % (q('|'.join(neuf)), m))
    for y in '|'.join(neuf).replace('|', ';').split(';'):
        if y: assert sql('select count(*) from sorts where id=%s' % y.split('@')[0])[0][0] == '1', y
# IA du Minotot : Kitos (soin de zone, 15 PA, sans limite) etait classe 'buff' -> lance chaque tour meme sans blesse ; soin = quand le Minotot passe sous 80 %.
# IA 3 (mi-distance) le faisait fuir apres chaque attaque, Destinos (contact) jamais lance -> IA 2 (agressif), comme le Minotoror.
SQ += ['UPDATE sorts SET type=3 WHERE id=814;', 'UPDATE monsters SET AI_Type=2 WHERE id=827;']
# Destinos (812) n'avait pas de cibles pour le coup critique -> en critique il se brulait lui-meme : memes cibles qu'en normal.
SQ.append("UPDATE sorts SET effectTarget='2;2;2;2;32;2;2:2;2;2;2;32;2;2' WHERE id=812;")
# Vampirisation Cochonne (596, Don Duss Ang) niveau 1 : critique casse ('913;21;30...' = effet inconnu) -> celui du niveau 2 (= Abrak).
SQ.append("UPDATE sorts SET lvl1=REPLACE(lvl1, ',913;21;30;-1;-1;0;1d10+20,', ',91;141;170;-1;0;0;1d30+140|171;21;30;-1;-1;0;1d10+20,') WHERE id=596;")
SQ.append('COMMIT;'); w('cochon-tot.sql', '\n'.join(SQ) + '\n')

# ---------------------------------------------------------------- textes du client
cr = lambda o: '[' + ','.join('[%d,%d]' % x for x in sorted(rec(o))) + ']'
L = ['''// Minotoror / Minotot et Dragon Cochon comme Abrak : 4 salles 21210-21213, Clef du Dragon Cochon, dialogues de Fwoued et Lorkos.
// Genere par C:\\DofusLocal\\creations\\donjons\\cochon-tot\\generer.py : ne pas modifier a la main. Appele avant LangEncyclo et LangDonjons.
class dofus.LangCochonTot
{
   function LangCochonTot()
   {
   }
   static function appliquer(sKey, o)
   {
      if(o == undefined || o == null)
      {
         return undefined;
      }
      switch(sKey)
      {
         case "MA":
            if(o.m != undefined && o.m[21210] == undefined)
            {'''] + lang_ma + ['''            }
            break;
         case "I":
            if(o.u != undefined && o.u[%d] == undefined)
            {
            o.u[%d] = {n:"%s",nn:"%s",t:84,d:"%s",ep:1,g:%d,l:%d,wd:true,fm:true,es:true,w:%d,drop:[],ef:{}};
            }
            break;
         case "CR":
            if(o[%d] == undefined)
            {
            o[%d] = %s;
            o[8320] = %s;
            }
            break;
         case "SK":
            if(o[182] != undefined && o[182].cl != undefined)
            {
               var i = 0;
               while(i < o[182].cl.length)
               {
                  if(o[182].cl[i] == %d)
                  {
                     return undefined;
                  }
                  i = i + 1;
               }
               o[182].cl.push(%d);
            }
            break;
         case "D":
            if(o.q != undefined && o.a != undefined && o.a[30987] == undefined)
            {''' % (CLEF, CLEF, esc(ob['n']), esc(ob['n']).upper(), esc(ob['d']), ob['g'], ob['l'], ob['w'], CLEF, CLEF, cr(CLEF), cr(8320), CLEF, CLEF)]
L += ['               o.q[%d] = "%s";' % (i, esc(D['q'][str(i)])) for i in (3213, 3214, 3216, 3223)]
L += ['               o.a[%d] = "%s";' % (i, esc(D['a'][str(i)])) for i in (2841, 2847, 2856, 30987)]
L += ['''            }
      }
      return undefined;
   }
}''']
w('LangCochonTot.as', '\n'.join(L) + '\n')
w('rapport.txt', '\n'.join(rap) + '\n'); print('\n'.join(rap))
