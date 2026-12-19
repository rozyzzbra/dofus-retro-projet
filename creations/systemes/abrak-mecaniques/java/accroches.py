# Branche Declencheurs.java (sorts declenches de Sakai et Merkator, Grolloum) dans le serveur StarLoco.
#   python -I accroches.py             -> ESSAI : compile une copie a part (travail\build-declencheurs), rien d'autre n'est modifie
#   python -I accroches.py --vraiment  -> refuse si le serveur tourne ; sauvegarde, ajoute les accroches, compile dans game.jar
# Les accroches de Merkator.java doivent deja etre en place. Fins de ligne d'origine gardees. Idempotent.
import os, sys, re, shutil, subprocess, datetime
ICI = os.path.dirname(os.path.abspath(__file__)).replace('\\', '/')
R = 'C:/DofusLocal'; G = R + '/serveur/game'; SRC = G + '/src/org/starloco/locos'
sys.path.insert(0, R + '/outils'); import installer as I
VRAI = '--vraiment' in sys.argv
M = 'org.starloco.locos.fight.Declencheurs.'

# (fichier, texte existant, nouvelle ligne a mettre APRES / 'remplace' : nouveau texte a la place)
ACCROCHES = [
    ('common/Formulas.java', 'apres', 'org.starloco.locos.fight.Glourseleste.invulnerable(fight, caster, target)',
     'if (!isHeal && ' + M + 'invulnerable(caster, target)) return 0; // Declencheurs : Grolloum invulnerable'),
    ('fight/Fight.java', 'apres', 'org.starloco.locos.fight.Merkator.debutTour(this, current);',
     M + 'debutTour(this, current); // Declencheurs : marques, Grolloum'),
    ('fight/Fight.java', 'apres_tous', 'org.starloco.locos.fight.Merkator.apresAction(this);',
     M + 'apresAction(this); // Declencheurs : sorts declenches'),
    ('fight/Fight.java', 'apres', 'public void onFighterDie(Fighter target, Fighter caster) {',
     '    ' + M + 'mort(this, target); // Declencheurs : Gelee blanche'),
    ('fight/Fight.java', 'avant', 'if (!perso.canCac()) {',
     'if (' + M + 'armeInterdite(caster)) return; // Declencheurs : etat Affaibli'),
    ('fight/Fighter.java', 'apres', 'public void removePdv(Fighter caster, int pdv) {',
     '    pdv = ' + M + 'vie(this, caster, pdv); // Declencheurs : coups et soins recus'),
    ('fight/spells/SpellEffect.java', 'apres', 'org.starloco.locos.fight.Merkator.apresEffet(fight, caster, effectID, targets);',
     M + 'apresEffet(fight, caster, effectID, targets); // Declencheurs : eboulis du Grolloum'),
    ('fight/spells/SpellEffect.java', 'avant', 'case 1000: // Glyph pair',
     ' '.join('case %d:' % i for i in range(2950, 2963)) + ' ' + M + 'poser(this, fight, caster, targets); break; // Declencheurs : marques'),
    # Aquadome : glyphe en croix de fin de tour, cibles gardees, IA
    ('fight/Fight.java', 'remplace', 'glyph.getSpell() != 476)', '!' + M + 'finDeTour(glyph.getSpell()))'),
    ('fight/Fight.java', 'remplace', 'g.getSpell() == 476)', M + 'finDeTour(g.getSpell()))'),
    ('fight/traps/Glyph.java', 'apres', 'public void onTrapped(Fighter target) {',
     '    if (target.isDead()) return; // deja tue par une autre case du glyphe'),
    ('fight/spells/SpellEffect.java', 'apres', 'private void applyEffect_402(Fight fight) {',
     "\tif (World.world.getSort(spell).getStatsByLevel(spellLvl).getPorteeType().charAt(0) == 'X') { applyEffect_401(fight); return; } // glyphe en croix"),
    ('fight/spells/SpellEffect.java', 'avant', 'Glyph gx = new Glyph(',
     'fight.getGlyphs().removeIf(o -> o.getSpell() == spell && o.getCell().getId() == c.getId()); // repose : un seul glyphe par case'),
    ('fight/spells/Spell.java', 'apres', 'ArrayList<Fighter> cibles = SpellEffect.getTargets(finalCells);',
     'cibles = ' + M + 'cibles(perso, spellID, num, cibles); // Declencheurs : Par ici, Gras de maree'),
    ('fight/spells/Spell.java', 'remplace', 'SE.applyToFight(fight, perso, cell, cibles);',
     'SE.applyToFight(fight, perso, ' + M + 'caseEffet(spellID, SE.getEffectID(), cell, cibles), cibles);'),
    ('fight/ia/util/newia/AttackFighterMind.java', 'remplace', 'effect.getEffectID() == 6).count() == 1)\n',
     'effect.getEffectID() == 6).count() == 1 && !' + M + 'attaqueQuiAttire(spell.getSpellID()))\n'),
    ('fight/ia/util/newia/AttackFighterMind.java', 'remplace', 'effect.getEffectID() == 6).count() == 1) {',
     'effect.getEffectID() == 6).count() == 1 && !' + M + 'attaqueQuiAttire(spell.getSpellID())) {'),
    ('fight/ia/util/newia/AttackFighterMind.java', 'remplace', 'if (dist == 1 && ',
     'if ((dist == 1 || ' + M + 'dansLaZone(ia.getFight(), ia.getFighter(), spell.getSpellID(), fighterCell)) && '),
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
            trouve += 1
            if mode == 'avant':
                d = t.rfind(nl, 0, i) + len(nl); ind = re.match(r'[ \t]*', t[d:]).group(0)
                if ligne not in t: t = t[:d] + ind + ligne + nl + t[d:]
                n += 1; break
            j = t.index(nl, i) + len(nl)
            ind = re.match(r'[ \t]*', t[t.rfind(nl, 0, i) + len(nl):]).group(0)
            if not t[j:].lstrip(' \t').startswith(ligne.strip()): t = t[:j] + ind + ligne + nl + t[j:]
            n += 1
            pos = j
            if mode == 'apres': break
        assert trouve, '%s : ancre introuvable : %s' % (f, ancre)
    open(chemin_ecrit, 'wb').write(t.encode('utf-8'))
    return n

FICHIERS = sorted({f for f, *_ in ACCROCHES})
if not VRAI:
    tmp = R + '/travail/build-declencheurs-src/org/starloco/locos'; out = R + '/travail/build-declencheurs'
    shutil.rmtree(R + '/travail/build-declencheurs-src', ignore_errors=True); shutil.rmtree(out, ignore_errors=True)
    srcs = []
    for f in FICHIERS:
        d = tmp + '/' + f; os.makedirs(os.path.dirname(d), exist_ok=True)
        print('%-32s %d accroche(s)' % (f, appliquer(SRC + '/' + f, d))); srcs.append(d)
    d = tmp + '/fight/Declencheurs.java'; shutil.copy2(ICI + '/Declencheurs.java', d); srcs.append(d)
    os.makedirs(out)
    r = subprocess.run([R + '/outils/jdk/bin/javac.exe', '-nowarn', '-encoding', 'UTF-8', '-cp', 'game.jar;libs/*', '-d', out] + srcs,
                       cwd=G, capture_output=True, text=True)
    print(r.stdout[-3000:], r.stderr[-3000:])
    print('compilation :', 'OK' if r.returncode == 0 else 'ECHEC', '->', out)
    print('[essai] game.jar et sources du serveur non modifies. --vraiment pour installer (serveur arrete).')
    sys.exit(r.returncode)

if I.port_ouvert(5555): sys.exit('le serveur tourne : l\'arreter d\'abord, rien fait')
sv = R + '/sauvegardes/installs/%s-declencheurs-java' % datetime.datetime.now().strftime('%Y%m%d-%H%M%S'); os.makedirs(sv)
for f in FICHIERS: shutil.copy2(SRC + '/' + f, sv + '/' + os.path.basename(f))
for f in FICHIERS: print(f, appliquer(SRC + '/' + f, SRC + '/' + f))
shutil.copy2(ICI + '/Declencheurs.java', SRC + '/fight/Declencheurs.java')
I.lancer(['bash', R + '/outils/java.sh'] + ['src/org/starloco/locos/' + f for f in FICHIERS] + ['src/org/starloco/locos/fight/Declencheurs.java'], cwd=G)
print('sauvegarde des sources :', sv)
