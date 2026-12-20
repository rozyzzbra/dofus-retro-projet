package org.starloco.locos.kernel;

import java.io.BufferedWriter;
import java.io.IOException;
import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.Paths;
import java.nio.file.StandardOpenOption;
import java.time.LocalDateTime;
import java.time.format.DateTimeFormatter;
import java.util.concurrent.ExecutorService;
import java.util.concurrent.Executors;
import java.util.concurrent.TimeUnit;

/**
 * Journal des mouvements d'objets et de kamas (logs/mouvements.log), ecrit sur un thread a part
 * pour ne jamais ralentir le jeu.
 *
 * Une ligne par mouvement, champs separes par des tabulations :
 *   date  type  origine  destination  objetGuid  templateId  quantite  kamas  detail
 *
 * - type        : ECHANGE, BANQUE, COFFRE, COFFRE_HEROS, DROP, HDV, MARCHAND, PNJ, CRAFT, FM, ADMIN, SUPPRESSION, ...
 * - origine / destination : "perso:<id>", "compte:<id>", "banque:<compte>", "coffre:<id>", "coffreHeros:<compte>",
 *   "monde" (apparition : drop, craft, admin), "neant" (destruction), "pnj:<id>", "hdv:<id>".
 * - objetGuid / templateId / quantite : -1 / -1 / 0 pour un mouvement de kamas seul.
 *
 * Les regles d'alerte (logs/alertes.log) sont appliquees par {@link #alerte(String)}.
 */
public final class JournalMouvements {
    private JournalMouvements() {}

    private static final DateTimeFormatter FMT = DateTimeFormatter.ofPattern("yyyy-MM-dd HH:mm:ss.SSS");
    private static final ExecutorService EXEC = Executors.newSingleThreadExecutor(r -> {
        Thread t = new Thread(r, "journal-mouvements");
        t.setDaemon(true);
        return t;
    });
    private static final Path MOUVEMENTS = Paths.get("logs", "mouvements.log");
    private static final Path ALERTES = Paths.get("logs", "alertes.log");

    /** Mouvement d'objet (quantite > 0). kamas = 0 si aucun kamas ne bouge. */
    public static void objet(String type, String origine, String destination, long objetGuid, int templateId, int quantite, String detail) {
        ecrire(MOUVEMENTS, ligne(type, origine, destination, objetGuid, templateId, quantite, 0, detail));
    }

    /** Mouvement de kamas seul. */
    public static void kamas(String type, String origine, String destination, long kamas, String detail) {
        ecrire(MOUVEMENTS, ligne(type, origine, destination, -1, -1, 0, kamas, detail));
    }

    /** Comportement anormal : paquet rejete (quantite negative, objet qui n'est pas au joueur...), incoherence detectee. */
    public static void alerte(String message) {
        ecrire(ALERTES, LocalDateTime.now().format(FMT) + "\t" + message);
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

    private static String ligne(String type, String origine, String destination, long guid, int template, int quantite, long kamas, String detail) {
        return LocalDateTime.now().format(FMT) + "\t" + type + "\t" + origine + "\t" + destination + "\t"
                + guid + "\t" + template + "\t" + quantite + "\t" + kamas + "\t" + (detail == null ? "" : detail.replace('\t', ' ').replace('\n', ' '));
    }

    private static void ecrire(Path fichier, String ligne) {
        try {
            EXEC.execute(() -> {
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
            });
        } catch (java.util.concurrent.RejectedExecutionException ignored) {
            // serveur en cours d'arret
        }
    }
}
