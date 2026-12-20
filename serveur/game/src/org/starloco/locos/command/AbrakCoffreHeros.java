package org.starloco.locos.command;

import org.starloco.locos.client.Player;
import org.starloco.locos.common.SocketManager;
import org.starloco.locos.database.DatabaseManager;
import org.starloco.locos.database.data.game.TrunkData;
import org.starloco.locos.entity.map.Trunk;
import org.starloco.locos.game.action.ExchangeAction;
import org.starloco.locos.game.world.World;

/**
 * Coffre de heros : un coffre partage par tous les persos joues depuis le meme PC (meme IP que le mode heros).
 * Stocke dans la table coffres comme un coffre de maison (id >= 1 000 000 000, sans maison).
 * Ouverture : .coffre dans le chat ou bouton "Coffre" de la fenetre Mes heros.
 */
public final class AbrakCoffreHeros {
    private AbrakCoffreHeros() {}

    private static final int BASE = 1_000_000_000;

    static int idPour(Player p) {
        String ip = p.getAccount() == null || p.getAccount().getCurrentIp() == null ? "?" : p.getAccount().getCurrentIp();
        return BASE + Math.floorMod(ip.hashCode(), 100_000_000);
    }

    private static synchronized Trunk coffre(Player p) {
        int id = idPour(p);
        Trunk t = World.world.getTrunk(id);
        if (t == null) {
            t = new Trunk(id, -1, -1, -1);
            t.setKey("-");
            World.world.addTrunk(t);
            TrunkData data = DatabaseManager.get(TrunkData.class);
            data.exist(t);       // cree la ligne si besoin
            data.loadFully();    // remplit objets et kamas depuis la base (les autres coffres sont deja a jour en base)
            if (t.getKey() == null) t.setKey("-");
        }
        return t;
    }

    /** Ouvre le coffre pour p. Renvoie le message a afficher. */
    public static synchronized String ouvrir(Player p) {
        if (p == null || !p.isOnline()) return "Personnage deconnecte.";
        if (p.getFight() != null) return "Impossible en combat.";
        if (p.getExchangeAction() != null) return "Ferme d'abord la fenetre d'echange en cours.";
        Trunk t = coffre(p);
        Player autre = t.getPlayer();
        if (autre != null && autre != p && autre.isOnline() && autre.getExchangeAction() != null
                && autre.getExchangeAction().getType() == ExchangeAction.IN_TRUNK && autre.getExchangeAction().getValue() == t)
            return "Le coffre de heros est deja ouvert par " + autre.getName() + ".";
        p.setExchangeAction(new ExchangeAction<>(ExchangeAction.IN_TRUNK, t));
        Trunk.open(p, "-", true);
        return "Coffre de heros ouvert sur " + p.getName() + ".";
    }

    // ---------- Onglets de persos dans le coffre des heros : un heros depose / retire depuis la fenetre du maitre ----------
    static Trunk ouvertPar(Player m) {
        ExchangeAction<?> ea = m.getExchangeAction();
        if (ea == null || ea.getType() != ExchangeAction.IN_TRUNK || !(ea.getValue() instanceof Trunk)) return null;
        Trunk t = (Trunk) ea.getValue();
        return t.getId() == idPour(m) ? t : null;
    }

    private static void diffuser(Trunk t, String str) {
        for (Player o : World.world.getOnlinePlayers())
            if (o.getExchangeAction() != null && o.getExchangeAction().getType() == ExchangeAction.IN_TRUNK
                    && o.getExchangeAction().getValue() instanceof Trunk && ((Trunk) o.getExchangeAction().getValue()).getId() == t.getId())
                SocketManager.GAME_SEND_EsK_PACKET(o, str);
    }

    private static void sauver(Trunk t, Player h) {
        DatabaseManager.get(TrunkData.class).update(t);
        ((org.starloco.locos.database.data.login.PlayerData) DatabaseManager.get(org.starloco.locos.database.data.login.PlayerData.class)).updateObjets(h);
    }

    private static String occupe(Player m, Player h) {
        if (ouvertPar(m) == null) return "Ouvre d'abord le coffre des heros.";
        if (h == m) return "Choisis un heros.";
        if (h.getGameClient() != null) h.getGameClient().abrakFermerPanneaux();
        if (h.getFight() != null || h.getExchangeAction() != null) return h.getName() + " est occupe (combat ou echange).";
        return null;
    }

    /** Tous les objets du heros (sac + equipement), au format des paquets d'inventaire (guid~modele~qte~pos~stats;...). */
    public static String inventaire(Player h) {
        // 1re entree (sans ~) : K kamas | pods utilises | pods max
        StringBuilder b = new StringBuilder("K").append(h.getKamas()).append('|').append(h.getPodUsed()).append('|').append(h.getMaxPod()).append(';');
        for (org.starloco.locos.object.GameObject o : new java.util.ArrayList<>(h.getItems().values()))
            b.append(o.encodeItem()); // equipes compris : la fenetre du coffre montre aussi l'equipement du heros
        return b.toString();
    }

