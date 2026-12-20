package org.starloco.locos.client.other;

import org.starloco.locos.area.map.GameCase;
import org.starloco.locos.client.Player;
import org.starloco.locos.common.PathFinding;
import org.starloco.locos.common.SocketManager;
import org.starloco.locos.fight.Fight;

import java.util.ArrayList;
import java.util.List;

public class Party {

    private Player chief, master;
    private final ArrayList<Player> players = new ArrayList<>();
    private final ArrayList<MasterOption> options = new ArrayList<>();

    public Party(Player p1, Player p2) {
        this.chief = p1;
        this.players.add(p1);
        this.players.add(p2);
    }
    public Player getChief() {
        return this.chief;
    }

    public void setChief(Player chief) {
        this.chief = chief;
    }

    public boolean isChief(int id) {
        return this.chief.getId() == id;
    }

    public Player getMaster() {
        return master;
    }

    public void setMaster(Player master) {
        // one window : l'ancien maitre recupere sa fenetre
        if (this.master != null && this.master != master) Fight.abrakRendre(this.master);
        this.master = master;
    }

    public ArrayList<Player> getPlayers() {
        return this.players;
    }

    public void addPlayer(Player player) {
        this.players.add(player);
    }

    public void leave(Player player) {
        if (!this.players.contains(player)) return;

        // one window : plus personne ne joue un perso sorti du groupe
        Fight.abrakRendre(player);
        Player pilote = Fight.abrakPiloteur(player);
        if (pilote != null) Fight.abrakRendre(pilote);
        if (this.master == player) this.master = null;

        player.follow = null;
        player.follower.clear();
        player.setParty(null);
        this.players.removeIf(player1 ->  player1.getId() == player.getId());

        for(Player member : this.players) {
            if(member.follow == player) member.follow = null;
            member.follower.remove(player.getId());
        }

        if (this.players.size() == 1) {
            this.players.get(0).setParty(null);
            if (this.players.get(0).getAccount() == null || this.players.get(0).getGameClient() == null)
                return;
            SocketManager.GAME_SEND_PV_PACKET(this.players.get(0).getGameClient(), "");
        } else {
            if(this.isChief(player.getId())) {
                this.chief = this.players.get(0);
                for(Player member : this.players) {
                    member.send("PL" + this.chief.getId());
                }
            }
            SocketManager.GAME_SEND_PM_DEL_PACKET_TO_GROUP(this, player.getId());
        }
    }

    public void moveAllPlayersToMaster(final GameCase cell, boolean tp) {
        if(this.master != null) {
            this.players.stream().filter((follower1) -> isWithTheMaster(follower1, false, false)).forEach(follower -> follower.setBlockMovement(true));
            this.players.stream().filter((follower1) -> isWithTheMaster(follower1, false, false)).forEach(follower -> {
                try {
                    final GameCase newCell = cell != null ? cell : this.master.getCurCell(), lastCell;
                    List<GameCase> cells = PathFinding.getShortestPathBetween(this.master.getCurMap(), follower.getCurCell().getId(), newCell.getId(), 0);

                    if(!cells.isEmpty()) {
                        lastCell = cells.get(cells.size() - 1);

                        if (lastCell != null) {
                            if (tp) {
                                follower.teleport(this.master.getCurMap(), this.master.getCurCell().getId());
                            } else {
                                String path = PathFinding.getShortestStringPathBetween(this.master.getCurMap(), follower.getCurCell().getId(), lastCell.getId(), 0);

                                if(path != null) {
                                    follower.getCurCell().removePlayer(follower);
                                    follower.setCurCell(lastCell);
                                    follower.getCurCell().addPlayer(follower);
                                    SocketManager.GAME_SEND_GA_PACKET_TO_MAP(follower.getCurMap(), "0", 1, follower.getId(), path);
                                }
                            }
                        }
                    }
                } catch (Exception ignored) {}
            });
            this.players.stream().filter((follower1) -> isWithTheMaster(follower1, false, false)).forEach(follower -> follower.setBlockMovement(false));
        }
    }

    public boolean isWithTheMaster(Player follower, boolean inFight, boolean changeMap) {
        final Player master = this.master; // peut partir pendant l'appel (taches differees)
        if (master == null) return false;
        boolean sameMap = changeMap || (master.getCurMap() != null && follower.getCurMap() != null && master.getCurMap().getId() == follower.getCurMap().getId());

        return sameMap && !follower.getName().equals(master.getName()) &&  this.players.contains(follower) && follower.getGameClient() != null &&
                this.haveSameIp(follower) && (inFight ? follower.getFight() == master.getFight() : follower.getFight() == null);
    }

    private boolean haveSameIp(Player follower) {
        if(follower.getAccount() != null && this.master != null && this.master.getAccount() != null)
            return org.starloco.locos.command.AbrakLiens.pilotable(this.master, follower); // securite : meme IP ET lien explicite
        return false;
    }

    public MasterOption getOptionByPlayer(Player player) {
        if(this.players.contains(player)) {
            for (MasterOption option : options)
                if (option.player.getId() == player.getId())
                    return option;
            MasterOption option = new MasterOption(player);
            options.add(option);
            return option;
        }
        return null;
    }

    /** Delai (ms) avant qu'un heros rejoigne le combat du maitre. Reglage .interval : 1 = tout de suite, 2 = +1 s, etc.
     *  Une vraie fenetre garde un peu de marge (fin de marche, ou chargement de la carte si on vient de la ramener). */
    public long abrakDelaiCombat(Player follower, boolean ramene) {
        MasterOption option = getOptionByPlayer(follower);
        long reglage = option == null ? 0 : Math.max(0, option.getSecond() - 1) * 1000L;
        boolean sansFenetre = org.starloco.locos.command.AbrakSansFenetre.sansFenetre(follower);
        return reglage + (sansFenetre ? (ramene ? 200 : 100) : (ramene ? 1000 : 400));
    }

    public ArrayList<MasterOption> getOptions() {
        return options;
    }

    public static class MasterOption {

        private final Player player;
        private byte second = 1, pass = 0;

        public MasterOption(Player player) {
            this.player = player;
        }

        public void setSecond(byte second) {
            this.second = second;
        }

        public byte getSecond() {
            return second;
        }

        public void togglePass() {
            this.pass = (byte) (this.pass == 0 ? 1 : 0);
        }

        public boolean passAuto() {
            return pass == 1;
        }
    }
}