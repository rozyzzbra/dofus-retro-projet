# Installe cochon-tot (lancer generer.py puis ..\donjons-abrak\generer.py avant). Sans --vraiment : ne fait rien. Serveur et client fermes.
#   sauvegarde (dump + fichiers) -> SQL -> Lua -> cartes et icone client -> classes Lang -> encyclopedie (compile le client) -> verification
import os, sys, shutil, subprocess, datetime
R = 'C:/DofusLocal'; S = R + '/creations/donjons/cochon-tot/sortie'; DJ = R + '/creations/donjons/donjons-abrak/sortie'; D = R + '/serveur/game/scripts/data'; C = 'C:/RetroClient'; CL = C + '/src/classes/dofus'
CNF = '--defaults-extra-file=' + R + '/secrets/client-starloco.cnf'; DB = R + '/outils/mariadb/bin'; TR = CL + '/utils/DofusTranslator.as'
sys.path.insert(0, R + '/outils'); import installer as I
copies = [(DJ + '/AbrakDonjons.lua', D + '/AbrakDonjons.lua'), (DJ + '/LangDonjons.as', CL + '/LangDonjons.as'), (S + '/LangCochonTot.as', CL + '/LangCochonTot.as')]
copies += [(DJ + '/' + n, D + '/npcs/dungeons/' + n) for n in ('783_Lorkos.lua', '784_Fwoued.lua')]
for f in sorted(os.listdir(S + '/cartes')):
    copies += [(S + '/cartes/' + f, D + '/maps/dungeons/Minos/' + f)] if f.endswith('.lua') else [(S + '/cartes/' + f, C + x + '/resources/app/retroclient/data/maps/' + f) for x in ('/overlay-local', '/dist/windows')]
copies += [(S + '/clips/items/84/802.swf', C + x + '/resources/app/retroclient/clips/items/84/802.swf') for x in ('/overlay-local', '/dist/windows')]
for a, b in copies: assert os.path.exists(a) and os.path.isdir(os.path.dirname(b)), (a, b); print('remplace' if os.path.exists(b) else 'nouveau ', b)
t = open(TR, 'rb').read().decode('utf-8'); nl = '\r\n' if '\r\n' in t else '\n'; av = '      dofus.LangMerkator.appliquer(sKey,_loc7_);' + nl; assert t.count(av) == 1
if '--vraiment' not in sys.argv: sys.exit('essai : rien fait')
if I.port_ouvert(5555): sys.exit("le serveur tourne : l'arreter d'abord, rien fait")
sv = R + '/sauvegardes/installs/%s-cochon-tot' % datetime.datetime.now().strftime('%Y%m%d-%H%M%S'); os.makedirs(sv); I.allumer_base()
for b in [b for _, b in copies] + [TR]:
    if os.path.exists(b): z = sv + '/f/' + b.replace(':', ''); os.makedirs(os.path.dirname(z), exist_ok=True); shutil.copy2(b, z)
with open(sv + '/starloco_game.sql', 'w', encoding='utf-8') as f: r = subprocess.run([DB + '/mariadb-dump.exe', CNF, 'starloco_game'], stdout=f, stderr=subprocess.PIPE, text=True)
if r.returncode: sys.exit('dump rate, rien applique : ' + r.stderr[-500:])
print('sauvegarde :', sv)
with open(S + '/cochon-tot.sql', 'rb') as f: r = subprocess.run([DB + '/mariadb.exe', CNF, '--default-character-set=utf8', 'starloco_game'], stdin=f, capture_output=True)
if r.returncode: sys.exit('SQL rate : ' + r.stderr.decode('utf-8', 'replace')[-800:])
for a, b in copies: shutil.copyfile(a, b)
if 'LangCochonTot' not in t: open(TR, 'wb').write(t.replace(av, av + av.replace('LangMerkator', 'LangCochonTot')).encode('utf-8'))
for c in (['generer.py'], ['installer.py', '--copie', CL]): I.lancer([sys.executable, '-I', R + '/creations/extraction/encyclopedie/' + c[0]] + c[1:])
I.lancer(['node', 'tools/package.mjs'], cwd=C, shell=True)       # client seulement : game.jar n'est pas touche
I.lancer([sys.executable, '-I', R + '/outils/cartes/verifier_carte.py', '21210-21213', '9880'])
print('Termine. Redemarrer le serveur puis le client.')
