package org.starloco.locos.command;

import org.starloco.locos.client.Player;
import org.starloco.locos.common.SocketManager;
import org.starloco.locos.game.world.World;
import org.starloco.locos.kernel.Constant;
import org.starloco.locos.object.GameObject;
import org.starloco.locos.object.ObjectTemplate;

import java.util.ArrayList;
import java.util.List;

/**
 * Trousseau de clefs (objet 10207), donne d'office a chaque perso et recharge comme sur Abrak : le dimanche et le mercredi (minuit).
 * Contenu garde dans la stat texte 814 : cles disponibles en hexa, separees par des virgules,
 * plus un marqueur de periode (PERIODE_BASE + numero de periode de 3 jours) pour savoir quand recharger.
 * Une cle de donjon absente de l'inventaire est prise dans le trousseau (Player.hasItemTemplate / removeItemByTemplateId).
 */
public final class AbrakTrousseau {
    private AbrakTrousseau() {}

    public static final int TROUSSEAU = 10207;
    private static final int PERIODE_BASE = 0x1000000;          // marqueur, jamais un id d'objet
    private static List<Integer> cles;

    /** Toutes les cles de donjon (objets de type 84). */
    public static synchronized List<Integer> cles() {
        if (cles == null) {
            List<Integer> l = new ArrayList<>();
            for (ObjectTemplate t : World.world.getObjTemplates())
                if (t != null && t.getType() == Constant.ITEM_TYPE_CLEFS) l.add(t.getId());
            java.util.Collections.sort(l);
            cles = l;
        }
        return cles;
    }

    /** Numero de periode : change chaque dimanche et chaque mercredi a minuit (heure du PC). */
    private static int periode() {
        long jours = java.time.LocalDate.now().toEpochDay() - 3;   // 1970-01-04 = dimanche
        long semaine = Math.floorDiv(jours, 7);
        long jour = Math.floorMod(jours, 7);                       // 0 dimanche .. 3 mercredi .. 6 samedi
        return (int) (semaine * 2 + (jour >= 3 ? 1 : 0));
    }

    private static String plein() {
        StringBuilder b = new StringBuilder(Integer.toHexString(PERIODE_BASE + periode()));
        for (int id : cles()) b.append(',').append(Integer.toHexString(id));
        return b.toString();
    }

    /** Cles disponibles du trousseau (sans le marqueur). */
    private static List<Integer> disponibles(String txt) {
        List<Integer> l = new ArrayList<>();
        if (txt == null) return l;
        for (String s : txt.split(",")) {
            try {
                int v = Integer.parseInt(s.trim(), 16);
                if (v < PERIODE_BASE) l.add(v);
            } catch (Exception ignored) {}
        }
        return l;
    }

    private static int periodeDe(String txt) {
        if (txt == null) return -1;
        for (String s : txt.split(",")) {
            try {
                int v = Integer.parseInt(s.trim(), 16);
                if (v >= PERIODE_BASE) return v - PERIODE_BASE;
            } catch (Exception ignored) {}
        }
        return -1;
    }

    /** Donne le trousseau s'il manque, et le recharge si la periode de 3 jours a change. */
    public static GameObject verifier(Player p) {
        if (p == null) return null;
        GameObject t = p.getItemTemplate(TROUSSEAU);
        if (t == null) {
            ObjectTemplate tpl = World.world.getObjTemplate(TROUSSEAU);
            if (tpl == null) return null;
            t = tpl.createNewItem(1, false);
            if (t == null) return null;
            t.getTxtStat().put(Constant.STATS_NAME_DJ, plein());
            if (p.addItem(t, false, true)) World.world.addGameObject(t);
            return t;
        }
        if (periodeDe(t.getTxtStat().get(Constant.STATS_NAME_DJ)) != periode()) {
            t.getTxtStat().put(Constant.STATS_NAME_DJ, plein());
            if (p.isOnline()) SocketManager.GAME_SEND_UPDATE_ITEM(p, t);
        }
        return t;
    }

    public static boolean contient(Player p, int cle) {
        if (!cles().contains(cle)) return false;
        GameObject t = verifier(p);
        return t != null && disponibles(t.getTxtStat().get(Constant.STATS_NAME_DJ)).contains(cle);
    }

    /** Remet le trousseau plein (commande admin TROUSSEAU). Le cree s'il manque. */
    public static void reinitialiser(Player p) {
        GameObject t = verifier(p);
        if (t == null) return;
        t.getTxtStat().put(Constant.STATS_NAME_DJ, plein());
        if (p.isOnline()) SocketManager.GAME_SEND_UPDATE_ITEM(p, t);
    }

    /** Retire une cle du trousseau. Renvoie false si elle n'y est pas. */
    public static boolean consommer(Player p, int cle) {
        if (!contient(p, cle)) return false;
        GameObject t = p.getItemTemplate(TROUSSEAU);
        String txt = t.getTxtStat().get(Constant.STATS_NAME_DJ);
        StringBuilder b = new StringBuilder();
        boolean retiree = false;
        for (String s : txt.split(",")) {
            if (!retiree && s.trim().equalsIgnoreCase(Integer.toHexString(cle))) { retiree = true; continue; }
            if (b.length() > 0) b.append(',');
            b.append(s.trim());
        }
        t.getTxtStat().put(Constant.STATS_NAME_DJ, b.toString());
        SocketManager.GAME_SEND_UPDATE_ITEM(p, t);
        SocketManager.GAME_SEND_Im_PACKET(p, "022;1~" + cle);
        return true;
    }

    /** Effets envoyes au client 1.50 : une ligne par cle, 4e valeur 1 = disponible, 0 = utilisee. */
    public static void encoder(String txt, StringBuilder stats) {
        List<Integer> dispo = disponibles(txt);
        for (int id : cles())
            stats.append(",").append(Integer.toHexString(Constant.STATS_NAME_DJ)).append("#").append(Integer.toHexString(id))
                 .append("#0#").append(dispo.contains(id) ? "1" : "0");
    }
}
