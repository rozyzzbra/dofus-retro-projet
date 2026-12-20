package org.starloco.locos.command;

import org.starloco.locos.area.map.GameCase;
import org.starloco.locos.area.map.GameMap;
import org.starloco.locos.client.Player;
import org.starloco.locos.common.PathFinding;
import org.starloco.locos.common.SocketManager;
import org.starloco.locos.game.world.World;
import org.starloco.locos.object.GameObject;
import org.starloco.locos.util.TimerWaiter;

import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.Paths;
import java.util.*;
import java.util.concurrent.ConcurrentHashMap;
import java.util.regex.Matcher;
import java.util.regex.Pattern;
import java.util.stream.Stream;

/**
 * Potion d'autopilotage comme Abrak : la potion donne la capacite pendant 2, 7 ou 30 jours ;
 * Maj + clic sur la carte du monde (client, paquet BaP x,y,superzone) -> le perso traverse les cartes tout seul jusqu'a la destination.
 * Trajet = plus court chemin sur les sorties de cartes des scripts (moveEndTeleport des .lua, lus au premier usage).
 * Chaque etape : vraie marche animee jusqu'a la sortie (GameClient.abrakMarcher), la sortie se declenche a l'arrivee (memes conditions qu'a pied). Arret : deplacement a la main, combat, echange, deconnexion.
 * Capacite par perso dans abrak-autopilote.txt (id;fin en ms).
 */
public final class AbrakAutopilote {
    private AbrakAutopilote() {}

    /** objet -> jours (Abrak : 43605 petite 2 j, 19349 7 j, 43604 30 j). */
    private static final Map<Integer, Integer> POTIONS = new HashMap<>();
    static { POTIONS.put(43605, 2); POTIONS.put(19349, 7); POTIONS.put(43604, 30); }
    private static final long PAUSE = 1200; // ms apres arrivee sur une carte (chargement cote client)
    private static final String FICHIER = "abrak-autopilote.txt";

    private static final Map<Integer, Long> FIN = new ConcurrentHashMap<>();
    private static final Map<Integer, Voyage> EN_COURS = new ConcurrentHashMap<>();
    private static Map<Integer, List<int[]>> arcs; // carte -> {case, carte arrivee, case arrivee}

    private static final class Voyage {
        final List<int[]> etapes; // {carte, case de sortie, carte arrivee, case arrivee}
        int i = 0, caseAttendue;
        Voyage(List<int[]> e, int c) { etapes = e; caseAttendue = c; }
    }

    static {
        try {
            Path f = Paths.get(FICHIER);
            if (Files.exists(f)) for (String l : Files.readAllLines(f, StandardCharsets.UTF_8)) {
                String[] s = l.trim().split(";");
                if (s.length == 2) FIN.put(Integer.parseInt(s[0]), Long.parseLong(s[1]));
            }
        } catch (Exception e) { e.printStackTrace(); }
    }

    private static synchronized void sauver() {
        try {
            List<String> l = new ArrayList<>();
            long now = System.currentTimeMillis();
            for (Map.Entry<Integer, Long> e : FIN.entrySet()) if (e.getValue() > now) l.add(e.getKey() + ";" + e.getValue());
            Files.write(Paths.get(FICHIER), l, StandardCharsets.UTF_8);
        } catch (Exception e) { e.printStackTrace(); }
    }

    /**
     * Audit 3 (M5) : construit le graphe des téléportations en arrière-plan au démarrage. Avant, le premier
     * trajet lisait les 9 520 fichiers de cartes sur le thread réseau du joueur (gel de plusieurs secondes).
     */
    public static void prechargerGraphe() {
        Thread t = new Thread(() -> {
            try { arcs(); } catch (Throwable e) { e.printStackTrace(); }
        }, "Autopilote-graphe");
        t.setDaemon(true);
        t.setPriority(Thread.MIN_PRIORITY);
        t.start();
    }

    private static synchronized Map<Integer, List<int[]>> arcs() {
        if (arcs != null) return arcs;
        Map<Integer, List<int[]>> a = new HashMap<>();
        Pattern md = Pattern.compile("MapDef\\(\\s*(\\d+)\\s*,");
        Pattern tp = Pattern.compile("\\[(\\d+)\\]\\s*=\\s*moveEndTeleport\\(\\s*(\\d+)\\s*,\\s*(\\d+)\\s*\\)");
        try (Stream<Path> s = Files.walk(Paths.get("scripts", "data", "maps"))) {
            s.filter(p -> p.toString().endsWith(".lua")).forEach(p -> {
                try {
                    String t = new String(Files.readAllBytes(p), StandardCharsets.ISO_8859_1);
                    Matcher m = md.matcher(t);
                    if (!m.find()) return;
                    int id = Integer.parseInt(m.group(1));
                    Matcher x = tp.matcher(t);
                    while (x.find())
                        a.computeIfAbsent(id, k -> new ArrayList<>()).add(new int[]{Integer.parseInt(x.group(1)), Integer.parseInt(x.group(2)), Integer.parseInt(x.group(3))});
                } catch (Exception ignored) {}
            });
        } catch (Exception e) { e.printStackTrace(); }
        arcs = a;
        return a;
    }

