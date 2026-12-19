# Pose les lignes "Royalmouth." dans Formulas, Fight, SpellEffect (garde les fins de ligne). Idempotent.
import sys, shutil, os, datetime
S = 'C:/DofusLocal/serveur/game/src/org/starloco/locos/'
SV = 'C:/DofusLocal/sauvegardes/royalmouth_lock_' + datetime.datetime.now().strftime('%Y%m%d-%H%M%S') + '/'
R = 'org.starloco.locos.fight.Royalmouth.'
def patch(f, reps):
    p = S + f; b = open(p, 'rb').read(); crlf = b'\r\n' in b; t = b.decode('utf-8')
    if 'Royalmouth.' in t: print(f, 'deja fait'); return
    if crlf: t = t.replace('\r\n', '\n')
    for old, new in reps:
        assert t.count(old) == 1, (f, old[:60], t.count(old)); t = t.replace(old, new)
    if crlf: t = t.replace('\n', '\r\n')
    os.makedirs(SV, exist_ok=True); shutil.copy2(p, SV + os.path.basename(f))
    open(p, 'wb').write(t.encode('utf-8')); print(f, 'ok', 'CRLF' if crlf else 'LF')
g = 'Glourseleste.invulnerable(fight, caster, target)) return 0; // Glourseleste : invulnerable sans coup au CaC\n'
patch('common/Formulas.java', [(g, g + '        if (!isHeal && ' + R + 'invulnerable(fight, caster, target)) return 0; // Royalmouth : Inimouth\n')])
x = '        org.starloco.locos.fight.XaKolosso.debutTour(this, current); // XaKolosso : effet global de Xa, relock du Kolosso\n'
patch('fight/Fight.java', [(x, x + '        ' + R + 'debutTour(this, current); // Royalmouth : lock Inimouth / relock\n')])
FIN = "{ if (caster.canPlay() && caster.getPlayer() != null) fight.endTurn(false); else if (caster.canPlay()) caster.setCanPlay(false); return; }"
patch('fight/spells/SpellEffect.java', [
 ('\t\t\t\tint newCellId = PathFinding.newCaseAfterPush(fight, cell, target.getCell(), value, spell == 1688);\n',
  '\t\t\t\tint newCellId = PathFinding.newCaseAfterPush(fight, cell, target.getCell(), value, spell == 1688);\n'
  '\t\t\t\tboolean royalSansDegats = newCellId > 0; // Royalmouth : poussee sans collision\n'),
 ('\t\t\t\t\tif (finalDmg > 0) {\n\t\t\t\t\t\tif(finalDmg > 200) finalDmg = Formulas.getRandomValue(189, 211);\n',
  '\t\t\t\t\tif (' + R + 'estBoss(target)) { // Royalmouth : dommages de poussee -> ses ennemis alignes sont tues\n'
  '\t\t\t\t\t\tfinalDmg = 0;\n\t\t\t\t\t\tif (' + R + 'degatsPoussee(fight, caster, target)) ' + FIN + '\n\t\t\t\t\t}\n'
  '\t\t\t\t\tif (finalDmg > 0) {\n\t\t\t\t\t\tif(finalDmg > 200) finalDmg = Formulas.getRandomValue(189, 211);\n'),
 ('\t\t\t\t\t\tFighter wallTarget = nextCase.getFirstFighter();\n\t\t\t\t\t\tfinalDmg = finalDmg / 2;\n',
  '\t\t\t\t\t\tFighter wallTarget = nextCase.getFirstFighter();\n'
  '\t\t\t\t\t\tif (' + R + 'estBoss(wallTarget)) { // Royalmouth : un combattant pousse contre lui\n'
  '\t\t\t\t\t\t\tif (' + R + 'degatsPoussee(fight, caster, wallTarget)) ' + FIN + '\n'
  '\t\t\t\t\t\t} else {\n'
  '\t\t\t\t\t\tfinalDmg = finalDmg / 2;\n'),
 ('                            fight.onFighterDie(wallTarget, target);//caster avant\n\t\t\t\t\t}\n',
  '                            fight.onFighterDie(wallTarget, target);//caster avant\n\t\t\t\t\t\t} // Royalmouth\n\t\t\t\t\t}\n'
  '\t\t\t\t\tif (target.isDead()) continue; // Royalmouth : cible terrassee\n'),
 ('\t\t\t\tSocketManager.GAME_SEND_GA_PACKET_TO_FIGHT(fight, 7, 5, target.getId() + "", target.getId() + "," + newCellId);\n\n\t\t\t\tFighter holding = target.getIsHolding();\n',
  '\t\t\t\tSocketManager.GAME_SEND_GA_PACKET_TO_FIGHT(fight, 7, 5, target.getId() + "", target.getId() + "," + newCellId);\n'
  '\t\t\t\t' + R + 'pousse(fight, caster, target, royalSansDegats); // Royalmouth : poussee sans dommages -> vulnerable\n'
  '\n\t\t\t\tFighter holding = target.getIsHolding();\n'),
])
print('sauvegarde', SV)
