package org.starloco.locos.kernel;

import org.starloco.locos.client.Player;

import java.io.BufferedWriter;
import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.Paths;
import java.nio.file.StandardOpenOption;
import java.time.LocalDateTime;
import java.time.format.DateTimeFormatter;
import java.util.ArrayDeque;
import java.util.HashMap;
import java.util.LinkedHashMap;
import java.util.Map;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import java.util.concurrent.TimeUnit;

/**
 * Journal des mouvements d'objets et de kamas (logs/mouvements.log), ecrit sur un thread a part
 * pour ne jamais ralentir le jeu. Les regles d'alerte tournent sur ce meme thread (pas de verrou).
 *
 * Une ligne par mouvement, champs separes par des tabulations :
 *   date  type  origine  destination  objetGuid  templateId  quantite  kamas  detail
 *
 * - type        : ECHANGE, BANQUE, COFFRE, COFFRE_HEROS, DROP, HDV, MARCHAND, PNJ, CRAFT, FM, ADMIN, SUPPRESSION, ...
 * - origine / destination : "perso:<id>", "compte:<id>", "banque:<compte>", "coffre:<id>", "coffreHeros:<compte>",
 *   "monde" (apparition : drop, craft, admin), "neant" (destruction), "pnj:<id>", "hdv:<id>", "marchand:<id>".
 * - objetGuid / templateId / quantite : -1 / -1 / 0 pour un mouvement de kamas seul.
 * - quantite et kamas sont toujours positifs : le sens est donne par origine -> destination.
 * - deplacement partiel d'un stack : journaliser le guid de l'objet qui ARRIVE dans la destination
 *   (le clone, ou le stack qui l'absorbe), pas celui qui reste dans l'origine.
 *
 * Les regles d'alerte (logs/alertes.log) : voir {@link #alerte(String)}, {@link #rejet(Player, String, String)}
 * et la section « Corrections appliquees — debordements et journal » de docs/audits/2-consistance.md.
 */
public final class JournalMouvements {
    private JournalMouvements() {}

    private static final DateTimeFormatter FMT = DateTimeFormatter.ofPattern("yyyy-MM-dd HH:mm:ss.SSS");
    private static final ExecutorService EXEC = Executors.newSingleThreadExecutor(r -> {
        Thread t = new Thread(r, "journal-mouvements");
        t.setDaemon(true);
        return t;
    });
    static {
        // vide la file a l'arret de la JVM (arret normal ou Ctrl+C ; pas Stop-Process -Force)
        Runtime.getRuntime().addShutdownHook(new Thread(JournalMouvements::fermer, "journal-mouvements-arret"));
    }
    private static final Path MOUVEMENTS = Paths.get("logs", "mouvements.log");
    private static final Path ALERTES = Paths.get("logs", "alertes.log");

    // ---------- seuils (reglables par -Djournal.xxx=valeur au lancement) ----------
    /** Kamas recus par un meme perso en une minute au-dela desquels on alerte. */
    private static final long SEUIL_KAMAS_MINUTE = Long.getLong("journal.kamasMinute", 5_000_000L);
    /** Quantite d'objets recue par un meme perso en une minute au-dela de laquelle on alerte. */
    private static final long SEUIL_OBJETS_MINUTE = Long.getLong("journal.objetsMinute", 20_000L);
    /** Nombre de paquets rejetes pour un meme perso, sur 10 minutes, au-dela duquel on alerte. */
    private static final int SEUIL_REJETS_10MIN = Integer.getInteger("journal.rejets10min", 3);
    /** Nombre de guid dont on retient le dernier conteneur connu. */
    private static final int GUIDS_SUIVIS = 200_000;

    // ---------- etat des regles : uniquement lu et ecrit par le thread du journal ----------
    private static final Map<String, long[]> GAINS_MINUTE = new HashMap<>();        // dest -> {minute, kamas, objets, alerteKamas, alerteObjets}
    private static final Map<String, ArrayDeque<Long>> REJETS = new HashMap<>();     // perso -> dates des rejets (10 min)
    private static final Map<Long, String> LIEU = new LinkedHashMap<Long, String>(1024, 0.75f, true) {
        @Override
        protected boolean removeEldestEntry(Map.Entry<Long, String> e) {
            return size() > GUIDS_SUIVIS;
        }
    };

