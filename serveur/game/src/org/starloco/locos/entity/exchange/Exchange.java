package org.starloco.locos.entity.exchange;

import org.starloco.locos.client.Player;
import org.starloco.locos.game.world.World;

import java.util.ArrayList;

public abstract class Exchange {

    protected final Player player1, player2;
    protected long kamas1 = 0, kamas2 = 0;
    protected ArrayList<World.Couple<Integer, Integer>> items1 = new ArrayList<>(),
            items2 = new ArrayList<>();
    protected boolean ok1, ok2;
    /** Echange applique ou annule : plus aucune modification ni validation possible (double application, constat E1). */
    protected volatile boolean termine = false;

    public Exchange(Player player1, Player player2) {
        this.player1 = player1;
        this.player2 = player2;
    }

    public static World.Couple<Integer, Integer> getCoupleInList(
            ArrayList<World.Couple<Integer, Integer>> items, int id) {
        for (World.Couple<Integer, Integer> couple : items)
            if (couple.first == id)
                return couple;
        return null;
    }

    public Player getPlayer1() {
        return player1;
    }

    public Player getPlayer2() {
        return player2;
    }

    public boolean isTermine() {
        return termine;
    }

    /**
     * Accepter puis, si les deux ont accepte, appliquer : une seule section sous le moniteur de l'echange, si bien
     * qu'aucune modification (objet, kamas) ne peut s'intercaler entre l'acceptation et le transfert.
     * L'appelant tient deja les verrous des deux joueurs (kernel.Verrous.joueurs), pris AVANT ce moniteur.
     */
    public synchronized void toogleOkEtAppliquer(int id) {
        if (termine) {
            org.starloco.locos.kernel.JournalMouvements.alerte("ECHANGE validation sur un echange termine : perso " + id
                    + " (" + player1.getId() + " <-> " + player2.getId() + ")");
            return;
        }
        if (toogleOk(id))
            apply();
    }

    public abstract boolean toogleOk(int id);

    public abstract void apply();

    public abstract void cancel();
}