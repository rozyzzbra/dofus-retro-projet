package org.starloco.locos.database;

import org.starloco.locos.kernel.JournalMouvements;
import org.starloco.locos.kernel.Main;
import org.starloco.locos.object.GameObject;

import java.sql.Connection;
import java.sql.PreparedStatement;
import java.sql.SQLException;
import java.util.ArrayList;
import java.util.List;
import java.util.Set;
import java.util.concurrent.ConcurrentHashMap;

/**
 * Objets « sales » : objets dont la ligne {@code world_objects} n'est plus a jour (quantite, position...),
 * et lignes d'objets a supprimer.
 *
 * Regle de coherence (audit 2-consistance, C1) : une liste qui reference des objets (sac, banque, coffre, magasin...)
 * ne doit jamais etre ecrite en base avant les quantites des objets qu'elle contient. Donc :
 * - {@link GameObject#setQuantity(int)} et {@link GameObject#setPosition(int)} marquent l'objet sale ;
 * - la suppression d'un objet ({@code ObjectData.delete}) est mise en attente ici, et ecrite dans la MEME transaction
 *   que les quantites : une fusion de piles (source supprimee, cible augmentee) arrive en base en une seule fois ;
 * - toute ecriture de liste (PlayerData, BankData, TrunkData...) ecrit d'abord les objets sales et les suppressions
 *   (dans la meme transaction quand la liste est dans la meme base, starloco_login) ;
 * - la sauvegarde differee vide cet ensemble toutes les {@link SauvegardeDifferee#DELAI_S} s, la sauvegarde du monde
 *   y ajoute les objets dont l'empreinte a change.
 *
 * {@link #VERROU} serialise toutes ces ecritures : sans lui, deux threads pourraient ecrire deux valeurs d'un meme
 * objet dans le desordre (valeur perimee en base, objet sorti de l'ensemble).
 * C'est un verrou « feuille » : sous ce verrou on ne fait que lire des champs d'objets et du JDBC,
 * jamais de verrou de jeu (objets du joueur, echange, coffre), donc pas d'interblocage possible.
 * Toujours prendre ce verrou AVANT d'emprunter une connexion.
 */
public final class ObjetsSales {
    private ObjetsSales() {}

    public static final Object VERROU = new Object();
    private static final Set<GameObject> SALES = ConcurrentHashMap.newKeySet();
    private static final Set<Integer> A_SUPPRIMER = ConcurrentHashMap.newKeySet();
    private static final String UPDATE = "UPDATE `world_objects` SET `template` = ?, `quantity` = ?, `position` = ?, `puit` = ?, `stats` = ? WHERE `id` = ?;";
    private static final String DELETE = "DELETE FROM `world_objects` WHERE `id` = ?;";
    private static final int LOT = 500;

    /** Ce qu'une transaction a ecrit : a valider apres le commit, ou a remettre apres un rollback. */
    public static final class Lot {
        final List<GameObject> objets = new ArrayList<>();
        final List<Integer> suppressions = new ArrayList<>();
    }

    public static void marquer(GameObject o) {
        if (o != null && o.getGuid() > 0 && !A_SUPPRIMER.contains(o.getGuid()))
            SALES.add(o);
    }

    /** Met la suppression de la ligne en attente (ecrite avec les prochaines quantites, voir la classe). */
    public static void supprimer(GameObject o) {
        if (o == null || o.getGuid() <= 0) return;
        SALES.remove(o);
        A_SUPPRIMER.add(o.getGuid());
    }

    public static int nombre() {
        return SALES.size() + A_SUPPRIMER.size();
    }

    private static boolean vide() {
        return SALES.isEmpty() && A_SUPPRIMER.isEmpty();
    }

    /** Remet ce qui n'a pas ete ecrit (transaction annulee). */
    public static void remettre(Lot lot) {
        if (lot == null) return;
        A_SUPPRIMER.addAll(lot.suppressions);
        for (GameObject o : lot.objets) marquer(o);
    }

