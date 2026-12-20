package org.starloco.locos.command;

import com.sun.net.httpserver.HttpExchange;
import com.sun.net.httpserver.HttpServer;
import org.starloco.locos.client.Player;
import org.starloco.locos.game.world.World;
import org.starloco.locos.job.JobAction;
import org.starloco.locos.object.GameObject;

import java.io.OutputStream;
import java.net.InetSocketAddress;
import java.net.URLDecoder;
import java.nio.charset.StandardCharsets;
import java.util.HashMap;
import java.util.Map;
import java.util.concurrent.Executors;

/**
 * API de la fenetre de forgemagie (web/fm.html) et du mode heros, port 8082.
 * Securite :
 *  - ecoute sur securite.api.ip (127.0.0.1 par defaut ; mettre l'IP Tailscale du serveur pour les amis) ;
 *  - chaque requete porte le jeton de la session de jeu du perso (parametre "jeton" : le ticket de connexion,
 *    connu seulement du client de jeu ; commande .jeton pour les pages web), et vient de la meme IP que ce client ;
 *  - le launcher local (meme PC que le serveur) utilise a la place l'en-tete X-Jeton-Local (fichier abrak-api-jeton.txt) ;
 *  - les actions qui modifient quelque chose sont en POST ; CORS limite a la page servie par la meme machine ;
 *    en-tete Host verifie (DNS rebinding).
 */
public final class AbrakFmHttp {
    private AbrakFmHttp() {}

    public static final int PORT = 8082;
    private static final String FICHIER_JETON_LOCAL = "abrak-api-jeton.txt";

    // securite : compte -> jeton de la session de jeu en cours
    private static final Map<Integer, String> JETONS = new java.util.concurrent.ConcurrentHashMap<>();
    private static volatile String jetonLocal;

    /** Appele a l'acceptation du ticket (GameClient.parseTicket) : le ticket devient le jeton de l'API pour ce compte. */
    public static void nouvelleSession(org.starloco.locos.client.Account a, String jeton) {
        if (a != null && jeton != null && jeton.length() >= 32) JETONS.put(a.getId(), jeton);
    }

    /** .jeton : donne au joueur le lien des pages web (heros.html, fm.html) avec le jeton de sa session. */
    public static boolean commandeJeton(Player p) {
        String j = p == null || p.getAccount() == null ? null : JETONS.get(p.getAccount().getId());
        if (j == null) { p.sendMessage("Pas de jeton pour cette session (reconnecte-toi)."); return true; }
        p.sendMessage("Pages web du mode heros et de la forgemagie : ajoute <b>#jeton=" + j + "</b> a l'adresse, par exemple "
                + "http://127.0.0.1/heros.html?perso=" + p.getName() + "#jeton=" + j + " . Ne le donne a personne (valable jusqu'a ta deconnexion).");
        return true;
    }

    public static void start() {
        try {
            // securite : delais d'attente du serveur HTTP du JDK (desactives par defaut : connexions lentes)
            if (System.getProperty("sun.net.httpserver.maxReqTime") == null) System.setProperty("sun.net.httpserver.maxReqTime", "10");
            if (System.getProperty("sun.net.httpserver.maxRspTime") == null) System.setProperty("sun.net.httpserver.maxRspTime", "10");
            jetonLocal = aleatoire();
            try {
                java.nio.file.Files.write(java.nio.file.Paths.get(FICHIER_JETON_LOCAL), jetonLocal.getBytes(StandardCharsets.US_ASCII));
            } catch (Exception e) {
                System.out.println(FICHIER_JETON_LOCAL + " : " + e);
            }
            String ips = org.starloco.locos.kernel.Config.apiIp == null || org.starloco.locos.kernel.Config.apiIp.isEmpty() ? "127.0.0.1" : org.starloco.locos.kernel.Config.apiIp;
            java.util.concurrent.ExecutorService pool = Executors.newFixedThreadPool(8);
            // une ou plusieurs adresses separees par des virgules (ex : 127.0.0.1,100.64.1.2 pour le launcher local ET les amis Tailscale)
            for (String ip : ips.split(",")) {
                ip = ip.trim();
                if (ip.isEmpty()) continue;
                try {
                    HttpServer s = HttpServer.create(new InetSocketAddress(ip, PORT), 0);
                    s.createContext("/fm", AbrakFmHttp::handle);
                    s.createContext("/heros", AbrakFmHttp::handle);
                    s.setExecutor(pool);
                    s.start();
                    System.out.println("Fenetre de forgemagie : API sur " + ip + ":" + PORT);
                } catch (Exception e) {
                    System.out.println("Fenetre de forgemagie : API non demarree sur " + ip + " (" + e.getMessage() + ")");
                }
            }
        } catch (Exception e) {
            System.out.println("Fenetre de forgemagie : API non demarree (" + e.getMessage() + ")");
        }
    }

