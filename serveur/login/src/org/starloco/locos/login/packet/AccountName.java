package org.starloco.locos.login.packet;

import org.starloco.locos.kernel.Config;
import org.starloco.locos.kernel.Main;
import org.starloco.locos.login.LoginClient;
import org.starloco.locos.object.Account;

class AccountName {

    static void verify(LoginClient client, String name) {
        if(name.isEmpty() || name.length() > 50 || !name.matches("[A-Za-z0-9.@-]+")) {
            client.send("AlEf");
            client.kick();
            return;
        }
        // securite : compte connu ou non, on passe toujours a l'etape du mot de passe (meme reponse, meme temps) :
        // le nom d'un compte ne se devine plus. L'ancienne session n'est expulsee qu'apres le bon mot de passe.
        client.setNomTente(name.toLowerCase());
        Account account = Main.database.getAccountData().load(name.toLowerCase());
        if (account != null) {
            client.setAccount(account);
            account.setClient(client);
        }
        client.setStatus(LoginClient.Status.WAIT_PASSWORD);
    }

    private static boolean loadAndSetAccount(LoginClient client, String name) {
        Account account = Main.database.getAccountData().load(name.toLowerCase());

        if(account == null) return false;

        client.setNomTente(name.toLowerCase());
        client.setAccount(account);
        account.setClient(client);
        connecte(client);
        return true;
    }

    /** Securite : appele apres l'authentification (mot de passe ou JWS) : remplace l'eventuelle session de login precedente. */
    static void connecte(LoginClient client) {
        String name = client.getAccount().getName();
        LoginClient ancien = Config.loginServer.clients.put(name, client);
        if (ancien != null && ancien != client)
            ancien.kick();
    }

    static void verifyJWS(LoginClient client,String name, String ip) {
        String currentIP = client.getIoSession().getRemoteAddress().toString().substring(1).split(":")[0];
        if(!ip.equals(currentIP) || !AccountName.loadAndSetAccount(client, name)) {
            client.send("AlEf");
            client.kick();
            return;
        }
        client.setStatus(LoginClient.Status.SERVER);

    }
}