    /** Mouvement d'objet (quantite > 0). kamas = 0 si aucun kamas ne bouge. */
    public static void objet(String type, String origine, String destination, long objetGuid, int templateId, int quantite, String detail) {
        final String date = maintenant();
        soumettre(() -> {
            ecrireMaintenant(MOUVEMENTS, ligne(date, type, origine, destination, objetGuid, templateId, quantite, 0, detail));
            reglesObjet(date, type, origine, destination, objetGuid, templateId, quantite);
        });
    }

    /** Mouvement de kamas seul (kamas > 0). */
    public static void kamas(String type, String origine, String destination, long kamas, String detail) {
        final String date = maintenant();
        soumettre(() -> {
            ecrireMaintenant(MOUVEMENTS, ligne(date, type, origine, destination, -1, -1, 0, kamas, detail));
            reglesKamas(date, type, origine, destination, kamas);
        });
    }

    /** Comportement anormal : paquet rejete (quantite negative, objet qui n'est pas au joueur...), incoherence detectee. */
    public static void alerte(String message) {
        final String date = maintenant();
        soumettre(() -> ecrireMaintenant(ALERTES, date + "\t" + nettoyer(message)));
    }

    /**
     * Paquet client rejete par une validation (quantite <= 0 ou trop grande, objet d'un autre joueur, prix qui deborde...).
     * Ecrit une alerte REJET, et une alerte REJETS_REPETES si le meme perso depasse le seuil sur 10 minutes.
     */
    public static void rejet(Player p, String raison, String paquet) {
        final String date = maintenant();
        final String qui = acteur(p);
        final String ip = ip(p);
        soumettre(() -> {
            ecrireMaintenant(ALERTES, date + "\tREJET\t" + qui + "\tip:" + ip + "\t" + nettoyer(raison) + "\t" + nettoyer(paquet));
            long t = System.currentTimeMillis();
            ArrayDeque<Long> l = REJETS.computeIfAbsent(qui, k -> new ArrayDeque<>());
            while (!l.isEmpty() && t - l.peekFirst() > 600_000L) l.pollFirst();
            l.addLast(t);
            if (l.size() == SEUIL_REJETS_10MIN + 1)   // une seule alerte quand le seuil est franchi
                ecrireMaintenant(ALERTES, date + "\tREJETS_REPETES\t" + qui + "\tip:" + ip + "\t" + l.size() + " paquets rejetes en 10 min");
            if (REJETS.size() > 10_000) REJETS.clear();
        });
    }

    /** "perso:<id>" (ou "perso:?" si p est nul). */
    public static String perso(Player p) {
        return p == null ? "perso:?" : "perso:" + p.getId();
    }

    /** Vide la file avant l'arret du serveur. */
    public static void fermer() {
        EXEC.shutdown();
        try {
            EXEC.awaitTermination(5, TimeUnit.SECONDS);
        } catch (InterruptedException e) {
            Thread.currentThread().interrupt();
        }
    }

    // ---------- regles ----------

    private static void reglesObjet(String date, String type, String origine, String destination, long guid, int template, int quantite) {
        if (quantite <= 0 || quantite > Montants.QUANTITE_MAX)
            ecrireMaintenant(ALERTES, date + "\tVALEUR_IMPOSSIBLE\t" + type + "\t" + origine + " -> " + destination
                    + "\tguid " + guid + " modele " + template + " quantite " + quantite);
        if (guid == 0 || guid < -1)
            ecrireMaintenant(ALERTES, date + "\tGUID_INVALIDE\t" + type + "\t" + origine + " -> " + destination + "\tguid " + guid);

        // meme guid vu dans deux conteneurs : il quitte un conteneur alors qu'on l'a vu arriver dans un autre
        if (guid > 0) {
            String connu = LIEU.get(guid);
            if (connu != null && estConteneur(origine) && estConteneur(connu) && !connu.equals(origine))
                ecrireMaintenant(ALERTES, date + "\tGUID_DEUX_CONTENEURS\t" + type + "\tguid " + guid + " modele " + template
                        + " part de " + origine + " alors qu'il a ete vu arriver dans " + connu + " (a verifier)");
            if ("neant".equals(destination)) LIEU.remove(guid);
            else LIEU.put(guid, destination);
        }

        if (quantite > 0 && estConteneur(destination) && !estConteneur(origine)) {
            long[] g = gains(destination);
            g[2] += quantite;
            if (g[2] > SEUIL_OBJETS_MINUTE && g[4] == 0) {
                g[4] = 1;
                ecrireMaintenant(ALERTES, date + "\tGAIN_OBJETS_ANORMAL\t" + destination + "\t" + g[2] + " objets recus en une minute (dernier : "
                        + type + " depuis " + origine + ", modele " + template + ")");
            }
        }
    }

