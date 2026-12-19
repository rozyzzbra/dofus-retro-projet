"""Installe le PNJ de test Kosme Tik + 22 cosmetiques Abrak portes.
  python installer_kosme.py            -> essai (ne change rien)
  python installer_kosme.py --vraiment -> sauvegarde puis installe (serveur NON relance ; game.jar NON touche)
Le build client (package.mjs) et les redemarrages sont faits a part.
"""
import os, sys, shutil, subprocess, time

ICI = os.path.dirname(os.path.abspath(__file__)).replace('\\', '/'); S = ICI + '/sortie'
D = 'C:/DofusLocal'; C = 'C:/RetroClient'; DB = D + '/outils/mariadb/bin'; CNF = D + '/secrets/client-starloco.cnf'
DATA = D + '/serveur/game/scripts/Data.lua'
LUA = D + '/serveur/game/scripts/data/KosmeTik.lua'
TR = C + '/src/classes/dofus/utils/DofusTranslator.as'
AS = C + '/src/classes/dofus/LangKosmeTik.as'
ACC = C + '/overlay-local/resources/app/retroclient/clips/sprites/accessories'
ACC_DIST = C + '/dist/windows/resources/app/retroclient/clips/sprites/accessories'
L_DATA = 'requireReload("data/KosmeTik") -- Kosme Tik : PNJ de test, donne 22 cosmetiques Abrak'
L_TR = 'dofus.LangKosmeTik.appliquer(sKey,_loc7_);'
vrai = '--vraiment' in sys.argv

sav = D + '/sauvegardes/kosme-tik-' + time.strftime('%Y%m%d-%H%M%S')
print('ESSAI (rien de change)' if not vrai else 'INSTALLATION', '- sauvegarde ->', sav)
print('a installer : 22 items (kosme.sql), KosmeTik.lua, LangKosmeTik.as, a14.swf, accessories.swf patche')
print('wiring : +1 ligne Data.lua (apres CartesLainu), +1 ligne DofusTranslator.as (apres LangCartes)')
for f in (S + '/kosme.sql', S + '/KosmeTik.lua', S + '/LangKosmeTik.as', ICI + '/a14.swf', ICI + '/accessories.swf'):
    assert os.path.exists(f), 'manque : ' + f
if not vrai:
    print('OK pour --vraiment.'); sys.exit(0)

os.makedirs(sav)
# 1) sauvegardes
for f in (DATA, TR, ACC_DIST + '/accessories.swf', ACC + '/accessories.swf'):
    if os.path.exists(f): shutil.copy(f, sav + '/' + os.path.basename(f) + ('.overlay' if f == ACC + '/accessories.swf' else ''))
with open(sav + '/item_template.sql', 'wb') as o:
    subprocess.run([DB + '/mariadb-dump.exe', '--defaults-extra-file=' + CNF, 'starloco_game', 'item_template'], stdout=o, check=True)
print('sauvegarde faite (Data.lua, DofusTranslator.as, accessories.swf, dump item_template)')

# 2) SQL (items)
with open(S + '/kosme.sql', 'rb') as i:
    r = subprocess.run([DB + '/mariadb.exe', '--defaults-extra-file=' + CNF, '--default-character-set=utf8', 'starloco_game'], stdin=i, capture_output=True, text=True)
assert r.returncode == 0, 'SQL: ' + r.stderr
print('SQL applique (INSERT IGNORE 22 items)')

# 3) fichiers serveur + client
shutil.copy(S + '/KosmeTik.lua', LUA)
shutil.copy(S + '/LangKosmeTik.as', AS)
for dossier in (ACC, ACC_DIST):
    os.makedirs(dossier, exist_ok=True)
    shutil.copy(ICI + '/a14.swf', dossier + '/a14.swf')
    shutil.copy(ICI + '/accessories.swf', dossier + '/accessories.swf')
print('copie : KosmeTik.lua, LangKosmeTik.as, a14.swf + accessories.swf (overlay + dist)')

# 4) wiring Data.lua
t = open(DATA, encoding='utf-8', newline='').read()
if 'data/KosmeTik' not in t:
    nl = '\r\n' if '\r\n' in t else '\n'; ap = 'requireReload("data/CartesLainu")'
    i = t.index(ap); j = t.index(nl, i) if nl in t[i:] else len(t)
    t = t[:j] + nl + L_DATA + t[j:]; open(DATA, 'w', encoding='utf-8', newline='').write(t)
    print('Data.lua : ligne KosmeTik ajoutee')
# 5) wiring DofusTranslator.as
t = open(TR, encoding='utf-8', newline='').read()
if L_TR not in t:
    nl = '\r\n' if '\r\n' in t else '\n'; ap = 'dofus.LangCartes.appliquer(sKey,_loc7_);'
    i = t.index(ap) + len(ap); t = t[:i] + nl + '      ' + L_TR + t[i:]; open(TR, 'w', encoding='utf-8', newline='').write(t)
    print('DofusTranslator.as : appel LangKosmeTik ajoute')

print('\nFAIT cote fichiers + DB. Reste (a part) :')
print('  1) build client : cd C:/RetroClient && node tools/package.mjs')
print('  2) redemarrer le SERVEUR (charge KosmeTik.lua + nouveaux items) et le CLIENT')
print('  Kosme Tik : carte Astrub 7411 (respawn), parle-lui pour recevoir les 22 cosmetiques.')