    private static String aleatoire() {
        byte[] b = new byte[16];
        new java.security.SecureRandom().nextBytes(b);
        StringBuilder s = new StringBuilder();
        for (byte x : b) s.append(String.format("%02x", x & 0xff));
        return s.toString();
    }

    private static boolean egal(String a, String b) {
        return a != null && b != null && java.security.MessageDigest.isEqual(a.getBytes(StandardCharsets.UTF_8), b.getBytes(StandardCharsets.UTF_8));
    }

    /** Securite (DNS rebinding) : Host doit etre une adresse IP ou localhost. */
    private static boolean hostValide(HttpExchange ex) {
        String h = ex.getRequestHeaders().getFirst("Host");
        if (h == null) return false;
        String nom = hote(h);
        return nom.equalsIgnoreCase("localhost") || nom.toLowerCase().endsWith(".ts.net") || nom.matches("[0-9.]+") || nom.matches("\\[[0-9A-Fa-f:.]+\\]");
    }

    private static String hote(String hostPort) {
        String h = hostPort.trim();
        if (h.startsWith("[")) { int i = h.indexOf(']'); return i > 0 ? h.substring(0, i + 1) : h; }
        int i = h.indexOf(':');
        return i >= 0 ? h.substring(0, i) : h;
    }

    /** Lit les parametres du corps d'un POST (application/x-www-form-urlencoded, 8 Ko au plus). */
    private static void corps(HttpExchange ex, Map<String, String> m) throws java.io.IOException {
        if (!"POST".equalsIgnoreCase(ex.getRequestMethod())) return;
        byte[] b = ex.getRequestBody().readNBytes(8192);
        String q = new String(b, StandardCharsets.UTF_8);
        for (String kv : q.split("&")) {
            int i = kv.indexOf('=');
            if (i <= 0) continue;
            try { m.put(kv.substring(0, i), URLDecoder.decode(kv.substring(i + 1), StandardCharsets.UTF_8)); } catch (Exception ignored) {}
        }
    }

    private static Map<String, String> query(HttpExchange ex) {
        Map<String, String> m = new HashMap<>();
        String q = ex.getRequestURI().getRawQuery();
        if (q == null) return m;
        for (String kv : q.split("&")) {
            int i = kv.indexOf('=');
            if (i <= 0) continue;
            m.put(kv.substring(0, i), URLDecoder.decode(kv.substring(i + 1), StandardCharsets.UTF_8));
        }
        return m;
    }

    private static String js(String s) {
        StringBuilder b = new StringBuilder("\"");
        for (char c : s.toCharArray()) {
            if (c == '"' || c == '\\') b.append('\\').append(c);
            else if (c < 0x20) b.append(String.format("\\u%04x", (int) c));
            else b.append(c);
        }
        return b.append('"').toString();
    }

