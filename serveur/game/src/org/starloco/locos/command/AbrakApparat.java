package org.starloco.locos.command;

import java.util.HashSet;
import java.util.Set;

/**
 * Objets d'apparat du client 1.50 (flag "ce" de la langue items).
 * Liste dans abrak-apparat.txt (un id par ligne), a cote de game.jar.
 * Un apparat se pose sur un equipement du meme type sans mimibiote (fenetre MakeMimibiote du client, paquet AEi1).
 */
public final class AbrakApparat {
    private AbrakApparat() {}

    private static Set<Integer> ids;

    public static synchronized boolean est(int templateId) {
        if (ids == null) {
            Set<Integer> s = new HashSet<>();
            try {
                for (String l : java.nio.file.Files.readAllLines(java.nio.file.Paths.get("abrak-apparat.txt"))) {
                    l = l.trim();
                    if (!l.isEmpty() && !l.startsWith("#")) s.add(Integer.parseInt(l));
                }
            } catch (Exception e) {
                System.out.println("abrak-apparat.txt : " + e);
            }
            ids = s;
        }
        return ids.contains(templateId);
    }

    /** Memes regles que la fenetre du client : meme type, ou deux armes, ou deux capes/sacs. */
    public static boolean typesCompatibles(int a, int b) {
        if (a == b) return true;
        if (org.starloco.locos.kernel.Constant.isTypeWeapon(a) && org.starloco.locos.kernel.Constant.isTypeWeapon(b)) return true;
        return estCape(a) && estCape(b);
    }

    private static boolean estCape(int t) {
        return t == org.starloco.locos.kernel.Constant.ITEM_TYPE_CAPE || t == org.starloco.locos.kernel.Constant.ITEM_TYPE_SAC_DOS;
    }
}
