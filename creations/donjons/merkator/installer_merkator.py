# Installe le donjon Aquadome de Merkator. PAR DEFAUT : essai, rien n'est modifie.
#   python -I installer_merkator.py            -> verifie les ids dans la base (lecture seule si elle tourne) et liste ce qui serait fait
#   python -I installer_merkator.py --vraiment -> sauvegarde puis installe (serveur ET client doivent etre arretes)
#   --ids-ok : continuer meme si des ids sont deja pris (reinstallation de nos propres ids)
# Lit sortie\ids.json (ecrit par generer.py) : rien a changer ici pour un autre donjon sauf le bloc PARAMETRES.
# Le mot de passe de la base n'est jamais lu : secrets/client-starloco.cnf est passe tel quel a mariadb.
import os, sys, shutil, subprocess, datetime, re, json
ICI = os.path.dirname(os.path.abspath(__file__)).replace('\\', '/'); S = ICI + '/sortie'
R = 'C:/DofusLocal'; G = R + '/serveur/game'; DATA = G + '/scripts/data'
C = 'C:/RetroClient'; OV = C + '/overlay-local/resources/app/retroclient'
DB = R + '/outils/mariadb/bin'; CNF = R + '/secrets/client-starloco.cnf'
sys.path.insert(0, R + '/outils'); import installer as I
VRAI = '--vraiment' in sys.argv

# ---------------------------------------------------------------- PARAMETRES
NOM, LUA, CLASSE = 'merkator', 'AquadomeMerkator', 'LangMerkator'
DOSSIER_CARTES = DATA + '/maps/dungeons/'
LIGNE_DATA = 'requireReload("data/AquadomeMerkator") -- donjon Aquadome de Merkator (Merkator, niveau 200)'
APRES_DATA = 'requireReload("data/CavernesKolosso")'
LIGNE_TR = 'dofus.%s.appliquer(sKey,_loc7_);' % CLASSE
APRES_TR = 'dofus.LangRoyalmouth.appliquer'
TACTIQUE = False           # True seulement sans decor peint (sinon les dalles tactiques cachent le fond)
PNJ, QUESTION, REPONSE = 1620, 10270, 103170
CFG_ENTREE = (29705, 240)
# ----------------------------------------------------------------
TR = C + '/src/classes/dofus/utils/DofusTranslator.as'
BF = C + '/src/classes/ank/battlefield/Battlefield.as'
IDS = json.load(open(S + '/ids.json'))
L = lambda x: ','.join(map(str, x))

copies = [(S + '/%s.lua' % LUA, DATA + '/%s.lua' % LUA), (S + '/%s.as' % CLASSE, C + '/src/classes/dofus/%s.as' % CLASSE)]
for f in sorted(os.listdir(S + '/cartes')):
    copies.append((S + '/cartes/' + f, (DOSSIER_CARTES if f.endswith('.lua') else OV + '/data/maps/') + f))
for d, _, fs in os.walk(S + '/clips'):            # icones (clips/items) et decors peints (clips/fonds)
    for f in sorted(fs):
        r = os.path.relpath(os.path.join(d, f), S).replace('\\', '/'); copies.append((S + '/' + r, OV + '/' + r))
sprites_manquants = []
for n in IDS['gfx']:
    if os.path.isfile(ICI + '/sprites/%d.swf' % n): copies.append((ICI + '/sprites/%d.swf' % n, OV + '/clips/sprites/%d.swf' % n))
    else: sprites_manquants.append(n)

# ---------------------------------------------------------------- ids libres ? (lecture seule ; seulement si la base tourne)
REQ = ("select 'sorts',count(*) from sorts where id in (%s) union all select 'monstres',count(*) from monsters where id in (%s) "
       "union all select 'objets',count(*) from item_template where id in (%s) union all select 'panoplies',count(*) from itemsets where id in (%s) "
       "union all select 'recettes',count(*) from crafts where id in (%s) union all select 'gfx',count(*) from monsters where gfxID in (%s) and id not in (%s) "
       "union all select 'pnj',count(*) from npc_template where id=%d"
       % (L(IDS['sorts']), L(IDS['monstres']), L(IDS['objets']), L(IDS['panoplies']), L(IDS['recettes'] or [0]), L(IDS['gfx']), L(IDS['monstres']), PNJ))
def ids_pris():
    r = subprocess.run([DB + '/mariadb.exe', '--defaults-extra-file=' + CNF, '-N', 'starloco_game', '-e', REQ], capture_output=True, text=True)
    if r.returncode: return None
    return {l.split('\t')[0]: int(l.split('\t')[1]) for l in r.stdout.strip().split('\n') if '\t' in l}
def conflits_fichiers():
    """cartes / sprites / icones deja presents ailleurs, ids de PNJ/dialogue deja utilises dans les Lua"""
    out = []
    for mid in IDS['cartes']:
        for d, _, fs in os.walk(DATA + '/maps'):
            out += ['carte %d deja dans %s' % (mid, d) for f in fs if f.startswith('%d_' % mid) and d.replace('\\', '/') + '/' != DOSSIER_CARTES]
    for f in os.listdir(DATA):
        if f.endswith('.lua') and f != LUA + '.lua':
            t = open(DATA + '/' + f, encoding='utf-8', errors='replace').read()
            for v, n in (('Npc(%d,' % PNJ, 'PNJ'), (', %d, 6602' % QUESTION, 'question'), (str(REPONSE), 'reponse')):
                if v in t: out.append('%s deja utilise dans %s' % (n, f))
    return out

