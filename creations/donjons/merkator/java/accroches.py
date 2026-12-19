# Branche Merkator.java (passif "Mer Kantile", version Abrak) dans le serveur StarLoco.
#   python -I accroches.py             -> ESSAI : copie les 3 sources du serveur, ajoute les accroches, compile a part
#                                         dans C:\DofusLocal\travail\build-merkator (game.jar et sources NON modifies)
#   python -I accroches.py --vraiment  -> refuse si le serveur tourne ; sauvegarde les sources, ajoute les accroches
#                                         dans les vraies sources, puis outils\java.sh (compile + installe dans game.jar)
# Chaque accroche = une ligne "Merkator." ; fins de ligne d'origine gardees (Fight.java est en CRLF). Idempotent.
import os, sys, re, shutil, subprocess, datetime
ICI = os.path.dirname(os.path.abspath(__file__)).replace('\\', '/')
R = 'C:/DofusLocal'; G = R + '/serveur/game'; SRC = G + '/src/org/starloco/locos'
sys.path.insert(0, R + '/outils'); import installer as I
VRAI = '--vraiment' in sys.argv
M = 'org.starloco.locos.fight.Merkator.'

# (fichier, texte existant, nouvelle ligne a mettre APRES / 'remplace' : nouveau texte a la place)
ACCROCHES = [
    ('common/Formulas.java', 'remplace',
     'return Math.max(calculFinalDommagee(fight, caster, target, statID, jet, isHeal, isCaC, spellid), 0);',
     'return Math.max(' + M + 'dommages(fight, caster, target, calculFinalDommagee(fight, caster, target, statID, jet, isHeal, isCaC, spellid), isHeal), 0); // Merkator : distance /2, bonus +2 %'),
    ('fight/Fight.java', 'apres',
     'SocketManager.GAME_SEND_GAMETURNSTART_PACKET_TO_FIGHT(this, 7, current.getId(), duration, this.totalTurns);',
     M + 'debutTour(this, current); // Merkator : Mer Cenaire'),
    ('fight/Fight.java', 'apres_tous',
     'Glourseleste.apresAction(this);',
     M + 'apresAction(this); // Merkator : recul au contact, attirance a distance'),
    ('fight/spells/SpellEffect.java', 'apres',
     'org.starloco.locos.fight.Glourseleste.apresEffet(fight, caster, effectID, targets);',
     M + 'apresEffet(fight, caster, effectID, targets); // Merkator : Mer Veille'),
]

def appliquer(chemin_lu, chemin_ecrit):
    t = open(chemin_lu, 'rb').read().decode('utf-8'); nl = '\r\n' if '\r\n' in t else '\n'
    rel = chemin_lu.replace('\\', '/').split('/locos/')[-1]
    n = 0
    for f, mode, ancre, ligne in ACCROCHES:
        if f != rel: continue
        if mode == 'remplace':
            if ligne in t: n += 1; continue
            assert t.count(ancre) == 1, '%s : ancre introuvable ou multiple : %s' % (f, ancre)
            t = t.replace(ancre, ligne); n += 1; continue
        pos, trouve = 0, 0
        while True:
            i = t.find(ancre, pos)
            if i < 0: break
            trouve += 1; j = t.index(nl, i) + len(nl)
            ind = re.match(r'[ \t]*', t[t.rfind(nl, 0, i) + len(nl):]).group(0)
            if not t[j:].lstrip(' \t').startswith(ligne): t = t[:j] + ind + ligne + nl + t[j:]
            n += 1
            pos = j
            if mode == 'apres': break
        assert trouve, '%s : ancre introuvable : %s' % (f, ancre)
    open(chemin_ecrit, 'wb').write(t.encode('utf-8'))
    return n

FICHIERS = sorted({f for f, *_ in ACCROCHES})
if not VRAI:
    tmp = R + '/travail/build-merkator-src/org/starloco/locos'; out = R + '/travail/build-merkator'
    shutil.rmtree(R + '/travail/build-merkator-src', ignore_errors=True); shutil.rmtree(out, ignore_errors=True)
    srcs = []
    for f in FICHIERS:
        d = tmp + '/' + f; os.makedirs(os.path.dirname(d), exist_ok=True)
        print('%-32s %d accroche(s)' % (f, appliquer(SRC + '/' + f, d))); srcs.append(d)
    d = tmp + '/fight/Merkator.java'; shutil.copy2(ICI + '/Merkator.java', d); srcs.append(d)
    os.makedirs(out)
    r = subprocess.run([R + '/outils/jdk/bin/javac.exe', '-nowarn', '-encoding', 'UTF-8', '-cp', 'game.jar;libs/*', '-d', out] + srcs,
                       cwd=G, capture_output=True, text=True)
    print(r.stdout[-3000:], r.stderr[-3000:])
    print('compilation :', 'OK' if r.returncode == 0 else 'ECHEC', '->', out)
    print('[essai] game.jar et sources du serveur non modifies. --vraiment pour installer (serveur arrete).')
    sys.exit(r.returncode)

if I.port_ouvert(5555): sys.exit('le serveur tourne : l\'arreter d\'abord, rien fait')
sv = R + '/sauvegardes/installs/%s-merkator-java' % datetime.datetime.now().strftime('%Y%m%d-%H%M%S'); os.makedirs(sv)
for f in FICHIERS: shutil.copy2(SRC + '/' + f, sv + '/' + os.path.basename(f))
for f in FICHIERS: print(f, appliquer(SRC + '/' + f, SRC + '/' + f))
shutil.copy2(ICI + '/Merkator.java', SRC + '/fight/Merkator.java')
I.lancer(['bash', R + '/outils/java.sh'] + ['src/org/starloco/locos/' + f for f in FICHIERS] + ['src/org/starloco/locos/fight/Merkator.java'], cwd=G)
print('sauvegarde des sources :', sv)
