# Installe le donjon Cavernes du Kolosso et le craft du Baton Brageut. PAR DEFAUT : essai, rien n'est modifie.
#   python -I installer_kolosso.py            -> liste ce qui serait fait
#   python -I installer_kolosso.py --vraiment -> sauvegarde puis installe (serveur ET client doivent etre arretes)
# Le mot de passe de la base n'est jamais lu : secrets/client-starloco.cnf est passe tel quel a mariadb.
# Modele : glours\installer_glours.py.
import os, sys, shutil, subprocess, datetime, re
ICI = os.path.dirname(os.path.abspath(__file__)).replace('\\', '/'); S = ICI + '/sortie'
R = 'C:/DofusLocal'; G = R + '/serveur/game'; DATA = G + '/scripts/data'
C = 'C:/RetroClient'; OV = C + '/overlay-local/resources/app/retroclient'
DB = R + '/outils/mariadb/bin'; CNF = R + '/secrets/client-starloco.cnf'
sys.path.insert(0, R + '/outils'); import installer as I
VRAI = '--vraiment' in sys.argv

copies = [(S + '/CavernesKolosso.lua', DATA + '/CavernesKolosso.lua'),
          (S + '/LangKolosso.as', C + '/src/classes/dofus/LangKolosso.as')]
for f in sorted(os.listdir(S + '/cartes')):
    copies.append((S + '/cartes/' + f, (DATA + '/maps/frigost/' if f.endswith('.lua') else OV + '/data/maps/') + f))
for t in sorted(os.listdir(S + '/clips/items')):
    for f in sorted(os.listdir(S + '/clips/items/' + t)):
        copies.append((S + '/clips/items/%s/%s' % (t, f), OV + '/clips/items/%s/%s' % (t, f)))
for n in range(9173, 9181):
    copies.append((ICI + '/sprites/%d.swf' % n, OV + '/clips/sprites/%d.swf' % n))
LIGNE_DATA = 'requireReload("data/CavernesKolosso") -- Frigost : donjon Cavernes du Kolosso (Kolosso, Professeur Xa)'
LIGNE_TR = 'dofus.LangKolosso.appliquer(sKey,_loc7_);'
TR = C + '/src/classes/dofus/utils/DofusTranslator.as'

print('A faire :')
print('  1. dump de starloco_game -> sauvegardes, puis kolosso.sql (ids verifies libres avant, sinon arret)')
print('     (sorts 3842-3866, monstres, clef 11180, ressources 11919-11932, baton 20445, recette, + baton dans le metier Sculpteur de Batons)')
for a, b in copies: print('  copie %-40s -> %s%s' % (os.path.basename(a), b.replace(R, '').replace(C, 'RetroClient'), '  (REMPLACE)' if os.path.exists(b) else ''))
print('  Data.lua : + ' + LIGNE_DATA)
print('  DofusTranslator.as : + ' + LIGNE_TR + ' (apres LangGlours)')
print('  generer_cartes.py (cartes 16026-16028 Crocs de verre, LangFrigost.as, FrigostAcces.lua : 4e destination du bateau)')
print('  node tools/package.mjs puis verifier_carte.py 16026-16028 16030-16034')
manque = [a for a, _ in copies if not os.path.isfile(a)]
deja = [b for _, b in copies if os.path.exists(b)]
if manque: print('MANQUE :', manque)
if deja: print('ATTENTION, fichiers deja presents (seront remplaces, sauvegarde faite) :', len(deja))
if not VRAI:
    print('\n[essai] rien n\'a ete modifie. Ajouter --vraiment pour installer.'); sys.exit(0)
if manque: sys.exit('fichiers manquants, rien fait')
if I.port_ouvert(5555): sys.exit('le serveur tourne : l\'arreter d\'abord, rien fait')

# sauvegardes
sv = R + '/sauvegardes/installs/%s-kolosso' % datetime.datetime.now().strftime('%Y%m%d-%H%M%S'); os.makedirs(sv)
for _, b in copies:
    if os.path.exists(b): os.makedirs(os.path.dirname(sv + '/f/' + b.replace(':', '')), exist_ok=True); shutil.copy2(b, sv + '/f/' + b.replace(':', ''))
