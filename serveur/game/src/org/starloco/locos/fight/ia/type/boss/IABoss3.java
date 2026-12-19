package org.starloco.locos.fight.ia.type.boss;

import org.starloco.locos.fight.Fight;
import org.starloco.locos.fight.Fighter;
import org.starloco.locos.fight.ia.type.IA3;
import org.starloco.locos.fight.spells.Spell;

/** Abrak IA : boss a mi-distance (AI_Type 3 + isBoss) = tactique de boss puis IA3. */
public class IABoss3 extends IA3 {

    private final BossTactique tactique = new BossTactique();
    private boolean fini = false;

    public IABoss3(Fight fight, Fighter fighter, byte count) {
        super(fight, fighter, count);
    }

    @Override
    public void run() {
        if (!fini) {
            final Spell.SortStats s = tactique.action(fight, fighter, heals, enemyBuffs);
            if (s != null) {
                setNextParams(-1, this.count + 1, s.getSpell().getDuration());
                return;
            }
            fini = true;
            this.flag = 0; // IA3 reprend a son debut
        }
        super.run();
    }
}
