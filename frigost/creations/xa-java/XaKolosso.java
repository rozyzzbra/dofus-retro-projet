package org.starloco.locos.fight;

import org.starloco.locos.common.PathFinding;
import org.starloco.locos.common.SocketManager;

import java.util.ArrayList;
import java.util.List;
import java.util.Map;
import java.util.WeakHashMap;

/**
 * Professeur Xa (monstre 2872) et Kolosso (monstre 2871), Cavernes du Kolosso, d'apres les guides Dofus 2 (Papycha, iBendouma) :
 *  1. Xa dans le combat : malus de 10 000 soins pour les joueurs (les soins de leurs invocations restent normaux) ;
 *  2. un tour sur deux de Xa (effet global) : chaque coup d'un joueur sur un monstre fait +100 dommages
 *     et soigne d'autant les joueurs a 2 cases ou moins du monstre frappe ;
 *  3. mort de Xa : tous les monstres restants font +500 dommages jusqu'a la fin du combat ;
 *  4. Kolosso invulnerable ; un coup d'une invocation des joueurs le rend blessable pendant un tour complet de combat
 *     (jusqu'au debut de son 2e tour suivant), pour que tous les joueurs en profitent quel que soit l'ordre de jeu.
 * Points d'accroche (une ligne "XaKolosso." chacun) : Formulas.calculFinalDommage, Fight.startTurn (debut de tour), Fight apres sort / apres coup d'arme.
 * Source de verite : creations\donjons\xa\java\XaKolosso.java. Pour tout retirer : enlever les lignes "XaKolosso." de ces fichiers.
 */
public final class XaKolosso {
    public static final int XA = 2872, KOLOSSO = 2871;
    private static final int MALUS_SOINS = 10000, BONUS_COUP = 100, SOIN_PO = 2, BONUS_MORT = 500;

    /** par combat : {equipe des monstres, tours de Xa, effet global actif (0/1), Xa mort annonce (0/1), Kolosso debloque (0, ou 2 puis 1 : debuts de tour du Kolosso restants), Xa present au debut (0/1)} */
    private static final Map<Fight, int[]> ETAT = new WeakHashMap<>();
    private static final Map<Fight, List<int[]>> SOINS = new WeakHashMap<>();   // {case du monstre frappe, montant}

    private XaKolosso() {}

    private static boolean est(Fighter f, int modele) {
        return f != null && !f.isDead() && f.getMob() != null && f.getMob().getTemplate() != null && f.getMob().getTemplate().getId() == modele;
    }

    private static Fighter trouver(Fight fight, int modele) {
        if (fight == null) return null;
        for (Fighter f : fight.getFighters(3)) if (est(f, modele)) return f;
        return null;
    }

    /** etat du combat, cree la premiere fois qu'on y voit Xa ou le Kolosso ; null si ni l'un ni l'autre n'y a jamais ete */
    private static int[] etat(Fight fight) {
        if (fight == null) return null;
        synchronized (ETAT) {
            int[] e = ETAT.get(fight);
            if (e != null) return e;
            Fighter m = trouver(fight, XA);
            if (m == null) m = trouver(fight, KOLOSSO);
            if (m == null) return null;
            e = new int[]{m.getTeam(), 0, 0, 0, 0, trouver(fight, XA) != null ? 1 : 0};
            ETAT.put(fight, e);
            if (trouver(fight, XA) != null)
                SocketManager.GAME_SEND_cMK_PACKET_TO_FIGHT(fight, 7, "", -1, "Professeur Xa", "Malus de 10 000 soins sur vos soins (sauf ceux de vos invocations).");
            return e;
        }
    }

