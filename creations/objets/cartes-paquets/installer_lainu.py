# Installe Lainu Prof + butin des paquets. python -I installer_lainu.py [--vraiment] (sans option : essai, ne change rien)
import os, shutil, subprocess, sys, time
ICI = os.path.dirname(os.path.abspath(__file__)); S = ICI + '/sortie'
D = 'C:/DofusLocal'; C = 'C:/RetroClient'; DB = D + '/outils/mariadb/bin'; CNF = D + '/secrets/client-starloco.cnf'
LUA = D + '/serveur/game/scripts/data/CartesLainu.lua'; DATA = D + '/serveur/game/scripts/Data.lua'
AS = C + '/src/classes/dofus/LangCartes.as'; TR = C + '/src/classes/dofus/utils/DofusTranslator.as'
L_DATA = 'requireReload("data/CartesLainu") -- Lainu Prof : classeur de cartes, recycleur, quete (Abrak)'
L_TR = 'dofus.LangCartes.appliquer(sKey,_loc7_);'
vrai = '--vraiment' in sys.argv
subprocess.run([sys.executable, '-I', ICI + '/lainu.py'], check=True)
sav = D + '/sauvegardes/cartes-lainu-' + time.strftime('%Y%m%d-%H%M%S')
print('essai' if not vrai else 'INSTALLATION', '- sauvegarde :', sav)
if not vrai: sys.exit(0)
os.makedirs(sav)
for f in (DATA, TR, LUA, AS):
    if os.path.exists(f): shutil.copy(f, sav + '/' + os.path.basename(f))
for t in ('drops', 'item_template'):
    with open(sav + '/%s.sql' % t, 'wb') as o:
        subprocess.run([DB + '/mariadb-dump.exe', '--defaults-extra-file=' + CNF, 'starloco_game', t], stdout=o, check=True)
with open(S + '/lainu.sql', 'rb') as i:
    r = subprocess.run([DB + '/mariadb.exe', '--defaults-extra-file=' + CNF, 'starloco_game'], stdin=i, capture_output=True, text=True)
print('SQL :', 'ok' if r.returncode == 0 else r.stderr)
if r.returncode: sys.exit(1)
shutil.copy(S + '/CartesLainu.lua', LUA); shutil.copy(S + '/LangCartes.as', AS)
t = open(DATA, encoding='utf-8', newline='').read()
if 'data/CartesLainu' not in t:
    nl = '\r\n' if '\r\n' in t else '\n'; ap = 'requireReload("data/MineSakai")'
    i = t.index(ap); j = t.index(nl, i) if nl in t[i:] else len(t)
    t = t[:j] + nl + L_DATA + t[j:]; open(DATA, 'w', encoding='utf-8', newline='').write(t)
t = open(TR, encoding='utf-8', newline='').read()
if L_TR not in t:
    nl = '\r\n' if '\r\n' in t else '\n'; ap = 'dofus.LangSakai.appliquer(sKey,_loc7_);'
    i = t.index(ap) + len(ap); t = t[:i] + nl + '      ' + L_TR + t[i:]; open(TR, 'w', encoding='utf-8', newline='').write(t)
# icones des cartes brillantes : copie de l'icone de la carte normale (clips/items/<type>/<gfx>.swf, gfx + 464)
import re
OV = C + '/overlay-local/resources/app/retroclient/clips/items'; BASE = C + '/dist/windows/resources/app/retroclient/clips/items'
n = 0
for t in (119, 120, 121, 122):
    d = BASE + '/%d' % t
    if not os.path.isdir(d): continue
    os.makedirs(OV + '/%d' % t, exist_ok=True)
    for f in os.listdir(d):
        m = re.fullmatch(r'(\d+)\.swf', f)
        if m and 1 <= int(m[1]) <= 464 and not os.path.exists(OV + '/%d/%d.swf' % (t, int(m[1]) + 464)):
            shutil.copy(d + '/' + f, OV + '/%d/%d.swf' % (t, int(m[1]) + 464)); n += 1
print('icones brillantes copiees :', n)
print('Lua, Data.lua, LangCartes.as, DofusTranslator.as : ok. Client : cd C:/RetroClient && node tools/package.mjs')
