package org.starloco.locos.fight.ia.type.boss;

import org.starloco.locos.fight.Fight;
import org.starloco.locos.fight.Fighter;
import org.starloco.locos.fight.ia.AbstractEasyIA;
import org.starloco.locos.fight.ia.util.newia.AttackFighterMind;
import org.starloco.locos.fight.ia.util.newia.BuffFighterMind;
import org.starloco.locos.fight.ia.util.newia.FighterMind;
import org.starloco.locos.fight.ia.util.newia.InvocationFighterMind;
import org.starloco.locos.fight.ia.util.newia.action.AttackAction;
import org.starloco.locos.fight.ia.util.newia.action.IAAction;

import java.util.Iterator;
import java.util.LinkedList;

/**
 * Created by Locos on 04/10/2015.
 */
public class IA10 extends AbstractEasyIA {

    /** {monstre, etat qui autorise son invocation} : primaire, secondaire, tertiaire, quaternaire. */
    private static final int[][] TENTACULES = {{424, 35}, {1092, 38}, {1091, 37}, {1090, 36}};
    private boolean tentaculeAppele;

    /** Abrak IA : Kraken finissait toujours sur l'etat 38 -> un seul tentacule possible. On ouvre celui d'un tentacule absent. */
    private boolean ouvrirTentacule() {
        final java.util.List<Integer> absents = new java.util.ArrayList<>();
        for (int[] t : TENTACULES)
            if (!get().hasMobInFight(fight, t[0])) absents.add(t[1]);
        if (absents.isEmpty()) return false;
        for (int[] t : TENTACULES) fighter.setState(t[1], 0);
        fighter.setState(absents.get(new java.util.Random().nextInt(absents.size())), 1);
        return true;
    }

    public IA10(Fight fight, Fighter fighter, byte count) {
        super(fight, fighter, count);
    }

    @Override
    public void run() {
        switch(this.flag) {
            case 1:
                //region Buff
                if ((fight.getCurFighterPa() > 0) && fight.getMap() != null) {
                    BuffFighterMind mind = new BuffFighterMind(this);

                    final LinkedList<IAAction> actions = mind.getHighPriorityActions().isEmpty() ? mind.getLowPriorityActions() : mind.getHighPriorityActions();
                    IAAction action;
                    if ((action = mind.executeActions(actions)) != null) {
                        this.setNextParams(0, 5, action.getWaitingTime());
                        break;
                    }
                }
                //endregion
                break;
            case 2:
                //region Invocations
                if ((fight.getCurFighterPa() > 0) && fight.getMap() != null && !this.tentaculeAppele && this.ouvrirTentacule()) {
                    InvocationFighterMind mind = new InvocationFighterMind(this);

                    final LinkedList<IAAction> actions = mind.getHighPriorityActions().isEmpty() ? mind.getLowPriorityActions() : mind.getHighPriorityActions();
                    IAAction action;

                    Iterator<IAAction> iterator = actions.iterator();
                    while (iterator.hasNext()) {
                        final IAAction suivante = iterator.next();
                        if (!(suivante instanceof AttackAction)) {
                            iterator.remove(); // il ne se deplace pas
                            continue;
                        }
                        AttackAction aa = (AttackAction) suivante;
                        switch(aa.getSpell().getSpellID()) {
                            case 1107: // Primaire
                                if(get().hasMobInFight(fight, 424)) iterator.remove();
                                break;
                            case 1108: // Secondaire
                                if(get().hasMobInFight(fight, 1092)) iterator.remove();
                                break;
                            case 1109: // Tertiaire
                                if(get().hasMobInFight(fight, 1091)) iterator.remove();
                                break;
                            case 1110: // Quaternaire
                                if(get().hasMobInFight(fight, 1090)) iterator.remove();
                                break;
                        }
                    }

                    if ((action = mind.executeActions(actions)) != null) {
                        if(get().hasMobInFight(fight, 1092))
                            fighter.setState(38, 0);
                        else if(get().hasMobInFight(fight, 1091))
                            fighter.setState(37, 0);
                        else if(get().hasMobInFight(fight, 1090))
                            fighter.setState(36, 0);
                        else if(get().hasMobInFight(fight, 424))
                            fighter.setState(35, 0);

                        this.tentaculeAppele = true; // un tentacule par tour
                        this.setNextParams(2, 3, action.getWaitingTime() + 300);
                        break;
                    }
                }
                //endregion
                break;
            case 3:
                //region Attack
                if (fight.getCurFighterPa() > 0 && fight.getMap() != null) {
                    FighterMind mind = new AttackFighterMind(this);
                    IAAction action;
                    if ((action = mind.executeActions(mind.getHighPriorityActions())) != null) {
                        this.setNextParams(2, 3, action.getWaitingTime());
                        break;
                    }
                }
                //endregion
                break;
            case 4:
                //region Buff
                if ((fight.getCurFighterPa() > 0) && fight.getMap() != null) {
                    BuffFighterMind mind = new BuffFighterMind(this);

                    final LinkedList<IAAction> actions = mind.getHighPriorityActions().isEmpty() ? mind.getLowPriorityActions() : mind.getHighPriorityActions();
                    IAAction action;
                    if ((action = mind.executeActions(actions)) != null) {
                        this.setNextParams(3, 2, action.getWaitingTime());
                        break;
                    }
                }
                //endregion
                break;
        }
    }
}