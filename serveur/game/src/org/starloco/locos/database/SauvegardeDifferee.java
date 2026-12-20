package org.starloco.locos.database;

import org.starloco.locos.client.Player;
import org.starloco.locos.database.data.login.PlayerData;
import org.starloco.locos.kernel.Main;

import java.util.ArrayList;
import java.util.Set;
import java.util.concurrent.ConcurrentHashMap;
import java.util.concurrent.Executors;
import java.util.concurrent.ScheduledExecutorService;
import java.util.concurrent.TimeUnit;

/**
 * Sauvegarde complete differee des persos (audit 3-performances E1).
 *
 * Avant : chaque action (point de carac, raccourci, equipement, ouverture de banque...) lancait un UPDATE de 46 colonnes
 * + guilde + monture + toutes les quetes du compte, sur le thread reseau. Maintenant ces actions appellent
 * {@link #planifier(Player)} : le perso est sauvegarde une seule fois, au plus tard {@link #DELAI_S} secondes apres,
 * sur ce thread dedie.
 *
 * Ce qui reste IMMEDIAT (securite anti-duplication) : un objet qui passe d'un conteneur persistant a un autre
 * (banque, coffre, magasin, HDV, echange) est ecrit tout de suite des deux cotes avec {@link PlayerData#updateObjets(Player)}
 * (liste + quantites dans une transaction). Ce qui est differe ne deplace rien entre conteneurs : au pire, un arret brutal
 * perd les dernieres secondes de progression (carac, sort, position), jamais un objet en double.
 */
public final class SauvegardeDifferee {
    private SauvegardeDifferee() {}

    public static final int DELAI_S = 5;
    private static final Set<Player> EN_ATTENTE = ConcurrentHashMap.newKeySet();
    private static final ScheduledExecutorService EXEC = Executors.newSingleThreadScheduledExecutor(r -> {
        Thread t = new Thread(r, "sauvegarde-differee");
        t.setDaemon(true);
        return t;
    });

    static {
        EXEC.scheduleWithFixedDelay(() -> {
            try {
                vider();
            } catch (Throwable e) {
                Main.logger.error("Sauvegarde differee", e);
            }
        }, DELAI_S, DELAI_S, TimeUnit.SECONDS);
    }

    public static void planifier(Player p) {
        if (p != null) EN_ATTENTE.add(p);
    }

    public static int enAttente() {
        return EN_ATTENTE.size();
    }

    /** Sauvegarde tout de suite les persos en attente (appele aussi par la sauvegarde du monde et a l'arret). */
    public static synchronized boolean vider() {
        boolean ok = true;
        if (EN_ATTENTE.isEmpty()) return ObjetsSales.vider();
        PlayerData dao = DatabaseManager.get(PlayerData.class);
        for (Player p : new ArrayList<>(EN_ATTENTE)) {
            EN_ATTENTE.remove(p);
            if (!dao.sauver(p)) { // seul ce perso sera retente
                EN_ATTENTE.add(p);
                ok = false;
            }
        }
        return ObjetsSales.vider() && ok;
    }
}
