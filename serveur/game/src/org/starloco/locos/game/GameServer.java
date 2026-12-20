package org.starloco.locos.game;

import ch.qos.logback.classic.Level;
import org.apache.mina.core.service.IoAcceptor;
import org.apache.mina.core.session.IdleStatus;
import org.apache.mina.filter.codec.ProtocolCodecFilter;
import org.apache.mina.filter.codec.textline.LineDelimiter;
import org.apache.mina.filter.codec.textline.TextLineCodecFactory;
import org.apache.mina.transport.socket.SocketSessionConfig;
import org.apache.mina.transport.socket.nio.NioSocketAcceptor;
import org.slf4j.LoggerFactory;
import org.starloco.locos.client.Account;
import org.starloco.locos.client.Player;
import org.starloco.locos.game.world.World;
import org.starloco.locos.kernel.Config;
import org.starloco.locos.kernel.Main;

import java.io.IOException;
import java.net.InetSocketAddress;
import java.nio.charset.StandardCharsets;
import java.util.ArrayList;
import ch.qos.logback.classic.Logger;
import java.util.stream.Collectors;

public class GameServer {
    public static short MAX_PLAYERS = 10000;

    // securite : tickets de connexion en attente (ticket aleatoire -> compte, IP du client, expiration)
    private final java.util.Map<String, Object[]> waitingClients = new java.util.concurrent.ConcurrentHashMap<>();
    private static final long TICKET_DUREE_MS = 60_000;
    private final IoAcceptor acceptor;

    public GameServer() {
        Config.gameServer = this;
        this.acceptor = new NioSocketAcceptor();
        this.acceptor.getFilterChain().addLast("codec", new ProtocolCodecFilter(new TextLineCodecFactory(StandardCharsets.UTF_8, LineDelimiter.NUL, new LineDelimiter("\n\0"))));
        // securite : evenement d'inactivite toutes les 30 s ; GameHandler.sessionIdle ferme les connexions sans ticket (slowloris)
        this.acceptor.getSessionConfig().setIdleTime(IdleStatus.READER_IDLE, 30);
        // Audit 3 (E2) : désactive l'algorithme de Nagle. Le serveur envoie des rafales de petits paquets texte
        // (GA, GTM, As, Im...) ; avec Nagle + ACK retardé du client, les paquets suivants attendaient 40 à 200 ms.
        ((SocketSessionConfig) this.acceptor.getSessionConfig()).setTcpNoDelay(true);
        this.acceptor.setHandler(new GameHandler());

        ((Logger)LoggerFactory.getLogger("org.apache.mina.filter.codec.ProtocolCodecFilter")).setLevel(Level.OFF);
    }
    public void initialize() {
        if (this.acceptor.isActive())
            return;

        try {
            this.acceptor.bind(new InetSocketAddress(Config.gamePort));
        } catch (IOException e) {
            Main.logger.error("The address '" + Config.gamePort + "' is already in use..");
            this.close();
            try { Thread.sleep(3000); } catch(Exception ignored) {}
            this.initialize();
        } finally {
            Main.logger.info("The game server started on address : " + Config.gamePort);
        }
    }

    public void close() {
        if (!this.acceptor.isActive())
            return;

        this.acceptor.getManagedSessions().values().stream().filter(session -> session.isConnected() || !session.isClosing()).forEach(session -> session.close(true));
        this.acceptor.dispose();
        this.acceptor.unbind();
        Main.logger.error("The game server was stopped.");
    }

    public ArrayList<GameClient> getClients() {
        return acceptor.getManagedSessions().values().stream().filter(session -> session.getAttribute("client") != null).map(session -> (GameClient) session.getAttribute("client")).collect(Collectors.toCollection(ArrayList::new));
    }

    public int getPlayersNumberByIp() {
        ArrayList<String> IPS = new ArrayList<>();
        this.getClients().stream().filter(client -> client != null && client.getAccount() != null).forEach(client -> {
            String IP = client.getAccount().getCurrentIp();
            if (!IP.equalsIgnoreCase("") && !IPS.contains(IP)) IPS.add(IP);
        });
        return IPS.size();
    }

    public static void setState(int state) {
        if (Config.exchangeClient != null && Config.exchangeClient.getConnectFuture() != null && !Config.exchangeClient.getConnectFuture().isCanceled() && Config.exchangeClient.getConnectFuture().isConnected())
            Config.exchangeClient.send("SS" + state);
    }

    /**
     * Securite : consomme le ticket (usage unique). Renvoie le compte si le ticket existe, n'a pas expire
     * et vient de la meme IP que celle vue par le serveur de login ; sinon null.
     */
    public Account takeWaitingAccount(String ticket, String ip) {
        if (ticket == null || ticket.isEmpty()) return null;
        long now = System.currentTimeMillis();
        this.waitingClients.values().removeIf(t -> (Long) t[2] < now);
        Object[] t = this.waitingClients.remove(ticket);
        if (t == null) return null;
        if (Config.ticketIp && !memeIp((String) t[1], ip)) {
            Main.logger.warn("Ticket de connexion presente depuis " + ip + " au lieu de " + t[1] + " : refuse.");
            return null;
        }
        return (Account) t[0];
    }

    private static boolean memeIp(String a, String b) {
        if (a == null || b == null) return false;
        return normaliserIp(a).equals(normaliserIp(b));
    }

    private static String normaliserIp(String ip) {
        if (ip.startsWith("/")) ip = ip.substring(1);
        if (ip.startsWith("::ffff:")) ip = ip.substring(7);
        if (ip.equals("0:0:0:0:0:0:0:1") || ip.equals("::1") || ip.startsWith("127.")) return "127.0.0.1";
        return ip;
    }

    public void addWaitingAccount(Account account, String ticket, String ip) {
        // un seul ticket valable par compte : le dernier
        this.waitingClients.values().removeIf(t -> t[0] == account);
        this.waitingClients.put(ticket, new Object[]{account, ip, System.currentTimeMillis() + TICKET_DUREE_MS});
    }

    public static void a() {}

    /** Securite : nombre de connexions de jeu ouvertes depuis cette IP (en plus du filtre de rythme). */
    public int connexionsDepuis(String ip, org.apache.mina.core.session.IoSession sauf) {
        int n = 0;
        for (org.apache.mina.core.session.IoSession s : this.acceptor.getManagedSessions().values())
            if (s != sauf && s.getRemoteAddress() instanceof InetSocketAddress
                    && ip.equals(((InetSocketAddress) s.getRemoteAddress()).getAddress().getHostAddress())) n++;
        return n;
    }

    public void kickAll(boolean kickGm) {
        for (Player player : new ArrayList<>(World.world.getOnlinePlayers())) {
            if (player != null && player.getGameClient() != null) {
                if (player.getGroup() != null && !player.getGroup().isPlayer() && kickGm)
                    continue;
                player.send("M04");
                try {
                    GameClient client = player.getGameClient();
                    if (client == null) continue;
                    if (client.abrakEstSansFenetre()) { // heros sans fenetre : pas de vraie session reseau
                        client.disconnect();
                        client.kick();
                    } else
                        ((GameHandler) client.getSession().getHandler()).kick(client.getSession());
                } catch (Exception e) { // un perso en erreur ne doit pas empecher de sauver les autres
                    e.printStackTrace();
                }
            }
        }
    }
}
