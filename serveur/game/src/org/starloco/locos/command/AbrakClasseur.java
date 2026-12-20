package org.starloco.locos.command;

import org.starloco.locos.client.Player;
import org.starloco.locos.common.Formulas;
import org.starloco.locos.common.SocketManager;
import org.starloco.locos.game.action.ExchangeAction;
import org.starloco.locos.game.world.World;
import org.starloco.locos.object.GameObject;

import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.Paths;
import java.nio.file.StandardCopyOption;
import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.TreeMap;

/**
 * Classeur de cartes Tragic The Gardening : une collection par compte, gardee dans abrak-cartes.txt
 * (une ligne par compte : "compte|carte,date;carte,date").
 *
 * Paquets du client 1.50 : "ts<id>|<nom>|<hash>" cree la collection, "td<id>|carte,date;..." marque les cartes possedees,
 * "ta<carte>" carte ajoutee, "ti" ouvre mon classeur. Le hash suit l'ordre interne du client : on l'envoie vide et "td" fait le reste.
 */
public final class AbrakClasseur {
    private AbrakClasseur() {}

    private static final Path FICHIER = Paths.get("abrak-cartes.txt");
    private static final int PREMIERE = 15000; // carte n -> objet 15000 + n
    /** 6 cartes par caractere, 'a' = aucune. Assez pour 960 cartes (464 normales + 464 brillantes), le client ignore le surplus. */
    private static final String VIDE = new String(new char[160]).replace('\0', 'a');

    private static Map<Integer, Map<Integer, Long>> collections;

    private static synchronized Map<Integer, Map<Integer, Long>> toutes() throws java.io.IOException {
        if (collections != null) return collections;
        Map<Integer, Map<Integer, Long>> m = new TreeMap<>();
        if (Files.exists(FICHIER))
            for (String ligne : Files.readAllLines(FICHIER, StandardCharsets.UTF_8)) {
                String[] s = ligne.trim().split("\\|");
                if (s.length < 2) continue;
                Map<Integer, Long> cartes = new TreeMap<>();
                for (String c : s[1].split(";")) {
                    String[] d = c.split(",");
                    cartes.put(Integer.parseInt(d[0]), Long.parseLong(d[1]));
                }
                m.put(Integer.parseInt(s[0]), cartes);
            }
        return collections = m;
    }

    private static String texte(Map<Integer, Long> cartes) {
        StringBuilder b = new StringBuilder();
        for (Map.Entry<Integer, Long> e : cartes.entrySet()) {
            if (b.length() > 0) b.append(';');
            b.append(e.getKey()).append(',').append(e.getValue());
        }
        return b.toString();
    }

    static synchronized String cartes(int compte) {
        try {
            Map<Integer, Long> c = toutes().get(compte);
            return c == null ? "" : texte(c);
        } catch (Exception e) {
            e.printStackTrace();
            return "";
        }
    }

    /** 1 = rangee, 0 = deja dans le classeur, -1 = erreur (rien n'est change). */
    static synchronized int ranger(int compte, int carte) {
        try {
            Map<Integer, Long> c = toutes().computeIfAbsent(compte, k -> new TreeMap<>());
            if (c.containsKey(carte)) return 0;
            c.put(carte, System.currentTimeMillis());
            try {
                List<String> l = new ArrayList<>();
                for (Map.Entry<Integer, Map<Integer, Long>> e : toutes().entrySet())
                    if (!e.getValue().isEmpty()) l.add(e.getKey() + "|" + texte(e.getValue()));
                Path tmp = Paths.get(FICHIER + ".tmp");
                Files.write(tmp, l, StandardCharsets.UTF_8);
                Files.move(tmp, FICHIER, StandardCopyOption.REPLACE_EXISTING);
            } catch (Exception e) {
                c.remove(carte);
                throw e;
            }
            return 1;
        } catch (Exception e) {
            e.printStackTrace();
            return -1;
        }
    }

    /** Envoie la collection de "qui" a la fenetre de "vers". */
    private static void envoyer(Player vers, Player qui) {
        vers.send("ts" + qui.getId() + "|" + qui.getName() + "|" + VIDE);
        dates(vers, qui);
    }

    private static void dates(Player vers, Player qui) {
        vers.send("td" + qui.getId() + "|" + cartes(qui.getAccID()));
    }

