# Installe l'encyclopedie + les bonus de panoplie (lancer generer.py avant). Sans --vraiment : ne fait rien.
#   sauvegarde (dump base, classes client, World.java) -> panoplies.sql -> World.java -> LangEncyclo.as -> client. Serveur arrete.
import os, sys, shutil, subprocess, datetime, re
R = 'C:/DofusLocal'; ICI = R + '/creations/extraction/encyclopedie'; C = 'C:/RetroClient'; CL = C + '/src/classes/dofus'
sys.path.insert(0, R + '/outils'); import installer as I
CNF = R + '/secrets/client-starloco.cnf'; DB = R + '/outils/mariadb/bin'; G = R + '/serveur/game'
W = 'src/org/starloco/locos/game/world/World.java'; TR = CL + '/utils/DofusTranslator.as'
def remplace(p, a, b):
    t = open(p, 'rb').read().decode('utf-8'); nl = '\r\n' if '\r\n' in t else '\n'; a, b = a.replace('\n', nl), b.replace('\n', nl)
    if b in t: return
    assert a in t, (p, a); open(p, 'wb').write(t.replace(a, b).encode('utf-8'))
def client(cl):
    shutil.copy2(ICI + '/sortie/LangEncyclo.as', cl + '/LangEncyclo.as')
    t = open(cl + '/utils/DofusTranslator.as', 'rb').read().decode('utf-8')
    if 'LangEncyclo' not in t: remplace(cl + '/utils/DofusTranslator.as', 'dofus.LangSakai.appliquer(sKey,_loc7_);\n', 'dofus.LangSakai.appliquer(sKey,_loc7_);\n      dofus.LangEncyclo.appliquer(sKey,_loc7_);\n')
    p = cl + '/LangGlours.as'; t = open(p, 'rb').read().decode('utf-8')      # 216 = Panoplie Grobe (officiel) -> 323
    open(p, 'wb').write(t.replace('s:216', 's:323').replace('o[216]', 'o[323]').encode('utf-8'))
if '--copie' in sys.argv: client(sys.argv[sys.argv.index('--copie') + 1]); sys.exit(0)
if '--vraiment' not in sys.argv: sys.exit('essai : rien fait')
if I.port_ouvert(5555): sys.exit('le serveur tourne : l\'arreter d\'abord, rien fait')
sv = R + '/sauvegardes/installs/%s-encyclopedie' % datetime.datetime.now().strftime('%Y%m%d-%H%M%S'); os.makedirs(sv)
for f in (TR, CL + '/LangGlours.as', G + '/' + W, G + '/game.jar', R + '/creations/donjons/frigost/glours/generer.py'): shutil.copy2(f, sv)
I.allumer_base()
with open(sv + '/starloco_game.sql', 'w', encoding='utf-8') as f:
    r = subprocess.run([DB + '/mariadb-dump.exe', '--defaults-extra-file=' + CNF, 'starloco_game'], stdout=f, stderr=subprocess.PIPE, text=True)
if r.returncode: sys.exit('dump rate, rien applique : ' + r.stderr[-500:])
print('sauvegarde :', sv)
with open(ICI + '/sortie/panoplies.sql', 'rb') as f: r = subprocess.run([DB + '/mariadb.exe', '--defaults-extra-file=' + CNF, 'starloco_game'], stdin=f, capture_output=True)
if r.returncode: sys.exit('SQL rate : ' + r.stderr.decode('utf-8', 'replace')[-800:])
# bonus de panoplie envoyes a la connexion : la boucle s'arretait au NOMBRE de panoplies (183) et sautait les ids plus grands
remplace(G + '/' + W, '        return ItemSets.size();', '        int max = 0; // plus grand id + 1 (les ids ont des trous)\n        for (int id : ItemSets.keySet()) if (id > max) max = id;\n        return max + 1;')
I.lancer(['bash', R + '/outils/java.sh', W], cwd=G)
t = open(R + '/creations/donjons/frigost/glours/generer.py', 'rb').read(); open(R + '/creations/donjons/frigost/glours/generer.py', 'wb').write(t.replace(b'PANO = 216 ', b'PANO = 323 ', 1))
client(CL)
I.lancer(['node', 'tools/package.mjs'], cwd=C, shell=True)
print('Termine. Redemarrer le serveur puis le client.')
