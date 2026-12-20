package org.starloco.locos.client.other;

import org.starloco.locos.client.Player;
import org.starloco.locos.guild.Guild;
import org.starloco.locos.kernel.Constant;

import java.util.HashMap;
import java.util.Map;
import java.util.TreeMap;
import java.util.Map.Entry;

public class Stats {

    private Map<Integer, Integer> effects = new HashMap<>();

    public Stats(Map<Integer, Integer> stats) {
        this.effects = stats;
    }

    public Stats(boolean addBases, Player player) {
        if (addBases) {
            this.effects.put(Constant.STATS_ADD_PA, player.getLevel() < 100 ? 6 : 7);
            this.effects.put(Constant.STATS_ADD_PM, 3);
            this.effects.put(Constant.STATS_ADD_PROS, player.getClasse() == Constant.CLASS_ENUTROF ? 120 : 100);
            this.effects.put(Constant.STATS_ADD_PODS, 1000);
            this.effects.put(Constant.STATS_SUMMON_COUNT, 1);
            this.effects.put(Constant.STATS_ADD_INIT, 1);
        }
    }

    public Stats(Map<Integer, Integer> stats, boolean addBases, Player player) {
        this.effects = stats;
        if (addBases) {
            this.effects.put(Constant.STATS_ADD_PA, player.getLevel() < 100 ? 6 : 7);
            this.effects.put(Constant.STATS_ADD_PM, 3);
            this.effects.put(Constant.STATS_ADD_PROS, player.getClasse() == Constant.CLASS_ENUTROF ? 120 : 100);
            this.effects.put(Constant.STATS_ADD_PODS, 1000);
            this.effects.put(Constant.STATS_SUMMON_COUNT, 1);
            this.effects.put(Constant.STATS_ADD_INIT, 1);
        }
    }
    
    public Stats(boolean a) { // Parchotage
        this.effects.put(Constant.STATS_ADD_VITA, 0);
        this.effects.put(Constant.STATS_ADD_SAGE, 0);
        this.effects.put(Constant.STATS_ADD_INTE, 0);
        this.effects.put(Constant.STATS_ADD_FORC, 0);
        this.effects.put(Constant.STATS_ADD_CHAN, 0);
        this.effects.put(Constant.STATS_ADD_AGIL, 0);
    }
    public Stats() { // Parchotage
    	this.effects = new TreeMap<>();
    }

    public Stats(Guild guild) { // Stats collector in fight
        if(guild != null) {
            this.effects.put(Constant.STATS_ADD_SAGE, guild.getStats(Constant.STATS_ADD_SAGE));
            this.effects.put(Constant.STATS_ADD_FORC, guild.getLvl());
            this.effects.put(Constant.STATS_ADD_INTE, guild.getLvl());
            this.effects.put(Constant.STATS_ADD_CHAN, guild.getLvl());
            this.effects.put(Constant.STATS_ADD_AGIL, guild.getLvl());
            int floor = (int) Math.floor(guild.getLvl() / 2);
            this.effects.put(Constant.STATS_ADD_RP_NEU, floor);
            this.effects.put(Constant.STATS_ADD_RP_FEU, floor);
            this.effects.put(Constant.STATS_ADD_RP_EAU, floor);
            this.effects.put(Constant.STATS_ADD_RP_AIR, floor);
            this.effects.put(Constant.STATS_ADD_RP_TER, floor);
            this.effects.put(Constant.STATS_ADD_ADODGE, floor);
            this.effects.put(Constant.STATS_ADD_MDODGE, floor);
        }
    }

    public Map<Integer, Integer> getEffects() {
        return this.effects;
    }

    public int get(int id) {
        return this.effects.getOrDefault(id, 0);
    }

    public int addOneStat(int id, int val) {
        if(id == 112) id = Constant.STATS_ADD_DOMA;
        if (this.effects.get(id) == null || this.effects.get(id) == 0) {
            if(val <= 0) return 0;
            this.effects.put(id, val);
        } else {
            int newVal = (this.effects.get(id) + val);
            if(newVal <= 0) {
                this.effects.remove(id);
                return 0;
            } else
                this.effects.put(id, newVal);
        }
        return this.effects.get(id);
    }

    public boolean isSameStats(Stats other) {
        for (Entry<Integer, Integer> entry : this.effects.entrySet()) {
            //Si la stat n'existe pas dans l'autre map
            if (other.getEffects().get(entry.getKey()) == null)
                return false;
            //Si la stat existe mais n'a pas la m�me valeur
            if (other.getEffects().get(entry.getKey()).compareTo(entry.getValue()) != 0)
                return false;
        }
        for (Entry<Integer, Integer> entry : other.getEffects().entrySet()) {
            //Si la stat n'existe pas dans l'autre map
            if (this.effects.get(entry.getKey()) == null)
                return false;
            //Si la stat existe mais n'a pas la m�me valeur
            if (this.effects.get(entry.getKey()).compareTo(entry.getValue()) != 0)
                return false;
        }
        return true;
    }