    /** A la connexion : le client doit connaitre la collection avant qu'on y range une carte. */
    public static void connexion(Player p) {
        envoyer(p, p);
    }

    public static void ouvrir(Player p) {
        envoyer(p, p);
        p.send("ti");
    }

    /** Range une carte (objet) dans le classeur de p. Vrai si l'objet doit etre consomme. */
    static boolean utiliserCarte(Player p, int objet) {
        int carte = objet - PREMIERE;
        switch (ranger(p.getAccID(), carte)) {
            case 1:
                p.send("ta" + carte);
                return true;
            case 0:
                p.sendMessage("Cette carte est d\u00e9j\u00e0 dans ton classeur.");
                return false;
            default:
                p.sendMessage("La carte n'a pas pu \u00eatre rang\u00e9e, elle reste dans ton sac.");
                return false;
        }
    }


    // ------------------------------------------------------------------ recycleur de cartes + quete de Lainu Prof

    /** Type d'echange "machine a cartes" (recycleur), propre a ce classeur. */
    public static final byte ECHANGE_CARTES = 27;
    private static final int PAQUET_FAMILLE = 14000;
    /** Chance (en %) qu'une carte recyclee rende un paquet de sa famille : commune, rare, epique. Les uniques sont refusees. */
    private static final int[] CHANCE_RECYCLAGE = {35, 70, 100};
    private static final Path FICHIER_QUETE = Paths.get("abrak-cartes-quete.txt");
    /** Quetes Abrak 1105-1148 "Un jour je serai le meilleur collectionneur" : la n-ieme famille terminee rapporte la n-ieme recompense. */
    private static final long[] XP_QUETE = {6330, 18980, 31640, 60100, 83830, 88570, 107550, 126530, 158160, 189790, 256220, 322640,
            354280, 385910, 449170, 512430, 572530, 602580, 632630, 771810, 910990, 993230, 1075470, 1293730, 1511980, 1768200,
            2024410, 2416640, 2668110, 2808870, 2919580, 3030290, 4074120, 5117950, 6338920, 6949410, 7559890, 9612760,
            11665640, 18456880, 25248130, 0};

    /** Ouvre le recycleur (854) ; la table magique (855) n'existe pas : le client 1.50 n'a pas de cartes brillantes. */
    public static void machine(Player p, int type) {
        if (p == null || (type != 854 && type != 855)) return;
        if (p.getExchangeAction() != null) {
            SocketManager.GAME_SEND_END_DIALOG_PACKET(p.getGameClient());
            p.setExchangeAction(null);
        }
        p.setAway(false);
        p.setExchangeAction(new ExchangeAction<>(ECHANGE_CARTES, 0));
        p.send("to" + type);
    }

    private static boolean enMachine(Player p) {
        return p.getExchangeAction() != null && p.getExchangeAction().getType() == ECHANGE_CARTES;
    }

