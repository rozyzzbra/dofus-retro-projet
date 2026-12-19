"""Installe les monstres et objets d'Abrak (sorties de generer.py / generer_objets.py / sprites.py).
   python -I installer.py --essai   : dit ce qui serait fait
   python -I installer.py           : sauvegarde (dump base + fichiers client remplaces), SQL, sprites, icones, patch client
Le paquet client (node tools/package.mjs) est lance a part. Ne touche ni au serveur Java ni a MajAmi150."""
import os, sys, json, shutil, subprocess, time
ICI = os.path.dirname(os.path.abspath(__file__)).replace('\\', '/'); os.chdir(ICI)
ESSAI = '--essai' in sys.argv
CLIENT = ['C:/RetroClient/overlay-local/resources/app/retroclient', 'C:/RetroClient/dist/windows/resources/app/retroclient']
MY = 'C:/DofusLocal/outils/mariadb/bin/mariadb.exe'; CNF = '--defaults-extra-file=C:/DofusLocal/secrets/client-starloco.cnf'
SAUV = 'C:/DofusLocal/sauvegardes/abrak-monstres-install-' + time.strftime('%Y%m%d-%H%M%S')
G = json.load(open('sortie/gfx.json')); O = json.load(open('sortie/objets.json'))

sprites = [g for g in G['gfx_a_convertir'] if os.path.exists('sprites/%d.swf' % g)]
manquants = [g for g in G['gfx_a_convertir'] if g not in sprites]
icones = [(t, f) for t in os.listdir('sortie/clips/items') for f in os.listdir('sortie/clips/items/' + t)] if os.path.isdir('sortie/clips/items') else []
deja = [d + '/clips/sprites/%d.swf' % g for d in CLIENT for g in sprites if os.path.exists(d + '/clips/sprites/%d.swf' % g)]
print('monstres %d, sorts %d, objets %d, panoplies %d, recettes %d' % (len(G['monstres']), len(G['sorts']), len(O['objets']), len(O['panoplies']), len(O['recettes'])))
print('sprites a copier %d (deja presents chez moi, non remplaces : %d) ; sprites non convertis : %s' % (len(sprites), len(deja), manquants))
print('icones a copier %d' % len(icones))
if manquants: print('ATTENTION : ces gfx n\'ont pas de swf, les monstres concernes seront invisibles :', manquants)
if ESSAI: sys.exit(0)

os.makedirs(SAUV, exist_ok=True)
with open(SAUV + '/starloco_game.sql', 'wb') as f:
    r = subprocess.run(['C:/DofusLocal/outils/mariadb/bin/mariadb-dump.exe', CNF, 'starloco_game', 'sorts', 'monsters', 'drops', 'item_template', 'itemsets', 'crafts', 'jobs_data'], stdout=f)
    assert r.returncode == 0, 'dump rate'
for fic in ('objets-abrak.sql', 'monstres-abrak.sql'):
    with open('sortie/' + fic, 'rb') as f:
        r = subprocess.run([MY, CNF, '--default-character-set=utf8', 'starloco_game'], stdin=f, capture_output=True)
    assert r.returncode == 0, (fic, r.stderr.decode('utf-8', 'replace')[:500]); print('SQL', fic, 'ok')
n = 0
for d in CLIENT:
    os.makedirs(d + '/clips/sprites', exist_ok=True)
    for g in sprites:
        dst = d + '/clips/sprites/%d.swf' % g
        if not os.path.exists(dst): shutil.copyfile('sprites/%d.swf' % g, dst); n += 1
    for t, f in icones:
        dst = '%s/clips/items/%s/%s' % (d, t, f)
        if os.path.exists(dst): continue
        os.makedirs(os.path.dirname(dst), exist_ok=True); shutil.copyfile('sortie/clips/items/%s/%s' % (t, f), dst); n += 1
print('fichiers client copies', n)
for f in ('LangMonstresAbrak.as', 'LangObjetsAbrak.as'):
    shutil.copyfile('sortie/' + f, 'C:/RetroClient/src/classes/dofus/' + f)
print('sauvegarde :', SAUV)
print('Reste : cd C:/RetroClient && node tools/build.mjs && node tools/package.mjs ; puis redemarrer serveur + client.')
