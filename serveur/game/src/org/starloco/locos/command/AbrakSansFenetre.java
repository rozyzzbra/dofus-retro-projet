package org.starloco.locos.command;

import org.starloco.locos.client.Account;
import org.starloco.locos.client.Player;
import org.starloco.locos.database.DatabaseManager;
import org.starloco.locos.database.data.login.PlayerData;
import org.starloco.locos.game.GameClient;
import org.starloco.locos.game.world.World;

import java.util.ArrayList;

/**
 * Mode heros en une seule fenetre : le maitre connecte ses heros cote serveur, sans client.
 * .connecter Nom   : connecte le heros (compte deja utilise depuis ce PC), le rappelle et le groupe.
 * .deconnecter Nom : le deconnecte (.deconnecter tous : tous ses heros sans fenetre).
 * Quand le maitre se deconnecte, ses heros sans fenetre partent avec lui.
 */
public final class AbrakSansFenetre {

    private AbrakSansFenetre() {}

    public static boolean sansFenetre(Player p) {
        return p != null && p.getGameClient() != null && p.getGameClient().abrakEstSansFenetre();
    }

    public static String connecter(Player maitre, String nom) {
        String err = ouvrir(maitre, nom);
        if (err != null) return err;
        Player h = World.world.getPlayerByName(nom.trim());
        CommandPlayer.analyse(maitre, ".groupe");
        if (h.getParty() == null || h.getParty().getMaster() != maitre)
            return h.getName() + " est connecte, mais pas dans ton groupe (" + AbrakHeros.MAX_HEROS + " persos maximum, et tu dois etre le chef du groupe).";
        return h.getName() + " est connecte sans fenetre et suit " + maitre.getName() + ".";
    }

    /** Connecte le heros aupres du maitre, sans le grouper. Renvoie null si tout va bien, sinon la raison. */
    static String ouvrir(Player maitre, String nom) {
        if (nom == null || nom.trim().isEmpty()) return "Usage : .connecter NomDuHeros";
        nom = nom.trim();
        if (maitre.getFight() != null || maitre.isInPrison()) return "Impossible en combat ou en prison.";
        if (sansFenetre(maitre)) return "Ce perso est lui-meme un heros sans fenetre.";
        Player h = World.world.getPlayerByName(nom);
        if (h == null) {
            int acc = DatabaseManager.get(PlayerData.class).abrakCompteDuPerso(nom);
            if (acc < 0) return "Perso " + nom + " inconnu.";
            World.world.ensureAccountLoaded(acc);
            h = World.world.getPlayerByName(nom);
            if (h == null) return "Perso " + nom + " introuvable.";
        }
        Account a = h.getAccount();
        if (a == null) return "Compte de " + h.getName() + " introuvable.";
        if (a.getId() == maitre.getAccount().getId()) return h.getName() + " est sur le meme compte que " + maitre.getName() + " : il faut un compte par heros.";
        if (h.getFight() != null) return h.getName() + " est encore dans un combat : attends la fin.";
        if (a.getGameClient() != null && a.getGameClient().abrakEstSansFenetre()
                && (!a.getGameClient().getSession().isConnected() || a.getCurrentPlayer() == null || !a.getCurrentPlayer().isOnline()))
            a.setGameClient(null); // reste d'une ancienne connexion
        if (a.getGameClient() != null) return a.getCurrentPlayer() != null ? a.getCurrentPlayer().getName() + " est deja connecte sur ce compte." : "Ce compte est deja connecte.";
        if (a.isBanned()) return "Compte banni.";
        String ip = maitre.getAccount().getCurrentIp();
        if (a.getLastIP() == null || !a.getLastIP().equals(ip)) return "Le compte de " + h.getName() + " n'a jamais joue depuis ce PC : connecte-le une fois normalement.";
        // securite : la meme IP ne prouve rien (box, CGNAT) ; il faut un lien cree par le proprietaire du heros
        if (!AbrakLiens.autorise(maitre.getAccount(), a))
            return "Le compte de " + h.getName() + " ne t'a pas autorise : connecte " + h.getName() + " dans une fenetre et tape .autoriser " + maitre.getName() + " (ou lance-le avec le launcher).";
        if (h.isDead() != 0) return h.getName() + " est mort.";
        try {
            GameClient.abrakSansFenetre(a, h, ip);
        } catch (Exception e) {
            e.printStackTrace();
            return "Echec de connexion de " + h.getName() + " (voir game.log).";
        }
        if (h.getFight() == null && !h.isInPrison() && maitre.getCurMap() != null)
            h.teleport(maitre.getCurMap().getId(), maitre.getCurCell().getId());
        return null;
    }

