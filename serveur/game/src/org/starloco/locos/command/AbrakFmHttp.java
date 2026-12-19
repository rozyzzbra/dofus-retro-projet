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
 * API de la fenetre de forgemagie (web/fm.html), port 8082.
 * Un personnage n'est pilotable que depuis la meme adresse IP que son client de jeu.
 */
public final class AbrakFmHttp {
    private AbrakFmHttp() {}

    public static final int PORT = 8082;

    public static void start() {
        try {
            HttpServer s = HttpServer.create(new InetSocketAddress("0.0.0.0", PORT), 0);
            s.createContext("/fm", AbrakFmHttp::handle);
            s.createContext("/heros", AbrakFmHttp::handle);
            s.setExecutor(Executors.newFixedThreadPool(2));
            s.start();
            System.out.println("Fenetre de forgemagie : API sur le port " + PORT);
        } catch (Exception e) {
            System.out.println("Fenetre de forgemagie : API non demarree (" + e.getMessage() + ")");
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
        ex.getResponseHeaders().set("Access-Control-Allow-Origin", "*");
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
            Map<String, String> q = query(ex);
            String path = ex.getRequestURI().getPath();
            if (path.endsWith("/compte")) {   // launcher de l'ami : nombre de persos d'un compte
                String nom = q.getOrDefault("nom", "");
                int n = -1;
                for (org.starloco.locos.client.Account a : World.world.getAccounts())
                    if (a != null && a.getName() != null && a.getName().equalsIgnoreCase(nom)) { n = a.getPlayers().size(); break; }
                send(ex, 200, "{\"ok\":" + (n >= 0) + ",\"persos\":" + Math.max(n, 0) + "}");
                return;
            }
            Player p = q.containsKey("perso") ? World.world.getPlayerByName(q.get("perso")) : null;
            if (p == null || !p.isOnline()) { send(ex, 200, "{\"ok\":false,\"msg\":\"Personnage introuvable ou deconnecte.\"}"); return; }
            String remote = ip(ex.getRemoteAddress().getAddress().getHostAddress());
            String joueur = ip(p.getAccount().getCurrentIp());
            if (!remote.equals(joueur) && !(remote.equals("127.0.0.1") && joueur.equals(ip(java.net.InetAddress.getLocalHost().getHostAddress())))) {
                send(ex, 200, "{\"ok\":false,\"msg\":\"Ce personnage n'est pas joue depuis ce PC.\"}");
                return;
            }

            if (path.startsWith("/heros")) {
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
            send(ex, 200, "{\"ok\":false,\"msg\":" + js("Erreur : " + e) + "}");
        }
    }
}
