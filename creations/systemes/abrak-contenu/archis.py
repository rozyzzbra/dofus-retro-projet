# Genere AbrakArchi.java (archimonstres qui reapparaissent comme Abrak) a partir de archis.json.
#   archis.json = paires [monstre, archimonstre] : champ "t" des monstres du client Abrak, gardees si les deux existent dans la base
#   et que le second est un archimonstre (isArchmonster=1). 285 paires le 14/12/2026.
#   python -I archis.py -> AbrakArchi.java (a compiler avec outils/java.sh, comme les autres Abrak*.java)
import json, os
ICI = os.path.dirname(os.path.abspath(__file__))
ok = json.load(open(os.path.join(ICI, 'archis.json')))
paires = ',\n            '.join(', '.join('%d, %d' % tuple(p) for p in ok[i:i + 8]) for i in range(0, len(ok), 8))
SRC = '''package org.starloco.locos.command;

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
 * Liens monstre -> archimonstre : champ "t" des monstres du client Abrak (%d paires presentes dans la base).
 * Genere par C:\\\\DofusLocal\\\\creations\\\\abrak-contenu\\\\archis.py (ne pas modifier a la main).
 * Etat garde en memoire : au demarrage du serveur, tous les archimonstres sont disponibles.
 */
public final class AbrakArchi {
    private AbrakArchi() {}

    private static final int[] PAIRES = {
            %s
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
''' % (len(ok), paires)
open(os.path.join(ICI, 'AbrakArchi.java'), 'w', encoding='utf-8', newline='\n').write(SRC)
print('AbrakArchi.java :', len(ok), 'paires')