print('A faire :')
print('  1. dump de starloco_game -> sauvegardes, puis %s.sql' % NOM)
for a, b in copies: print('  copie %-32s -> %s%s' % (os.path.basename(a), b.replace(R, '').replace(C, 'RetroClient'), '  (REMPLACE)' if os.path.exists(b) else ''))
print('  Data.lua : + ' + LIGNE_DATA)
print('  DofusTranslator.as : + ' + LIGNE_TR)
if TACTIQUE: print('  Battlefield.as : CARTES_TACTIQUES + ' + ','.join('m%d:true' % m for m in IDS['cartes']))
print('  node tools/package.mjs puis verifier_carte.py %d-%d --donjon %s.lua' % (IDS['cartes'][0], IDS['cartes'][-1], LUA))
print('  Java : java\\accroches.py --vraiment (Merkator.java + 5 lignes "Merkator." dans Formulas/Fight/SpellEffect, game.jar)')
print('  ENTREE du donjon : PNJ %d sur la carte %s' % (PNJ, CFG_ENTREE) if CFG_ENTREE else '  ENTREE du donjon : non installee (PNJ %d sans carte)' % PNJ)
if sprites_manquants: print('  SPRITES ABSENTS (monstres invisibles) :', sprites_manquants)
manque = [a for a, _ in copies if not os.path.isfile(a)]
if manque: print('MANQUE :', manque)
cf = conflits_fichiers()
print('conflits fichiers/Lua :', cf or 'aucun')
pris = ids_pris()
print('ids deja pris dans la base :', 'base eteinte, non verifie' if pris is None else (pris if any(pris.values()) else 'aucun (tous libres)'))
if not VRAI:
    print('\n[essai] rien n\'a ete modifie. Ajouter --vraiment pour installer.'); sys.exit(0)

# ================================================================= vraie installation
if manque: sys.exit('fichiers manquants, rien fait')
if cf and '--ids-ok' not in sys.argv: sys.exit('conflits ci-dessus, rien fait (--ids-ok pour forcer)')
if I.port_ouvert(5555): sys.exit('le serveur tourne : l\'arreter d\'abord, rien fait')
sv = R + '/sauvegardes/installs/%s-%s' % (datetime.datetime.now().strftime('%Y%m%d-%H%M%S'), NOM); os.makedirs(sv)
for _, b in copies:
    if os.path.exists(b): os.makedirs(os.path.dirname(sv + '/f/' + b.replace(':', '')), exist_ok=True); shutil.copy2(b, sv + '/f/' + b.replace(':', ''))
for b in (G + '/scripts/Data.lua', TR, BF): shutil.copy2(b, sv + '/' + os.path.basename(b))
I.allumer_base()
with open(sv + '/starloco_game.sql', 'w', encoding='utf-8') as f:
    r = subprocess.run([DB + '/mariadb-dump.exe', '--defaults-extra-file=' + CNF, 'starloco_game'], stdout=f, stderr=subprocess.PIPE, text=True)
if r.returncode: sys.exit('dump rate, rien applique : ' + r.stderr[-500:])
print('sauvegarde :', sv)
pris = ids_pris() or {}
if any(pris.values()) and '--ids-ok' not in sys.argv:
    sys.exit('ids deja pris %s : arrete, rien applique (sauvegarde faite). --ids-ok si ce sont les notres.' % pris)
with open(S + '/%s.sql' % NOM, 'rb') as f:
    r = subprocess.run([DB + '/mariadb.exe', '--defaults-extra-file=' + CNF, 'starloco_game'], stdin=f, capture_output=True)
if r.returncode: sys.exit('SQL rate : %s\nrestaurer avec %s/starloco_game.sql' % (r.stderr.decode('utf-8', 'replace')[-800:], sv))
for a, b in copies: os.makedirs(os.path.dirname(b), exist_ok=True); shutil.copy2(a, b)

def ajouter(chemin, apres, ligne):
    t = open(chemin, 'rb').read().decode('utf-8'); nl = '\r\n' if '\r\n' in t else '\n'
    if ligne in t: return
    i = t.index(apres); j = t.index(nl, i) + len(nl)
    ind = re.match(r'[ \t]*', t[t.rfind(nl, 0, i) + len(nl):]).group(0)
    open(chemin, 'wb').write((t[:j] + ind + ligne + nl + t[j:]).encode('utf-8'))
ajouter(G + '/scripts/Data.lua', APRES_DATA, LIGNE_DATA)
ajouter(TR, APRES_TR, LIGNE_TR)
if TACTIQUE:
    t = open(BF, 'rb').read().decode('utf-8')
    neuf = ''.join(',m%d:true' % m for m in IDS['cartes'] if 'm%d:true' % m not in t)
    if neuf: open(BF, 'wb').write(re.sub(r'(static var CARTES_TACTIQUES = \{[^}]*)\}', lambda m: (m.group(1) + neuf).replace('{,', '{') + '}', t, 1).encode('utf-8'))

I.lancer([sys.executable, '-I', ICI + '/java/accroches.py', '--vraiment'], cwd=ICI + '/java')   # passif de Merkator (version Abrak)
I.lancer([sys.executable, '-I', R + '/creations/systemes/abrak-mecaniques/java/accroches.py', '--vraiment'], cwd=R + '/creations/systemes/abrak-mecaniques/java')   # sorts declenches (Sakai + Merkator)
print('client : node tools/package.mjs ...')
I.lancer(['node', 'tools/package.mjs'], cwd=C, shell=True)
v = R + '/outils/cartes/verifier_carte.py'
for args in (['%d-%d' % (IDS['cartes'][0], IDS['cartes'][-1])], ['--donjon', DATA + '/%s.lua' % LUA]):
    print(subprocess.run([sys.executable, '-I', v] + args, capture_output=True, text=True).stdout[-1500:])
print('\nTermine. Redemarrer le serveur puis le client. Sauvegarde :', sv)