    private static void reglesKamas(String date, String type, String origine, String destination, long kamas) {
        if (kamas < 0 || kamas > Montants.KAMAS_MAX)
            ecrireMaintenant(ALERTES, date + "\tVALEUR_IMPOSSIBLE\t" + type + "\t" + origine + " -> " + destination + "\tkamas " + kamas);
        if (kamas > 0 && estConteneur(destination) && !estConteneur(origine)) {
            long[] g = gains(destination);
            g[1] += kamas;
            if (g[1] > SEUIL_KAMAS_MINUTE && g[3] == 0) {
                g[3] = 1;
                ecrireMaintenant(ALERTES, date + "\tGAIN_KAMAS_ANORMAL\t" + destination + "\t" + g[1] + " kamas recus en une minute (dernier : "
                        + type + " depuis " + origine + ")");
            }
        }
    }

    /** Compteurs de la minute en cours pour cette destination. */
    private static long[] gains(String destination) {
        long minute = System.currentTimeMillis() / 60_000L;
        long[] g = GAINS_MINUTE.get(destination);
        if (g == null || g[0] != minute) {
            if (GAINS_MINUTE.size() > 10_000) GAINS_MINUTE.clear();
            g = new long[]{minute, 0, 0, 0, 0};
            GAINS_MINUTE.put(destination, g);
        }
        return g;
    }

    /** Conteneur d'un joueur (sac, banque, coffre...), par opposition aux sources et puits (monde, neant, pnj, hdv). */
    private static boolean estConteneur(String lieu) {
        return lieu != null && (lieu.startsWith("perso:") || lieu.startsWith("compte:") || lieu.startsWith("banque:")
                || lieu.startsWith("coffre:") || lieu.startsWith("coffreHeros:") || lieu.startsWith("marchand:"));
    }

    // ---------- ecriture ----------

    private static String acteur(Player p) {
        if (p == null) return "perso:?";
        return "perso:" + p.getId() + "\tcompte:" + p.getAccID();
    }

    private static String ip(Player p) {
        try {
            String ip = p == null || p.getAccount() == null ? null : p.getAccount().getCurrentIp();
            return ip == null ? "?" : ip;
        } catch (Exception e) {
            return "?";
        }
    }

    private static String maintenant() {
        return LocalDateTime.now().format(FMT);
    }

    private static String nettoyer(String s) {
        return s == null ? "" : s.replace('\t', ' ').replace('\n', ' ').replace('\r', ' ');
    }

    private static String ligne(String date, String type, String origine, String destination, long guid, int template, int quantite, long kamas, String detail) {
        return date + "\t" + type + "\t" + origine + "\t" + destination + "\t"
                + guid + "\t" + template + "\t" + quantite + "\t" + kamas + "\t" + nettoyer(detail);
    }

    private static void soumettre(Runnable r) {
        try {
            EXEC.execute(() -> {
                try {
                    r.run();
                } catch (RuntimeException e) {
                    System.out.println("JournalMouvements : " + e);
                }
            });
        } catch (java.util.concurrent.RejectedExecutionException ignored) {
            // serveur en cours d'arret
        }
    }

    /** Appele uniquement depuis le thread du journal. */
    private static void ecrireMaintenant(Path fichier, String ligne) {
        try {
            Files.createDirectories(fichier.getParent());
            try (BufferedWriter w = Files.newBufferedWriter(fichier, StandardCharsets.UTF_8,
                    StandardOpenOption.CREATE, StandardOpenOption.APPEND)) {
                w.write(ligne);
                w.newLine();
            }
        } catch (IOException e) {
            System.out.println("JournalMouvements : " + e);
        }
    }
}