    public static String deconnecter(Player maitre, String nom) {
        if (nom == null || nom.trim().isEmpty()) return "Usage : .deconnecter NomDuHeros (ou tous)";
        nom = nom.trim();
        int n = 0;
        for (Player h : heros(maitre)) {
            if (nom.equalsIgnoreCase("tous") || h.getName().equalsIgnoreCase(nom)) {
                if (h.getFight() != null) {
                    if (nom.equalsIgnoreCase("tous")) continue;
                    return h.getName() + " est en combat : attends la fin.";
                }
                fermer(h);
                n++;
            }
        }
        return n == 0 ? "Aucun heros sans fenetre nomme " + nom + "." : n + " heros deconnecte(s).";
    }

    /** Heros sans fenetre joues depuis la meme IP que le maitre. */
    public static java.util.List<Player> heros(Player maitre) {
        java.util.List<Player> l = new ArrayList<>();
        if (maitre == null || maitre.getAccount() == null) return l;
        String ip = maitre.getAccount().getCurrentIp();
        for (Player o : World.world.getOnlinePlayers())
            if (o != maitre && sansFenetre(o) && o.getAccount() != null && ip != null && ip.equals(o.getAccount().getCurrentIp())
                    && AbrakLiens.autorise(maitre.getAccount(), o.getAccount())) l.add(o);
        return l;
    }

    /** Touche W : la fenetre du maitre passe au perso suivant de son groupe (ou a celui nomme). Hors combat. */
    public static String suivant(Player m, String nom) {
        if (m.getFight() != null) return "En combat, la fenetre change toute seule a chaque tour.";
        if (m.getExchangeAction() != null) return "Termine d'abord l'echange en cours.";
        java.util.List<Player> l = new ArrayList<>();
        l.add(m);
        org.starloco.locos.client.other.Party party = m.getParty();
        String ip = m.getAccount().getCurrentIp();
        if (party != null && party.getMaster() == m)
            for (Player o : party.getPlayers())
                if (o != m && o.getGameClient() != null && o.getFight() == null && o.getAccount() != null && ip.equals(o.getAccount().getCurrentIp())
                        && AbrakLiens.autorise(m.getAccount(), o.getAccount())) l.add(o);
        if (l.size() < 2) return "Aucun heros a jouer : groupe-les et deviens maitre (fenetre Mes heros).";
        Player cur = org.starloco.locos.fight.Fight.abrakPilote(m), next = null;
        if (nom != null && !nom.trim().isEmpty()) {
            for (Player o : l) if (o.getName().equalsIgnoreCase(nom.trim())) next = o;
            if (next == null) return nom + " n'est pas dans ton groupe.";
        } else {
            next = l.get((l.indexOf(cur) + 1) % l.size());
        }
        org.starloco.locos.fight.Fight.abrakChoisir(m, next);
        return next == m ? "Tu joues " + m.getName() + " (maitre)." : "Tu joues " + next.getName() + " : inventaire, sorts et caracteristiques.";
    }

    /** Heros sans fenetre du groupe dont m est le maitre, dans ce combat et dans la meme equipe. */
    public static java.util.List<Player> herosDansCombat(Player m, org.starloco.locos.fight.Fight f) {
        java.util.List<Player> l = new ArrayList<>();
        org.starloco.locos.client.other.Party party = m.getParty();
        if (f == null || party == null || party.getMaster() != m) return l;
        for (Player h : heros(m))
            if (h.getParty() == party && h.getFight() == f && f.getTeamId(h.getId()) == f.getTeamId(m.getId())) l.add(h);
        return l;
    }

    /** Heros sans fenetre du groupe dont m est le maitre. */
    private static java.util.List<Player> suiveurs(Player m) {
        java.util.List<Player> l = new ArrayList<>();
        org.starloco.locos.client.other.Party party = m == null ? null : m.getParty();
        if (party == null || party.getMaster() != m) return l;
        for (Player h : heros(m)) if (h.getParty() == party) l.add(h);
        return l;
    }