    private static void send(HttpExchange ex, int code, String body) throws java.io.IOException {
        byte[] b = body.getBytes(StandardCharsets.UTF_8);
        ex.getResponseHeaders().set("Content-Type", "application/json; charset=utf-8");
        // securite : plus de CORS "*" ; seule une page servie par la meme machine (heros.html, fm.html sur le port 80) peut lire la reponse
        String origin = ex.getRequestHeaders().getFirst("Origin");
        String host = ex.getRequestHeaders().getFirst("Host");
        if (origin != null && host != null && (origin.equals("http://" + hote(host)) || origin.equals("http://" + hote(host) + ":80"))) {
            ex.getResponseHeaders().set("Access-Control-Allow-Origin", origin);
            ex.getResponseHeaders().set("Vary", "Origin");
        }
        ex.getResponseHeaders().set("Cache-Control", "no-store");
        ex.sendResponseHeaders(code, b.length);
        try (OutputStream os = ex.getResponseBody()) { os.write(b); }
    }

    private static String ip(String s) {
        if (s == null) return "";
        if (s.startsWith("/")) s = s.substring(1);
        int i = s.lastIndexOf(':');
        if (i > 0 && s.indexOf(':') == i) s = s.substring(0, i);
        return s.equals("0:0:0:0:0:0:0:1") || s.equals("::1") ? "127.0.0.1" : s;
    }

