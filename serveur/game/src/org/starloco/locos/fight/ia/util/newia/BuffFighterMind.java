package org.starloco.locos.fight.ia.util.newia;

import org.starloco.locos.fight.Fighter;
import org.starloco.locos.fight.ia.AbstractEasyIA;
import org.starloco.locos.fight.ia.util.AStarPathFinding;
import org.starloco.locos.fight.ia.util.Function;
import org.starloco.locos.fight.ia.util.newia.action.AttackAction;
import org.starloco.locos.fight.ia.util.newia.action.MoveAction;
import org.starloco.locos.fight.spells.Spell;
import org.starloco.locos.fight.spells.SpellEffect;

import java.util.Comparator;
import java.util.LinkedList;

/**
 * Created by Locos on 28/04/2018.
 */
public class BuffFighterMind extends FighterMind {

    public BuffFighterMind(AbstractEasyIA ia) {
        super(ia);

        for(Fighter target : this.getFriends()) {
            final AStarPathFinding aStar = new AStarPathFinding(ia.getFight(), ia.getFighter().getCell().getId(), target.getCell().getId());

            final LinkedList<Spell.SortStats> sortedSpells = new LinkedList<>();
            for(Spell.SortStats spell : ia.getFriendBuffsSpells()) {
                if (spell != null && ia.getFight().canLaunchSpell(ia.getFighter(), spell, target.getCell()))
                    sortedSpells.addLast(spell);
            }
            this.fightersCases.addLast(new FighterCase(target, aStar, sortedSpells));
        }

        this.fightersCases.sort(Comparator.comparingInt(t0 -> t0 != null && t0.getShortestPath() != null ? t0.getShortestPath().size() : 999));
        this.init();
    }

    private boolean ennemiAPortee() {
        for (Fighter e : this.getEnemies(false))
            for (Spell.SortStats s : ia.getAttacksSpells())
                if (e.getCell() != null && ia.getFight().canCastSpell1(ia.getFighter(), s, e.getCell(), -1)) return true;
        return false;
    }

    // Retro : vrai sort d'attaque (qui inflige des degats ou vole de la vie), pas un utilitaire type 0 (attirance, poussee...).
    private boolean faitDesDegats(Spell.SortStats s) {
        for (SpellEffect e : s.getEffects()) {
            int id = e.getEffectID();
            if ((id >= 91 && id <= 100) || (id >= 82 && id <= 84) || (id >= 275 && id <= 279) || id == 672 || id == 788)
                return true;
        }
        return false;
    }

    public void init() {
        // Retro : garder assez de PA pour attaquer un ennemi avant de buffer
        // (sinon le monstre lance son buff et n'a plus les PA pour taper -> "tape rien").
        int paRestant = ia.getFight().getCurFighterPa();
        int reserve = 0;
        if (!this.getEnemies(false).isEmpty()) {
            int minAtk = Integer.MAX_VALUE;
            for (Spell.SortStats s : ia.getAttacksSpells())
                if (s != null && faitDesDegats(s)) minAtk = Math.min(minAtk, s.getPACost());
            if (minAtk != Integer.MAX_VALUE && minAtk <= paRestant) reserve = minAtk;
        }
        for(FighterCase cas : this.fightersCases) {
            for(Spell.SortStats spell : cas.getSortedSpells()) {
                // Si sort de corps-à-corps ((buff sois-même)
                if(spell.getMaxPO() == 0 && cas.getFighter() == ia.getFighter()) {
                    // Abrak IA : Coraillement Magistral l'immobilise 3 tours -> seulement s'il a deja un ennemi a portee
                    if (spell.getSpellID() == 1026 && !ennemiAPortee()) continue;
                    if (paRestant - spell.getPACost() >= reserve && ia.getFight().canCastSpell1(ia.getFighter(), spell, ia.getFighter().getCell(), -1)) {
                        this.highPriorityActions.addFirst(new AttackAction(ia.getFighter(), ia.getFighter().getCell(), spell));
                        paRestant -= spell.getPACost();
                    }
                // Sinon, sort de distance
                } else if (paRestant - spell.getPACost() >= reserve && ia.getFight().canCastSpell1(ia.getFighter(), spell, cas.getFighter().getCell(), -1)) {
                    this.highPriorityActions.addLast(new AttackAction(ia.getFighter(), cas.getFighter().getCell(), spell));
                    paRestant -= spell.getPACost();
                }
            }
        }

        if(this.highPriorityActions != null && !this.highPriorityActions.isEmpty())
            return;

        // Gérer les priorités basse
        for(FighterCase cas : this.fightersCases) {
            for (Spell.SortStats spell : cas.getSortedSpells()) {
                if (reserve == 0 && ia.getFight().canLaunchSpell(ia.getFighter(), spell, cas.getFighter().getCell()) && Function.getInstance().moveToAttack(ia.getFight(), ia.getFighter(), cas.getFighter().getCell(), spell, false)) {
                    this.lowPriorityActions.addLast(new MoveAction(ia.getFighter(), spell, cas.getFighter().getCell()));
                    this.lowPriorityActions.addLast(new AttackAction(ia.getFighter(), cas.getFighter().getCell(), spell));
                }
            }
        }
    }
}
