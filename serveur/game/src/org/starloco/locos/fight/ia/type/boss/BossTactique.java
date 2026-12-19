package org.starloco.locos.fight.ia.type.boss;

import org.starloco.locos.fight.Fight;
import org.starloco.locos.fight.Fighter;
import org.starloco.locos.fight.spells.Spell;

import java.util.List;

/**
 * Abrak IA : tactique commune des boss (isBoss) en IA 2 ou 3, jouee avant l'IA normale a chaque tour :
 * 1. sous 50 % de vie : se soigne lui-meme (2 soins max par tour) ;
 * 2. une fois par tour : lance ses malus (sorts "buff ennemi", ex. retrait PA/PM) sur l'ennemi le plus dangereux
 *    (le plus de vie, hors invocations) au lieu de les garder pour la fin du tour.
 * Ensuite l'IA normale (IA2/IA3 amelioree) joue avec ce qui reste.
 */
public final class BossTactique {

    private int soins = 0;
    private boolean malusFait = false;

    /** Joue une action de boss ; renvoie le sort lance, ou null s'il n'y a plus rien de special a faire. */
    public Spell.SortStats action(Fight fight, Fighter boss, List<Spell.SortStats> heals, List<Spell.SortStats> malus) {
        try {
            if (fight == null || boss == null || boss.isDead() || boss.getCell() == null || fight.getMap() == null)
                return null;
            if (soins < 2 && heals != null && !heals.isEmpty() && pourcentVie(boss) < 50) {
                for (Spell.SortStats s : heals) {
                    if (s == null || fight.getCurFighterPa() < s.getPACost()) continue;
                    if (fight.canCastSpell1(boss, s, boss.getCell(), -1) && fight.tryCastSpell(boss, s, boss.getCell().getId()) == 0) {
                        soins++;
                        return s;
                    }
                }
                soins = 2;
            }
            if (!malusFait) {
                malusFait = true;
                if (malus != null && !malus.isEmpty()) {
                    Fighter cible = null;
                    for (Fighter f : fight.getFighters(3)) {
                        if (f == null || f.isDead() || f.getTeam() == boss.getTeam() || f.isInvocation() || f.isHidden() || f.getCell() == null)
                            continue;
                        if (cible == null || f.getPdv() > cible.getPdv()) cible = f;
                    }
                    if (cible != null) {
                        for (Spell.SortStats s : malus) {
                            if (s == null || fight.getCurFighterPa() < s.getPACost()) continue;
                            if (s.getEffects().stream().anyMatch(e -> e.getEffectID() == 132)) continue; // desenvoutement : gere par l'IA normale
                            if (fight.canCastSpell1(boss, s, cible.getCell(), -1) && fight.tryCastSpell(boss, s, cible.getCell().getId()) == 0)
                                return s;
                        }
                    }
                }
            }
        } catch (Throwable ignored) {
        }
        return null;
    }

    private static int pourcentVie(Fighter f) {
        return f.getPdv() * 100 / Math.max(1, f.getPdvMax());
    }
}
