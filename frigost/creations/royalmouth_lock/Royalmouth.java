package org.starloco.locos.fight;

import org.starloco.locos.area.map.GameCase;
import org.starloco.locos.common.PathFinding;
import org.starloco.locos.common.SocketManager;
import org.starloco.locos.fight.spells.SpellEffect;

import java.util.ArrayList;
import java.util.List;
import java.util.Map;
import java.util.WeakHashMap;

/**
 * Lock du Royalmouth (monstre 2854, Serre du Royalmouth), comme dans Dofus 2.0 :
 *  1. Inimouth : des le debut du combat, le Royalmouth est invulnerable (etat 56) ;
 *  2. le pousser SANS dommages de poussee le rend vulnerable du debut du tour de celui qui l'a pousse
 *     jusqu'au debut de son tour suivant ; il gagne alors +4 PM pendant 1 tour ;
 *  3. s'il subit des dommages de poussee (pousse contre un obstacle, ou un combattant pousse contre lui),
 *     il ne perd pas de PV, mais tous ses ennemis alignes avec lui (4 directions, toute la ligne) sont tues,
 *     puis Berserkmouth : +100 dommages pour lui et ses allies pendant 1 tour.
 * Points d'accroche (une ligne "Royalmouth." chacun) : Formulas.calculFinalDommagee, Fight.startTurn,
 * SpellEffect.applyEffect_5 (poussee : deplacement, dommages, combattant percute).
 * Source de verite : creations\donjons\frigost\royalmouth_lock\Royalmouth.java. Pour tout retirer : enlever les lignes "Royalmouth." de ces fichiers.
 */
public final class Royalmouth {
    public static final int BOSS = 2854;
    private static final int INVULNERABLE = 56;
    private static final String NOM = "Royalmouth";

    /** par combat : {lock pose (0/1), id du pousseur qui l'a debloque (0 = bloque)} */
    private static final Map<Fight, int[]> ETAT = new WeakHashMap<>();

    private Royalmouth() {}

    public static boolean estBoss(Fighter f) {
        return f != null && !f.isDead() && f.getMob() != null && f.getMob().getTemplate() != null
                && f.getMob().getTemplate().getId() == BOSS;
    }

    private static Fighter boss(Fight fight) {
        if (fight == null) return null;
        for (Fighter f : fight.getFighters(3)) if (estBoss(f)) return f;
        return null;
    }

    private static int[] etat(Fight fight) {
        synchronized (ETAT) { return ETAT.computeIfAbsent(fight, k -> new int[]{0, 0}); }
    }

    /** debut de chaque tour : pose le lock au premier tour ; relock au debut du tour suivant du pousseur */
    public static void debutTour(Fight fight, Fighter courant) {
        Fighter b = boss(fight);
        if (b == null) return;
        int[] e = etat(fight);
        if (e[0] == 0) {
            e[0] = 1; e[1] = 0;
            afficher(fight, b, true);
            message(fight, "Inimouth ! Le Royalmouth est invulnerable. Poussez-le (sans dommages de poussee) pour le rendre vulnerable un tour.");
            return;
        }
        if (e[1] == 0) return;
        Fighter pousseur = trouverId(fight, e[1]);
        if ((courant != null && courant.getId() == e[1]) || pousseur == null || pousseur.isDead()) {
            e[1] = 0;
            afficher(fight, b, true);
            message(fight, "Le Royalmouth redevient invulnerable.");
        }
    }

    private static Fighter trouverId(Fight fight, int id) {
        for (Fighter f : fight.getFighters(3)) if (f.getId() == id) return f;
        return null;
    }

    /** avant le calcul des dommages : true = le coup fait 0 */
    public static boolean invulnerable(Fight fight, Fighter caster, Fighter target) {
        if (fight == null || caster == null || !estBoss(target) || caster.getTeam() == target.getTeam()) return false;
        int[] e = etat(fight);
        return e[0] == 1 && e[1] == 0;
    }

