package org.starloco.locos.command;

import org.starloco.locos.client.Player;
import org.starloco.locos.common.SocketManager;
import org.starloco.locos.database.DatabaseManager;
import org.starloco.locos.database.data.login.PlayerData;

import org.starloco.locos.fight.spells.Spell;

/**
 * Reinitialisation des caracteristiques et des sorts, comme sur Abrak : gratuite, autant de fois que voulu,
 * hors combat, parchemins de caracteristiques conserves.
 * Boutons du client : AZ|nom (caracteristiques), SX|nom (tous les sorts), SD|nom|sort (oublier un niveau d'un sort).
 * nom = perso affiche au moment du clic : en mode heros, la demande est refusee si la fenetre a change de perso entre-temps.
 */
public final class AbrakRestat {
    private AbrakRestat() {}

    public static boolean estDemande(String packet) {
        return packet.equals("AZ") || packet.startsWith("AZ|") || packet.equals("SX") || packet.startsWith("SX|") || packet.startsWith("SD|");
    }

    /** Raison de refuser la demande recue par la fenetre de p, qui joue cible (p lui-meme ou un de ses heros). Null si tout va bien. */
    public static String refus(Player p, Player cible, String packet) {
        if (p.getFight() != null || cible.getFight() != null) return "Impossible en combat.";
        if (cible.getGameClient() == null) return cible.getName() + " n'est plus connecte.";
        String[] t = packet.split("\\|");
        if (t.length > 1 && !t[1].isEmpty() && !t[1].equalsIgnoreCase(cible.getName()))
            return "La fenetre joue maintenant " + cible.getName() + " : rien n'a ete change.";
        if (cible.getMorphMode()) return "Impossible pendant une transformation ou une incarnation.";
        return null;
    }

    /** Execute une demande deja acceptee (voir refus) pour p. */
    public static void traiter(Player p, String packet) {
        if (packet.startsWith("AZ")) caracteristiques(p);
        else if (packet.startsWith("SX")) sorts(p);
        else {
            String[] t = packet.split("\\|");
            try {
                oublierNiveau(p, Integer.parseInt(t[2]));
            } catch (NumberFormatException | ArrayIndexOutOfBoundsException e) {
                p.sendMessage("Impossible d'oublier un niveau de ce sort.");
            }
        }
    }

    private static synchronized void caracteristiques(Player p) {
        p.resetStats(false); // parchemins conserves ; envoie aussi les caracteristiques au client
        DatabaseManager.get(PlayerData.class).update(p);
        p.sendMessage("Tes caract\u00e9ristiques ont \u00e9t\u00e9 remises \u00e0 0 (parchemins conserv\u00e9s) : <b>" + p.getCapital() + "</b> points \u00e0 r\u00e9partir.");
    }

    private static synchronized void sorts(Player p) {
        int rendus = 0;
        for (Spell.SortStats ss : p.getSpells()) {
            int niveau = ss.getLevel();
            if (niveau > 1 && p.learnSpell(ss.getSpellID(), 1, false, false, false)) rendus += cout(niveau);
        }
        p.addSpellPoint(rendus);
        SocketManager.GAME_SEND_SPELL_LIST(p);
        SocketManager.GAME_SEND_STATS_PACKET(p);
        DatabaseManager.get(PlayerData.class).update(p);
        p.sendMessage("Tous tes sorts sont revenus au niveau 1 : <b>" + rendus + "</b> points de sort rendus (total : " + p.get_spellPts() + ").");
    }

    private static synchronized void oublierNiveau(Player p, int sort) {
        Spell.SortStats ss = p.getSortStatBySortIfHas(sort);
        int niveau = ss == null ? 0 : ss.getLevel();
        if (niveau <= 1 || !p.learnSpell(sort, niveau - 1, false, false, false)) {
            p.sendMessage("Impossible d'oublier un niveau de ce sort.");
            return;
        }
        p.addSpellPoint(niveau - 1); // passer du niveau N-1 au niveau N coute N-1 points
        SocketManager.GAME_SEND_SPELL_UPGRADE_SUCCESS(p.getGameClient(), sort, niveau - 1);
        SocketManager.GAME_SEND_STATS_PACKET(p);
        DatabaseManager.get(PlayerData.class).update(p);
    }

    /** Points depenses pour monter un sort du niveau 1 a ce niveau : 1 + 2 + ... + (niveau - 1). */
    static int cout(int niveau) {
        return niveau * (niveau - 1) / 2;
    }

    /** Commandes .restat et .resetsorts : meme chemin que les boutons (perso joue en mode heros compris). */
    static boolean commande(Player p, String packet) {
        try {
            p.getGameClient().parsePacket(packet);
        } catch (InterruptedException e) {
            Thread.currentThread().interrupt();
        }
        return true;
    }
}
