package org.starloco.locos.fight.ia.util;

import org.starloco.locos.area.map.GameCase;
import org.starloco.locos.area.map.GameMap;
import org.starloco.locos.common.PathFinding;
import org.starloco.locos.fight.Fight;

import java.util.*;

public class AStarPathFinding {

    private java.util.Map<Integer, Node> openList = new HashMap<>(), closeList = new LinkedHashMap<>();

    private Fight fight;
    private GameMap map;
    private int cellStart, cellEnd;


    public AStarPathFinding(GameMap map, int cellStart, int cellEnd) {
        this.map = map;
        this.cellStart = cellStart;
        this.cellEnd = cellEnd;
    }

    public AStarPathFinding(Fight fight, int cellStart, int cellEnd) {
        this.fight = fight;
        this.map = fight.getMap();
        this.cellStart = cellStart;
        this.cellEnd = cellEnd;
        GameCase cellEnd1 = map != null ? fight.getMap().getCase(cellEnd) : null;
        if(cellEnd1 != null && Function.getInstance().getCellsAvailableAround(fight, cellEnd1, true, (byte) 0).isEmpty()) {
            int dist = PathFinding.getDistanceBetween(map, cellStart, cellEnd);
            for (GameCase cell : Function.getInstance().getCellsAround(fight, cellEnd1)) {
                List<GameCase> cells2 =  Function.getInstance().getCellsAvailableAround(fight, cell, true, (byte) 0);
                for(GameCase check : cells2) {
                    int tmp = PathFinding.getDistanceBetween(map, cellStart, check.getId());
                    if(tmp < dist) {
                        dist = tmp; // Abrak IA : la case la plus proche, pas la derniere trouvee
                        this.cellEnd = check.getId();
                    }
                }
            }
            if(cellEnd1.getId() == this.cellEnd)
                this.cellEnd = -1;
        }
    }

    public ArrayList<GameCase> getShortestPath() {
        if(this.cellEnd == -1) return getPath();

        final Node start = new Node(map.getCase(cellStart), null);
        openList.put(cellStart, start);

        // Audit 3 (E5) : mêmes tests qu'avant, sans recalculs inutiles (résultat identique) :
        // - cases occupées : la liste des combattants (PathFinding.haveFighterOnThisCell recréait une ArrayList de
        //   tous les combattants pour chaque voisin) est lue une fois par recherche ;
        // - isWalkable (2 verrous globaux du World par appel) : mémorisé par case pour la durée de la recherche ;
        // - cellArroundCaseIDisOccuped (8 streams) : n'était utilisé que si current == cellEnd, n'est plus
        //   calculé que dans ce cas.
        final Set<Integer> occupiedCells = fight != null ? occupiedCells(fight) : null;
        final Map<Integer, Boolean> walkable = new HashMap<>();
        final char[] dirs = {'b', 'd', 'f', 'h'};

        while (!openList.isEmpty() && !closeList.containsKey(cellEnd)) {
            final Node current = bestNode();

            if (current.getCell().getId() == cellEnd) {
                boolean around = fight != null && PathFinding.cellArroundCaseIDisOccuped(fight, current.getCell().getId());
                if (!around)
                    return getPath();
            }

            addListClose(current);
            for (int loc0 = 0; loc0 < 4; loc0++) {
                int cellId = PathFinding.getCaseIDFromDirrection(current.getCell().getId(), dirs[loc0], map);

                final GameCase cell = map.getCase(cellId);
                if(cell == null) continue;

                if (cellId != cellEnd && !walkable.computeIfAbsent(cellId, id -> cell.isWalkable(true, true, -1)))
                    continue;

                boolean occupied = occupiedCells != null && occupiedCells.contains(cellId);
                if (occupied && cellId != cellEnd || closeList.containsKey(cellId))
                    continue;

                final Node node = new Node(cell, current);

                if (openList.containsKey(cellId)) {
                    if (openList.get(cellId).getCountG() > getCostG(node)) {
                        current.setChild(openList.get(cellId));
                        openList.get(cellId).setParent(current);
                        openList.get(cellId).setCountG(getCostG(node));
                        openList.get(cellId).setHeristic(PathFinding.getDistanceBetween(map, cellId, cellEnd) * 10);
                        openList.get(cellId).setCountF(openList.get(cellId).getCountG() + openList.get(cellId).getHeristic());
                    }
                } else {
                    openList.put(cellId, node);
                    current.setChild(node);
                    node.setParent(current);
                    node.setCountG(getCostG(node));
                    node.setHeristic(PathFinding.getDistanceBetween(map, cellId, cellEnd) * 10);
                    node.setCountF(node.getCountG() + node.getHeristic());
                }
            }
        }
        return getPath();
    }

    private ArrayList<GameCase> getPath() {
        // Abrak IA : cible inaccessible (entouree) -> s'en approcher au mieux, avant le monstre partait sur la derniere case visitee
        Node current = closeList.containsKey(cellEnd) || closeList.isEmpty() ? getLastNode(closeList) : getNearestNode();
        if (current == null)
            return null;

        ArrayList<GameCase> path = new ArrayList<>();
        Map<Integer, GameCase> path0 = new HashMap<>();
        for (int index = closeList.size(); current.getCell().getId() != cellStart; index--) {
            if (current.getCell().getId() == cellStart)
                continue;
            path0.put(index, map.getCase(current.getCell().getId()));
            current = current.getParent();

        }
        int index = -1;
        while (path.size() != path0.size()) {
            index++;
            GameCase cell = path0.get(index);
            if (cell != null) path.add(cell);
        }
        return path;
    }

    /** Cases occupées au sens de PathFinding.haveFighterOnThisCell(cell, fight, true). */
    private static Set<Integer> occupiedCells(Fight fight) {
        final Set<Integer> cells = new HashSet<>();
        for (org.starloco.locos.fight.Fighter f : fight.getFighters(3)) {
            final GameCase c = f.getCell();
            if (c != null && !f.isDead())
                cells.add(c.getId());
        }
        return cells;
    }

    private Node getLastNode(Map<Integer, Node> list) {
        Node node = null;
        for (Node entry : list.values())
            node = entry;
        return node;
    }

    private Node getNearestNode() {
        Node best = null;
        int bestDist = Integer.MAX_VALUE, bestG = Integer.MAX_VALUE;
        for (Node node : closeList.values()) {
            final int dist = PathFinding.getDistanceBetween(map, node.getCell().getId(), cellEnd), g = getCostG(node);
            if (dist < bestDist || dist == bestDist && g < bestG) {
                best = node;
                bestDist = dist;
                bestG = g;
            }
        }
        return best;
    }

    private Node bestNode() {
        int bestCountF = 150000;
        Node bestNode = null;
        for (Node node : openList.values()) {
            if (node.getCountF() < bestCountF) {
                bestCountF = node.getCountF();
                bestNode = node;
            }
        }
        return bestNode;
    }

    private void addListClose(Node node) {
        int id = node.getCell().getId();
        if (openList.containsKey(id)) openList.remove(id);
        if (!closeList.containsKey(id)) closeList.put(id, node);
    }

    private int getCostG(Node node) {
        int costG = 0;
        // Abrak IA : vraie longueur du chemin ("==" donnait toujours 0 : detours inutiles)
        while (node.getParent() != null && node.getCell().getId() != cellStart) {
            node = node.getParent();
            costG += 10;
        }
        return costG;
    }
}
