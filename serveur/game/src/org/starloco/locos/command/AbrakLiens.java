package org.starloco.locos.command;

import org.starloco.locos.client.Account;
import org.starloco.locos.client.Player;
import org.starloco.locos.database.DatabaseManager;
import org.starloco.locos.database.data.login.PlayerData;
import org.starloco.locos.game.world.World;

import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Paths;
import java.util.ArrayList;
import java.util.LinkedHashSet;
import java.util.List;
import java.util.Set;

/**
 * Securite du mode heros : liens explicites "compte maitre -> compte heros" (abrak-heros-liens.txt, une ligne "maitre:heros").
 * Avant, "meme IP" suffisait pour piloter les persos d'un autre compte (box partagee, CGNAT, Wi-Fi public).
 * Un lien n'est cree que par le proprietaire du compte heros (.autoriser, tape dans une vraie fenetre, donc apres son mot de passe)
 * ou par le launcher local, qui connait le mot de passe du compte heros (API 8082 avec le jeton local).
 * La meme IP reste exigee en plus, comme simple filtre.
 */
public final class AbrakLiens {
    private AbrakLiens() {}

    private static final String FICHIER = "abrak-heros-liens.txt";
    private static Set<String> liens;

    private static synchronized Set<String> liens() {
        if (liens == null) {
            liens = new LinkedHashSet<>();
            try {
                for (String l : Files.readAllLines(Paths.get(FICHIER), StandardCharsets.UTF_8))
                    if (l.trim().matches("\\d+:\\d+")) liens.add(l.trim());
            } catch (Exception ignored) {}
        }
        return liens;
    }

    private static synchronized void sauver() {
        try {
            Files.write(Paths.get(FICHIER), liens(), StandardCharsets.UTF_8);
        } catch (Exception e) {
            System.out.println(FICHIER + " : " + e);
        }
    }

    /** Le compte maitre peut-il piloter le compte heros ? (meme compte, ou lien cree par le proprietaire du heros) */
    public static boolean autorise(Account maitre, Account heros) {
        if (maitre == null || heros == null) return false;
        return autorise(maitre.getId(), heros.getId());
    }

    public static synchronized boolean autorise(int maitre, int heros) {
        return maitre == heros || liens().contains(maitre + ":" + heros);
    }

    /** Meme IP (filtre) ET lien explicite (preuve). */
    public static boolean pilotable(Player maitre, Player heros) {
        if (maitre == null || heros == null || maitre.getAccount() == null || heros.getAccount() == null) return false;
        String ip = maitre.getAccount().getCurrentIp();
        return ip != null && ip.equals(heros.getAccount().getCurrentIp()) && autorise(maitre.getAccount(), heros.getAccount());
    }

    public static synchronized boolean ajouter(int maitre, int heros) {
        if (maitre == heros || maitre <= 0 || heros <= 0) return false;
        boolean nouveau = liens().add(maitre + ":" + heros);
        if (nouveau) sauver();
        return nouveau;
    }

    private static synchronized int retirerEntre(int a, int b) {
        int n = 0;
        if (liens().remove(a + ":" + b)) n++;
        if (liens().remove(b + ":" + a)) n++;
        if (n > 0) sauver();
        return n;
    }

    private static int compteDuPerso(String nom) {
        Player p = World.world.getPlayerByName(nom);
        if (p != null && p.getAccount() != null) return p.getAccount().getId();
        return DatabaseManager.get(PlayerData.class).abrakCompteDuPerso(nom);
    }

    /** .autoriser NomDuMaitre : tape depuis le compte heros, autorise le compte de NomDuMaitre a le piloter. */
    public static boolean commandeAutoriser(Player p, String msg) {
        String[] t = msg.trim().split("\\s+", 2);
        if (t.length < 2 || t[1].trim().isEmpty()) {
            p.sendMessage("Usage : .autoriser NomDuPersoMaitre (a taper sur le compte du heros, pas sur le maitre).");
            return true;
        }
        if (AbrakSansFenetre.sansFenetre(p)) {
            p.sendMessage("Un heros sans fenetre ne peut pas donner d'autorisation : connecte-le dans une vraie fenetre.");
            return true;
        }
        String nom = t[1].trim();
        int maitre = compteDuPerso(nom);
        if (maitre < 0) {
            p.sendMessage("Perso " + nom + " inconnu.");
            return true;
        }
        if (maitre == p.getAccount().getId()) {
            p.sendMessage(nom + " est sur ton propre compte : rien a autoriser.");
            return true;
        }
        ajouter(maitre, p.getAccount().getId());
        p.sendMessage("Le compte de " + nom + " peut maintenant piloter les persos de ce compte en mode heros (.interdire " + nom + " pour annuler).");
        return true;
    }

    /** .interdire Nom : supprime le lien entre ce compte et celui de Nom (dans les deux sens). */
    public static boolean commandeInterdire(Player p, String msg) {
        String[] t = msg.trim().split("\\s+", 2);
        if (t.length < 2 || t[1].trim().isEmpty()) {
            p.sendMessage("Usage : .interdire NomDuPerso");
            return true;
        }
        int autre = compteDuPerso(t[1].trim());
        int n = autre < 0 ? 0 : retirerEntre(autre, p.getAccount().getId());
        p.sendMessage(n == 0 ? "Aucun lien avec " + t[1].trim() + "." : "Lien supprime avec " + t[1].trim() + ".");
        return true;
    }

    /** .liens : comptes autorises a piloter ce compte, et comptes que ce compte pilote. */
    public static boolean commandeListe(Player p) {
        int moi = p.getAccount().getId();
        List<String> maitres = new ArrayList<>(), heros = new ArrayList<>();
        synchronized (AbrakLiens.class) {
            for (String l : liens()) {
                String[] t = l.split(":");
                if (t[1].equals(String.valueOf(moi))) maitres.add(nomCompte(Integer.parseInt(t[0])));
                if (t[0].equals(String.valueOf(moi))) heros.add(nomCompte(Integer.parseInt(t[1])));
            }
        }
        p.sendMessage("Peuvent piloter ce compte : " + (maitres.isEmpty() ? "personne" : String.join(", ", maitres)));
        p.sendMessage("Ce compte pilote : " + (heros.isEmpty() ? "aucun compte" : String.join(", ", heros)));
        return true;
    }

    private static String nomCompte(int id) {
        Account a = World.world.getAccount(id);
        if (a == null || a.getPlayers().isEmpty()) return "compte " + id;
        List<String> n = new ArrayList<>();
        for (Player x : a.getPlayers().values()) n.add(x.getName());
        return String.join("/", n);
    }
}
