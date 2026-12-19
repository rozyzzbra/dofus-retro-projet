package org.starloco.locos.fight;

import org.starloco.locos.common.PathFinding;
import org.starloco.locos.common.SocketManager;
import org.starloco.locos.fight.spells.SpellEffect;

import java.util.ArrayList;
import java.util.List;
import java.util.Map;
import java.util.WeakHashMap;

/**
 * Passif "Mer Kantile" de Merkator (boss de l'Aquadome de Merkator, monstre 3534), version du serveur Abrak (wiki public) :
 *  1. dommages subis a distance divises par 2 ; chaque coup a distance lui donne +2 % de dommages finaux pendant 3 de ses tours ;
 *  2. frappe au corps a corps : repousse l'attaquant de 3 cases ; frappe a distance : l'attire de 3 cases (s'il est aligne) ;
 *  3. au debut de son tour (Mer Cenaire) : 150 a 200 dommages Eau a chaque ennemi colle a lui, soigne de 1500 les allies a 2 cases ou moins ;
 *  4. tentative de lui retirer des PM (Mer Veille) : 500 dommages Neutre a l'auteur.
 * Points d'accroche (une ligne "Merkator." chacun, ajoutee par creations\donjons\merkator\java\accroches.py) :
 *  Formulas.calculFinalDommage, Fight.startTurn (apres GAMETURNSTART), Fight apres sort / apres coup d'arme, fin de SpellEffect.applyEffect.
 * Ecrit dans creations\donjons\merkator\java\ (source de verite) ; ne pas modifier la copie du serveur a la main.
 */
public final class Merkator {
    public static final int BOSS = 3534;
    private static final int RECUL = 3, ATTIRE = 3;
    private static final int EAU_MIN = 150, EAU_MAX = 200, SOIN = 1500, SOIN_PO = 2, VEILLE = 500;
    private static final int[] RETRAIT_PM = {77, 127, 169};

    /** par combat : [nombre de tours du boss], fins (en tours du boss) des bonus +2 %, coup a traiter apres l'action */
    private static final Map<Fight, int[]> TOURS = new WeakHashMap<>();
    private static final Map<Fight, List<Integer>> BONUS = new WeakHashMap<>();
    private static final Map<Fight, Object[]> COUP = new WeakHashMap<>();   // {attaquant, Boolean auContact}

    private Merkator() {}

    public static boolean estBoss(Fighter f) {
        return f != null && !f.isDead() && f.getMob() != null && f.getMob().getTemplate() != null
                && f.getMob().getTemplate().getId() == BOSS;
    }

    private static int distance(Fight fight, Fighter a, Fighter b) {
        if (a.getCell() == null || b.getCell() == null) return 99;
        return PathFinding.getDistanceBetween(fight.getMap(), a.getCell().getId(), b.getCell().getId());
    }

    /** Formulas.calculFinalDommage : dommages finaux (sans soin) modifies par le passif */
    public static int dommages(Fight fight, Fighter caster, Fighter target, int dmg, boolean soin) {
        if (soin || dmg <= 0 || fight == null || caster == null || target == null) return dmg;
        if (estBoss(caster) && target.getTeam() != caster.getTeam()) {
            int n = bonusActifs(fight);
            return n == 0 ? dmg : dmg * (100 + 2 * n) / 100;
        }
        if (!estBoss(target) || caster.getTeam() == target.getTeam()) return dmg;
        boolean contact = distance(fight, caster, target) <= 1;
        Fighter courant = fight.getFighterByGameOrder();
        synchronized (TOURS) {
            if (courant != null && courant.getId() == caster.getId()) COUP.put(fight, new Object[]{caster, contact});
            if (!contact) {
                int t = TOURS.computeIfAbsent(fight, k -> new int[1])[0];
                BONUS.computeIfAbsent(fight, k -> new ArrayList<>()).add(t + 3);
            }
        }
        return contact ? dmg : dmg / 2;
    }

    private static int bonusActifs(Fight fight) {
        synchronized (TOURS) {
            List<Integer> l = BONUS.get(fight);
            if (l == null) return 0;
            int t = TOURS.computeIfAbsent(fight, k -> new int[1])[0];
            l.removeIf(fin -> fin <= t);
            return l.size();
        }
    }

