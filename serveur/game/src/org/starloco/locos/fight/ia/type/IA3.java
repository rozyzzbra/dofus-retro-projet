package org.starloco.locos.fight.ia.type;

import org.starloco.locos.area.map.GameCase;
import org.starloco.locos.common.Formulas;
import org.starloco.locos.fight.Fight;
import org.starloco.locos.fight.Fighter;
import org.starloco.locos.fight.ia.AbstractEasyIA;
import org.starloco.locos.fight.ia.util.Function;
import org.starloco.locos.fight.ia.util.newia.*;
import org.starloco.locos.fight.ia.util.newia.action.AttackAction;
import org.starloco.locos.fight.ia.util.newia.action.IAAction;
import org.starloco.locos.fight.spells.Spell;
import org.starloco.locos.game.world.World;

import java.util.LinkedList;
import java.util.List;

/**
 * Created by Locos on 17/04/2018.
 */
public class IA3 extends AbstractEasyIA {

    private World.Couple<Fighter, Spell.SortStats> last = null;
    private boolean reattaque = false; // monstre de corps a corps : une nouvelle attaque apres s'etre approche

    public IA3(Fight fight, Fighter fighter, byte count) {
        super(fight, fighter, count);
    }

    @Override
    public void run() {
        Fighter target;

        if(this.relanceValide(last)) { // audit E-3 : relance seulement une attaque sur un ennemi vivant
            this.setNextParams(this.flag - 1, this.count + 1, last.second.getSpell().getDuration());
            if(!(fight.tryCastSpell(fighter, last.second, last.first.getCell().getId()) == 0))
                last = null;
        } else {
            last = null;
            switch (this.flag) {
                case 1:
                    if ((fight.getCurFighterPa() > 0) && fight.getMap() != null) {
                        InvocationFighterMind mind = new InvocationFighterMind(this);

                        final LinkedList<IAAction> actions = mind.getHighPriorityActions().isEmpty() ? mind.getLowPriorityActions() : mind.getHighPriorityActions();
                        IAAction action;
                        if ((action = mind.executeActions(actions)) != null) {
                            // On reset l'esprit de l'ia si plus d'actions
                            this.setNextParams(0, 7, action.getWaitingTime());
                            break;
                        }
                    }
                    break;
                case 2:
                    if ((fight.getCurFighterPa() > 0) && fight.getMap() != null) {
                        BuffFighterMind mind = new BuffFighterMind(this);

                        final LinkedList<IAAction> actions = mind.getHighPriorityActions().isEmpty() ? mind.getLowPriorityActions() : mind.getHighPriorityActions();
                        IAAction action;
                        if ((action = mind.executeActions(actions)) != null) {
                            // On reset l'esprit de l'ia si plus d'actions
                            // pas de relance `last` pour un buff ou un soin : l'esprit recalcule (seuil de soin, reserve de PA)
                            this.setNextParams(1, 6, action.getWaitingTime());
                            break;
                        }
                    }
                    break;

                case 3:
                    if (fight.getCurFighterPa() > 0 && fight.getMap() != null) {
                        FighterMind mind = new AttackFighterMind(this);
                        IAAction action;
                        if ((action = mind.executeActions(mind.getHighPriorityActions())) != null) {
                            // On reset l'esprit de l'ia si plus d'actions
                            if (action instanceof AttackAction)
                                last = new World.Couple<>(((AttackAction) action).getCell().getFirstFighter(), ((AttackAction) action).getSpell());
                            this.setNextParams(2, 5, action.getWaitingTime());
                            break;
                        }
                    }
                    break;

                case 4:
                    if ((fight.getCurFighterPa() > 0) && fight.getMap() != null) {
                        HealFighterMind mind = new HealFighterMind(this);

                        final LinkedList<IAAction> actions = mind.getHighPriorityActions().isEmpty() ? mind.getLowPriorityActions() : mind.getHighPriorityActions();
                        IAAction action;
                        if ((action = mind.executeActions(actions)) != null) {
                            // On reset l'esprit de l'ia si plus d'actions
                            // pas de relance `last` pour un buff ou un soin : l'esprit recalcule (seuil de soin, reserve de PA)
                            this.setNextParams(3, 4, action.getWaitingTime());
                            break;
                        }
                    }
                    break;
                case 5:
                    if ((fight.getCurFighterPa() > 0 || fight.getCurFighterPm() > 0) && fight.getMap() != null) {
                        FighterMind mind = new AttackFighterMind(this);
                        final LinkedList<IAAction> actions = mind.getHighPriorityActions().isEmpty() ? mind.getLowPriorityActions() : mind.getHighPriorityActions();
                        IAAction action;
                        if ((action = mind.executeActions(actions)) != null) {
                            // On reset l'esprit de l'ia si plus d'actions
                            if (action instanceof AttackAction)
                                last = new World.Couple<>(((AttackAction) action).getCell().getFirstFighter(), ((AttackAction) action).getSpell());
                            this.setNextParams(4, 3, action.getWaitingTime());
                        }
                    }
                    break;
                case 6:
                    target = Function.getInstance().getNearestEnnemy(fight, fighter, true);
                    if (target != null) {
                        if (!tryEnemyBuff()) {
                            if (!tryTrap(target)) {
                                int pm = this.fighter.getCurPm(fight);
                                if (!this.aUneAttaqueADistance()) {
                                    // Correctif (audit M-1) : un monstre sans attaque a distance ne fuit pas apres avoir
                                    // frappe (Bouftou Royal, Royalmouth, Maitre Corbac...) : il s'approche comme en IA 2.
                                    if (pm > 0 && Function.getInstance().moveToAttack(fight, fighter, target, null)) {
                                        this.time = 1250;
                                        if (!reattaque && fight.getCurFighterPa() > 0) {
                                            reattaque = true;
                                            this.setNextParams(4, 3, 1250);
                                        } else if (pm != this.fighter.getCurPm(fight) && this.fighter.getCurPm(fight) > 0) {
                                            this.setNextParams(5, 2, 1250);
                                        }
                                    }
                                } else if (pm > 0) {
                                    Function.getInstance().moveFarIfPossible(fight, fighter);
                                    this.time = 1250;
                                    if (pm != this.fighter.getCurPm(fight) && this.fighter.getCurPm(fight) > 0) {
                                        this.setNextParams(5, 2, 1250);
                                    }
                                }
                            }
                        }
                    } else {
                        Function.getInstance().moveFarIfPossible(fight, fighter);
                        this.time = 1000;
                    }
                    break;
            }
        }
    }