    public String encodeItemSetStats() {
        StringBuilder str = new StringBuilder();
        if (this.effects.isEmpty())
            return "";
        for (Entry<Integer, Integer> entry : this.effects.entrySet()) {
            if (str.length() > 0)
                str.append(",");
            str.append(Integer.toHexString(entry.getKey())).append("#").append(Integer.toHexString(entry.getValue())).append("#0#0");
        }
        return str.toString();
    }

    public int getEffect(int id) {
        int val = this.effects.get(id) == null ? 0 : this.effects.get(id);

        switch (id) {
            case Constant.STATS_ADD_ADODGE:
                if (this.effects.get(Constant.STATS_REM_AFLEE) != null)
                    val -= getEffect(Constant.STATS_REM_AFLEE);
                if (this.effects.get(Constant.STATS_ADD_SAGE) != null)
                    val += getEffect(Constant.STATS_ADD_SAGE) / 4;
                break;
            case Constant.STATS_ADD_MDODGE:
                if (this.effects.get(Constant.STATS_REM_MFLEE) != null)
                    val -= getEffect(Constant.STATS_REM_MFLEE);
                if (this.effects.get(Constant.STATS_ADD_SAGE) != null)
                    val += getEffect(Constant.STATS_ADD_SAGE) / 4;
                break;
            case Constant.STATS_ADD_INIT:
                if (this.effects.get(Constant.STATS_REM_INIT) != null)
                    val -= this.effects.get(Constant.STATS_REM_INIT);
                break;
            case Constant.STATS_ADD_AGIL:
                if (this.effects.get(Constant.STATS_REM_AGIL) != null)
                    val -= this.effects.get(Constant.STATS_REM_AGIL);
                break;
            case Constant.STATS_ADD_FORC:
                if (this.effects.get(Constant.STATS_REM_FORC) != null)
                    val -= this.effects.get(Constant.STATS_REM_FORC);
                break;
            case Constant.STATS_ADD_CHAN:
                if (this.effects.get(Constant.STATS_REM_CHAN) != null)
                    val -= this.effects.get(Constant.STATS_REM_CHAN);
                break;
            case Constant.STATS_ADD_INTE:
                if (this.effects.get(Constant.STATS_REM_INTE) != null)
                    val -= this.effects.get(Constant.STATS_REM_INTE);
                break;
            case Constant.STATS_ADD_PA:
                if (this.effects.get(Constant.STATS_ADD_PA2) != null)
                    val += this.effects.get(Constant.STATS_ADD_PA2);
                if (this.effects.get(Constant.STATS_REM_PA) != null)
                    val -= this.effects.get(Constant.STATS_REM_PA);
                if (this.effects.get(Constant.STATS_REM_PA2) != null)//Non esquivable
                    val -= this.effects.get(Constant.STATS_REM_PA2);
                break;
            case Constant.STATS_ADD_PM:
                if (this.effects.get(Constant.STATS_ADD_PM2) != null)
                    val += this.effects.get(Constant.STATS_ADD_PM2);
                if (this.effects.get(Constant.STATS_REM_PM) != null)
                    val -= this.effects.get(Constant.STATS_REM_PM);
                if (this.effects.get(Constant.STATS_REM_PM2) != null)//Non esquivable
                    val -= this.effects.get(Constant.STATS_REM_PM2);
                break;
            case Constant.STATS_ADD_PO:
                if (this.effects.get(Constant.STATS_REM_PO) != null)
                    val -= this.effects.get(Constant.STATS_REM_PO);
                break;
            case Constant.STATS_ADD_VITA:
                if (this.effects.get(Constant.STATS_REM_VITA) != null)
                    val -= this.effects.get(Constant.STATS_REM_VITA);
                break;
            case Constant.STATS_ADD_VIE:
                val = Constant.STATS_ADD_VIE;
                break;
            case Constant.STATS_ADD_DOMA:
                if (this.effects.get(Constant.STATS_REM_DOMA) != null)
                    val -= this.effects.get(Constant.STATS_REM_DOMA);
                break;
            case Constant.STATS_ADD_PODS:
                if (this.effects.get(Constant.STATS_REM_PODS) != null)
                    val -= this.effects.get(Constant.STATS_REM_PODS);
                break;
            case Constant.STATS_ADD_PROS:
                if (this.effects.get(Constant.STATS_REM_PROS) != null)
                    val -= this.effects.get(Constant.STATS_REM_PROS);
                break;
            case Constant.STATS_ADD_R_TER:
                if (this.effects.get(Constant.STATS_REM_R_TER) != null)
                    val -= this.effects.get(Constant.STATS_REM_R_TER);
                break;
            case Constant.STATS_ADD_R_EAU:
                if (this.effects.get(Constant.STATS_REM_R_EAU) != null)
                    val -= this.effects.get(Constant.STATS_REM_R_EAU);
                break;
            case Constant.STATS_ADD_R_AIR:
                if (this.effects.get(Constant.STATS_REM_R_AIR) != null)
                    val -= this.effects.get(Constant.STATS_REM_R_AIR);
                break;
            case Constant.STATS_ADD_RES_M:
                if (this.effects.get(172) != null)
                    val -= this.effects.get(172);
                break;
            case Constant.STATS_ADD_R_FEU:
                if (this.effects.get(Constant.STATS_REM_R_FEU) != null)
                    val -= this.effects.get(Constant.STATS_REM_R_FEU);
                break;
            case Constant.STATS_ADD_R_NEU:
                if (this.effects.get(Constant.STATS_REM_R_NEU) != null)
                    val -= this.effects.get(Constant.STATS_REM_R_NEU);
                break;
            case Constant.STATS_ADD_RP_TER:
                if (this.effects.get(Constant.STATS_REM_RP_TER) != null)
                    val -= this.effects.get(Constant.STATS_REM_RP_TER);
                break;
            case Constant.STATS_ADD_RP_EAU:
                if (this.effects.get(Constant.STATS_REM_RP_EAU) != null)
                    val -= this.effects.get(Constant.STATS_REM_RP_EAU);
                break;
            case Constant.STATS_ADD_RP_AIR:
                if (this.effects.get(Constant.STATS_REM_RP_AIR) != null)
                    val -= this.effects.get(Constant.STATS_REM_RP_AIR);
                break;
            case Constant.STATS_ADD_RP_FEU:
                if (this.effects.get(Constant.STATS_REM_RP_FEU) != null)
                    val -= this.effects.get(Constant.STATS_REM_RP_FEU);
                break;
            case Constant.STATS_ADD_RP_NEU:
                if (this.effects.get(Constant.STATS_REM_RP_NEU) != null)
                    val -= this.effects.get(Constant.STATS_REM_RP_NEU);
                break;
            case Constant.STATS_ADD_MAITRISE:
                if (this.effects.get(Constant.STATS_ADD_MAITRISE) != null)
                    val = this.effects.get(Constant.STATS_ADD_MAITRISE);
                break;
        }
        return val;
    }

