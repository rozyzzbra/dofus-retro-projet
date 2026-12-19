package org.starloco.locos.fight.ia.util.newia;

import org.starloco.locos.area.map.GameCase;
import org.starloco.locos.common.Formulas;
import org.starloco.locos.fight.Fighter;
import org.starloco.locos.fight.ia.util.AStarPathFinding;
import org.starloco.locos.fight.ia.util.Function;
import org.starloco.locos.fight.spells.Spell;

import java.util.LinkedList;
import java.util.List;

/**
 * Created by Locos on 28/04/2018.
 */
public class FighterCase {

    private final Fighter fighter;
    private boolean discovered = false;
    private List<GameCase> shortestPath;
    private final LinkedList<Spell.SortStats> sortedSpells;

    FighterCase(Fighter fighter, AStarPathFinding aStar, LinkedList<Spell.SortStats> sortedSpells) {
        this.fighter = fighter;
        if(aStar != null) this.shortestPath = aStar.getShortestPath();
        this.sortedSpells = sortedSpells;
    }

    public Fighter getFighter() {
        return fighter;
    }

    // Abrak IA : case devinee pour une cible invisible (tiree une seule fois par tour)
    private GameCase caseDevinee = null;

    public GameCase getFighterCell() {
        if(fighter.isHidden() && !discovered) {
            if (caseDevinee != null) return caseDevinee;
            try {
                byte pm = (byte) (fighter.getPm());
                final List<GameCase> cells = new java.util.ArrayList<>();
                // la vraie case fait partie des possibilites (sinon le monstre rate toujours)
                if (fighter.getCell() != null) cells.add(fighter.getCell());
                for (GameCase c : Function.getInstance().getCellsAvailableAround(fighter, pm == 1, pm)) {
                    // jamais une case vide de la carte ou occupee par un autre combattant (allie du monstre)
                    if (c == null || cells.contains(c)) continue;
                    if (c.getFirstFighter() != null && c.getFirstFighter() != fighter) continue;
                    if (!c.isWalkable(true, true, c.getId())) continue;
                    cells.add(c);
                }
                if (!cells.isEmpty()) {
                    GameCase cell = cells.get(Formulas.random.nextInt(cells.size()));
                    if (fighter.getCell() != null && cell.getId() == fighter.getCell().getId())
                        discovered = true;
                    caseDevinee = cell;
                    return cell;
                }
            } catch (Throwable ignored) { }
        }
        return fighter.getCell();
    }

    public void setShortestPath(List<GameCase> shortestPath) {
        this.shortestPath = shortestPath;
    }

    public List<GameCase> getShortestPath() {
        return shortestPath;
    }

    public LinkedList<Spell.SortStats> getSortedSpells() {
        return sortedSpells;
    }
}
