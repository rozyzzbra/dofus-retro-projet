package org.starloco.locos.game.scheduler.entity;

import org.starloco.locos.common.SocketManager;
import org.starloco.locos.database.DatabaseManager;
import org.starloco.locos.database.ObjetsSales;
import org.starloco.locos.database.SauvegardeDifferee;
import org.starloco.locos.database.data.game.*;
import org.starloco.locos.database.data.login.*;
import org.starloco.locos.entity.monster.MonsterGroup;
import org.starloco.locos.game.scheduler.Updatable;
import org.starloco.locos.game.world.World;
import org.starloco.locos.kernel.Config;
import org.starloco.locos.kernel.JournalMouvements;
import org.starloco.locos.object.GameObject;

import java.util.*;
import java.util.function.Consumer;

/**
 * Sauvegarde du monde (toutes les 20 min, commande admin SAVE, arret du serveur).
 *
 * Corrections (audits 2-consistance M3 / 3-performances C1) :
 * - objets : on n'ecrit plus que ceux qui ont change (objets « sales » + empreinte differente de la ligne en base),
 *   par lots JDBC de 500 dans une transaction (voir {@link ObjetsSales#vider()}) ;
 * - comptes : seulement ceux qui sont connectes (les autres ont ete sauvegardes a la deconnexion) ;
 * - une erreur sur un element ne relance plus toute la sauvegarde (avant : jusqu'a 10 fois) : seul l'element en erreur
 *   est journalise et reste a ecrire (objets et persos restent « sales » et seront retentes) ;
 * - tourne sur son propre thread, sans passer le serveur en etat « sauvegarde » : le jeu n'est pas bloque.
 */
public class WorldSave extends Updatable<Void> {

    public final static WorldSave instance = new WorldSave(20 * 60 * 1000);
    private static final Object VERROU = new Object();

    private WorldSave(int wait) {
        super(wait);
    }

    @Override
    public void update() {
        if (this.verify() && !Config.isSaving) {
            Thread thread = new Thread(() -> {
                sauvegarder();
                abrakStarTick++;
                if (abrakStarTick % 3 == 0) ajouterEtoiles();
            }, WorldSave.class.getName());
            thread.setDaemon(true);
            thread.start();
        }
    }

    /** Sauvegarde synchrone (commande SAVE, arret). Le parametre est garde pour compatibilite. */
    public static void cast(int trys) {
        sauvegarder();
    }