    /** Le maitre ferme une fenetre ou repart : ses heros ne restent pas coinces dans une banque, un dialogue ou un zaap. */
    public static void liberer(Player m) {
        for (Player h : suiveurs(m)) if (h.getGameClient() != null) h.getGameClient().abrakFermerPanneaux();
    }

    /** Apres un zaap / zaapi du maitre : les heros restes en arriere (zaap inconnu, pas de kamas) le rejoignent. */
    public static void suivre(Player m, org.starloco.locos.area.map.GameMap avant) {
        liberer(m);
        if (avant == null || m.getCurMap() == null || m.getCurMap().getId() == avant.getId()) return;
        for (Player h : suiveurs(m))
            if (h.getFight() == null && !h.isInPrison() && h.getCurMap() != null && h.getCurMap().getId() == avant.getId())
                h.teleport(m.getCurMap().getId(), m.getCurCell().getId());
    }

    /** Coupure du maitre en combat : heros sans fenetre -> maitre qu'ils attendent. */
    private static final java.util.Map<Integer, Integer> ATTENTE = new java.util.concurrent.ConcurrentHashMap<>();

    /** Le maitre revient dans son combat apres une coupure : il reprend la main sur ses heros sans fenetre. */
    public static void regrouper(Player m, org.starloco.locos.fight.Fight f) {
        try {
            if (m == null || sansFenetre(m)) return;
            for (Player h : heros(m)) {
                // seulement les heros qui attendaient CE maitre (un heros a fenetre qui se reconnecte ne prend pas ceux du maitre)
                if (!ATTENTE.remove(h.getId(), m.getId())) continue;
                if (h.getFight() != f || f.getTeamId(h.getId()) != f.getTeamId(m.getId())) continue;
                if (h.getParty() != null && h.getParty().getMaster() != null) continue; // repris par un autre maitre entre-temps
                if (h.getParty() != null) h.getParty().leave(h);
                AbrakHeros.grouper(m, h);
                if (m.getParty() != null && m.getParty().getMaster() == null) m.getParty().setMaster(m);
            }
        } catch (Exception e) {
            e.printStackTrace();
        }
    }

    private static void fermer(Player h) {
        GameClient c = h.getGameClient();
        if (c == null) return;
        Player m = org.starloco.locos.fight.Fight.abrakPiloteur(h);
        if (m != null) org.starloco.locos.fight.Fight.abrakRendre(m);
        try {
            // en combat, la deconnexion laisserait le heros (et son compte) bloque jusqu'a la fin : il abandonne d'abord
            if (h.getFight() != null) h.getFight().leftFight(h, null);
        } catch (Exception e) {
            e.printStackTrace();
        }
        try {
            c.disconnect();
            c.kick();
        } catch (Exception e) {
            e.printStackTrace();
        }
    }

    /** Appele quand un perso se deconnecte : s'il est un maitre avec fenetre, ses heros sans fenetre partent aussi. */
    public static void maitreParti(Player p) {
        if (p == null || sansFenetre(p) || p.getAccount() == null) return;
        String ip = p.getAccount().getCurrentIp();
        if (ip == null || ip.isEmpty()) return;
        // coupure en plein combat : le maitre peut revenir, ses heros l'attendent dans le combat
        org.starloco.locos.fight.Fight f = p.getFight();
        org.starloco.locos.fight.Fighter moi = f == null ? null : f.getFighterByPerso(p);
        if (moi != null && f.getState() < org.starloco.locos.kernel.Constant.FIGHT_STATE_FINISHED && moi.getNbrDisconnection() < 5) {
            for (Player h : suiveurs(p))
                if (h.getFight() == f && h.getGameClient() != null) {
                    ATTENTE.put(h.getId(), p.getId());
                    h.getGameClient().abrakFinirDeplacement();
                }
            return;
        }
        // il reste une autre vraie fenetre sur ce PC : on garde les heros
        for (Player o : World.world.getOnlinePlayers())
            if (o != p && !sansFenetre(o) && o.getAccount() != null && ip.equals(o.getAccount().getCurrentIp())) return;
        for (Player h : heros(p)) fermer(h);
    }
}
