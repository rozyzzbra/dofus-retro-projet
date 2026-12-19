package org.starloco.locos.command;

import org.starloco.locos.object.ItemHash;

import java.nio.charset.StandardCharsets;
import java.nio.file.Files;
import java.nio.file.Path;
import java.nio.file.Paths;
import java.nio.file.StandardCopyOption;
import java.util.ArrayList;
import java.util.List;
import java.util.Map;
import java.util.concurrent.ConcurrentHashMap;

/**
 * Raccourcis d'objets gardes apres un redemarrage (abrak-raccourcis.txt).
 * Une ligne par raccourci, separee par des tabulations : perso, position, modele, empreinte, effets.
 */
public class AbrakRaccourcis {

    private static final Path FICHIER = Paths.get("abrak-raccourcis.txt");
    private static final Map<Integer, Map<Integer, ItemHash>> PERSOS = new ConcurrentHashMap<>();
    private static boolean charge = false, lisible = true;

    /** Raccourcis du perso (position -> objet). Appeler sauver() apres une modification. */
    public static Map<Integer, ItemHash> de(int perso) {
        charger();
        return PERSOS.computeIfAbsent(perso, k -> new ConcurrentHashMap<>());
    }

    private static synchronized void charger() {
        if (charge) return;
        charge = true;
        if (!Files.exists(FICHIER)) return;
        try {
            for (String l : Files.readAllLines(FICHIER, StandardCharsets.UTF_8)) {
                String[] p = l.split("\t", -1);
                if (p.length != 5) continue;
                try {
                    ItemHash h = new ItemHash(Integer.parseInt(p[2]), p[4], p[3]);
                    PERSOS.computeIfAbsent(Integer.parseInt(p[0]), k -> new ConcurrentHashMap<>()).put(Integer.parseInt(p[1]), h);
                } catch (NumberFormatException ignored) {
                }
            }
        } catch (Exception e) {
            lisible = false; // ne pas ecraser un fichier qu'on n'a pas su lire
            e.printStackTrace();
        }
    }

    public static synchronized void sauver() {
        if (!lisible) return;
        try {
            List<String> lignes = new ArrayList<>();
            for (Map.Entry<Integer, Map<Integer, ItemHash>> perso : PERSOS.entrySet())
                for (Map.Entry<Integer, ItemHash> r : perso.getValue().entrySet()) {
                    ItemHash h = r.getValue();
                    if (h.strStats.indexOf('\t') >= 0 || h.strStats.indexOf('\n') >= 0 || h.strStats.indexOf('\r') >= 0) continue;
                    lignes.add(perso.getKey() + "\t" + r.getKey() + "\t" + h.templateId + "\t" + h.hash + "\t" + h.strStats);
                }
            Path tmp = Paths.get(FICHIER + ".tmp");
            Files.write(tmp, lignes, StandardCharsets.UTF_8);
            Files.move(tmp, FICHIER, StandardCopyOption.REPLACE_EXISTING);
        } catch (Exception e) {
            e.printStackTrace();
        }
    }
}
