# Installe une zone de cartes reprise d'Abrak (sortie/<zone>/, ecrite par generer.py). PAR DEFAUT : essai, rien n'est modifie.
#   python -I installer_cartes.py vulkania            -> liste ce qui serait fait + conflits
#   python -I installer_cartes.py vulkania --vraiment -> sauvegarde puis installe (serveur arrete : port 5555 libre)
# Serveur : Lua dans scripts/data/maps/abrak-<zone>/ (charge par loadPack("data/maps")).
# Client  : swf dans overlay-local ET dist (data/maps), Lang<Zone>.as + ligne dans DofusTranslator.as, puis node tools/package.mjs.
# Base de donnees : rien (comme Frigost, les sous-zones sont declarees cote client seulement).
import os, sys, shutil, subprocess, datetime, re, json
ICI = os.path.dirname(os.path.abspath(__file__)).replace('\\', '/')
R = 'C:/DofusLocal'; G = R + '/serveur/game'; DATA = G + '/scripts/data'
C = 'C:/RetroClient'
CLIENT_MAPS = [C + '/overlay-local/resources/app/retroclient/data/maps', C + '/dist/windows/resources/app/retroclient/data/maps']
TR = C + '/src/classes/dofus/utils/DofusTranslator.as'
APRES_TR = 'dofus.LangDonjons.appliquer'
sys.path.insert(0, R + '/outils'); import installer as I

zone = [a for a in sys.argv[1:] if not a.startswith('--')]
if not zone: sys.exit(__doc__ if __doc__ else 'zone ?')
zone = zone[0]; VRAI = '--vraiment' in sys.argv
S = ICI + '/sortie/' + zone; IDS = json.load(open(S + '/ids.json'))
K = IDS['classe']; DOSSIER = DATA + '/maps/abrak-' + IDS['dossier']
LIGNE_TR = 'dofus.%s.appliquer(sKey,_loc7_);' % K

copies = [(S + '/%s.as' % K, C + '/src/classes/dofus/%s.as' % K)]
ACCES = IDS.get('acces')                      # passeur (PNJ) : scripts/data/<ACCES>.lua + ligne dans Data.lua
DATA_LUA = G + '/scripts/Data.lua'
LIGNE_DATA = 'requireReload("data/%s") -- cartes reprises d\'Abrak (%s) : passeur' % (ACCES, zone) if ACCES else None
APRES_DATA = 'requireReload("data/FrigostAcces")'
if ACCES: copies.append((S + '/%s.lua' % ACCES, DATA + '/%s.lua' % ACCES))
for f in sorted(os.listdir(S + '/cartes')):
    if f.endswith('.lua'): copies.append((S + '/cartes/' + f, DOSSIER + '/' + f))
    else: copies += [(S + '/cartes/' + f, d + '/' + f) for d in CLIENT_MAPS]

# conflits : id deja defini dans une autre carte serveur, ou fichier client deja present
conflits = []
ids = set(IDS['cartes'])
for d, _, fs in os.walk(DATA):
    if d.replace('\\', '/').startswith(DOSSIER): continue
    for f in fs:
        m = re.match(r'(\d+)_', f)
        if f.endswith('.lua') and m and int(m.group(1)) in ids: conflits.append('carte %s deja dans %s' % (m.group(1), d))
for a, b in copies:
    if b.endswith('.swf') and os.path.exists(b) and not VRAI: conflits.append('swf deja present (sera remplace) : ' + b)

print('Zone %s : %d cartes' % (zone, len(ids)))
print('  serveur : %d Lua -> %s' % (sum(1 for a, b in copies if b.endswith('.lua')), DOSSIER.replace(R, '')))
print('  client  : %d swf -> overlay-local + dist' % (sum(1 for a, b in copies if b.endswith('.swf')) // 2))
print('  client  : %s.as + DofusTranslator.as (+ %s) puis node tools/package.mjs' % (K, LIGNE_TR))
if ACCES: print('  serveur : %s.lua + Data.lua (+ %s)' % (ACCES, LIGNE_DATA))
print('conflits :', conflits or 'aucun')
if not VRAI:
    print('\n[essai] rien n\'a ete modifie. Ajouter --vraiment pour installer.'); sys.exit(0)

if [c for c in conflits if c.startswith('carte')]: sys.exit('cartes deja presentes ailleurs, rien fait')
if I.port_ouvert(5555): sys.exit('le serveur tourne : l\'arreter d\'abord, rien fait')
sv = R + '/sauvegardes/installs/%s-cartes-abrak-%s' % (datetime.datetime.now().strftime('%Y%m%d-%H%M%S'), zone); os.makedirs(sv)
for _, b in copies:
    if os.path.exists(b):
        os.makedirs(os.path.dirname(sv + '/f/' + b.replace(':', '')), exist_ok=True); shutil.copy2(b, sv + '/f/' + b.replace(':', ''))
shutil.copy2(TR, sv + '/DofusTranslator.as'); shutil.copy2(DATA_LUA, sv + '/Data.lua')
if os.path.isdir(DOSSIER): shutil.copytree(DOSSIER, sv + '/ancien-dossier-serveur')
print('sauvegarde :', sv)

if os.path.isdir(DOSSIER): shutil.rmtree(DOSSIER)          # on remplace le dossier de la zone en entier (cartes retirees comprises)
for a, b in copies: os.makedirs(os.path.dirname(b), exist_ok=True); shutil.copy2(a, b)

def ajouter(chemin, apres, ligne):
    t = open(chemin, 'rb').read().decode('utf-8'); nl = '\r\n' if '\r\n' in t else '\n'
    if ligne in t: return
    i = t.index(apres); j = t.index(nl, i) + len(nl)
    ind = re.match(r'[ \t]*', t[t.rfind(nl, 0, i) + len(nl):]).group(0)
    open(chemin, 'wb').write((t[:j] + ind + ligne + nl + t[j:]).encode('utf-8'))
ajouter(TR, APRES_TR, LIGNE_TR)
if ACCES: ajouter(DATA_LUA, APRES_DATA, LIGNE_DATA)

print('client : node tools/package.mjs ...', flush=True)
I.lancer(['node', 'tools/package.mjs'], cwd=C, shell=True)
v = R + '/outils/cartes/verifier_carte.py'
r = subprocess.run([sys.executable, '-I', v] + [str(m) for m in sorted(ids)], capture_output=True, text=True)
open(sv + '/verification.txt', 'w', encoding='utf-8').write(r.stdout + r.stderr)
print(r.stdout[-2500:])
print('\nTermine. Redemarrer le serveur puis le client. Sauvegarde :', sv)