    /** Coffre ouvert : equiper / desequiper un objet de h (le maitre lui-meme ou un heros). t = nom|guid|position */
    public static synchronized String equiper(Player m, Player h, String[] t) {
        if (t.length < 3) return "Requete invalide.";
        if (h.getFight() != null || m.getFight() != null) return "Impossible en combat.";
        if (h.getGameClient() == null) return h.getName() + " n'est pas connecte.";
        int guid = Integer.parseInt(t[1]), pos = Integer.parseInt(t[2]);
        if (h.getItems().get(guid) == null) return "Objet introuvable dans l'inventaire de " + h.getName() + ".";
        // le coffre ouvert (echange) bloque les mouvements d'objets : on le met de cote le temps de l'equipement
        ExchangeAction<?> ea = h.getExchangeAction();
        if (ea != null && (h != m || ouvertPar(m) == null)) return h.getName() + " est occupe (echange).";
        try {
            if (ea != null) h.setExchangeAction(null);
            h.getGameClient().movementObject("OM" + guid + "|" + pos);
        } finally {
            if (ea != null) h.setExchangeAction(ea);
        }
        return "";
    }

    /** Kamas entre le heros h et le coffre : depot (vers le coffre) ou retrait. */
    public static synchronized String kamas(Player m, Player h, long qua, boolean depot) {
        String err = occupe(m, h);
        if (err != null) return err;
        Trunk t = ouvertPar(m);
        if (qua <= 0) return "";
        if (depot) {
            qua = Math.min(qua, h.getKamas());
            h.setKamas(h.getKamas() - qua);
            t.setKamas(t.getKamas() + qua);
        } else {
            qua = Math.min(qua, t.getKamas());
            t.setKamas(t.getKamas() - qua);
            h.setKamas(h.getKamas() + qua);
        }
        diffuser(t, "G" + t.getKamas());
        SocketManager.GAME_SEND_STATS_PACKET(h);
        sauver(t, h);
        return "";
    }

    public static synchronized String deposer(Player m, Player h, int guid, int qua) {
        String err = occupe(m, h);
        if (err != null) return err;
        Trunk t = ouvertPar(m);
        org.starloco.locos.object.GameObject o = h.getItems().get(guid);
        if (o == null || o.getPosition() != org.starloco.locos.kernel.Constant.ITEM_POS_NO_EQUIPED || o.isAttach()) return "Objet introuvable dans l'inventaire de " + h.getName() + ".";
        if (qua <= 0) return "";
        if (qua > o.getQuantity()) qua = o.getQuantity();
        org.starloco.locos.object.GameObject sim = null;
        for (org.starloco.locos.object.GameObject x : t.getObject().values())
            if (World.world.getConditionManager().stackIfSimilar(x, o, true)) { sim = x; break; }
        if (qua >= o.getQuantity()) {
            h.removeItem(guid);
            SocketManager.GAME_SEND_REMOVE_ITEM_PACKET(h, guid);
            if (sim == null) {
                t.getObject().put(guid, o);
                sim = o;
            } else {
                sim.setQuantity(sim.getQuantity() + o.getQuantity());
                World.world.removeGameObject(guid);
            }
        } else {
            o.setQuantity(o.getQuantity() - qua);
            SocketManager.GAME_SEND_OBJECT_QUANTITY_PACKET(h, o);
            if (sim == null) {
                sim = o.getClone(qua, true);
                World.world.addGameObject(sim);
                t.getObject().put(sim.getGuid(), sim);
            } else sim.setQuantity(sim.getQuantity() + qua);
        }
        diffuser(t, "O+" + sim.getGuid() + "|" + sim.getQuantity() + "|" + sim.getTemplate().getId() + "|" + sim.encodeStats());
        SocketManager.GAME_SEND_Ow_PACKET(h);
        sauver(t, h);
        return "";
    }

    public static synchronized String retirer(Player m, Player h, int guid, int qua) {
        String err = occupe(m, h);
        if (err != null) return err;
        Trunk t = ouvertPar(m);
        org.starloco.locos.object.GameObject c = t.getObject().get(guid);
        if (c == null) return "Objet introuvable dans le coffre.";
        if (qua <= 0) return "";
        if (qua > c.getQuantity()) qua = c.getQuantity();
        org.starloco.locos.object.GameObject p = h.getSimilarItem(c);
        int reste = c.getQuantity() - qua;
        String str;
        if (p == null) {
            if (reste <= 0) {
                t.getObject().remove(guid);
                h.getItems().put(guid, c);
                SocketManager.GAME_SEND_OAKO_PACKET(h, c);
                str = "O-" + guid;
            } else {
                p = c.getClone(qua, true);
                World.world.addGameObject(p);
                c.setQuantity(reste);
                h.getItems().put(p.getGuid(), p);
                SocketManager.GAME_SEND_OAKO_PACKET(h, p);
                str = "O+" + c.getGuid() + "|" + c.getQuantity() + "|" + c.getTemplate().getId() + "|" + c.encodeStats();
            }
        } else {
            if (reste <= 0) {
                t.getObject().remove(guid);
                World.world.removeGameObject(guid);
                p.setQuantity(p.getQuantity() + c.getQuantity());
                str = "O-" + guid;
            } else {
                c.setQuantity(reste);
                p.setQuantity(p.getQuantity() + qua);
                str = "O+" + c.getGuid() + "|" + c.getQuantity() + "|" + c.getTemplate().getId() + "|" + c.encodeStats();
            }
            SocketManager.GAME_SEND_OBJECT_QUANTITY_PACKET(h, p);
        }
        diffuser(t, str);
        SocketManager.GAME_SEND_Ow_PACKET(h);
        sauver(t, h);
        return "";
    }

    /** Commande .coffre */
    public static boolean commande(Player p) {
        SocketManager.GAME_SEND_MESSAGE(p, ouvrir(p));
        return true;
    }
}