    /** Formulas.calculFinalDommage : soins et dommages finaux modifies */
    public static int dommages(Fight fight, Fighter caster, Fighter target, int val, boolean soin) {
        if (fight == null || caster == null || target == null) return val;
        int[] e = etat(fight);
        if (e == null) return val;
        int monstres = e[0];
        if (soin) {                                                          // 1. malus de soins des joueurs
            if (caster.getTeam() != monstres && !caster.isInvocation() && e[5] == 1) return Math.max(0, val - MALUS_SOINS);
            return val;
        }
        if (val <= 0 && !est(target, KOLOSSO)) return val;
        if (caster.getTeam() != monstres && target.getTeam() == monstres) {
            if (est(target, KOLOSSO)) {                                      // 4. lock du Kolosso
                synchronized (ETAT) {
                    if (caster.isInvocation()) {
                        if (e[4] == 0) SocketManager.GAME_SEND_cMK_PACKET_TO_FIGHT(fight, 7, "", -1, "Kolosso", "Une invocation frappe le Kolosso : il est vulnerable pendant un tour complet !");
                        e[4] = 2;
                    } else if (e[4] == 0) return 0;
                }
            }
            if (val > 0 && e[2] == 1 && trouver(fight, XA) != null) {     // 2. effet global de Xa
                val += BONUS_COUP;
                final int[] s = {target.getCell() != null ? target.getCell().getId() : -1, val};
                synchronized (ETAT) {
                    if (s[0] >= 0) SOINS.computeIfAbsent(fight, k -> new ArrayList<>()).add(s);
                }
            }
            return val;
        }
        if (caster.getTeam() == monstres && target.getTeam() != monstres && e[3] == 1 && val > 0) return val + BONUS_MORT;   // 3. Xa mort
        return val;
    }

    /** SpellEffect (soins 81, 108, 143...) : malus de 10 000 soins des joueurs (pas de leurs invocations) */
    public static int soin(Fight fight, Fighter caster, int val) {
        int[] e = etat(fight);
        if (e == null || caster == null || e[5] != 1 || caster.getTeam() == e[0] || caster.isInvocation()) return val;
        return Math.max(0, val - MALUS_SOINS);
    }

    /** Fight.startTurn : debut de tour */
    public static void debutTour(Fight fight, Fighter courant) {
        int[] e = etat(fight);
        if (e == null || courant == null) return;
        verifierMortXa(fight, e);
        synchronized (ETAT) {
            if (est(courant, XA)) {
                e[1]++;
                e[2] = (e[1] % 2 == 1) ? 1 : 0;
                SocketManager.GAME_SEND_cMK_PACKET_TO_FIGHT(fight, 7, "", -1, "Professeur Xa", e[2] == 1
                        ? "Effet global : chaque coup porte a un monstre le blesse de 100 de plus et soigne vos allies autour de lui !"
                        : "L'effet global du Professeur Xa se dissipe.");
            } else if (est(courant, KOLOSSO) && e[4] > 0) {
                e[4]--;
                if (e[4] == 0) SocketManager.GAME_SEND_cMK_PACKET_TO_FIGHT(fight, 7, "", -1, "Kolosso", "Le Kolosso redevient invulnerable.");
            }
        }
    }

    /** Fight, apres un sort ou un coup d'arme : soins de l'effet global, mort de Xa */
    public static void apresAction(Fight fight) {
        int[] e = etat(fight);
        if (e == null) return;
        List<int[]> l;
        synchronized (ETAT) { l = SOINS.remove(fight); }
        if (l != null)
            for (int[] s : l)
                for (Fighter f : new ArrayList<>(fight.getFighters(3))) {
                    if (f.isDead() || f.getCell() == null || f.getTeam() == e[0]) continue;
                    if (PathFinding.getDistanceBetween(fight.getMap(), s[0], f.getCell().getId()) > SOIN_PO) continue;
                    int soin = Math.min(s[1], f.getPdvMax() - f.getPdv());
                    if (soin <= 0) continue;
                    f.setPdv(f.getPdv() + soin);
                    Fighter xa = trouver(fight, XA);
                    SocketManager.GAME_SEND_GA_PACKET_TO_FIGHT(fight, 7, 108, (xa != null ? xa.getId() : f.getId()) + "", f.getId() + "," + soin);
                }
        verifierMortXa(fight, e);
    }

    private static void verifierMortXa(Fight fight, int[] e) {
        synchronized (ETAT) {
            if (e[3] == 1 || trouver(fight, XA) != null) return;
            boolean xaEtait = false;
            for (Fighter f : fight.getDeadList())
                if (f.getMob() != null && f.getMob().getTemplate() != null && f.getMob().getTemplate().getId() == XA) xaEtait = true;
            if (!xaEtait) return;
            e[3] = 1; e[2] = 0;
            SocketManager.GAME_SEND_cMK_PACKET_TO_FIGHT(fight, 7, "", -1, "Professeur Xa", "Le Professeur Xa est mort : les monstres restants gagnent 500 dommages !");
        }
    }
}