for b in (G + '/scripts/Data.lua', TR, C + '/src/classes/dofus/LangFrigost.as', DATA + '/FrigostAcces.lua'):
    shutil.copy2(b, sv + '/' + os.path.basename(b))
for f in os.listdir(DATA + '/maps/frigost'):
    if f.startswith(('16026', '16027', '16028')): shutil.copy2(DATA + '/maps/frigost/' + f, sv)
I.allumer_base()
with open(sv + '/starloco_game.sql', 'w', encoding='utf-8') as f:
    r = subprocess.run([DB + '/mariadb-dump.exe', '--defaults-extra-file=' + CNF, 'starloco_game'], stdout=f, stderr=subprocess.PIPE, text=True)
if r.returncode: sys.exit('dump rate, rien applique : ' + r.stderr[-500:])
print('sauvegarde :', sv)

# ids libres ?
q = ("select 'sorts',count(*) from sorts where id between 3842 and 3866 "
     "union all select 'monstres',count(*) from monsters where id between 2865 and 2872 "
     "union all select 'objets',count(*) from item_template where id in (11180,11919,11922,11924,11925,11927,11930,11931,11932,20445) "
     "union all select 'recette',count(*) from crafts where id=20445 "
     "union all select 'pnj',count(*) from npc_template where id=1612")
out = subprocess.run([DB + '/mariadb.exe', '--defaults-extra-file=' + CNF, '-N', 'starloco_game', '-e', q], capture_output=True, text=True).stdout
print(out.strip())
if any(l.split('\t')[1] != '0' for l in out.strip().split('\n') if '\t' in l):
    print('ATTENTION : ids deja pris (le .sql fait des DELETE avant INSERT ; verifier que ce ne sont pas d\'autres contenus)')
    if '--ids-ok' not in sys.argv: sys.exit('arrete, rien applique (sauvegarde faite). Relancer avec --ids-ok si c\'est voulu.')
with open(S + '/kolosso.sql', 'rb') as f:
    r = subprocess.run([DB + '/mariadb.exe', '--defaults-extra-file=' + CNF, 'starloco_game'], stdin=f, capture_output=True)
if r.returncode: sys.exit('SQL rate : %s\nrestaurer avec %s/starloco_game.sql' % (r.stderr.decode('utf-8', 'replace')[-800:], sv))

for a, b in copies: os.makedirs(os.path.dirname(b), exist_ok=True); shutil.copy2(a, b)

def ajouter(chemin, apres, ligne):
    t = open(chemin, 'rb').read().decode('utf-8'); nl = '\r\n' if '\r\n' in t else '\n'
    if ligne in t: return
    i = t.index(apres); j = t.index(nl, i) + len(nl)
    ind = re.match(r'[ \t]*', t[t.rfind(nl, 0, i) + len(nl):]).group(0)
    open(chemin, 'wb').write((t[:j] + ind + ligne + nl + t[j:]).encode('utf-8'))
ajouter(G + '/scripts/Data.lua', 'requireReload("data/AntichambreGloursons")', LIGNE_DATA)
ajouter(TR, 'dofus.LangGlours.appliquer', LIGNE_TR)

I.lancer([sys.executable, '-I', R + '/creations/donjons/frigost/generer_cartes.py'], cwd=R + '/creations/donjons/frigost')
print('client : node tools/package.mjs ...')
I.lancer(['node', 'tools/package.mjs'], cwd=C, shell=True)
v = R + '/outils/cartes/verifier_carte.py'
for args in (['16026-16028', '16030-16034'], ['--donjon', DATA + '/CavernesKolosso.lua']):
    print(subprocess.run([sys.executable, '-I', v] + args, capture_output=True, text=True).stdout[-1500:])
print('\nTermine. Redemarrer le serveur puis le client. Sauvegarde :', sv)
