package org.starloco.locos.command;

import org.starloco.locos.entity.monster.Monster;
import org.starloco.locos.entity.monster.MonsterGrade;
import org.starloco.locos.fight.Fighter;
import org.starloco.locos.game.world.World;

import java.util.HashMap;
import java.util.List;
import java.util.Map;

/**
 * Archimonstres comme Abrak : quand un groupe aleatoire de monstres apparait sur une carte (MonsterGroup), un monstre normal
 * est remplace par son archimonstre si celui-ci est disponible. Un seul exemplaire de chaque archimonstre a la fois.
 * Tue par des joueurs : il revient apres 1h30 (niveau 1) a 9h (niveau 200), comme sur Abrak.
 * Liens monstre -> archimonstre : champ "t" des monstres du client Abrak (285 paires presentes dans la base).
 * Genere par C:\\DofusLocal\\creations\\systemes\\abrak-contenu\\archis.py (ne pas modifier a la main).
 * Etat garde en memoire : au demarrage du serveur, tous les archimonstres sont disponibles.
 */
public final class AbrakArchi {
    private AbrakArchi() {}

    private static final int[] PAIRES = {
            31, 2574, 34, 2332, 46, 2331, 47, 2309, 48, 2358, 52, 2310, 53, 2418, 54, 2319,
            55, 2487, 56, 2371, 57, 2376, 59, 2323, 61, 2336, 62, 2430, 63, 2327, 64, 2304,
            65, 2403, 68, 2402, 72, 2294, 74, 2417, 75, 2367, 76, 2377, 78, 2352, 79, 2348,
            82, 2451, 87, 2450, 88, 2372, 89, 2449, 90, 2369, 91, 2445, 93, 2448, 94, 2446,
            95, 2447, 96, 2293, 97, 2308, 98, 2355, 99, 2498, 101, 2317, 102, 2337, 103, 2349,
            104, 2353, 106, 2436, 108, 2276, 110, 2321, 111, 2357, 112, 2549, 118, 2335, 119, 2328,
            123, 2325, 124, 2532, 126, 2354, 127, 2302, 134, 2315, 148, 2324, 149, 2316, 150, 2542,
            153, 2318, 154, 2522, 155, 2314, 159, 2333, 170, 2368, 171, 2379, 178, 2494, 179, 2305,
            194, 2282, 198, 2281, 200, 2465, 207, 2431, 208, 2292, 209, 2573, 211, 2502, 212, 2506,
            213, 2507, 214, 2505, 215, 2301, 216, 2495, 217, 2484, 218, 2541, 220, 2297, 221, 2295,
            222, 2296, 223, 2298, 228, 2408, 229, 2538, 231, 2419, 233, 2300, 236, 2347, 240, 2283,
            241, 2280, 249, 2543, 253, 2388, 254, 2389, 255, 2393, 256, 2299, 259, 2311, 273, 2404,
            274, 2406, 275, 2405, 276, 2407, 277, 2396, 278, 2399, 279, 2400, 280, 2401, 281, 2437,
            287, 2503, 288, 2286, 290, 2322, 291, 2320, 292, 2422, 293, 2438, 297, 2279, 298, 2285,
            299, 2378, 300, 2520, 301, 2589, 343, 2420, 344, 2397, 371, 2359, 378, 2467, 379, 2468,
            380, 2563, 384, 2384, 385, 2391, 386, 2433, 387, 2493, 388, 2508, 389, 2525, 390, 2539,
            391, 2540, 392, 2585, 393, 2289, 396, 2421, 397, 2440, 442, 2273, 449, 2275, 465, 2350,
            466, 2313, 467, 2277, 473, 2356, 474, 2312, 475, 2334, 483, 2326, 489, 2344, 490, 2345,
            491, 2341, 492, 2343, 493, 2342, 495, 2616, 496, 2524, 498, 2486, 515, 2413, 517, 2592,
            518, 2415, 519, 2414, 520, 2392, 522, 2434, 523, 2329, 524, 2548, 525, 2412, 527, 2303,
            528, 2278, 529, 2526, 530, 2511, 531, 2510, 532, 2512, 534, 2591, 535, 2527, 537, 2597,
            546, 2398, 547, 2590, 548, 2411, 549, 2598, 566, 2593, 583, 2469, 584, 2564, 585, 2374,
            586, 2370, 587, 2483, 588, 2477, 589, 2471, 590, 2472, 594, 2473, 595, 2474, 596, 2475,
            597, 2470, 598, 2476, 603, 2432, 650, 2385, 651, 2386, 652, 2427, 653, 2426, 654, 2424,
            655, 2425, 668, 2568, 744, 2519, 745, 2307, 746, 2306, 747, 2442, 748, 2517, 749, 2497,
            751, 2509, 752, 2513, 753, 2516, 754, 2518, 755, 2528, 756, 2514, 758, 2531, 759, 2429,
            760, 2534, 761, 2482, 763, 2462, 783, 2567, 784, 2270, 785, 2515, 786, 2271, 829, 2287,
            830, 2615, 834, 2533, 835, 2529, 836, 2521, 848, 2457, 853, 2464, 855, 2461, 858, 2458,
            862, 2452, 876, 2416, 878, 2454, 879, 2456, 884, 2459, 885, 2453, 886, 2455, 905, 2460,
            920, 2340, 921, 2338, 922, 2346, 923, 2272, 924, 2339, 926, 2351, 932, 2466, 1019, 2547,
            1020, 2382, 1022, 2555, 1025, 2561, 1026, 2556, 1029, 2565, 1041, 2546, 1043, 2383, 1044, 2570,
            1046, 2577, 1047, 2381, 1048, 2588, 1049, 2545, 1052, 2578, 1053, 2566, 1054, 2569, 1055, 2562,
            1056, 2587, 1057, 2614, 1058, 2361, 1059, 2363, 1060, 2557, 1061, 2558, 1062, 2560, 1063, 2559,
            1064, 2581, 1065, 2582, 1066, 2584, 1067, 2583, 1068, 2580, 1069, 2571, 1070, 2572, 1073, 2550,
            1074, 2579, 1075, 2360, 1076, 2554, 1077, 2544, 1096, 2575, 1153, 2601, 1154, 2553, 1155, 2552,
            1156, 2600, 1157, 2373, 1158, 2551, 261, 2439, 263, 2428
    };
    private static final long SECURITE = 24L * 3600 * 1000;    // apparu mais jamais combattu (groupe disparu) : de nouveau possible apres 24 h
    private static final Map<Integer, Integer> ARCHI = new HashMap<>();
    private static final Map<Integer, Long> PROCHAIN = new HashMap<>();
    static {
        for (int i = 0; i < PAIRES.length; i += 2) ARCHI.put(PAIRES[i], PAIRES[i + 1]);
    }

