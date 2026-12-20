package org.starloco.locos.fight.ia;

import org.starloco.locos.fight.Fight;
import org.starloco.locos.fight.Fighter;
import org.starloco.locos.util.TimerWaiter;

import java.util.concurrent.Executors;
import java.util.concurrent.ScheduledExecutorService;
import java.util.concurrent.TimeUnit;

/**
 * Created by Locos on 18/09/2015.
 */
public abstract class AbstractIA implements IA {

    private final static ScheduledExecutorService executor = Executors.newScheduledThreadPool(5, r ->  new Thread(r, "AbstractIA"));

    protected Fight fight;
    protected Fighter fighter;
    protected boolean stop;
    protected byte count;

    public AbstractIA(Fight fight, Fighter fighter, byte count) {
        this.fight = fight;
        this.fighter = fighter;
        this.count = count;
    }

    public Fight getFight() {
        return fight;
    }

    public Fighter getFighter() {
        return fighter;
    }

    public boolean isStop() {
        return stop;
    }

    public void setStop(boolean stop) {
        this.stop = stop;
    }

    public void endTurn() {
        this.fight.endTurn(false, this.fighter);
    }

    protected void decrementCount() {
        this.count--;
        if(this.stop || this.count == 0) {
            this.endTurn();
        } else {
            this.apply();
        }
    }

    public void addNext(Runnable runnable, Integer time) {
        int t = time == null ? 0 : Math.max(40, time / 3);   // Abrak : monstres 3x plus rapides
        executor.schedule(() -> this.executerEtape(runnable), t, TimeUnit.MILLISECONDS);
    }

    /** Correctif (audit E-4) : avant, une exception dans une etape coupait la chaine de taches et le monstre
     *  restait fige jusqu'au minuteur de tour (~32 s). Maintenant on journalise et on finit son tour. */
    private void executerEtape(Runnable runnable) {
        try {
            runnable.run();
        } catch (Throwable e) {
            System.err.println("[IA] erreur pendant le tour de " + (this.fighter != null ? this.fighter.getPacketsName() + " (" + this.fighter.getId() + ")" : "?")
                    + " sur la carte " + (this.fight != null && this.fight.getMap() != null ? this.fight.getMap().getId() : -1) + " : " + e);
            e.printStackTrace();
            this.stop = true;
            try {
                if (this.fight != null && this.fight.getFighterByGameOrder() == this.fighter)
                    this.endTurn();
            } catch (Throwable e2) {
                e2.printStackTrace();
            }
        }
    }
}