    /** le boss vient d'etre deplace par une poussee ; sansDegats = aucune collision pendant cette poussee */
    public static void pousse(Fight fight, Fighter caster, Fighter target, boolean sansDegats) {
        if (!sansDegats || caster == null || !estBoss(target) || caster.getTeam() == target.getTeam()) return;
        Fighter courant = fight.getFighterByGameOrder();
        Fighter pousseur = courant != null && courant.getTeam() == caster.getTeam() ? courant : caster;
        if (pousseur.isInvocation() && pousseur.getInvocator() != null) pousseur = pousseur.getInvocator();
        int[] e = etat(fight);
        boolean deja = e[1] != 0;
        e[0] = 1; e[1] = pousseur.getId();
        afficher(fight, target, false);
        if (!deja) message(fight, "Le Royalmouth est vulnerable jusqu'au prochain tour de " + nom(pousseur) + " !");
        appliquer(fight, target, 128, "4;-1;-1;1;0;0d0+4", target);   // +4 PM pendant 1 tour
    }

    /**
     * le boss subit des dommages de poussee : il tue ses ennemis alignes, puis Berserkmouth.
     * Retourne true si le lanceur de la poussee est mort (l'appelant doit alors arreter l'effet).
     */
    public static boolean degatsPoussee(Fight fight, Fighter caster, Fighter b) {
        if (!estBoss(b) || b.getCell() == null) return false;
        List<Fighter> morts = new ArrayList<>();
        for (char dir : new char[]{'b', 'd', 'f', 'h'}) {
            int c = b.getCell().getId();
            for (int i = 0; i < 40; i++) {
                c = PathFinding.GetCaseIDFromDirection(c, dir, fight.getMap(), true);
                if (c < 0) break;
                GameCase gc = fight.getMap().getCase(c);
                if (gc == null) break;
                Fighter f = gc.getFirstFighter();
                if (f != null && !f.isDead() && f.getTeam() != b.getTeam() && !morts.contains(f)) morts.add(f);
            }
        }
        message(fight, "Le Royalmouth subit des dommages de poussee : tous ceux qui sont alignes avec lui sont terrasses !");
        for (Fighter f : morts) {
            if (f.isDead()) continue;
            int pdv = f.getPdv();
            f.removePdv(b, pdv);
            SocketManager.GAME_SEND_GA_PACKET_TO_FIGHT(fight, 7, 100, b.getId() + "", f.getId() + ",-" + pdv);
            fight.onFighterDie(f, b);
        }
        message(fight, "Berserkmouth ! Le Royalmouth et ses allies gagnent 100 dommages pendant 1 tour.");
        for (Fighter a : fight.getFighters(3))
            if (!a.isDead() && a.getTeam() == b.getTeam()) appliquer(fight, b, 112, "100;-1;-1;1;0;0d0+100", a);
        return caster != null && caster.isDead();
    }

    private static void appliquer(Fight fight, Fighter lanceur, int effet, String args, Fighter cible) {
        try {
            SpellEffect se = new SpellEffect(effet, args, 0, 1);
            ArrayList<Fighter> l = new ArrayList<>();
            l.add(cible);
            se.applyToFight(fight, lanceur, cible.getCell(), l);
        } catch (Exception ex) {
            ex.printStackTrace();
        }
    }

    private static void afficher(Fight fight, Fighter b, boolean invulnerable) {
        b.setState(INVULNERABLE, invulnerable ? 9999 : 0);
        SocketManager.GAME_SEND_GA_PACKET_TO_FIGHT(fight, 7, 950, b.getId() + "", b.getId() + "," + INVULNERABLE + "," + (invulnerable ? 1 : 0));
    }

    private static void message(Fight fight, String txt) {
        SocketManager.GAME_SEND_cMK_PACKET_TO_FIGHT(fight, 7, "", -1, NOM, txt);
    }

    private static String nom(Fighter f) {
        return f.getPlayer() != null ? f.getPlayer().getName() : "ce combattant";
    }
}
