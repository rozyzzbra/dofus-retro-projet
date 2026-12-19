package org.starloco.locos.fight.ia.type.boss;

import org.starloco.locos.fight.Fight;
import org.starloco.locos.fight.Fighter;
import org.starloco.locos.fight.ia.AbstractNeedSpell;
import org.starloco.locos.fight.ia.util.Function;
import org.starloco.locos.fight.spells.Spell.SortStats;


/**
 * Created by Locos on 04/10/2015.
 */
public class IA17 extends AbstractNeedSpell  {

    // Mecanique pair / impair : Boum Boh (1071) donne au Kimbo l'etat pair (30) ou impair (29) ;
    // Etat pair / impair (1075 / 1076) le transmet a un disciple ; les disciples (IA18) posent alors
    // le glyphe pair / impair qui retire 400 resistances au Kimbo (traps/Glyph.java).
    private static final int BOUM_BOH = 1071, INVOC_DISCIPLE = 1074, ETAT_PAIR = 1075, ETAT_IMPAIR = 1076, DISCIPLE = 1088;
    private boolean boumFait = false, etatDonne = false;

    private int disciplesVivants() {
        int n = 0;
        for (Fighter f : this.fight.getTeam(this.fight.getTeamId(this.fighter.getId())).values())
            if (!f.isDead() && f.getMob() != null && f.getMob().getTemplate().getId() == DISCIPLE) n++;
        return n;
    }

    private Fighter discipleSans(int etat) {
        for (Fighter f : this.fight.getTeam(this.fight.getTeamId(this.fighter.getId())).values())
            if (!f.isDead() && f.getMob() != null && f.getMob().getTemplate().getId() == DISCIPLE && !f.haveState(etat)) return f;
        return null;
    }

    private boolean lancer(int sortId, Fighter cible) {
        SortStats s = Function.getInstance().findSpell(this.fighter, sortId);
        return s != null && cible != null && this.fight.tryCastSpell(this.fighter, s, cible.getCell().getId()) == 0;
    }

    public IA17(Fight fight, Fighter fighter, byte count) {
        super(fight, fighter, count);
    }

    @Override
    public void apply() {
        if (!this.stop && this.fighter.canPlay() && this.count > 0) {
            Fighter ennemy = Function.getInstance().getNearestEnnemy(this.fight, this.fighter, false);
            int time = 100, maxPo = 1;
            boolean action = false;

            // 1. Boum Boh une fois par tour, si le Kimbo n'a ni l'etat pair ni l'etat impair
            if (!this.boumFait && this.fighter.getCurPa(this.fight) > 0) {
                this.boumFait = true;
                if (!this.fighter.haveState(29) && !this.fighter.haveState(30) && this.lancer(BOUM_BOH, this.fighter)) {
                    // Boum Boh applique tous ses effets a la suite (le dernier gagnerait toujours) : tirage pair / impair
                    int etat = org.starloco.locos.common.Formulas.getRandomValue(0, 1) == 0 ? 29 : 30;
                    this.fighter.setState(59 - etat, 0);
                    this.fighter.setState(etat, 1);
                    time = 1500; action = true;
                }
            }
            // 2. invoquer un disciple s'il en manque (le sort 1074 n'est pas classe invocation dans la base)
            if (!action && this.fighter.getCurPa(this.fight) > 0 && this.disciplesVivants() < 2) {
                SortStats invoc = Function.getInstance().findSpell(this.fighter, INVOC_DISCIPLE);
                if (invoc != null && this.fighter.nbInvocation() < this.fighter.getTotalStats().getEffect(org.starloco.locos.kernel.Constant.STATS_SUMMON_COUNT)) {
                    // le sort se lance a 4 cases exactement : on cherche n'importe quelle case libre ou il passe
                    for (org.starloco.locos.area.map.GameCase c : this.fight.getMap().getCases()) {
                        if (c == null || !c.isWalkable(true) || c.getFirstFighter() != null) continue;
                        if (!this.fight.canCastSpell1(this.fighter, invoc, c, -1)) continue;
                        if (this.fight.tryCastSpell(this.fighter, invoc, c.getId()) == 0) { time = 3000; action = true; }
                        break;
                    }
                }
            }
            // 3. transmettre l'etat a un disciple
            if (!action && !this.etatDonne && this.fighter.getCurPa(this.fight) > 0 && (this.fighter.haveState(29) || this.fighter.haveState(30))) {
                this.etatDonne = true;
                int etat = this.fighter.haveState(30) ? 30 : 29;
                if (this.lancer(etat == 30 ? ETAT_PAIR : ETAT_IMPAIR, this.discipleSans(etat))) {
                    time = 1500; action = true;
                }
            }

            for(SortStats spellStats : this.highests)
                if(spellStats != null && spellStats.getMaxPO() > maxPo)
                    maxPo = spellStats.getMaxPO();

            Fighter target = Function.getInstance().getEnnemyWithDistance(this.fight, this.fighter, 0, 2, null);

            if(target != null)
                if(target.isHidden())
                    target = null;

            if(!action && this.fighter.getCurPa(this.fight) > 0) {
                if (Function.getInstance().invocIfPossibleloin(this.fight, this.fighter, this.invocations)) {
                    time = 4000;
                    action = true;
                }
            }


            if(!action && this.fighter.getCurPa(this.fight) > 0) {
                if (Function.getInstance().invocIfPossibleloin(this.fight, this.fighter, this.invocations)) {
                    time = 3000;
                    action = true;
                }
            }

            if(!action && this.fighter.getCurPm(this.fight) > 0 && target == null) {
                int num = Function.getInstance().moveautourIfPossible(this.fight, this.fighter, ennemy);
                if(num != 0) {
                    time = num;
                    action = true;
                    target = Function.getInstance().getEnnemyWithDistance(this.fight, this.fighter, 0, 2, null);
                }
            }

            if(!action && this.fighter.getCurPa(this.fight) > 0 && target == null) {
                int num = Function.getInstance().attackBondIfPossible(this.fight, this.fighter, ennemy);
                if(num != 0) {
                    time = num;
                    action = true;
                    target = Function.getInstance().getEnnemyWithDistance(this.fight, this.fighter, 0, 2, null);//2 = po min 1 + 1;
                }
            }

            if(!action && this.fighter.getCurPa(this.fight) > 0 && target == null) {
                int num = Function.getInstance().attackIfPossible(this.fight, this.fighter, this.highests);
                if(num != 0) {
                    time = num;
                    action = true;
                }
            } else if(this.fighter.getCurPa(this.fight) > 0 && target != null && !action) {
                int num = Function.getInstance().attackIfPossible(this.fight, this.fighter, this.cacs);
                if(num != 0) {
                    time = num;
                    action = true;
                }
            }

            if(this.fighter.getCurPm(this.fight) > 0 && !action) {
                int num = Function.getInstance().moveautourIfPossible(this.fight, this.fighter, ennemy);
                if(num != 0) time = num;
            }

            if(this.fighter.getCurPa(this.fight) == 0 && this.fighter.getCurPm(this.fight) == 0) this.stop = true;
            addNext(this::decrementCount, time);
        } else {
            this.stop = true;
        }
    }
}