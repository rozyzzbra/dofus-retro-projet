package org.starloco.locos.kernel;

import java.io.BufferedWriter;
import java.io.File;
import java.io.FileWriter;
import java.io.IOException;
import java.util.ArrayList;
import java.util.Calendar;
import java.util.HashMap;
import java.util.List;
import java.util.Map;
import java.util.concurrent.BlockingQueue;
import java.util.concurrent.LinkedBlockingQueue;
import java.util.concurrent.TimeUnit;

/**
 * Journaux texte (Logs/<nom>/<date>.log).
 *
 * Performances (audit 3, E4) : avant, chaque ligne était écrite puis flush()ée sur le thread appelant
 * (souvent le thread réseau MINA), via une ArrayList non synchronisée partagée par tous les threads, et le
 * fichier n'était jamais changé à minuit. Maintenant write() ne fait que mettre la ligne (déjà horodatée)
 * dans une file bornée ; un thread unique « Logging-writer » écrit les lignes par lots, flush() une fois par
 * lot et change de fichier quand la date change. Format des lignes et des noms de fichiers inchangé.
 * Si la file est pleine (disque bloqué), les lignes en trop sont abandonnées plutôt que de bloquer le jeu.
 */
public class Logging {
    private static final Logging singleton = new Logging();
    public static boolean USE_LOG = true;

    private static final int MAX_QUEUE = 200_000;
    private static final Entry POISON = new Entry(null, null, null);

    private final BlockingQueue<Entry> queue = new LinkedBlockingQueue<>(MAX_QUEUE);
    /** Accédé par le thread d'écriture (et par stop() une fois ce thread arrêté). */
    private final Map<String, Log> logs = new HashMap<>();
    private volatile Thread writer;
    private volatile boolean stopped;

    public static Logging getInstance() {
        return singleton;
    }

    public void initialize() {
        if (!new File("logs").exists()) new File("logs/").mkdir();
        startWriter();
    }

    private synchronized void startWriter() {
        if (writer != null || stopped) return;
        Thread t = new Thread(this::run, "Logging-writer");
        t.setDaemon(true);
        t.start();
        writer = t;
    }

    public void stop() {
        stopped = true;
        Thread t = writer;
        if (t != null) {
            try {
                queue.put(POISON);
                t.join(5000);
            } catch (InterruptedException ignored) {
                Thread.currentThread().interrupt();
            }
        }
        closeAll();
    }

    public void write(String name, String arg0) {
        if (!USE_LOG || stopped || name == null) return;
        if (writer == null) startWriter();
        queue.offer(new Entry(name, prefix(), arg0)); // ligne abandonnée si la file est pleine
    }

    private void run() {
        List<Entry> batch = new ArrayList<>(256);
        try {
            while (true) {
                Entry first = queue.poll(1, TimeUnit.SECONDS);
                if (first == null) continue;
                batch.add(first);
                queue.drainTo(batch, 4096);
                boolean end = false;
                synchronized (this) {
                    for (Entry e : batch) {
                        if (e == POISON) { end = true; continue; }
                        writeNow(e);
                    }
                    flushAll();
                }
                batch.clear();
                if (end) return;
            }
        } catch (InterruptedException ignored) {
            Thread.currentThread().interrupt();
        } catch (Throwable t) {
            t.printStackTrace();
        }
    }

    private void writeNow(Entry e) {
        try {
            String date = currentDate();
            Log log = logs.get(e.name);
            if (log == null || !log.date.equals(date)) {
                if (log != null) log.close();
                log = new Log(e.name, date);
                logs.put(e.name, log);
            }
            log.writeRaw(e.prefix + e.text);
        } catch (IOException ex) {
            ex.printStackTrace();
        }
    }

    private void flushAll() {
        for (Log log : logs.values()) {
            try {
                log.buffer.flush();
            } catch (IOException e) {
                e.printStackTrace();
            }
        }
    }

    private synchronized void closeAll() {
        // Si le thread d'écriture ne s'est pas arrêté à temps, on écrit ici ce qui reste.
        List<Entry> rest = new ArrayList<>();
        queue.drainTo(rest);
        for (Entry e : rest) if (e != POISON) writeNow(e);
        for (Log log : logs.values()) log.close();
        logs.clear();
    }

    private static String currentDate() {
        Calendar c = Calendar.getInstance();
        return c.get(Calendar.YEAR) + "-" + c.get(Calendar.MONTH) + "-" + c.get(Calendar.DAY_OF_MONTH);
    }

    private static String prefix() {
        Calendar c = Calendar.getInstance();
        int hour = c.get(Calendar.HOUR_OF_DAY), min = c.get(Calendar.MINUTE), sec = c.get(Calendar.SECOND);
        return "[" + (hour < 10 ? "0" : "") + hour + " : " + (min < 10 ? "0" : "") + min + " : "
                + (sec < 10 ? "0" : "") + sec + "] : ";
    }

    private static final class Entry {
        final String name, prefix, text;

        Entry(String name, String prefix, String text) {
            this.name = name;
            this.prefix = prefix;
            this.text = text;
        }
    }

    public static class Log {
        private final String name;
        private final String date;
        private final BufferedWriter buffer;

        public Log(String name, String date) throws IOException {
            this.name = name;
            this.date = date;

            if (!new File("Logs/" + this.name).exists())
                new File("Logs/" + this.name).mkdirs();

            this.buffer = new BufferedWriter(new FileWriter("Logs/" + this.name
                    + "/" + date + ".log", true));
            this.write("Starting logger..");
        }

        public void write(String arg0) throws IOException {
            writeRaw(prefix() + arg0);
        }

        void writeRaw(String line) throws IOException {
            this.buffer.write(line);
            this.buffer.newLine();
        }

        void close() {
            try {
                buffer.close();
            } catch (IOException e) {
                e.printStackTrace();
            }
        }

        public String getName() {
            return name;
        }

        public BufferedWriter getBuffer() {
            return buffer;
        }
    }
}
