# clefs_monstres.py : (1) recettes Bricoleur des clefs des 3 donjons de Frigost (Royalmouth, Gloursons, Kolosso)
#                     (2) groupes de monstres des donjons sur les cartes exterieures (Champs de glace, Mont Torrideau, Crocs de verre)
# Ne modifie pas les generer.py (sessions Frigost). A RELANCER apres generer_cartes.py (qui remet mobGroupsCount = 0).
#   python -I clefs_monstres.py --essai   -> ecrit sortie\ (SQL, LangClefsFrigost.as, Lua), n'installe rien
#   python -I clefs_monstres.py           -> sauvegarde (dump DB + fichiers) puis installe SQL + Lua + AS client (recompiler le client ensuite)
import os, sys, re, glob, shutil, subprocess, datetime
ESSAI = '--essai' in sys.argv
ICI = os.path.dirname(os.path.abspath(__file__)); OUT = os.path.join(ICI, 'sortie'); os.makedirs(OUT + '/lua', exist_ok=True)
MAPS = 'C:/DofusLocal/serveur/game/scripts/data/maps/frigost/'
AS_DIR = 'C:/RetroClient/src/classes/dofus/'
TR = 'C:/RetroClient/src/classes/dofus/utils/DofusTranslator.as'
BASH = 'C:/Program Files/Git/bin/bash.exe'
METIER, SKILL = 65, 171          # Bricoleur, "Fabriquer une clef"

# recettes Dofus 3 (x2 / x3 comme dans le jeu) ; ressources Dofus 3 -> ressource du meme monstre dans nos donjons,
# ingredients absents de Retro -> equivalent Retro : Viande Saignante/Noire -> Viande de Kanigrou (8498),
# Espadon -> Requin Marteau-Faucille (602), Mandragore -> Edelweiss (594)
VIANDE, POISSON, PLANTE = 8498, 602, 594
RECETTES = {
    11174: [(20416, 2), (20414, 2), (20412, 2), (20410, 2), (VIANDE, 2), (1801, 2), (7059, 2), (405, 2)],   # Royalmouth
    11180: [(11924, 2), (11927, 2), (11925, 2), (11919, 2), (11922, 2), (VIANDE, 2), (POISSON, 2), (PLANTE, 3)],  # Kolosso
    11181: [(20421, 2), (20423, 2), (20429, 2), (20425, 2), (20430, 2), (VIANDE, 2), (POISSON, 2), (PLANTE, 3)],  # Gloursons
}
# monstres (sans les boss) par carte exterieure : (ids, groupes, taille min, taille max)
ROYAL = [2850, 2851, 2852, 2853]
GLOURS = [2861, 2862, 2863, 2987, 2988, 2989]
KOLO = [2865, 2866, 2867, 2868, 2869, 2870]
CARTES = {16000: ROYAL, 16001: ROYAL, 16002: ROYAL, 16016: GLOURS, 16017: GLOURS, 16018: GLOURS,
          16026: KOLO, 16027: KOLO, 16028: KOLO}
NB, MINI, MAXI = 2, 2, 5

# ------------------------------------------------------------------ SQL
ids = sorted(RECETTES)
sql = ['-- recettes des clefs de Frigost (creations/donjons/frigost/clefs_monstres/clefs_monstres.py)', 'SET NAMES utf8;',
       'DELETE FROM crafts WHERE id IN (%s);' % ','.join(map(str, ids))]
for k in ids:
    sql.append("INSERT INTO crafts (id,craft) VALUES (%d,'%s');" % (k, ';'.join('%d*%d' % x for x in RECETTES[k])))
for k in ids:   # ajoute la clef a la section "171;..." du Bricoleur (premiere section)
    sql.append("UPDATE jobs_data SET crafts=CONCAT('%d;%d,', SUBSTRING(crafts,%d)) WHERE id=%d AND crafts LIKE '%d;%%' "
               "AND CONCAT(',',REPLACE(REPLACE(crafts,';',','),'|',','),',') NOT LIKE '%%,%d,%%';"
               % (SKILL, k, len(str(SKILL)) + 2, METIER, SKILL, k))
open(OUT + '/clefs.sql', 'w', encoding='utf-8', newline='\n').write('\n'.join(sql) + '\n')

# ------------------------------------------------------------------ client
cr = '\n'.join('            if(o[%d] == undefined)\n            {\n               o[%d] = [%s];\n            }'
               % (k, k, ','.join('[%d,%d]' % x for x in RECETTES[k])) for k in ids)