    /** "tr id;qte|id;qte" : recycle des cartes, rend des paquets de leur famille. */
    private static void recycler(Player p, String arg) {
        if (!enMachine(p)) {
            p.sendMessage("Le recycleur n'est pas ouvert : parle d'abord \u00e0 Lainu Prof.");
            p.send("tr");
            return;
        }
        Map<Integer, Integer> voulu = new LinkedHashMap<>();
        for (String c : arg.split("\\|")) {
            String[] d = c.split(";");
            if (d.length < 2) continue;
            try {
                int id = Integer.parseInt(d[0].trim()), q = Integer.parseInt(d[1].trim());
                if (q > 0) voulu.merge(id, q, Integer::sum);
            } catch (NumberFormatException ignored) {}
        }
        Map<Integer, Integer> paquets = new TreeMap<>();
        for (Map.Entry<Integer, Integer> e : voulu.entrySet()) {
            int id = e.getKey(), q = e.getValue();
            org.starloco.locos.object.ObjectTemplate t = World.world.getObjTemplate(id);
            if (t == null || t.getType() < 119 || t.getType() > 121) {
                if (t != null && t.getType() == 122) p.sendMessage("Les cartes uniques ne peuvent pas \u00eatre recycl\u00e9es.");
                continue;
            }
            int famille = AbrakPaquets.familleDe(id);
            if (famille == 0) continue;
            int total = 0;
            for (GameObject o : new ArrayList<>(p.getItems().values()))
                if (o.getTemplate().getId() == id && o.getPosition() == org.starloco.locos.kernel.Constant.ITEM_POS_NO_EQUIPED) total += o.getQuantity();
            q = Math.min(q, total);
            if (q < 1 || !p.removeItemByTemplateId(id, q, false)) continue;
            org.starloco.locos.kernel.JournalMouvements.objet("RECYCLEUR", "perso:" + p.getId(), "neant", -1, id, q, "cartes recyclees");
            SocketManager.GAME_SEND_Im_PACKET(p, "022;" + q + "~" + id);
            int chance = CHANCE_RECYCLAGE[t.getType() - 119];
            for (int i = 0; i < q; i++)
                if (Formulas.getRandomValue(1, 100) <= chance) paquets.merge(PAQUET_FAMILLE + famille, 1, Integer::sum);
        }
        StringBuilder rep = new StringBuilder();
        for (Map.Entry<Integer, Integer> e : paquets.entrySet()) {
            if (!AbrakPaquets.donnerObjet(p, e.getKey(), e.getValue())) continue;
            if (rep.length() > 0) rep.append('|');
            rep.append(e.getKey()).append(';').append(e.getValue());
        }
        SocketManager.GAME_SEND_Ow_PACKET(p);
        p.send("tr" + rep);
    }


    private static final int NB_CARTES = 464; // la brillante de la carte n est la carte n + 464

    /** "tu <objet de la carte normale>" : 3 exemplaires (2 si la carte est deja au classeur) -> carte brillante rangee au classeur. */
    private static void fusionner(Player p, String arg) {
        if (!enMachine(p)) return;
        int id;
        try { id = Integer.parseInt(arg.trim()); } catch (NumberFormatException e) { return; }
        int carte = id - PREMIERE;
        org.starloco.locos.object.ObjectTemplate t = World.world.getObjTemplate(id);
        if (carte < 1 || carte > NB_CARTES || t == null || t.getType() < 119 || t.getType() > 122) return;
        int brillante = carte + NB_CARTES;
        if (World.world.getObjTemplate(PREMIERE + brillante) == null) {
            p.sendMessage("Cette carte n'a pas de version brillante.");
            return;
        }
        Player maitre = org.starloco.locos.fight.Fight.abrakPiloteur(p);
        if (maitre == null) maitre = p;
        Map<Integer, Long> col;
        try {
            col = toutes().get(maitre.getAccID());
        } catch (Exception e) {
            return;
        }
        if (col != null && col.containsKey(brillante)) {
            p.sendMessage("Tu as d\u00e9j\u00e0 la version brillante de cette carte dans ton classeur.");
            return;
        }
        int besoin = col != null && col.containsKey(carte) ? 2 : 3, total = 0;
        for (GameObject o : new ArrayList<>(p.getItems().values()))
            if (o.getTemplate().getId() == id && o.getPosition() == org.starloco.locos.kernel.Constant.ITEM_POS_NO_EQUIPED) total += o.getQuantity();
        if (total < besoin) {
            p.sendMessage("Il te faut " + besoin + " exemplaires de cette carte (tu en as " + total + ").");
            return;
        }
        if (ranger(maitre.getAccID(), brillante) != 1) {
            p.sendMessage("La carte brillante n'a pas pu \u00eatre rang\u00e9e, rien n'est consomm\u00e9.");
            return;
        }
        if (!p.removeItemByTemplateId(id, besoin, false)) {
            org.starloco.locos.kernel.JournalMouvements.alerte("CARTE_BRILLANTE_SANS_COUT\tperso:" + p.getId() + "\tcarte " + id + " : brillante rangee mais " + besoin + " cartes non retirees");
            p.sendMessage("Les cartes n'ont pas pu \u00eatre retir\u00e9es de ton sac.");
            return;
        }
        org.starloco.locos.kernel.JournalMouvements.objet("RECYCLEUR", "perso:" + p.getId(), "neant", -1, id, besoin, "fusion en carte brillante " + brillante);
        SocketManager.GAME_SEND_Im_PACKET(p, "022;" + besoin + "~" + id);
        SocketManager.GAME_SEND_Ow_PACKET(p);
        p.send("ta" + brillante);
    }

