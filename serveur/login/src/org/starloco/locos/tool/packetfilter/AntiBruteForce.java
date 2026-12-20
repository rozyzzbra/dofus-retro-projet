package org.starloco.locos.tool.packetfilter;

import java.util.Map;
import java.util.concurrent.ConcurrentHashMap;

/**
 * Securite : limite les essais de mot de passe au login.
 * Par compte : 5 echecs -> bloque 15 minutes. Par IP : 20 echecs -> bloquee 15 minutes.
 * Les compteurs s'effacent 15 minutes apres le dernier echec, et le compteur du compte apres une connexion reussie.
 */
public final class AntiBruteForce {
    private AntiBruteForce() {}

    private static final int MAX_COMPTE = 5, MAX_IP = 20;
    private static final long DUREE_MS = 15 * 60_000L;

    // cle -> {nombre d'echecs, date du dernier echec, bloque jusqu'a}
    private static final Map<String, long[]> ECHECS = new ConcurrentHashMap<>();

    public static boolean bloque(String compte, String ip) {
        long now = System.currentTimeMillis();
        return bloque("c:" + compte, now) || bloque("i:" + ip, now);
    }

    private static boolean bloque(String cle, long now) {
        long[] e = ECHECS.get(cle);
        return e != null && e[2] > now;
    }

    public static void echec(String compte, String ip) {
        long now = System.currentTimeMillis();
        if (ECHECS.size() > 100_000) purger(now);
        if (compte != null) compter("c:" + compte, MAX_COMPTE, now);
        compter("i:" + ip, MAX_IP, now);
    }

    private static void compter(String cle, int max, long now) {
        ECHECS.compute(cle, (k, e) -> {
            if (e == null || now - e[1] > DUREE_MS) e = new long[3];
            e[0]++;
            e[1] = now;
            if (e[0] >= max) e[2] = now + DUREE_MS;
            return e;
        });
    }

    public static void succes(String compte, String ip) {
        if (compte != null) ECHECS.remove("c:" + compte);
    }

    private static void purger(long now) {
        ECHECS.entrySet().removeIf(en -> now - en.getValue()[1] > DUREE_MS && en.getValue()[2] < now);
    }
}
