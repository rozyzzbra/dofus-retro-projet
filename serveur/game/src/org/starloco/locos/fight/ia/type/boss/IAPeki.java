package org.starloco.locos.fight.ia.type.boss;

import org.starloco.locos.area.map.GameCase;
import org.starloco.locos.common.PathFinding;
import org.starloco.locos.fight.Fight;
import org.starloco.locos.fight.Fighter;
import org.starloco.locos.fight.ia.type.IA2;
import org.starloco.locos.fight.spells.Spell;

/**
 * Abrak IA : boss Peki Peki (monstre 605). Avant l'IA agressive normale (IA2), a chaque tour :
 * 1. Aboiement (641) des qu'il est disponible (poison en zone autour de lui) ;
 * 2. s'il n'est pas invisible : Transpekisation (1280) sur l'ennemi le plus en forme (echange, debuff, invisible) ;
 * 3. focus sur l'ennemi le plus faible (hors invocations) : Bond (142) pour le rejoindre,
 *    marche, puis Croutage (229) au contact, en le rattrapant apres chaque poussee.
 * Ensuite IA2 utilise ce qui reste (PA/PM).
 */
public class IAPeki extends IA2 {

    private static final int BOND = 142, CROUTAGE = 229, TRANSPEKI = 1280, ABOIEMENT = 641;
    private static final int MAX_ACTIONS_FOCUS = 8;

    private int etape = 0, actionsFocus = 0;

    public IAPeki(Fight fight, Fighter fighter, byte count) {
        super(fight, fighter, count);
    }

    @Override
    public void run() {
        try {
            if (etape == 0) {
                etape = 1;
                if (lancer(sort(ABOIEMENT), fighter.getCell())) return;
            }
            if (etape == 1) {
                etape = 2;
                if (!fighter.isHidden() && transpekiser()) return;
            }
            if (etape == 2) {
                if (actionsFocus < MAX_ACTIONS_FOCUS && focus()) {
                    actionsFocus++;
                    return;
                }
                etape = 3;
                this.flag = 0; // IA2 reprend a son debut
            }
        } catch (Throwable e) {
            etape = 3;
            this.flag = 0;
        }
        super.run();
    }

    /** Une action du focus ; false quand il n'y a plus rien d'utile a faire. */
    private boolean focus() {
        final Fighter cible = plusFaible();
        if (cible == null || cible.getCell() == null || fighter.getCell() == null) return false;
        final Spell.SortStats croutage = sort(CROUTAGE);
        final boolean contact = PathFinding.isNextTo(fight.getMap(), fighter.getCell().getId(), cible.getCell().getId());

        if (contact) return lancer(croutage, cible.getCell());
        if (croutage == null || fight.getCurFighterPa() < croutage.getPACost()) return false;

        // trop loin pour marcher jusqu'a lui : Bond pour se rapprocher
        final Spell.SortStats bond = sort(BOND);
        if (bond != null && fighter.getCurPm(fight) < distance(cible) - 1) {
            final int c = get().getMaxCellForTP(fight, fighter, cible, bond.getMaxPO());
            if (c != -1 && lancer(bond, fight.getMap().getCase(c))) return true;
        }
        // marcher jusqu'au contact
        if (fighter.getCurPm(fight) > 0 && get().moveToAttack(fight, fighter, cible, null)) {
            setNextParams(-1, this.count + 1, 1250);
            return true;
        }
        return false;
    }

    /** Transpekisation sur l'ennemi le plus en forme : echange de place, lui retire ses buffs, Peki devient invisible. */
    private boolean transpekiser() {
        final Spell.SortStats s = sort(TRANSPEKI);
        if (s == null) return false;
        Fighter meilleur = null;
        for (Fighter f : fight.getFighters(3)) {
            if (!ennemi(f) || f.getCell() == null) continue;
            if (meilleur == null || f.getPdv() > meilleur.getPdv()) meilleur = f;
        }
        return meilleur != null && lancer(s, meilleur.getCell());
    }

    private Fighter plusFaible() {
        Fighter res = null;
        for (Fighter f : fight.getFighters(3)) {
            if (!ennemi(f) || f.isInvocation() || f.isHidden()) continue;
            if (res == null || f.getPdv() < res.getPdv()) res = f;
        }
        return res;
    }

    private boolean ennemi(Fighter f) {
        return f != null && !f.isDead() && f.getTeam() != fighter.getTeam();
    }

    private boolean lancer(Spell.SortStats s, GameCase cell) {
        if (s == null || cell == null || fight.getCurFighterPa() < s.getPACost()) return false;
        if (fight.tryCastSpell(fighter, s, cell.getId()) != 0) return false;
        setNextParams(-1, this.count + 1, s.getSpell().getDuration());
        return true;
    }

    private Spell.SortStats sort(int id) {
        return fighter.getMob() == null ? null : fighter.getMob().getSpells().get(id);
    }

    private int distance(Fighter f) {
        return PathFinding.getDistanceBetweenTwoCase(fight.getMap(), fighter.getCell(), f.getCell());
    }

    private static int pourcentVie(Fighter f) {
        return f.getPdv() * 100 / Math.max(1, f.getPdvMax());
    }
}