    /** @return true si tout a ete ecrit */
    public static boolean sauvegarder() {
        synchronized (VERROU) {
            long debut = System.currentTimeMillis();
            Config.isSaving = true;
            boolean ok = true;
            try {
                World.world.logger.debug("Starting the save of the world..");
                try { SocketManager.GAME_SEND_Im_PACKET_TO_ALL("1164;"); } catch (Exception ignore) {}

                // 1. Objets d'abord : une liste ne doit jamais etre en base avant les quantites qu'elle reference.
                ok &= etape("objets modifies", () -> {
                    int n = 0;
                    for (GameObject o : World.world.getGameObjects()) {
                        try {
                            if (o != null && o.getGuid() > 0 && o.aChange()) {
                                ObjetsSales.marquer(o);
                                n++;
                            }
                        } catch (RuntimeException e) { // stats illisibles : on le reecrit par securite
                            ObjetsSales.marquer(o);
                        }
                    }
                    World.world.logger.info("-> objects changed: " + n + ", dirty: " + ObjetsSales.nombre());
                    return ObjetsSales.vider();
                });

                // 2. Persos (en attente de sauvegarde differee + connectes) et comptes connectes.
                ok &= etape("persos en attente", SauvegardeDifferee::vider);
                ok &= chaque("persos", copie(World.world.getPlayers()), p -> {
                    if (p.isOnline() && !DatabaseManager.get(PlayerData.class).sauver(p))
                        throw new IllegalStateException("perso " + p.getId() + " non sauvegarde");
                });
                ok &= chaque("comptes", copie(World.world.getAccounts()), a -> {
                    if (a.isOnline()) DatabaseManager.get(AccountData.class).update(a);
                });

                // 3. Le reste du monde, element par element.
                ok &= chaque("prismes", copie(World.world.getPrisms().values()), x -> DatabaseManager.get(PrismData.class).update(x));
                ok &= chaque("guildes", copie(World.world.getGuilds().values()), x -> DatabaseManager.get(GuildData.class).update(x));
                ok &= chaque("percepteurs", copie(World.world.getCollectors().values()), x -> {
                    if (x.getInFight() <= 0) DatabaseManager.get(CollectorData.class).update(x);
                });
                ok &= chaque("maisons", copie(World.world.getHouses().values()), x -> {
                    if (x.getOwnerId() > 0) DatabaseManager.get(HouseData.class).update(x);
                });
                ok &= chaque("coffres", copie(World.world.getTrunks().values()), x -> DatabaseManager.get(TrunkData.class).update(x));
                ok &= chaque("enclos", copie(World.world.getMountparks().values()), x -> {
                    if (x.getOwner() > 0 || x.getOwner() == -1) DatabaseManager.get(MountParkData.class).update(x);
                });
                ok &= chaque("montures", copie(World.world.getMounts().values()), x -> DatabaseManager.get(MountData.class).update(x));
                ok &= chaque("zones", copie(World.world.getAreas().values()), x -> DatabaseManager.get(AreaData.class).update(x));
                ok &= chaque("sous-zones", copie(World.world.getSubAreas().values()), x -> DatabaseManager.get(SubAreaData.class).update(x));

                // 4. Ce qui a pu changer pendant la sauvegarde.
                ok &= etape("objets modifies (fin)", ObjetsSales::vider);

                World.world.logger.info("The save is done in " + (System.currentTimeMillis() - debut) + " ms" + (ok ? "" : " (with errors)"));
                try { SocketManager.GAME_SEND_Im_PACKET_TO_ALL("1165;"); } catch (Exception ignore) {}
                if (!ok) JournalMouvements.alerte("Sauvegarde du monde incomplete : voir les erreurs du serveur");
            } finally {
                Config.isSaving = false;
            }
            return ok;
        }
    }

    private interface Etape {
        boolean executer() throws Exception;
    }

    private static boolean etape(String nom, Etape etape) {
        try {
            return etape.executer();
        } catch (Throwable e) {
            World.world.logger.error("Save of " + nom + " failed", e);
            return false;
        }
    }

    private static <T> boolean chaque(String nom, List<T> elements, Consumer<T> sauver) {
        boolean ok = true;
        for (T x : elements) {
            try {
                if (x != null) sauver.accept(x);
            } catch (Throwable e) {
                ok = false;
                World.world.logger.error("Save of " + nom + " : one element failed", e);
            }
        }
        return ok;
    }

    /** Copie sure d'une collection partagee (quelques essais si elle est modifiee pendant la copie). */
    private static <T> List<T> copie(Collection<T> c) {
        for (int i = 0; i < 5; i++) {
            try {
                return new ArrayList<>(c);
            } catch (ConcurrentModificationException ignore) {
            }
        }
        World.world.logger.error("Save : collection copy failed");
        return Collections.emptyList();
    }

    private static void ajouterEtoiles() {
        try {
            World.world.getMaps().stream().filter(map -> map != null && map.getMobGroups() != null)
                    .forEach(map -> {
                        map.getMobGroups().values().stream().filter(Objects::nonNull).forEach(MonsterGroup::addStarBonus);
                        map.getFixMobGroups().values().stream().filter(Objects::nonNull).forEach(MonsterGroup::addStarBonus);
                    });
        } catch (Exception e) {
            e.printStackTrace();
        }
    }

    @Override
    public Void get() {
        return null;
    }
    private static int abrakStarTick = 0; // sauvegarde toutes les 20 min : etoiles toutes les heures
}
