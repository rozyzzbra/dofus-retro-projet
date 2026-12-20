package org.starloco.locos.kernel;

import org.starloco.locos.client.Player;

import java.util.ArrayDeque;
import java.util.Deque;
import java.util.concurrent.ConcurrentHashMap;
import java.util.concurrent.TimeUnit;
import java.util.concurrent.locks.ReentrantLock;

/**
 * Verrous metier des inventaires, kamas, banques et coffres.
 *
 * Plusieurs threads modifient l'etat d'un meme joueur : son thread reseau (MINA), le thread reseau du maitre qui pilote
 * ses heros, le pool HTTP 8082 (AbrakFmHttp), TimerWaiter (drops de fin de combat, craft et brisage repetes).
 * Tout chemin qui fait "verifier puis modifier" sur le sac, les kamas, la banque ou un coffre d'un joueur
 * doit le faire sous {@link #joueur(Player)} (ou {@link #joueurs(Player, Player)} pour deux joueurs).
 *
 * ORDRE DE PRISE (anti-interblocage) - toujours de haut en bas, jamais dans l'autre sens :
 *   0. moniteurs existants de "haut niveau" : GameClient (methodes synchronized), classe AbrakCoffreHeros, classe AbrakFm.
 *      Ne jamais appeler une methode synchronized d'un GameClient (movementObject, parsePacket...) ni AbrakCoffreHeros /
 *      AbrakFm en tenant un verrou de joueur ou de coffre.
 *   1. verrous de joueurs : {@link #joueurs(Player, Player)} prend le plus petit id d'abord. Un thread qui tient deja
 *      le verrou d'un joueur ne doit pas en prendre un second hors de cette methode (sinon : ordre non garanti).
 *   2. verrou d'un coffre ({@link #coffre(Object)}) : coffre de maison, coffre de heros, percepteur, boutique.
 *      Un seul coffre a la fois.
 *   3. moniteurs internes de courte duree (PlayerExchange / CraftSecure / NpcExchange, Player.objects, listingsLock
 *      de l'HDV, cases de carte) : feuilles, ils ne prennent aucun verrou de joueur ou de coffre.
 *
 * Filet de securite : chaque prise attend au plus {@link #ATTENTE_MS} ms. Au-dela, une alerte est ecrite
 * (logs/alertes.log) et l'operation est refusee par une {@link IllegalStateException} levee AVANT toute modification :
 * un interblocage eventuel devient un refus d'action, jamais un serveur fige.
 */
public final class Verrous {
    private Verrous() {}

    public static final long ATTENTE_MS = 5000;

    private static final ConcurrentHashMap<Integer, ReentrantLock> JOUEURS = new ConcurrentHashMap<>();
    private static final ConcurrentHashMap<Object, ReentrantLock> COFFRES = new ConcurrentHashMap<>();

    /** Prise de verrous, a utiliser dans un try-with-resources : liberation dans l'ordre inverse. */
    public static final class Prise implements AutoCloseable {
        private final Deque<ReentrantLock> pris = new ArrayDeque<>(2);

        private void prendre(ReentrantLock l, String quoi) {
            boolean ok;
            try {
                ok = l.tryLock(ATTENTE_MS, TimeUnit.MILLISECONDS);
            } catch (InterruptedException e) {
                Thread.currentThread().interrupt();
                ok = false;
            }
            if (!ok) {
                close();
                JournalMouvements.alerte("VERROU attente > " + ATTENTE_MS + " ms sur " + quoi + " (thread " + Thread.currentThread().getName() + ") : action refusee");
                throw new IllegalStateException("Verrou indisponible : " + quoi);
            }
            pris.push(l);
        }

        @Override
        public void close() {
            while (!pris.isEmpty()) pris.pop().unlock();
        }
    }

    private static ReentrantLock deJoueur(Player p) {
        return JOUEURS.computeIfAbsent(p.getId(), k -> new ReentrantLock());
    }

    /** Verrou d'un joueur (inventaire, kamas, banque du compte, boutique). Reentrant. */
    public static Prise joueur(Player p) {
        Prise prise = new Prise();
        if (p != null) prise.prendre(deJoueur(p), "perso:" + p.getId());
        return prise;
    }

    /** Verrous de deux joueurs, plus petit id d'abord (echanges, achat chez un marchand). */
    public static Prise joueurs(Player a, Player b) {
        if (a == null || b == null || a.getId() == b.getId()) return joueur(a != null ? a : b);
        Player premier = a.getId() < b.getId() ? a : b, second = premier == a ? b : a;
        Prise prise = new Prise();
        prise.prendre(deJoueur(premier), "perso:" + premier.getId());
        prise.prendre(deJoueur(second), "perso:" + second.getId());
        return prise;
    }

    /** Verrou d'un conteneur partage (Trunk, Collector, boutique...), a prendre APRES le(s) joueur(s). Reentrant. */
    public static Prise coffre(Object conteneur) {
        Prise prise = new Prise();
        if (conteneur != null) prise.prendre(COFFRES.computeIfAbsent(conteneur, k -> new ReentrantLock()), "coffre:" + conteneur);
        return prise;
    }

    /** Joueur puis coffre, dans l'ordre documente. */
    public static Prise joueurEtCoffre(Player p, Object conteneur) {
        Prise prise = new Prise();
        if (p != null) prise.prendre(deJoueur(p), "perso:" + p.getId());
        if (conteneur != null) prise.prendre(COFFRES.computeIfAbsent(conteneur, k -> new ReentrantLock()), "coffre:" + conteneur);
        return prise;
    }

    /** Vrai si le thread courant tient le verrou de ce joueur (assertions / diagnostics). */
    public static boolean tenu(Player p) {
        ReentrantLock l = p == null ? null : JOUEURS.get(p.getId());
        return l != null && l.isHeldByCurrentThread();
    }
}
