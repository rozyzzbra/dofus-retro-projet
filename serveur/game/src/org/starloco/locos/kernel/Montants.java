package org.starloco.locos.kernel;

/**
 * Bornes des quantites et des kamas, et calculs de prix sans debordement.
 *
 * KAMAS_MAX tient dans un int(11) signe : les colonnes kamas de la base (banks.kamas, coffres.kamas) sont en int,
 * un solde plus grand ferait echouer l'UPDATE de la banque (et donc la sauvegarde de ses objets).
 */
public final class Montants {
    private Montants() {}

    /** Plafond de kamas d'un perso, d'une banque, d'un coffre, d'un prix. */
    public static final long KAMAS_MAX = 2_000_000_000L;
    /** Quantite maximale acceptee dans un paquet client (taille max d'un stack). */
    public static final int QUANTITE_MAX = 100_000;

    /** 0 < q <= QUANTITE_MAX */
    public static boolean quantiteValide(long q) {
        return q > 0 && q <= QUANTITE_MAX;
    }

    /** 0 <= k <= KAMAS_MAX */
    public static boolean kamasValide(long k) {
        return k >= 0 && k <= KAMAS_MAX;
    }

    /** Prix unitaire x quantite, ou -1 si une valeur est negative, si le calcul deborde ou depasse KAMAS_MAX. */
    public static long prixTotal(long unitaire, long quantite) {
        if (unitaire < 0 || quantite < 0) return -1;
        try {
            long total = Math.multiplyExact(unitaire, quantite);
            return total > KAMAS_MAX ? -1 : total;
        } catch (ArithmeticException e) {
            return -1;
        }
    }

    /** Vrai si un solde peut recevoir ce gain sans depasser KAMAS_MAX. */
    public static boolean peutRecevoir(long solde, long gain) {
        return gain >= 0 && solde <= KAMAS_MAX - gain;
    }
}
