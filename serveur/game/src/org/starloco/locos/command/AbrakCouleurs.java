package org.starloco.locos.command;

import org.starloco.locos.client.Player;
import org.starloco.locos.common.SocketManager;

/**
 * Potion de changement des couleurs (objet 10861).
 * Utiliser la potion envoie "AEc" : le client 1.50 ouvre la fenetre EditPlayer (couleurs).
 * Le client renvoie "AEc<c1>|<c2>|<c3>" : on applique les couleurs et on consomme la potion.
 */
public final class AbrakCouleurs {
    private AbrakCouleurs() {}

    public static final int POTION = 10861;

    /** Paquet a envoyer au client pour ouvrir la fenetre des couleurs. */
    public static final String OUVRIR = "AEc";

    public static void appliquer(Player p, String data) {
        if (p == null || data == null) return;
        if (p.getFight() != null) return;
        if (p.getItemTemplate(POTION) == null) {
            SocketManager.GAME_SEND_MESSAGE(p, "Il te faut une Potion de changement des couleurs.");
            return;
        }
        String[] c = data.split("\\|");
        if (c.length < 3) return;
        int[] v = new int[3];
        try {
            for (int i = 0; i < 3; i++) {
                v[i] = Integer.parseInt(c[i].trim());
                if (v[i] < -1 || v[i] > 0xFFFFFF) return;
            }
        } catch (NumberFormatException e) {
            return;
        }
        if (!p.removeItemByTemplateId(POTION, 1, true)) return;
        p.setColors(v[0], v[1], v[2]);
        if (p.getCurMap() != null) SocketManager.GAME_SEND_ALTER_GM_PACKET(p.getCurMap(), p);
        SocketManager.GAME_SEND_MESSAGE(p, "Nouvelles couleurs appliquées.");
    }
}
