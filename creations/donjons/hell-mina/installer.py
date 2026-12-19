# Installe l'Antre d'Hell Mina (lancer generer.py avant). Sans --vraiment : liste seulement. Serveur et client fermes.
#   sauvegarde (dump + fichiers remplaces) -> SQL -> Lua + Data.lua -> cartes, sprite, icones -> LangHellMina + DofusTranslator -> build + package -> verification
#   Annuler : remettre les fichiers de sauvegardes\installs\<date>-hell-mina\f\, retirer la ligne HellMina de Data.lua et de DofusTranslator.as,
#             recharger starloco_game.sql (ou supprimer : sorts 9747-9752, monstre 10224, objets 43750-43754, panoplie 221, recettes, drops 10224).
import os, sys, shutil, subprocess, datetime
R = 'C:/DofusLocal'; ICI = R + '/creations/donjons/hell-mina'; S = ICI + '/sortie'; D = R + '/serveur/game/scripts'; C = 'C:/RetroClient'; CL = C + '/src/classes/dofus'
CNF = '--defaults-extra-file=' + R + '/secrets/client-starloco.cnf'; DB = R + '/outils/mariadb/bin'; TR = CL + '/utils/DofusTranslator.as'; DATA = D + '/Data.lua'
sys.path.insert(0, R + '/outils'); import installer as I
CLI = [C + x + '/resources/app/retroclient/' for x in ('/overlay-local', '/dist/windows')]
copies = [(S + '/HellMina.lua', D + '/data/HellMina.lua'), (S + '/LangHellMina.as', CL + '/LangHellMina.as')]
os.makedirs(D + '/data/maps/dungeons/HellMina', exist_ok=True)
for f in sorted(os.listdir(S + '/cartes')):
    copies += [(S + '/cartes/' + f, D + '/data/maps/dungeons/HellMina/' + f)] if f.endswith('.lua') else [(S + '/cartes/' + f, c + 'data/maps/' + f) for c in CLI]
copies += [(ICI + '/sprites/9690.swf', c + 'clips/sprites/9690.swf') for c in CLI]
for t in os.listdir(S + '/clips/items'):
    for f in os.listdir(S + '/clips/items/' + t): copies += [(S + '/clips/items/%s/%s' % (t, f), c + 'clips/items/%s/%s' % (t, f)) for c in CLI]
for a, b in copies:
    if not os.path.isdir(os.path.dirname(b)): os.makedirs(os.path.dirname(b))
    assert os.path.exists(a), a; print('remplace' if os.path.exists(b) else 'nouveau ', b)
t = open(TR, 'rb').read().decode('utf-8'); nl = '\r\n' if '\r\n' in t else '\n'; av = '      dofus.LangMusiques.appliquer(sKey,_loc7_);' + nl; assert t.count(av) == 1
dl = open(DATA, 'rb').read().decode('utf-8'); nl2 = '\r\n' if '\r\n' in dl else '\n'
av2 = 'requireReload("data/AquadomeMerkator") -- donjon Aquadome de Merkator (Merkator, niveau 200)' + nl2; assert dl.count(av2) == 1
if '--vraiment' not in sys.argv: sys.exit('essai : rien fait')
if I.port_ouvert(5555): sys.exit("le serveur tourne : l'arreter d'abord, rien fait")
sv = R + '/sauvegardes/installs/%s-hell-mina' % datetime.datetime.now().strftime('%Y%m%d-%H%M%S'); os.makedirs(sv); I.allumer_base()
for b in [b for _, b in copies] + [TR, DATA]:
    if os.path.exists(b): z = sv + '/f/' + b.replace(':', ''); os.makedirs(os.path.dirname(z), exist_ok=True); shutil.copy2(b, z)
with open(sv + '/starloco_game.sql', 'w', encoding='utf-8') as f: r = subprocess.run([DB + '/mariadb-dump.exe', CNF, 'starloco_game'], stdout=f, stderr=subprocess.PIPE, text=True)
if r.returncode: sys.exit('dump rate, rien applique : ' + r.stderr[-500:])
print('sauvegarde :', sv)
with open(S + '/hell-mina.sql', 'rb') as f: r = subprocess.run([DB + '/mariadb.exe', CNF, '--default-character-set=utf8', 'starloco_game'], stdin=f, capture_output=True)
if r.returncode: sys.exit('SQL rate : ' + r.stderr.decode('utf-8', 'replace')[-800:])
for a, b in copies: shutil.copyfile(a, b)
if 'LangHellMina' not in t: open(TR, 'wb').write(t.replace(av, av + av.replace('LangMusiques', 'LangHellMina')).encode('utf-8'))
if 'data/HellMina' not in dl: open(DATA, 'wb').write(dl.replace(av2, av2 + 'requireReload("data/HellMina") -- donjon Antre d\'Hell Mina (comme Abrak, boss niveau 400)' + nl2).encode('utf-8'))
I.lancer(['node', 'tools/build.mjs'], cwd=C, shell=True)
I.lancer(['node', 'tools/package.mjs'], cwd=C, shell=True)
I.lancer([sys.executable, '-I', R + '/outils/cartes/verifier_carte.py', '32440-32444', '--donjon', D + '/data/HellMina.lua'])
print('Termine. Redemarrer le serveur puis le client.')
