package org.starloco.locos.command;

import org.starloco.locos.area.map.GameMap;
import org.starloco.locos.entity.npc.Npc;

import java.nio.file.*;
import java.util.*;

/**
 * Abrak : PNJ ajoutes en jeu par ADDNPC, gardes dans abrak-pnj.txt (a cote de game.jar).
 * Une ligne par PNJ : carte;pnj;case;orientation
 */
public final class AbrakPnj {
    private static final Path FICHIER = Paths.get("abrak-pnj.txt");
    private static List<int[]> liste;

    private AbrakPnj() {}

    private static List<int[]> liste() {
        if (liste != null) return liste;
        List<int[]> l = new ArrayList<>();
        if (Files.exists(FICHIER)) {
            try {
                for (String ligne : Files.readAllLines(FICHIER)) {
                    String[] s = ligne.trim().split(";");
                    if (s.length != 4) continue;
                    try {
                        l.add(new int[]{Integer.parseInt(s[0]), Integer.parseInt(s[1]), Integer.parseInt(s[2]), Integer.parseInt(s[3])});
                    } catch (NumberFormatException e) {
                        System.out.println("abrak-pnj.txt, ligne ignoree : " + ligne);
                    }
                }
            } catch (java.io.IOException e) {
                System.out.println("abrak-pnj.txt : " + e);
            }
        }
        return liste = l;
    }

    private static boolean ecrire() {
        List<String> out = new ArrayList<>();
        for (int[] n : liste()) out.add(n[0] + ";" + n[1] + ";" + n[2] + ";" + n[3]);
        try {
            Files.write(FICHIER, out);
            return true;
        } catch (java.io.IOException e) {
            System.out.println("abrak-pnj.txt : " + e);
            return false;
        }
    }

    public static synchronized void poser(GameMap map) {
        for (int[] n : liste())
            if (n[0] == map.getId()) map.addNpc(n[1], n[2], n[3]);
    }

    public static synchronized boolean ajouter(int map, Npc npc) {
        liste().add(new int[]{map, npc.getTemplate().getId(), npc.getCellId(), npc.getOrientation()});
        return ecrire();
    }

    /** false si le PNJ ne venait pas de ce fichier. */
    public static synchronized boolean retirer(int map, Npc npc) {
        boolean ok = liste().removeIf(n -> n[0] == map && n[1] == npc.getTemplate().getId() && n[2] == npc.getCellId());
        return ok && ecrire();
    }
}
