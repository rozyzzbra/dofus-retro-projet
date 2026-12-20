package org.starloco.locos.login.packet;

import org.starloco.locos.kernel.Config;
import org.starloco.locos.login.LoginClient;
import org.starloco.locos.login.LoginClient.Status;
import org.starloco.locos.kernel.Main;
import org.starloco.locos.object.Account;
import org.starloco.locos.tool.packetfilter.AntiBruteForce;

import java.net.InetAddress;
import java.net.InetSocketAddress;
import java.security.MessageDigest;
import java.security.NoSuchAlgorithmException;
import java.util.Objects;

public class Password {

    static void verify(LoginClient client, String pass) {
        InetAddress inetAddress = ((InetSocketAddress) client.getIoSession().getRemoteAddress()).getAddress();
        String IP = inetAddress.getHostAddress();
        String nom = client.getNomTente();

        // securite : compte ou IP bloques apres trop d'echecs (meme reponse qu'un mauvais mot de passe)
        if (AntiBruteForce.bloque(nom, IP)) {
            client.send("AlEf");
            client.kick();
            return;
        }

        // securite : le mot de passe est TOUJOURS verifie. Avant, une IP "AUTHORIZED" se connectait a n'importe quel compte sans mot de passe ;
        // elle garde seulement l'acces pendant la maintenance.
        Account account = client.getAccount();
        String password;
        try {
            password = decryptPassword(pass, client.getKey());
        } catch (Exception e) {
            password = null;
        }
        boolean ok = verifier(password, account); // calcul fait meme pour un compte inconnu (meme temps de reponse)
        if (!ok) {
            AntiBruteForce.echec(nom, IP);
            client.send("AlEf");
            client.kick();
            return;
        }
        AntiBruteForce.succes(nom, IP);
        if (Config.loginServer.authorizedIp.contains(IP))
            client.setMaintain();

        AccountName.connecte(client);
        client.setStatus(Status.SERVER);
    }

    // ---------- securite : hachage PBKDF2-HMAC-SHA256 sale (JDK), migration depuis l'ancien SHA-512(MD5) ----------
    private static final String PREFIXE = "pbkdf2_sha256";
    private static final int ITERATIONS = 310_000;
    private static final java.security.SecureRandom ALEA = new java.security.SecureRandom();
    private static final String FACTICE = hacher("mot de passe factice pour egaliser le temps de reponse");

    /** Nouveau hachage : pbkdf2_sha256$iterations$sel(base64)$hachage(base64). Meme format que scripts/inscription.py. */
    public static String hacher(String password) {
        byte[] sel = new byte[16];
        ALEA.nextBytes(sel);
        return PREFIXE + "$" + ITERATIONS + "$" + java.util.Base64.getEncoder().encodeToString(sel) + "$"
                + java.util.Base64.getEncoder().encodeToString(pbkdf2(password, sel, ITERATIONS));
    }

    private static byte[] pbkdf2(String password, byte[] sel, int iterations) {
        try {
            javax.crypto.SecretKeyFactory f = javax.crypto.SecretKeyFactory.getInstance("PBKDF2WithHmacSHA256");
            return f.generateSecret(new javax.crypto.spec.PBEKeySpec(password.toCharArray(), sel, iterations, 256)).getEncoded();
        } catch (Exception e) {
            throw new IllegalStateException(e);
        }
    }

    private static boolean verifierHash(String password, String stocke) {
        if (password == null || stocke == null) return false;
        if (stocke.startsWith(PREFIXE + "$")) {
            String[] t = stocke.split("\\$");
            if (t.length != 4) return false;
            try {
                byte[] attendu = java.util.Base64.getDecoder().decode(t[3]);
                byte[] calcule = pbkdf2(password, java.util.Base64.getDecoder().decode(t[2]), Integer.parseInt(t[1]));
                return MessageDigest.isEqual(attendu, calcule);
            } catch (Exception e) {
                return false;
            }
        }
        // ancien format StarLoco : SHA-512(hex(MD5)) sans sel
        String ancien = encrypt(password);
        return ancien != null && MessageDigest.isEqual(ancien.getBytes(), stocke.toLowerCase().getBytes());
    }

    /** Verifie le mot de passe ; un ancien hachage est remplace par un PBKDF2 a la premiere connexion reussie. */
    private static boolean verifier(String password, Account account) {
        if (account == null || account.getPass() == null) {
            verifierHash(password == null ? "" : password, FACTICE);
            return false;
        }
        if (!verifierHash(password, account.getPass())) return false;
        if (!account.getPass().startsWith(PREFIXE + "$")) {
            String nouveau = hacher(password);
            if (Main.database.getAccountData().updatePass(account.getUUID(), nouveau))
                account.setPass(nouveau);
        }
        return true;
    }

    private static String decryptPassword(String pass, String key) {
        if (pass.startsWith("#1"))
            pass = pass.substring(2);
        String chain = "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789-_";

        char PPass, PKey;
        int APass, AKey, ANB, ANB2, somme1, somme2;

        StringBuilder decrypted = new StringBuilder();

        if (pass.length() % 2 != 0 || pass.length() / 2 > key.length()) throw new IllegalArgumentException("mot de passe chiffre invalide");
        for (int i = 0; i < pass.length(); i += 2) {
            PKey = key.charAt(i / 2);
            ANB = chain.indexOf(pass.charAt(i));
            ANB2 = chain.indexOf(pass.charAt(i + 1));

            somme1 = ANB + chain.length();
            somme2 = ANB2 + chain.length();

            APass = somme1 - (int) PKey;
            if (APass < 0)
                APass += 64;
            APass *= 16;

            AKey = somme2 - (int) PKey;
            if (AKey < 0)
                AKey += 64;

            PPass = (char) (APass + AKey);

            decrypted.append(PPass);
        }

        return decrypted.toString();
    }

    private static String cryptPassword(String message, String type) {
        MessageDigest md;
        try {
            md = MessageDigest.getInstance(type);
            md.update(message.getBytes());
            byte[] mb = md.digest();
            StringBuilder out = new StringBuilder();
            for (byte temp : mb) {
                StringBuilder s = new StringBuilder(Integer.toHexString(temp));
                while (s.length() < 2) {
                    s.insert(0, "0");
                }
                s = new StringBuilder(s.substring(s.length() - 2));
                out.append(s);
            }
            return out.toString();
        } catch (NoSuchAlgorithmException e) {
            e.printStackTrace();
        }
        return null;
    }

    public static String encrypt(String password)
    {
        return cryptPassword(Objects.requireNonNull(cryptPassword(password, "MD5")), "SHA-512");
    }

}