    /*
     * Audit 3 (E3) : cumulStat / cumulStatFight bouclaient de 0 à MAX_EFFECTS_ID (1 501 tours, 2 à 4 HashMap.get
     * avec boxing chacun) pour additionner deux petites maps. On ne parcourt plus que les clés présentes.
     * Résultat strictement identique à l'ancienne boucle : mêmes clés (seulement 0..MAX_EFFECTS_ID, valeur null
     * = absente), mêmes sommes, et clés insérées dans l'ordre croissant dans un HashMap neuf, donc même ordre
     * d'itération qu'avant (vérifié par un test aléatoire comparant ancien et nouveau calcul).
     */
    public static Stats cumulStat(Stats s1, Stats s2) {
        int[] keys = collectKeys(s1.effects, s2.effects, false);
        HashMap<Integer, Integer> effets = new HashMap<>();
        for (int a : keys) {
            Integer v1 = s1.effects.get(a), v2 = s2.effects.get(a);
            int som = 0;
            if (v1 != null) som += v1;
            if (v2 != null) som += v2;
            effets.put(a, som);
        }
        return new Stats(effets, false, null);
    }

    public static Stats cumulStatFight(Stats s1, Stats s2) {
        int[] keys = collectKeys(s1.effects, s2.effects, true);
        HashMap<Integer, Integer> effets = new HashMap<>();
        for (int a : keys) {
            Integer v1 = s1.effects.get(a), v2 = s2.effects.get(a);
            int som = 0;
            if (v1 != null) som += v1;
            if (v2 != null) som += v2;
            effets.put(a, som);
        }
        return new Stats(effets, false, null);
    }

