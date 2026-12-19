# Installe les donjons comme Abrak (lancer generer.py avant). Sans --vraiment : ne fait rien. Serveur arrete.
#   sauvegarde -> butin.sql -> lua -> LangDonjons.as. Ensuite relancer l'encyclopedie (generer.py puis installer.py --vraiment), qui compile le client.
import os, sys, shutil, subprocess, datetime
R = 'C:/DofusLocal'; ICI = R + '/creations/donjons/donjons-abrak'; CL = 'C:/RetroClient/src/classes/dofus'; D = R + '/serveur/game/scripts/data'
sys.path.insert(0, R + '/outils'); import installer as I
CNF = R + '/secrets/client-starloco.cnf'; DB = R + '/outils/mariadb/bin'; TR = CL + '/utils/DofusTranslator.as'
LUA = {'AbrakDonjons.lua': D, 'LordCrow.lua': D + '/dungeons'}; LUA.update({n: D + '/npcs/dungeons' for n in ('783_Lorkos.lua', '784_Fwoued.lua', '778_Kazy_Ingalsse.lua', '797_Josette_Taplane.lua')})
if '--vraiment' not in sys.argv: sys.exit('essai : rien fait')
if I.port_ouvert(5555): sys.exit("le serveur tourne : l'arreter d'abord, rien fait")
sv = R + '/sauvegardes/installs/%s-donjons-abrak' % datetime.datetime.now().strftime('%Y%m%d-%H%M%S'); os.makedirs(sv)
for n, d in LUA.items(): shutil.copy2(d + '/' + n, sv)
shutil.copy2(TR, sv)
with open(sv + '/starloco_game.sql', 'w', encoding='utf-8') as f: r = subprocess.run([DB + '/mariadb-dump.exe', '--defaults-extra-file=' + CNF, 'starloco_game'], stdout=f, stderr=subprocess.PIPE, text=True)
if r.returncode: sys.exit('dump rate, rien applique : ' + r.stderr[-500:])
print('sauvegarde :', sv)
with open(ICI + '/sortie/butin.sql', 'rb') as f: r = subprocess.run([DB + '/mariadb.exe', '--defaults-extra-file=' + CNF, '--default-character-set=utf8', 'starloco_game'], stdin=f, capture_output=True)
if r.returncode: sys.exit('SQL rate : ' + r.stderr.decode('utf-8', 'replace')[-800:])
for n, d in LUA.items(): shutil.copyfile(ICI + '/sortie/' + n, d + '/' + n)
shutil.copyfile(ICI + '/sortie/LangDonjons.as', CL + '/LangDonjons.as')
t = open(TR, 'rb').read().decode('utf-8'); nl = '\r\n' if '\r\n' in t else '\n'; a = '      dofus.LangEncyclo.appliquer(sKey,_loc7_);' + nl
if 'LangDonjons' not in t: assert t.count(a) == 1; open(TR, 'wb').write(t.replace(a, a + a.replace('LangEncyclo', 'LangDonjons')).encode('utf-8'))
print('Serveur fait. Client : relancer encyclopedie/generer.py puis installer.py --vraiment')
