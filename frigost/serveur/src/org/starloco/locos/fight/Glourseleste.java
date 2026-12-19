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
 * Mecaniques du Glourseleste (boss de l'Antichambre des Gloursons, monstre 2864), comme dans Dofus 2/3 :
 *  1. invulnerable pour un ennemi tant que celui-ci ne l'a pas frappe au corps a corps pendant son tour ;
 *  2. le frapper au corps a corps repousse l'attaquant de 4 cases ;
 *  3. dans ce combat, les dommages de poussee contre un obstacle tuent ;
 *  4. lui retirer des PM / de la PO ou le deplacer ressuscite le dernier allie mort (etat "Resuglours").
 * Points d'accroche : Formulas.calculFinalDommagee, Fight.startTurn / tryCastSpell / tryCaC, SpellEffect (poussee, effets).
 * Pour tout retirer : enlever les lignes "Glourseleste." de ces fichiers (copies dans sauvegardes/*.avant-glours).
 */
public final class Glourseleste {
    public static final int BOSS = 2864;
    private static final int RECUL = 4;
    /** effets qui retirent PM/PO ou deplacent la cible */
    private static final int[] DECLENCHEURS = {77, 127, 169, 116, 320, 5, 6, 8, 50};

    /** par combat : id du combattant qui a debloque le boss pendant son tour en cours (0 = personne) */
    private static final Map<Fight, int[]> ETAT = new WeakHashMap<>();
    private static final Map<Fight, Fighter> RECUL_A_FAIRE = new WeakHashMap<>();

    private Glourseleste() {}

    public static boolean estBoss(Fighter f) {
        return f != null && !f.isDead() && f.getMob() != null && f.getMob().getTemplate() != null
                && f.getMob().getTemplate().getId() == BOSS;
    }

    public static Fighter boss(Fight fight) {
        if (fight == null) return null;
        for (Fighter f : fight.getFighters(3)) if (estBoss(f)) return f;
        return null;
    }

    /** debut de chaque tour : le boss redevient invulnerable */
    public static void nouveauTour(Fight fight) {
        synchronized (ETAT) { ETAT.remove(fight); RECUL_A_FAIRE.remove(fight); }
    }

    /**
     * Appele avant le calcul des dommages. Retourne true si le coup doit faire 0.
     * Un coup au corps a corps (distance 1) du combattant dont c'est le tour debloque le boss pour ce tour.
     */
    public static boolean invulnerable(Fight fight, Fighter caster, Fighter target) {
        if (fight == null || caster == null || !estBoss(target) || caster.getTeam() == target.getTeam()) return false;
        Fighter courant = fight.getFighterByGameOrder();
        synchronized (ETAT) {
            int[] e = ETAT.get(fight);
            if (courant != null && caster.getId() == courant.getId() && caster.getCell() != null && target.getCell() != null
                    && PathFinding.getDistanceBetween(fight.getMap(), caster.getCell().getId(), target.getCell().getId()) == 1) {
                if (e == null || e[0] != caster.getId())
                    SocketManager.GAME_SEND_cMK_PACKET_TO_FIGHT(fight, 7, "", -1, "Glourséleste", "Le Glourseleste est vulnerable pour " + nom(caster) + " ce tour-ci.");
                ETAT.put(fight, new int[]{caster.getId()});
                RECUL_A_FAIRE.put(fight, caster);
                return false;
            }
            return e == null || courant == null || e[0] != courant.getId();
        }
    }

    /** apres un sort ou un coup d'arme : recul de 4 cases de celui qui a frappe au corps a corps */
    public static void apresAction(Fight fight) {
        Fighter attaquant;
        synchronized (ETAT) { attaquant = RECUL_A_FAIRE.remove(fight); }
        Fighter b = boss(fight);
        if (attaquant == null || b == null || attaquant.isDead() || attaquant.getCell() == null) return;
        try {
            SpellEffect recul = new SpellEffect(5, RECUL + ";-1;-1;0;0;0d0+" + RECUL, 0, 1);
            ArrayList<Fighter> cibles = new ArrayList<>();
            cibles.add(attaquant);
            recul.applyToFight(fight, b, attaquant.getCell(), cibles);
        } catch (Exception e) {
            e.printStackTrace();
        }
    }

    /** dommages de poussee contre un obstacle : mortels si le Glourseleste est dans le combat */
    public static int dommagesPoussee(Fight fight, Fighter cible, int dommages) {
        if (cible != null && boss(fight) != null) return Math.max(dommages, cible.getPdv());
        return dommages;
    }

    /** apres un effet : si un ennemi a retire PM/PO au boss ou l'a deplace, il ressuscite le dernier allie mort */
    public static void apresEffet(Fight fight, Fighter caster, int effet, List<Fighter> cibles) {
        if (fight == null || caster == null || cibles == null) return;
        boolean declenche = false;
        for (int d : DECLENCHEURS) if (d == effet) { declenche = true; break; }
        if (!declenche) return;
        Fighter b = null;
        for (Fighter c : cibles) if (estBoss(c)) { b = c; break; }
        if (b == null || caster.getTeam() == b.getTeam()) return;
        ressusciter(fight, b);
    }

    private static void ressusciter(Fight fight, Fighter b) {
        Fighter cible = null;
        for (Fighter f : fight.getDeadList())
            if (!f.hasLeft() && f.getTeam() == b.getTeam() && !estBoss(f) && !f.isInvocation()) cible = f;
        if (cible == null) return;
        GameCase cell = caseLibre(fight, b);
        if (cell == null) return;
        Fighter courant = fight.getFighterByGameOrder();

        fight.addFighterInTeam(cible, cible.getTeam());
        cible.setIsDead(false);
        cible.getFightBuff().clear();
        List<Fighter> ordre = fight.getOrderPlaying();
        if (!ordre.contains(cible)) ordre.add(ordre.indexOf(b) + 1, cible);
        if (courant != null && ordre.contains(courant)) fight.setCurPlayer(ordre.indexOf(courant));
        cible.setCell(cell);
        cell.addFighter(cible);
        cible.fullPdv();

        String gm = cible.getGmPacket('+', true).substring(3);
        String gtl = fight.getGTL();
        SocketManager.GAME_SEND_cMK_PACKET_TO_FIGHT(fight, 7, "", -1, "Glourséleste", "Resuglours ! Le Glourseleste ramene un Glourson a la vie.");
        SocketManager.GAME_SEND_GIC_PACKETS_TO_FIGHT(fight, 7);
        SocketManager.GAME_SEND_GA_PACKET_TO_FIGHT(fight, 7, 780, cible.getId() + "", gm);
        SocketManager.GAME_SEND_GTL_PACKET_TO_FIGHT(fight, 7);
        SocketManager.GAME_SEND_GTM_PACKET_TO_FIGHT(fight, 7);
        SocketManager.GAME_SEND_GA_PACKET_TO_FIGHT(fight, 7, 999, cible.getId() + "", gtl);
    }

    private static GameCase caseLibre(Fight fight, Fighter b) {
        for (char dir : new char[]{'b', 'd', 'f', 'h'}) {
            int id = PathFinding.GetCaseIDFromDirection(b.getCell().getId(), dir, fight.getMap(), true);
            GameCase c = fight.getMap().getCase(id);
            if (c != null && c.isWalkable(true) && c.getFirstFighter() == null) return c;
        }
        return null;
    }

    private static String nom(Fighter f) {
        return f.getPlayer() != null ? f.getPlayer().getName() : "ce combattant";
    }
}