    /**
     * Ecrit les objets sales puis les suppressions avec la connexion fournie, par lots, SANS commit :
     * l'appelant doit tenir {@link #VERROU}, gerer la transaction, puis appeler {@link #valider} ou {@link #remettre}.
     * En cas d'exception, ce qui etait pris est deja remis.
     */
    public static Lot ecrire(Connection c) throws SQLException {
        Lot lot = new Lot();
        if (vide()) return lot;
        try {
            if (!SALES.isEmpty()) {
                try (PreparedStatement p = c.prepareStatement(UPDATE)) {
                    int n = 0;
                    for (GameObject o : new ArrayList<>(SALES)) {
                        SALES.remove(o); // retire AVANT de lire : une modification pendant l'ecriture le remarquera
                        lot.objets.add(o);
                        if (!remplir(p, o)) continue;
                        p.addBatch();
                        if (++n % LOT == 0) p.executeBatch();
                    }
                    if (n % LOT != 0) p.executeBatch();
                }
            }
            if (!A_SUPPRIMER.isEmpty()) {
                try (PreparedStatement p = c.prepareStatement(DELETE)) {
                    int n = 0;
                    for (Integer id : new ArrayList<>(A_SUPPRIMER)) {
                        A_SUPPRIMER.remove(id);
                        lot.suppressions.add(id);
                        p.setInt(1, id);
                        p.addBatch();
                        if (++n % LOT == 0) p.executeBatch();
                    }
                    if (n % LOT != 0) p.executeBatch();
                }
            }
        } catch (SQLException | RuntimeException e) {
            remettre(lot);
            throw e instanceof SQLException ? (SQLException) e : new SQLException(e);
        }
        return lot;
    }

    /** Apres un commit reussi : memorise l'empreinte ecrite (la sauvegarde du monde ne les reecrira pas). */
    public static void valider(Lot lot) {
        if (lot != null) for (GameObject o : lot.objets) o.marquerSauve();
    }

    private static boolean remplir(PreparedStatement p, GameObject o) throws SQLException {
        if (o.getTemplate() == null || o.getGuid() <= 0) return false;
        int template = o.getTemplate().getId(), quantite = o.getQuantity(), position = o.getPosition(), puit = o.getPuit();
        String stats = o.parseToSave();
        p.setInt(1, template);
        p.setInt(2, quantite);
        p.setInt(3, position);
        p.setInt(4, puit);
        p.setString(5, stats);
        p.setInt(6, o.getGuid());
        o.noterEcrite(GameObject.empreinte(template, quantite, position, puit, stats));
        return true;
    }

    /**
     * Ecrit tout ce qui est en attente dans sa propre transaction.
     * En cas d'erreur de lot, reessaie element par element : seul l'element en erreur reste en attente.
     * @return true si tout est ecrit
     */
    public static boolean vider() {
        if (vide()) return true;
        synchronized (VERROU) {
            try (Connection c = DatabaseManager.getInstance().getLoginDataSource().getConnection()) {
                c.setAutoCommit(false);
                try {
                    Lot lot = ecrire(c);
                    c.commit();
                    valider(lot);
                    return true;
                } catch (SQLException e) {
                    try { c.rollback(); } catch (SQLException ignore) {}
                    Main.logger.error("Ecriture des objets modifies : lot en erreur, nouvel essai element par element", e);
                } finally {
                    try { c.setAutoCommit(true); } catch (SQLException ignore) {}
                }
                return viderUnParUn(c);
            } catch (SQLException e) {
                Main.logger.error("Ecriture des objets modifies impossible (connexion)", e);
                return false;
            }
        }
    }

    private static boolean viderUnParUn(Connection c) throws SQLException {
        boolean ok = true;
        try (PreparedStatement p = c.prepareStatement(UPDATE)) {
            for (GameObject o : new ArrayList<>(SALES)) {
                SALES.remove(o);
                try {
                    if (remplir(p, o)) p.executeUpdate();
                    o.marquerSauve();
                } catch (SQLException | RuntimeException e) {
                    ok = false;
                    marquer(o);
                    Main.logger.error("Ecriture de l'objet " + o.getGuid() + " impossible", e);
                    JournalMouvements.alerte("Objet " + o.getGuid() + " non sauvegarde : " + e.getMessage());
                }
            }
        }
        try (PreparedStatement p = c.prepareStatement(DELETE)) {
            for (Integer id : new ArrayList<>(A_SUPPRIMER)) {
                A_SUPPRIMER.remove(id);
                try {
                    p.setInt(1, id);
                    p.executeUpdate();
                } catch (SQLException e) {
                    ok = false;
                    A_SUPPRIMER.add(id);
                    Main.logger.error("Suppression de l'objet " + id + " impossible", e);
                    JournalMouvements.alerte("Objet " + id + " non supprime en base : " + e.getMessage());
                }
            }
        }
        return ok;
    }
}
