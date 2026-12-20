package org.starloco.locos.login;

import org.apache.mina.core.service.IoHandler;
import org.apache.mina.core.session.IdleStatus;
import org.apache.mina.core.session.IoSession;
import org.starloco.locos.kernel.Config;
import org.starloco.locos.kernel.Console;
import org.starloco.locos.tool.packetfilter.PacketFilter;

import java.security.SecureRandom;

public class LoginHandler implements IoHandler {

    private static final SecureRandom random = new SecureRandom(); // securite : cle HC imprevisible
    private static final PacketFilter filter = new PacketFilter().activeSafeMode();

    public static synchronized void sendToAll(String packet) {
        LoginServer login = Config.loginServer;
        if (login == null) return;

        for (LoginClient client : login.getClients().values()) {
            if (client == null) continue;
            IoSession ioSession = client.getIoSession();
            if (ioSession != null && (ioSession.isConnected() || !ioSession.isClosing()))
                client.send(packet);
        }
    }

    @Override
    public void exceptionCaught(IoSession arg0, Throwable arg1) {
        Console.instance.write("session " + arg0.getId() + " exception : " + arg1.getMessage());
    }

    @Override
    public void messageReceived(IoSession arg0, Object arg1) {
        if (arg0.getAttribute("client") instanceof LoginClient) {
            LoginClient client = (LoginClient) arg0.getAttribute("client");
            if(client != null) {
                for(String data : ((String) arg1).split("\n")) {
                    // securite : jamais le paquet du mot de passe (chiffre de facon reversible avec la cle HC) dans les journaux
                    boolean secret = client.getStatus() == LoginClient.Status.WAIT_PASSWORD || client.getStatus() == LoginClient.Status.WAIT_GAMESERVER_JWS;
                    Console.instance.write((client.getAccount() != null ? client.getAccount().getPseudo() : "") + " session " + arg0.getId() + " : recv < " + (secret ? "[masque]" : data));
                    client.parser(data);
                }
            }
        }
    }

    @Override
    public void messageSent(IoSession arg0, Object arg1) {
        String s = arg1.toString();
        // securite : ni la cle de session HC (qui dechiffre le mot de passe), ni la politique Flash, ni le ticket de jeu (AYK)
        if (s.startsWith("HC")) s = "HC[masque]";
        else if (s.startsWith("AYK")) s = "AYK[masque]";
        else if (s.startsWith("<?xml")) s = "[politique Flash]";
        Console.instance.write("session " + arg0.getId() + " : sent > " + s);
    }

    @Override
    public void inputClosed(IoSession ioSession) {
        ioSession.close(true);
    }

    @Override
    public void sessionClosed(IoSession arg0) {
        Console.instance.write("session " + arg0.getId() + " closed");

        if (arg0.getAttribute("client") instanceof LoginClient) {
            LoginClient client = (LoginClient) arg0.getAttribute("client");
            // securite : pas de NPE avant le nom de compte, et pas d'ecriture en base pour une session non authentifiee
            if (client.getAccount() != null && client.getStatus() == LoginClient.Status.SERVER)
                client.getAccount().setState(0);
        }
    }

    @Override
    public void sessionCreated(IoSession arg0) {
        String ipClient = ((java.net.InetSocketAddress) arg0.getRemoteAddress()).getAddress().getHostAddress();
        if (!filter.authorizes(ipClient) || Config.loginServer.trop(arg0, ipClient)) // securite : rythme ET nombre simultane par IP
            arg0.close(true);
        else {

            String ip = ipClient;
            Console.instance.write("session " + arg0.getId() + " created ip :" + ip);
            arg0.setAttribute("client", new LoginClient(arg0, generateKey()));
        }
    }

    @Override
    public void sessionIdle(IoSession arg0, IdleStatus arg1) {
        // securite : une connexion muette est fermee (slowloris) ; le delai est regle dans LoginServer.
        // Un joueur authentifie (choix du serveur) garde 10 minutes.
        Object c = arg0.getAttribute("client");
        if (c instanceof LoginClient && ((LoginClient) c).getStatus() == LoginClient.Status.SERVER
                && System.currentTimeMillis() - arg0.getLastReadTime() < 10 * 60_000L)
            return;
        Console.instance.write("session " + arg0.getId() + " idle : fermee");
        arg0.close(true);
    }

    @Override
    public void sessionOpened(IoSession arg0) {
        Console.instance.write("session " + arg0.getId() + " oppened");
    }

    private String generateKey() {
        String alphabet = "abcdefghijklmnopqrstuvwxyz";
        StringBuilder hashKey = new StringBuilder();

        for (int i = 0; i < 32; i++)
            hashKey.append(alphabet.charAt(random.nextInt(alphabet.length())));
        return hashKey.toString();
    }
}