    /** Fight, apres un sort ou un coup d'arme : recul (contact) ou attirance (distance) de l'attaquant */
    public static void apresAction(Fight fight) {
        Object[] c;
        synchronized (TOURS) { c = COUP.remove(fight); }
        if (c == null) return;
        Fighter attaquant = (Fighter) c[0], b = boss(fight);
        if (b == null || attaquant.isDead() || attaquant.getCell() == null) return;
        boolean contact = (Boolean) c[1];
        int effet = contact ? 5 : 6, n = contact ? RECUL : ATTIRE;
        appliquer(fight, b, attaquant, effet + ";" + n + ";-1;-1;0;0;0d0+" + n);
    }

    /** Fight.startTurn : debut du tour du boss (Mer Cenaire) */
    public static void debutTour(Fight fight, Fighter courant) {
        if (!estBoss(courant)) return;
        synchronized (TOURS) { TOURS.computeIfAbsent(fight, k -> new int[1])[0]++; }
        SocketManager.GAME_SEND_cMK_PACKET_TO_FIGHT(fight, 7, "", -1, "Merkator", "Mer Cenaire !");
        for (Fighter f : new ArrayList<>(fight.getFighters(3))) {
            if (f.isDead() || f.getCell() == null) continue;
            int d = distance(fight, courant, f);
            if (f.getTeam() != courant.getTeam() && d == 1)
                blesser(fight, courant, f, EAU_MIN + (int) (Math.random() * (EAU_MAX - EAU_MIN + 1)));
            else if (f.getTeam() == courant.getTeam() && f != courant && d <= SOIN_PO) {
                int soin = Math.min(SOIN, f.getPdvMax() - f.getPdv());
                if (soin > 0) {
                    f.setPdv(f.getPdv() + soin);
                    SocketManager.GAME_SEND_GA_PACKET_TO_FIGHT(fight, 7, 108, courant.getId() + "", f.getId() + "," + soin);
                }
            }
        }
    }

    /** fin de SpellEffect.applyEffect : tentative de retrait de PM sur le boss par un ennemi (Mer Veille) */
    public static void apresEffet(Fight fight, Fighter caster, int effet, List<Fighter> cibles) {
        if (fight == null || caster == null || cibles == null || caster.isDead()) return;
        boolean retrait = false;
        for (int e : RETRAIT_PM) if (e == effet) { retrait = true; break; }
        if (!retrait) return;
        for (Fighter c : cibles)
            if (estBoss(c) && c.getTeam() != caster.getTeam()) {
                SocketManager.GAME_SEND_cMK_PACKET_TO_FIGHT(fight, 7, "", -1, "Merkator", "Mer Veille !");
                blesser(fight, c, caster, VEILLE);
                return;
            }
    }

    // ---------------------------------------------------------------- outils
    public static Fighter boss(Fight fight) {
        if (fight == null) return null;
        for (Fighter f : fight.getFighters(3)) if (estBoss(f)) return f;
        return null;
    }

    private static void appliquer(Fight fight, Fighter lanceur, Fighter cible, String args) {
        try {
            int id = Integer.parseInt(args.substring(0, args.indexOf(';')));
            SpellEffect se = new SpellEffect(id, args.substring(args.indexOf(';') + 1), 0, 1);
            ArrayList<Fighter> l = new ArrayList<>();
            l.add(cible);
            se.applyToFight(fight, lanceur, cible.getCell(), l);
        } catch (Exception e) {
            e.printStackTrace();
        }
    }

    /** dommages fixes (sans stats ni resistances), comme dans le wiki d'Abrak */
    private static void blesser(Fight fight, Fighter lanceur, Fighter cible, int dmg) {
        dmg = Math.min(dmg, cible.getPdv());
        if (dmg <= 0) return;
        cible.removePdv(lanceur, dmg);
        SocketManager.GAME_SEND_GA_PACKET_TO_FIGHT(fight, 7, 100, lanceur.getId() + "", cible.getId() + ",-" + dmg);
        if (cible.getPdv() <= 0) {
            fight.onFighterDie(cible, lanceur);
            if (cible.canPlay() && cible.getPlayer() != null) fight.endTurn(false);
            else if (cible.canPlay()) cible.setCanPlay(false);
        }
    }
}