    private static void handle(HttpExchange ex) throws java.io.IOException {
        try {
            if (!hostValide(ex)) { send(ex, 403, "{\"ok\":false,\"msg\":\"Hote refuse.\"}"); return; }
            String methode = ex.getRequestMethod();
            if (!"GET".equalsIgnoreCase(methode) && !"POST".equalsIgnoreCase(methode)) { send(ex, 405, "{\"ok\":false}"); return; }
            Map<String, String> q = query(ex);
            corps(ex, q);
            String path = ex.getRequestURI().getPath();
            String remoteIp = ip(ex.getRemoteAddress().getAddress().getHostAddress());
            // securite : launcher sur le meme PC que le serveur (il lit abrak-api-jeton.txt)
            boolean local = remoteIp.equals("127.0.0.1") && egal(ex.getRequestHeaders().getFirst("X-Jeton-Local"), jetonLocal);
            boolean modifie = path.endsWith("/action") || path.endsWith("/rune") || path.endsWith("/runes");
            if (modifie && !"POST".equalsIgnoreCase(methode)) { send(ex, 405, "{\"ok\":false,\"msg\":\"POST obligatoire.\"}"); return; }
            if (path.endsWith("/compte")) {   // launcher : nombre de persos d'un compte (securite : launcher local seulement)
                if (!local) { send(ex, 403, "{\"ok\":false}"); return; }
                String nom = q.getOrDefault("nom", "");
                int n = -1;
                for (org.starloco.locos.client.Account a : World.world.getAccounts())
                    if (a != null && a.getName() != null && a.getName().equalsIgnoreCase(nom)) { n = a.getPlayers().size(); break; }
                send(ex, 200, "{\"ok\":" + (n >= 0) + ",\"persos\":" + Math.max(n, 0) + "}");
                return;
            }
            Player p = q.containsKey("perso") ? World.world.getPlayerByName(q.get("perso")) : null;
            if (p == null || !p.isOnline()) { send(ex, 200, "{\"ok\":false,\"msg\":\"Personnage introuvable ou deconnecte.\"}"); return; }
            String remote = remoteIp;
            String joueur = ip(p.getAccount().getCurrentIp());
            if (!local && !remote.equals(joueur) && !(remote.equals("127.0.0.1") && joueur.equals(ip(java.net.InetAddress.getLocalHost().getHostAddress())))) {
                send(ex, 200, "{\"ok\":false,\"msg\":\"Ce personnage n'est pas joue depuis ce PC.\"}");
                return;
            }
            // securite : jeton de la session de jeu de ce perso (l'IP seule ne prouve rien face a une page web piegee)
            if (!local && !egal(q.get("jeton"), JETONS.get(p.getAccount().getId()))) {
                send(ex, 200, "{\"ok\":false,\"msg\":\"Jeton absent ou perime : dans le jeu, tape .jeton (pages web) ou reconnecte-toi.\"}");
                return;
            }

            if (path.startsWith("/heros")) {
                if (path.endsWith("/action") && "lier".equals(q.get("a"))) {
                    // launcher local seulement : il connait le mot de passe du compte heros, il peut donc le lier au maitre
                    if (!local) { send(ex, 403, "{\"ok\":false,\"msg\":\"Reserve au launcher.\"}"); return; }
                    Player h = q.get("cible") == null ? null : World.world.getPlayerByName(q.get("cible"));
                    int compteHeros = h != null && h.getAccount() != null ? h.getAccount().getId()
                            : org.starloco.locos.database.DatabaseManager.get(org.starloco.locos.database.data.login.PlayerData.class).abrakCompteDuPerso(q.get("cible"));
                    boolean ok = compteHeros > 0 && (AbrakLiens.ajouter(p.getAccount().getId(), compteHeros) || AbrakLiens.autorise(p.getAccount().getId(), compteHeros));
                    send(ex, 200, "{\"ok\":" + ok + ",\"msg\":\"" + (ok ? "lie" : "perso inconnu") + "\"}");
                    return;
                }
                if (path.endsWith("/action")) {
                    String msg = AbrakHeros.action(p, q.getOrDefault("a", ""), q.get("cible"));
                    send(ex, 200, "{\"ok\":true,\"msg\":" + js(msg) + "}");
                } else send(ex, 200, AbrakHeros.etat(p, AbrakFmHttp::js));
                return;
            }
            if (path.endsWith("/rune")) {
                int id = Integer.parseInt(q.getOrDefault("id", "0"));
                String err = AbrakFm.appliquerRune(p, id);
                send(ex, 200, "{\"ok\":" + (err == null) + ",\"msg\":" + js(err == null ? "" : err) + "}");
                return;
            }
            if (path.endsWith("/runes")) {
                String msg = AbrakFm.deplacerRunes(p, "1".equals(q.get("ranger")));
                send(ex, 200, "{\"ok\":true,\"msg\":" + js(msg) + "}");
                return;
            }

            // etat
            JobAction ja = AbrakFm.atelier(p);
            GameObject o = ja == null ? null : AbrakFm.objetPose(ja);
            StringBuilder b = new StringBuilder("{\"ok\":true,\"atelier\":").append(ja != null);
            if (o != null) {
                b.append(",\"objet\":").append(js(o.getTemplate().getName())).append(",\"guid\":").append(o.getGuid())
                 .append(",\"enCours\":").append(ja.getJobCraft() != null).append(",\"lignes\":[");
                boolean first = true;
                for (int[] l : AbrakFm.lignes(o)) {
                    if (!first) b.append(',');
                    first = false;
                    b.append("{\"nom\":").append(js(AbrakFm.NOMS.getOrDefault(l[0], "Effet " + l[0])))
                     .append(",\"min\":").append(l[1]).append(",\"max\":").append(l[2]).append(",\"actuel\":").append(l[3])
                     .append(",\"runes\":[");
                    int[] r = AbrakFm.RUNES_EFFET.get(l[0]);
                    for (int t = 0; t < 3; t++) {
                        if (t > 0) b.append(',');
                        int id = r == null ? 0 : r[t];
                        b.append("{\"id\":").append(id).append(",\"qte\":").append(id == 0 ? 0 : AbrakFm.quantite(p, id)).append('}');
                    }
                    b.append("]}");
                }
                b.append(']');
            }
            b.append('}');
            send(ex, 200, b.toString());
        } catch (Exception e) {
            e.printStackTrace(); // securite : le detail reste dans le journal du serveur, pas dans la reponse
            send(ex, 200, "{\"ok\":false,\"msg\":\"Erreur interne du serveur.\"}");
        }
    }
}