    /**
     * Clés (triées, sans doublon) comprises entre 0 et MAX_EFFECTS_ID dont la valeur est non nulle
     * (et, si skipZero, différente de 0) dans au moins une des deux maps.
     */
    private static int[] collectKeys(Map<Integer, Integer> m1, Map<Integer, Integer> m2, boolean skipZero) {
        int[] keys;
        int n = 0;
        try {
            keys = new int[m1.size() + m2.size()];
            n = addKeys(m1, keys, n, skipZero);
            n = addKeys(m2, keys, n, skipZero);
        } catch (java.util.ConcurrentModificationException | ArrayIndexOutOfBoundsException e) {
            // Une map modifiée par un autre thread pendant le parcours : on revient au balayage complet
            // de l'ancienne version (qui ne faisait que des get() et ne levait donc jamais d'exception).
            keys = new int[Constant.MAX_EFFECTS_ID + 1];
            n = 0;
            for (int a = 0; a <= Constant.MAX_EFFECTS_ID; a++) {
                Integer v1 = m1.get(a), v2 = m2.get(a);
                boolean p1 = v1 != null && (!skipZero || v1 != 0), p2 = v2 != null && (!skipZero || v2 != 0);
                if (p1 || p2) keys[n++] = a;
            }
        }
        java.util.Arrays.sort(keys, 0, n);
        int u = 0;
        for (int i = 0; i < n; i++)
            if (u == 0 || keys[u - 1] != keys[i])
                keys[u++] = keys[i];
        return u == keys.length ? keys : java.util.Arrays.copyOf(keys, u);
    }

    private static int addKeys(Map<Integer, Integer> m, int[] keys, int n, boolean skipZero) {
        for (Entry<Integer, Integer> e : m.entrySet()) {
            Integer k = e.getKey(), v = e.getValue();
            if (k == null || v == null || k < 0 || k > Constant.MAX_EFFECTS_ID) continue;
            if (skipZero && v == 0) continue;
            keys[n++] = k;
        }
        return n;
    }

    /**
     * Audit 3 (E3) : équivalent exact d'une chaîne « s = cumulStat(s, x1); s = cumulStat(s, x2); ... » partant
     * d'une Stats vide, mais en un seul passage : chaque cumulStat de la chaîne recréait un HashMap complet.
     * Le résultat d'une telle chaîne est l'union des clés 0..MAX_EFFECTS_ID à valeur non nulle des x_i, avec la
     * somme de leurs valeurs, insérées dans l'ordre croissant : c'est ce que produit toStats().
     * Non thread-safe : un accumulateur par calcul.
     */
    public static final class Accumulator {
        private final int[] sums = new int[Constant.MAX_EFFECTS_ID + 1];
        private final boolean[] present = new boolean[Constant.MAX_EFFECTS_ID + 1];
        private int[] keys = new int[64];
        private int count;
        private int[] tmpK = new int[32], tmpV = new int[32];

        public Accumulator add(Stats stats) {
            if (stats == null) throw new NullPointerException(); // comme cumulStat(s, null)
            Map<Integer, Integer> m = stats.effects;
            int n = 0;
            try {
                if (tmpK.length < m.size()) { tmpK = new int[m.size() + 16]; tmpV = new int[m.size() + 16]; }
                for (Entry<Integer, Integer> e : m.entrySet()) {
                    Integer k = e.getKey(), v = e.getValue();
                    if (k == null || v == null || k < 0 || k > Constant.MAX_EFFECTS_ID) continue;
                    tmpK[n] = k; tmpV[n] = v; n++;
                }
            } catch (java.util.ConcurrentModificationException | ArrayIndexOutOfBoundsException ex) {
                // map modifiée par un autre thread : balayage par get(), comme l'ancienne version
                n = 0;
                tmpK = new int[Constant.MAX_EFFECTS_ID + 1]; tmpV = new int[Constant.MAX_EFFECTS_ID + 1];
                for (int a = 0; a <= Constant.MAX_EFFECTS_ID; a++) {
                    Integer v = m.get(a);
                    if (v != null) { tmpK[n] = a; tmpV[n] = v; n++; }
                }
            }
            for (int i = 0; i < n; i++) {
                int k = tmpK[i];
                if (!present[k]) {
                    present[k] = true;
                    if (count == keys.length) keys = java.util.Arrays.copyOf(keys, count * 2);
                    keys[count++] = k;
                }
                sums[k] += tmpV[i];
            }
            return this;
        }

        public Stats toStats() {
            java.util.Arrays.sort(keys, 0, count);
            HashMap<Integer, Integer> effets = new HashMap<>();
            for (int i = 0; i < count; i++)
                effets.put(keys[i], sums[keys[i]]);
            return new Stats(effets, false, null);
        }
    }
}