sk = '\n'.join('            if(o[%d] != undefined && o[%d].cl != undefined && !dofus.LangClefsFrigost.contient(o[%d].cl,%d))\n'
               '            {\n               o[%d].cl.push(%d);\n            }' % (SKILL, SKILL, SKILL, k, SKILL, k) for k in ids)
AS = '''// Recettes Bricoleur des clefs de Frigost (Royalmouth, Kolosso, Gloursons).
// Genere par C:\\DofusLocal\\creations\\donjons\\frigost\\clefs_monstres\\clefs_monstres.py : ne pas modifier a la main.
class dofus.LangClefsFrigost
{
   function LangClefsFrigost()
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
         case "CR":
%s
            break;
         case "SK":
%s
            break;
      }
   }
   static function contient(a, v)
   {
      var _loc3_ = 0;
      while(_loc3_ < a.length)
      {
         if(a[_loc3_] == v)
         {
            return true;
         }
         _loc3_ = _loc3_ + 1;
      }
      return false;
   }
}
''' % (cr, sk)
open(OUT + '/LangClefsFrigost.as', 'w', encoding='utf-8', newline='\n').write(AS)

# ------------------------------------------------------------------ Lua des cartes exterieures
lua_out = {}
for mid, mobs in CARTES.items():
    f = glob.glob(MAPS + '%d_*.lua' % mid); assert len(f) == 1, f; f = f[0]
    t = open(f, encoding='utf-8').read()
    t = re.sub(r'\nmap\.allowedMobGrades = \{.*?\n\}\n', '\n', t, flags=re.S)
    t = re.sub(r'map\.mobGroupsMinSize = \d+\n', '', t)
    bloc = ('map.mobGroupsCount = %d\nmap.mobGroupsMinSize = %d\nmap.mobGroupsMaxSize = %d\nmap.allowedMobGrades = {\n%s\n}\n'
            % (NB, MINI, MAXI, ',\n'.join('\t{%d, %d}' % (m, g) for m in mobs for g in range(1, 6))))
    t, n = re.subn(r'map\.mobGroupsCount = \d+\nmap\.mobGroupsMaxSize = \d+\n', lambda _: bloc, t)
    assert n == 1, (mid, 'mobGroupsCount/MaxSize introuvables')
    assert 'map.positions = "' in t and '|' in t.split('map.positions = "')[1].split('"')[0], (mid, 'pas de placements de combat')
    open(OUT + '/lua/' + os.path.basename(f), 'w', encoding='utf-8', newline='\n').write(t); lua_out[f] = OUT + '/lua/' + os.path.basename(f)
    print(mid, ': %d groupes de %d a %d parmi %s' % (NB, MINI, MAXI, mobs))
for k in ids: print('recette', k, RECETTES[k])
if ESSAI:
    print('ESSAI : rien installe ->', OUT); sys.exit()

# ------------------------------------------------------------------ installation
SV = 'C:/DofusLocal/sauvegardes/installs/' + datetime.datetime.now().strftime('%Y%m%d-%H%M%S') + '-clefs-monstres-frigost/'
os.makedirs(SV + 'lua')
r = subprocess.run([BASH, 'C:/DofusLocal/outils/base/dump.sh', SV + 'dump.sql'], capture_output=True, text=True)
assert r.returncode == 0 and os.path.getsize(SV + 'dump.sql') > 1000000, 'dump rate : ' + r.stderr[-500:]
r = subprocess.run([BASH, 'C:/DofusLocal/outils/base/qf.sh', OUT + '/clefs.sql'], capture_output=True, text=True)
assert r.returncode == 0 and 'ERROR' not in r.stdout + r.stderr, 'SQL : ' + (r.stdout + r.stderr)[-800:]
for f, n in lua_out.items():
    shutil.copy2(f, SV + 'lua/'); shutil.copy2(n, f)
shutil.copy2(TR, SV + 'DofusTranslator.as')
if os.path.exists(AS_DIR + 'LangClefsFrigost.as'): shutil.copy2(AS_DIR + 'LangClefsFrigost.as', SV)
shutil.copy2(OUT + '/LangClefsFrigost.as', AS_DIR + 'LangClefsFrigost.as')
t = open(TR, 'rb').read()
if b'LangClefsFrigost' not in t:
    a = b'      dofus.LangKolosso.appliquer(sKey,_loc7_);\n'; assert t.count(a) == 1
    t = t.replace(a, a + b'      dofus.LangClefsFrigost.appliquer(sKey,_loc7_);\n'); open(TR, 'wb').write(t)
print('installe ; sauvegarde :', SV)