    private static boolean actif(Player p) {
        Long f = FIN.get(p.getId());
        return f != null && f > System.currentTimeMillis();
    }

    private static int superZone(GameMap m) {
        try { return m.getSubArea().getArea().getSuperArea(); } catch (Exception e) { return -1; }
    }

    /** OU : potion d'autopilotage. true = paquet traite. */
    public static boolean utiliser(Player p, String packet) {
        if (p == null) return false;
        GameObject o;
        try { o = p.getItems().get(Integer.parseInt(packet.substring(2).split("\\|")[0])); } catch (Exception e) { return false; }
        if (o == null || o.getTemplate() == null || !POTIONS.containsKey(o.getTemplate().getId())) return false;
        if (p.getFight() != null) { p.sendMessage("Impossible en combat."); return true; }
        long now = System.currentTimeMillis(), base = Math.max(now, FIN.getOrDefault(p.getId(), 0L));
        long fin = base + POTIONS.get(o.getTemplate().getId()) * 86400000L;
        FIN.put(p.getId(), fin);
        sauver();
        p.removeItem(o.getGuid(), 1, true, true);
        p.sendMessage("Autopilotage actif jusqu'au " + new java.text.SimpleDateFormat("dd/MM 'a' HH'h'mm").format(new Date(fin))
                + ". Maj + clic sur la carte du monde (touche M) pour choisir la destination.");
        return true;
    }

    /** BaP x,y,superzone */
    public static void demander(Player p, String data) {
        try { demander0(p, data); } catch (Exception e) { e.printStackTrace(); if (p != null) p.sendMessage("Autopilotage : erreur, trajet annule (" + e + " @ " + (e.getStackTrace().length > 0 ? e.getStackTrace()[0] : "?") + ")."); }
    }

    private static void demander0(Player p, String data) {
        if (p == null || p.getCurMap() == null) return;
        if (!actif(p)) { p.sendMessage("Il te faut une potion d'autopilotage (2, 7 ou 30 jours)."); return; }
        if (p.getFight() != null || p.getExchangeAction() != null || p.isInPrison()) { p.sendMessage("Autopilotage impossible maintenant."); return; }
        int x, y, sz;
        try {
            String[] s = data.split(",");
            x = Integer.parseInt(s[0].trim()); y = Integer.parseInt(s[1].trim());
            sz = s.length > 2 && !s[2].trim().isEmpty() && !s[2].trim().equals("undefined") ? Integer.parseInt(s[2].trim()) : superZone(p.getCurMap());
        } catch (Exception e) { return; }
        int depart = p.getCurMap().getId();
        GameMap ici = p.getCurMap();
        if (ici.getX() == x && ici.getY() == y && superZone(ici) == sz) { p.sendMessage("Tu y es deja."); return; }

        Map<Integer, List<int[]>> a = arcs();
        Map<Integer, int[]> prec = new HashMap<>();
        prec.put(depart, null);
        ArrayDeque<Integer> q = new ArrayDeque<>();
        q.add(depart);
        Integer but = null;
        while (!q.isEmpty() && but == null) {
            int m = q.poll();
            for (int[] e : a.getOrDefault(m, Collections.emptyList())) {
                if (prec.containsKey(e[1])) continue;
                GameMap d;
                boolean ici2;
                try { d = World.world.getMap(e[1]); ici2 = d != null && d.getX() == x && d.getY() == y && superZone(d) == sz; } catch (Exception ex) { continue; } // carte mal chargee
                if (d == null) continue;
                prec.put(e[1], new int[]{m, e[0], e[1], e[2]});
                if (ici2) { but = e[1]; break; }
                q.add(e[1]);
            }
        }
        if (but == null) { p.sendMessage("Aucun chemin connu jusqu'en [" + x + "," + y + "]."); return; }
        LinkedList<int[]> etapes = new LinkedList<>();
        for (int[] s = prec.get(but); s != null; s = prec.get(s[0])) etapes.addFirst(s);

        Voyage v = new Voyage(etapes, p.getCurCell().getId());
        EN_COURS.put(p.getId(), v);
        p.sendMessage("Autopilotage vers [" + x + "," + y + "] : " + etapes.size() + " carte(s). Bouge toi-meme pour l'arreter.");
        TimerWaiter.addNext(() -> etape(p, v), 300);
    }

    /** Deplacement a la main : fin du trajet. */
    public static void arreter(Player p) {
        if (p != null && EN_COURS.remove(p.getId()) != null) p.sendMessage("Autopilotage arrete.");
    }

    private static void fin(Player p, Voyage v, String msg) {
        if (EN_COURS.remove(p.getId(), v) && msg != null) p.sendMessage(msg);
    }