    /** Delai de reapparition en ms : 1h30 au niveau 1 -> 9h au niveau 200. */
    public static long delai(int niveau) {
        int n = Math.max(1, Math.min(200, niveau));
        return (90L + (n - 1) * 450L / 199L) * 60_000L;
    }

    /** Creation d'un groupe aleatoire : remplace au plus un monstre par son archimonstre disponible. */
    public static synchronized void remplacer(Map<Integer, MonsterGrade> mobs) {
        try {
            long now = System.currentTimeMillis();
            for (Map.Entry<Integer, MonsterGrade> e : mobs.entrySet()) {
                Integer a = ARCHI.get(e.getValue().getTemplate().getId());
                if (a == null || PROCHAIN.getOrDefault(a, 0L) > now) continue;
                Monster m = World.world.getMonstre(a);
                if (m == null || m.getRandomGrade() == null) continue;
                e.setValue(m.getRandomGrade().getCopy());
                PROCHAIN.put(a, now + SECURITE);
                return;
            }
        } catch (Exception ignore) {
        }
    }

    /** Fin de combat gagne par les joueurs : les archimonstres tues reviendront apres leur delai. */
    public static synchronized void tues(List<Fighter> perdants) {
        try {
            long now = System.currentTimeMillis();
            for (Fighter f : perdants) {
                if (f.getMob() == null || f.isInvocation() || !f.getMob().getTemplate().isArchMonster()) continue;
                int id = f.getMob().getTemplate().getId();
                if (ARCHI.containsValue(id)) PROCHAIN.put(id, now + delai(f.getMob().getLevel()));
            }
        } catch (Exception ignore) {
        }
    }
}