    // ---- quete

    /** Nombre de familles dont toutes les cartes sont dans le classeur du compte. */
    static int famillesCompletes(int compte) {
        Map<Integer, Long> c;
        try {
            c = toutes().get(compte);
        } catch (Exception e) {
            return 0;
        }
        if (c == null) return 0;
        int n = 0;
        for (int f : AbrakPaquets.familles()) {
            List<Integer> cartes = AbrakPaquets.cartesDeFamille(f);
            if (cartes.isEmpty()) continue;
            boolean complete = true;
            for (int o : cartes) if (!c.containsKey(o - PREMIERE)) { complete = false; break; }
            if (complete) n++;
        }
        return n;
    }

    private static synchronized Map<Integer, Integer> payes() throws java.io.IOException {
        Map<Integer, Integer> m = new TreeMap<>();
        if (Files.exists(FICHIER_QUETE))
            for (String l : Files.readAllLines(FICHIER_QUETE, StandardCharsets.UTF_8)) {
                String[] s = l.trim().split("\\|");
                if (s.length == 2) m.put(Integer.parseInt(s[0]), Integer.parseInt(s[1]));
            }
        return m;
    }

    /** Lainu Prof evalue le classeur : une recompense Abrak par famille terminee non encore payee. Renvoie le nombre de recompenses donnees (-1 = erreur). */
    public static synchronized int evaluerQuete(Player p) {
        if (p == null) return -1;
        Player maitre = org.starloco.locos.fight.Fight.abrakPiloteur(p);
        if (maitre == null) maitre = p;
        try {
            int compte = maitre.getAccID();
            int faites = famillesCompletes(compte);
            Map<Integer, Integer> m = payes();
            int deja = m.getOrDefault(compte, 0);
            int paliers = Math.min(faites, XP_QUETE.length);
            if (paliers <= deja) return 0;
            long xp = 0;
            for (int i = deja; i < paliers; i++) xp += XP_QUETE[i];
            m.put(compte, paliers);
            List<String> l = new ArrayList<>();
            for (Map.Entry<Integer, Integer> e : m.entrySet()) l.add(e.getKey() + "|" + e.getValue());
            Files.write(FICHIER_QUETE, l, StandardCharsets.UTF_8);
            if (xp > 0) {
                SocketManager.GAME_SEND_Im_PACKET(maitre, "08;" + xp);
                maitre.addXp(xp);
            }
            return paliers - deja;
        } catch (Exception e) {
            e.printStackTrace();
            return -1;
        }
    }

    /** Nombre de familles terminees et de recompenses deja versees (pour le dialogue). */
    public static String bilan(Player p) {
        Player maitre = org.starloco.locos.fight.Fight.abrakPiloteur(p);
        if (maitre == null) maitre = p;
        int faites = famillesCompletes(maitre.getAccID()), deja = 0;
        try { deja = payes().getOrDefault(maitre.getAccID(), 0); } catch (Exception ignored) {}
        return faites + "|" + deja;
    }

    /** Paquets "t..." du client. */
    public static void paquet(Player p, String packet) {
        if (p == null || packet.length() < 2) return;
        String arg = packet.substring(2);
        switch (packet.charAt(1)) {
            case 's': { // menu d'un joueur : voir sa collection
                Player q = World.world.getPlayerByName(arg);
                if (q == null) return;
                if (q == p) ouvrir(p);
                else envoyer(p, q);
                break;
            }
            case 'r': // recycleur de cartes
                try {
                    recycler(p, arg);
                } catch (Exception e) {
                    e.printStackTrace();
                    p.sendMessage("Le recycleur est en panne : " + e);
                    p.send("tr");
                }
                break;
            case 'c': // fermeture du recycleur
                if (enMachine(p)) p.setExchangeAction(null);
                p.send("tc");
                break;
            case 'u': // table magique : fusion de 3 cartes en une carte brillante
                fusionner(p, arg);
                break;
            case 'd': { // la fenetre demande les dates
                try {
                    Player q = World.world.getPlayer(Integer.parseInt(arg.trim()));
                    if (q != null) dates(p, q);
                } catch (NumberFormatException ignored) {}
                break;
            }
        }
    }
}
