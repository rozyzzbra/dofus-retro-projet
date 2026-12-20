package org.starloco.locos.util;

import org.starloco.locos.game.world.World;

import java.util.concurrent.Executors;
import java.util.concurrent.ScheduledExecutorService;
import java.util.concurrent.ScheduledFuture;
import java.util.concurrent.TimeUnit;

public class TimerWaiter {

    private static final int numberOfThread = 10;
    private static final ScheduledExecutorService scheduler = Executors.newScheduledThreadPool(numberOfThread, r -> new Thread(r, "TimerWaiter"));

    public static ScheduledFuture<?> addNext(Runnable run, long time, TimeUnit unit) {
        return TimerWaiter.scheduler.schedule(catchRunnable(run), time, unit);
    }

    public static ScheduledFuture<?> addNext(Runnable run, long time) {
        return TimerWaiter.addNext(run, time, TimeUnit.MILLISECONDS);
    }

    public static void update() {
        //numberOfThread = getNumberOfThread() + 20;
        //scheduler.shutdownNow();
        //scheduler = Executors.newScheduledThreadPool(numberOfThread);
    }

    private static int getNumberOfThread() {
        int fight = getNumberOfFight();
        int player = World.world.getOnlinePlayers().size();
        return (fight + player) / 30;
    }

    private static int getNumberOfFight() {
        final int[] fights = {0};
        World.world.getMaps().forEach(map -> fights[0] += map.getFights().size());
        return fights[0];
    }

    public static Runnable catchRunnable(Runnable run) {
        return () -> {
            try {
                run.run();
            } catch (Throwable e) {
                // Correctif (audit E-4) : getCause() vaut null pour une NPE ; l'ancien code relancait une NPE
                // depuis le catch et l'erreur d'origine etait perdue dans le Future.
                System.err.println("[TimerWaiter] erreur dans une tache planifiee (" + Thread.currentThread().getName() + ") : " + e);
                e.printStackTrace();
            }
        };
    }
}