    private boolean tryEnemyBuff() {
        if(!this.enemyBuffs.isEmpty()) {
            int pm = fighter.getCurPm(fight);
            for(Fighter enemy : fight.getFighters(3)) {
                if(enemy.getTeam() == fighter.getTeam()) continue;
                for (Spell.SortStats s : this.enemyBuffs) {
                    // audit F-10 : meme filtre qu'en IA 2, pas de desenvoutement (132) sur un ennemi sans buff
                    if (s.getEffects().stream().anyMatch(effect -> effect.getEffectID() == 132)) {
                        byte friendBuff = 0, enemyBuff = 0;
                        for (org.starloco.locos.fight.spells.SpellEffect effect : enemy.getFightBuff()) {
                            if (effect.getCaster() != null && effect.getCaster().getTeam() == fighter.getTeam())
                                friendBuff++;
                            else enemyBuff++;
                        }
                        if (friendBuff > 2 || enemyBuff <= 1) continue;
                    }
                    if (get().moveToAttack(fight, fighter, enemy, s)) {
                        pm -= fighter.getCurPm(fight);
                        this.setNextParams(2, 3, pm <= 3 ? pm * 200 : pm * 100);
                        return true;
                    } else if (get().tryCastSpell(this, enemy, s)) {
                        this.setNextParams(0, 5, s.getSpell().getDuration());
                        return true;
                    }
                }
            }
        }
        return false;
    }

    private boolean tryTrap(Fighter target) {
        if(this.traps.isEmpty()) return false;
        final List<GameCase> cells = get().getCellsAvailableAround(target, false, (byte) 1);
        final List<GameCase> cellsCaster = get().getCellsAvailableAround(fighter, true, (byte) 0);
        cells.removeIf(cellsCaster::contains);
        cells.remove(target.getCell());

        if(!cells.isEmpty()) {
            GameCase cell = cells.get(Formulas.getRandomValue(0, cells.size() - 1));
            for(Spell.SortStats spell : this.traps) {
                if (cell != null && fight.tryCastSpell(fighter, spell, cell.getId()) == 0) {
                    this.setNextParams(2, 2, spell.getSpell().getDuration());
                    return true;
                }
            }
        }
        return false;
    }
}
