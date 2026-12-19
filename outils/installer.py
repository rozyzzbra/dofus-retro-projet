# -*- coding: utf-8 -*-
"""
Installe une creation (donjon, PNJ, sorts...) sur le serveur et le client, en une commande.

  python -I C:/DofusLocal/outils/installer.py <dossier> [--essai] [--java F.java ...] [--sans-client]

Ce que fait le script, dans l'ordre :
  1. lance <dossier>/generer.py s'il existe (refait .sql / .lua / LangPerso.as) ;
  2. regarde ce qui a change par rapport a ce qui est installe (rien ne change = rien a faire) ;
  3. sauvegarde tout ce qui va etre remplace dans sauvegardes/installs/<date>-<nom>/
     (dump complet de starloco_game si un .sql est applique) ;
  4. applique les .sql a starloco_game (demarre la base si elle est eteinte, comme Lancer-StarLoco.bat) ;
  5. copie les .lua dans serveur/game/scripts/data/ (avertit s'ils ne sont pas charges par Data.lua) ;
  6. --java : compile les .java donnes et les met dans game.jar, seulement si le port 5555 est libre
     (sinon game-nouveau.jar est laisse a cote) ;
  7. LangPerso.as -> C:/RetroClient/src/classes/dofus/ puis node tools/package.mjs (client) ;
  8. dit quoi redemarrer.

--essai : n'ecrit et n'installe rien, dit seulement ce qui serait fait.
Le mot de passe de la base n'est jamais lu : on passe par secrets/client-starloco.cnf.
"""
import argparse, datetime, hashlib, os, shutil, socket, subprocess, sys, time

RACINE = 'C:/DofusLocal'
SERVEUR = RACINE + '/serveur/game'
DATA_LUA = SERVEUR + '/scripts/data'
DB_BIN = RACINE + '/outils/mariadb/bin'
CNF = RACINE + '/secrets/client-starloco.cnf'
MY_INI = RACINE + '/donnees/mariadb/my.ini'
JDK = RACINE + '/outils/jdk/bin'
CLIENT = 'C:/RetroClient'
LANG_AS = CLIENT + '/src/classes/dofus/LangPerso.as'
BASE = 'starloco_game'


def dit(msg):
    print(msg, flush=True)


def empreinte(chemin):
    if not os.path.isfile(chemin):
        return None
    return hashlib.sha256(open(chemin, 'rb').read()).hexdigest()


def port_ouvert(port):
    with socket.socket() as s:
        s.settimeout(0.5)
        return s.connect_ex(('127.0.0.1', port)) == 0


def lancer(cmd, **kw):
    r = subprocess.run(cmd, capture_output=True, text=True, **kw)
    if r.returncode != 0:
        raise SystemExit('ERREUR (%s) :\n%s%s' % (os.path.basename(cmd[0]), r.stdout[-3000:], r.stderr[-3000:]))
    return r


def base_allumee():
    r = subprocess.run([DB_BIN + '/mariadb-admin.exe', '--defaults-extra-file=' + CNF, 'ping'],
                       capture_output=True, text=True)
    return r.returncode == 0