    /** Plus court chemin (largeur d'abord, 4 directions diagonales comme a pied) ; "dir+case" par pas, sans "a"+depart. null si impossible. */
    static String chemin(GameMap map, int depart, int arrivee) {
        if (depart == arrivee || map.getCase(arrivee) == null) return null;
        Map<Integer, Integer> prec = new HashMap<>();
        Map<Integer, Character> dir = new HashMap<>();
        ArrayDeque<Integer> q = new ArrayDeque<>();
        prec.put(depart, -1); q.add(depart);
        while (!q.isEmpty() && !prec.containsKey(arrivee)) {
            int c = q.poll();
            for (char d : new char[]{'b', 'd', 'f', 'h'}) {
                int w = map.getW(), n = c + (d == 'b' ? w : d == 'd' ? w - 1 : d == 'f' ? -w : -w + 1); // voisins diagonaux, cases du bord comprises
                if (prec.containsKey(n)) continue;
                GameCase gc = map.getCase(n);
                if (gc == null || PathFinding.getDistanceBetween(map, c, n) != 1) continue;
                if (n != arrivee && !gc.isWalkable(true, true, -1)) continue;
                prec.put(n, c); dir.put(n, d); q.add(n);
            }
        }
        if (!prec.containsKey(arrivee)) return null;
        LinkedList<String> pas = new LinkedList<>();
        for (int c = arrivee; c != depart; c = prec.get(c))
            pas.addFirst(dir.get(c) + World.world.getCryptManager().cellID_To_Code(c));
        return String.join("", pas);
    }

    private static boolean pret(Player p, Voyage v) {
        if (EN_COURS.get(p.getId()) != v) return false;
        if (!p.isOnline() || p.getCurMap() == null || p.getCurCell() == null) { EN_COURS.remove(p.getId(), v); return false; }
        if (p.getFight() != null || p.getExchangeAction() != null || p.isInPrison()) { fin(p, v, "Autopilotage arrete."); return false; }
        return true;
    }

    /** Une carte : marche animee jusqu'a la case de sortie (le jeu declenche la sortie a l'arrivee), sinon declenchement direct. */
    private static void etape(Player p, Voyage v) {
        if (!pret(p, v)) return;
        int[] e = v.etapes.get(v.i);
        GameMap map = p.getCurMap();
        if (map.getId() != e[0] || p.getCurCell().getId() != v.caseAttendue) { fin(p, v, "Autopilotage arrete."); return; }
        if (map.getCase(e[1]) == null) { fin(p, v, "Autopilotage bloque."); return; }
        String chemin = null;
        try { chemin = chemin(map, p.getCurCell().getId(), e[1]); } catch (Exception ex) { ex.printStackTrace(); }
        if (chemin != null && p.getGameClient() != null && p.getGameClient().abrakMarcher(chemin)) {
            attendre(p, v, map.getId(), System.currentTimeMillis() + 15000);
        } else declencher(p, v, map, e);
    }

    /** Attend le changement de carte apres la marche (verifie toutes les 300 ms, 15 s au plus). */
    private static void attendre(Player p, Voyage v, int carte, long limite) {
        TimerWaiter.addNext(() -> {
            if (!pret(p, v)) return;
            int[] e = v.etapes.get(v.i);
            if (p.getCurMap().getId() != carte) { suivant(p, v, p.getCurMap()); return; }
            if (p.getCurCell().getId() == e[1]) { fin(p, v, "Autopilotage bloque : cette sortie ne s'ouvre pas."); return; }
            if (System.currentTimeMillis() < limite) { attendre(p, v, carte, limite); return; }
            if (p.getCurCell().getId() != v.caseAttendue) { fin(p, v, "Autopilotage arrete."); return; } // marche interrompue
            declencher(p, v, p.getCurMap(), e);
        }, 300);
    }

    private static void declencher(Player p, Voyage v, GameMap map, int[] e) {
        GameCase sortie = map.getCase(e[1]);
        // comme une arrivee a pied sur la case de sortie (GameClient, walkFast) : la sortie se declenche avec ses conditions
        p.getCurCell().removePlayer(p);
        p.setCurCell(sortie);
        sortie.addPlayer(p);
        map.onPlayerArriveOnCell(p, sortie.getId());
        if (p.getCurMap() == null || p.getCurMap().getId() == map.getId()) {
            SocketManager.GAME_SEND_ERASE_ON_MAP_TO_MAP(map, p.getId());
            SocketManager.GAME_SEND_ADD_PLAYER_TO_MAP(map, p);
            fin(p, v, "Autopilotage bloque : cette sortie ne s'ouvre pas.");
            return;
        }
        suivant(p, v, map);
    }

    private static void suivant(Player p, Voyage v, GameMap avant) {
        try { AbrakSansFenetre.suivre(p, avant); } catch (Exception ex) { ex.printStackTrace(); }
        v.caseAttendue = p.getCurCell().getId();
        v.i++;
        if (v.i >= v.etapes.size()) { fin(p, v, "Autopilotage : arrive !"); return; }
        TimerWaiter.addNext(() -> etape(p, v), PAUSE);
    }
}