def allumer_base():
    if base_allumee():
        return False
    dit('  la base est eteinte : je la demarre (comme Lancer-StarLoco.bat)')
    os.makedirs(RACINE + '/logs', exist_ok=True)
    subprocess.Popen([DB_BIN + '/mariadbd.exe', '--defaults-file=' + MY_INI, '--log-error=' + RACINE + '/logs/mariadb.log'],
                     creationflags=0x08000000 | 0x00000200)  # sans fenetre, detache
    for _ in range(30):
        time.sleep(1)
        if base_allumee():
            return True
    raise SystemExit('ERREUR : la base ne demarre pas, voir logs/mariadb.log')


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('dossier')
    ap.add_argument('--essai', action='store_true')
    ap.add_argument('--java', nargs='*', default=[])
    ap.add_argument('--sans-client', action='store_true', help='ne pas recompiler le client')
    a = ap.parse_args()

    dossier = os.path.abspath(a.dossier).replace('\\', '/')
    nom = os.path.basename(dossier.rstrip('/'))
    if not os.path.isdir(dossier):
        raise SystemExit('Dossier introuvable : ' + dossier)

    # 1. generer
    gen = dossier + '/generer.py'
    if os.path.isfile(gen):
        if a.essai:
            dit('[essai] generer.py serait relance (les fichiers ci-dessous sont ceux deja generes)')
        else:
            dit('1. generer.py')
            lancer([sys.executable, '-I', gen], cwd=dossier)

    fichiers = sorted(os.listdir(dossier))
    sqls = [dossier + '/' + f for f in fichiers if f.endswith('.sql')]
    luas = [dossier + '/' + f for f in fichiers if f.endswith('.lua')]
    lang = dossier + '/LangPerso.as' if 'LangPerso.as' in fichiers else None
    javas = [os.path.abspath(j).replace('\\', '/') for j in a.java]

    # 2. ce qui change
    a_faire = []
    etat = RACINE + '/sauvegardes/installs/.etat-' + nom  # empreintes des .sql deja appliques
    deja = dict(l.split(' ', 1)[::-1] for l in open(etat, encoding='utf-8').read().split('\n') if ' ' in l) if os.path.isfile(etat) else {}
    sql_neufs = [s for s in sqls if deja.get(os.path.basename(s)) != empreinte(s)]
    lua_neufs = [l for l in luas if empreinte(l) != empreinte(DATA_LUA + '/' + os.path.basename(l))]
    lang_neuf = lang and empreinte(lang) != empreinte(LANG_AS)
    for s in sql_neufs: a_faire.append('SQL     ' + os.path.basename(s) + ' -> ' + BASE)
    for l in lua_neufs: a_faire.append('Lua     ' + os.path.basename(l) + ' -> serveur/game/scripts/data/')
    for j in javas:     a_faire.append('Java    ' + os.path.basename(j) + ' -> game.jar')
    if lang_neuf:       a_faire.append('Client  LangPerso.as -> RetroClient puis package' + (' (desactive par --sans-client)' if a.sans_client else ''))

    if not a_faire:
        dit('Rien a installer : tout est deja a jour.')
        return
    dit('A installer :\n  ' + '\n  '.join(a_faire))

    # avertissements utiles avant de toucher a quoi que ce soit
    data_lua = open(SERVEUR + '/scripts/Data.lua', encoding='utf-8', errors='replace').read()
    for l in luas:
        n = os.path.splitext(os.path.basename(l))[0]
        if 'data/' + n not in data_lua:
            dit('  ATTENTION : %s n\'est pas charge par scripts/Data.lua (ajouter requireReload("data/%s"))' % (n, n))
    if javas and port_ouvert(5555):
        dit('  ATTENTION : le serveur tourne (port 5555) : game.jar ne sera pas remplace, game-nouveau.jar sera laisse a cote')

    if a.essai:
        dit('[essai] rien n\'a ete modifie.')
        return

    # 3. sauvegardes
    stamp = datetime.datetime.now().strftime('%Y%m%d-%H%M%S')
    sauve = RACINE + '/sauvegardes/installs/%s-%s' % (stamp, nom)
    os.makedirs(sauve, exist_ok=True)
    dit('2. sauvegardes -> ' + sauve)
    for l in lua_neufs:
        d = DATA_LUA + '/' + os.path.basename(l)
        if os.path.isfile(d): shutil.copy2(d, sauve)
    if lang_neuf and os.path.isfile(LANG_AS): shutil.copy2(LANG_AS, sauve)
    if javas: shutil.copy2(SERVEUR + '/game.jar', sauve + '/game.jar')
    for j in javas: shutil.copy2(j, sauve + '/' + os.path.basename(j) + '.avant')

    a_redemarrer = set()

    # 4. SQL
    if sql_neufs:
        allumer_base()
        dit('3. dump de %s puis SQL' % BASE)
        with open(sauve + '/' + BASE + '.sql', 'w', encoding='utf-8') as f:
            r = subprocess.run([DB_BIN + '/mariadb-dump.exe', '--defaults-extra-file=' + CNF, BASE], stdout=f, stderr=subprocess.PIPE, text=True)
        if r.returncode != 0:
            raise SystemExit('ERREUR dump : ' + r.stderr[-2000:] + '\nRien n\'a ete applique.')
        for s in sql_neufs:
            with open(s, 'rb') as f:
                r = subprocess.run([DB_BIN + '/mariadb.exe', '--defaults-extra-file=' + CNF, BASE], stdin=f, capture_output=True)
            if r.returncode != 0:
                raise SystemExit('ERREUR SQL dans %s :\n%s\nRestaurer : mariadb %s < %s/%s.sql'
                                 % (os.path.basename(s), r.stderr.decode('utf-8', 'replace')[-2000:], BASE, sauve, BASE))
            deja[os.path.basename(s)] = empreinte(s)
            dit('   ok ' + os.path.basename(s))
        open(etat, 'w', encoding='utf-8').write('\n'.join(v + ' ' + k for k, v in deja.items()))
        a_redemarrer.add('serveur')

    # 5. Lua
    for l in lua_neufs:
        shutil.copy2(l, DATA_LUA + '/' + os.path.basename(l))
        dit('4. copie ' + os.path.basename(l))
        a_redemarrer.add('serveur')

    # 6. Java
    if javas:
        dit('5. compilation Java')
        build = RACINE + '/travail/build-' + stamp
        os.makedirs(build, exist_ok=True)
        lancer([JDK + '/javac.exe', '-nowarn', '-encoding', 'UTF-8', '-cp', 'game.jar;libs/*', '-d', build] + javas, cwd=SERVEUR)
        neuf = SERVEUR + '/game-nouveau.jar'
        shutil.copy2(SERVEUR + '/game.jar', neuf)
        lancer([JDK + '/jar.exe', 'uf', neuf, '-C', build, '.'], cwd=SERVEUR)
        if port_ouvert(5555):
            dit('   le serveur tourne : game-nouveau.jar est pret, relancer ce script serveur arrete pour l\'installer')
        else:
            os.replace(neuf, SERVEUR + '/game.jar')
            dit('   game.jar remplace')
            a_redemarrer.add('serveur')

    # 7. Client
    if lang_neuf and not a.sans_client:
        shutil.copy2(lang, LANG_AS)
        dit('6. client : node tools/package.mjs (1 a 3 min)...')
        lancer(['node', 'tools/package.mjs'], cwd=CLIENT, shell=True)
        a_redemarrer.add('client')
    elif lang_neuf:
        shutil.copy2(lang, LANG_AS)
        dit('6. LangPerso.as copie, client NON recompile (--sans-client)')

    dit('\nTermine. Sauvegarde : ' + sauve)
    if a_redemarrer:
        dit('A redemarrer : ' + ' et '.join(sorted(a_redemarrer)))


if __name__ == '__main__':
    main()
