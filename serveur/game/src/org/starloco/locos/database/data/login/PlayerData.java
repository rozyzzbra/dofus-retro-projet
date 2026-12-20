package org.starloco.locos.database.data.login;

import com.mysql.jdbc.Statement;
import com.zaxxer.hikari.HikariDataSource;
import org.apache.commons.lang.NotImplementedException;
import org.starloco.locos.client.Account;
import org.starloco.locos.client.Player;
import org.starloco.locos.database.DatabaseManager;
import org.starloco.locos.database.ObjetsSales;

import org.starloco.locos.database.data.FunctionDAO;
import org.starloco.locos.database.data.game.GuildMemberData;
import org.starloco.locos.database.data.game.QuestProgressData;
import org.starloco.locos.game.world.World;
import org.starloco.locos.kernel.Config;
import org.starloco.locos.kernel.Constant;
import org.starloco.locos.kernel.JournalMouvements;
import org.starloco.locos.kernel.Main;
import org.starloco.locos.object.GameObject;

import java.sql.Connection;
import java.sql.PreparedStatement;
import java.sql.ResultSet;
import java.sql.SQLException;
import java.util.ArrayList;
import java.util.HashMap;
import java.util.List;
import java.util.Objects;

public class PlayerData extends FunctionDAO<Player> {

    public PlayerData(HikariDataSource dataSource) {
        super(dataSource, "world_players");
    }

    @Override
    public void loadFully() {
        throw new NotImplementedException("cannot load all players at once");
    }

    private Player buildFromResultSet(ResultSet result) throws SQLException {
        return new Player(result.getInt("id"), result.getString("name"), result.getInt("groupe"), result.getInt("sexe"),
                result.getInt("class"), result.getInt("color1"), result.getInt("color2"), result.getInt("color3"), result.getLong("kamas"),
                result.getInt("spellboost"), result.getInt("capital"), result.getInt("energy"), result.getInt("level"), result.getLong("xp"),
                result.getInt("size"), result.getInt("gfx"), result.getByte("alignement"), result.getInt("account"), this.getStats(result),
                result.getByte("seeFriend"), result.getByte("seeAlign"), result.getByte("seeSeller"), result.getString("canaux"),
                result.getShort("map"), result.getInt("cell"), result.getString("objets"), result.getString("storeObjets"),
                result.getInt("pdvper"), result.getString("spells"), result.getString("savepos"), result.getString("jobs"),
                result.getInt("mountxpgive"), result.getInt("mount"), result.getInt("honor"), result.getInt("deshonor"),
                result.getInt("alvl"), result.getString("zaaps"), result.getByte("title"), result.getInt("wife"),
                result.getString("morphMode"), result.getString("allTitle"), result.getString("emotes"), result.getLong("prison"),
                false, result.getString("parcho"), result.getLong("timeDeblo"), result.getBoolean("noall"),
                result.getString("deadInformation"), result.getByte("deathCount"), result.getLong("totalKills"));
    }

    @Override
    public Player load(int id) {
        Player oldPlayer = World.world.getPlayer(id);
        try {
            Player player = getData("SELECT * FROM " + getTableName() + " WHERE id = '" + id + "' AND server = " + Config.gameServerId + ";", result -> {
                if(!result.next())return null;
                return buildFromResultSet(result);
            });
            if(oldPlayer != null)
                player.setLastFightForEndFightAction(oldPlayer.getLastFight());

            player.VerifAndChangeItemPlace();

            // Les quetes sont rangees par compte : on passe l'id du COMPTE (avant : id du perso, audit perf F8).
            if (World.world.getAccount(player.getAccID()) != null)
                DatabaseManager.get(QuestProgressData.class).load(player.getAccID());

            // Find player's guild
            World.world.getGuilds().values().stream().map(g -> g.getMember(id)).findFirst().ifPresent(player::setGuildMember);

            // Add to world
            World.world.addPlayer(player);

            return player;
        } catch (SQLException e) {
            super.sendError(e);
            Main.stop("unknown");
        }
        return null;
    }

    @Override
    public boolean insert(Player entity) {
        PreparedStatement statement = null;
        boolean ok = true;
        try {
            Connection connection = this.getConnection();
            String sql = "INSERT INTO " + getTableName() + "(`name`, `sexe`, `class`, `color1`, `color2`, `color3`, `kamas`, `spellboost`, `capital`, `energy`, `level`, `xp`, `size`, `gfx`, `account`, `cell`, `map`, `spells`, `objets`, `storeObjets`, `morphMode`, `server`) VALUES (?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,?,'','','0',?)";
            statement = connection.prepareStatement(sql, Statement.RETURN_GENERATED_KEYS);
            statement.setString(1, entity.getName());
            statement.setInt(2, entity.getSexe());
            statement.setInt(3, entity.getClasse());
            statement.setInt(4, entity.getColor1());
            statement.setInt(5, entity.getColor2());
            statement.setInt(6, entity.getColor3());
            statement.setLong(7, entity.getKamas());
            statement.setInt(8, entity.get_spellPts());
            statement.setInt(9, entity.getCapital());
            statement.setInt(10, entity.getEnergy());
            statement.setInt(11, entity.getLevel());
            statement.setLong(12, entity.getExp());
            statement.setInt(13, entity.get_size());
            statement.setInt(14, entity.getGfxId());
            statement.setInt(15, entity.getAccID());
            statement.setInt(16, entity.getCurCell().getId());
            statement.setInt(17, entity.getCurMap().getId());
            statement.setString(18, entity.encodeSpellsToDB());
            statement.setInt(19, Config.gameServerId);

            int affectedRows = statement.executeUpdate();
            if (affectedRows != 0) {
                try (ResultSet generatedKeys = statement.getGeneratedKeys()) {
                    if (generatedKeys.next()) {
                        entity.setId(generatedKeys.getInt(1));
                    }
                    else {
                        ok = false;
                    }
                }
            } else {
                ok = false;
            }
        } catch (SQLException e) {
            super.sendError(e);
            ok = false;
        } finally {
            close(statement);
        }
        return ok;
    }

    @Override
    public void delete(Player entity) {
        PreparedStatement p = null;
        try {
            p = getPreparedStatement("DELETE FROM " + getTableName() + " WHERE id = ?");
            p.setInt(1, entity.getId());
            execute(p);

            ObjectData dao = (ObjectData) DatabaseManager.get(ObjectData.class);
            if (!entity.getItemsIDSplitByChar(",").equals(""))
                for(String id : entity.getItemsIDSplitByChar(",").split(","))
                    dao.delete(World.world.getGameObject(Integer.parseInt(id)));
            if (!entity.getStoreItemsIDSplitByChar(",").equals(""))
                for(String id : entity.getStoreItemsIDSplitByChar(",").split(","))
                    dao.delete(World.world.getGameObject(Integer.parseInt(id)));
            if (entity.getMount() != null)
                ((MountData) DatabaseManager.get(MountData.class)).update(entity.getMount());
        } catch (SQLException e) {
            super.sendError(e);
        } finally {
            close(p);
        }
    }

    private static final String SQL_UPDATE = "UPDATE `world_players` SET `kamas`= ?, `spellboost`= ?, `capital`= ?, `energy`= ?, `level`= ?, `xp`= ?, `size` = ?, `gfx`= ?, `alignement`= ?, `honor`= ?, `deshonor`= ?, `alvl`= ?, `vitalite`= ?, `force`= ?, `sagesse`= ?, `intelligence`= ?, `chance`= ?, `agilite`= ?, `seeFriend`= ?, `seeAlign`= ?, `seeSeller`= ?, `canaux`= ?, `map`= ?, `cell`= ?, `pdvper`= ?, `spells`= ?, `objets`= ?, `storeObjets`= ?, `savepos`= ?, `zaaps`= ?, `jobs`= ?, `mountxpgive`= ?, `mount`= ?, `title`= ?, `wife`= ?, `morphMode`= ?, `allTitle` = ?, `emotes` = ?, `prison` = ?, `parcho` = ?, `timeDeblo` = ?, `noall` = ?, `deadInformation` = ?, `deathCount` = ?, `totalKills` = ? WHERE `id` = ? LIMIT 1";
    private static final String SQL_UPDATE_OBJETS = "UPDATE `world_players` SET `kamas` = ?, `objets` = ?, `storeObjets` = ? WHERE `id` = ? LIMIT 1";

    /** Valeurs de l'UPDATE complet, calculees AVANT de prendre le verrou d'ecriture (voir ObjetsSales). */
    private Object[] valeursUpdate(Player entity) {
        return new Object[]{
                entity.getKamas(),
                entity.get_spellPts(),
                entity.getCapital(),
                entity.getEnergy(),
                entity.getLevel(),
                entity.getExp(),
                entity.get_size(),
                entity.getGfxId(),
                entity.getAlignment(),
                entity.get_honor(),
                entity.getDeshonor(),
                entity.getALvl(),
                entity.stats.getEffect(Constant.STATS_ADD_VITA),
                entity.stats.getEffect(Constant.STATS_ADD_FORC),
                entity.stats.getEffect(Constant.STATS_ADD_SAGE),
                entity.stats.getEffect(Constant.STATS_ADD_INTE),
                entity.stats.getEffect(Constant.STATS_ADD_CHAN),
                entity.stats.getEffect(Constant.STATS_ADD_AGIL),
                (entity.is_showFriendConnection() ? 1 : 0),
                (entity.is_showWings() ? 1 : 0),
                (entity.isShowSeller() ? 1 : 0),
                entity.get_canaux(),
                (entity.getCurMap() != null ? entity.getCurMap().getId() : 7411),
                (entity.getCurCell() != null ? entity.getCurCell().getId() : 311),
                entity.get_pdvper(),
                entity.encodeSpellsToDB(),
                entity.parseObjetsToDB(),
                entity.parseStoreItemstoBD(),
                entity.getSavePosition().toString(","),
                entity.parseZaaps(),
                entity.parseJobData(),
                entity.getMountXpGive(),
                (entity.getMount() != null ? entity.getMount().getId() : -1),
                (entity.getCurrentTitle()),
                entity.getWife(),
                (entity.getMorphMode() ? 1 : 0) + ";" + entity.getMorphId(),
                entity.getAllTitle(),
                entity.parseEmoteToDB(),
                (entity.isInEnnemyFaction ? entity.enteredOnEnnemyFaction : 0),
                entity.parseStatsParcho(),
                entity.getTimeTaverne(),
                entity.noall,
                entity.getDeathInformation(),
                entity.getDeathCount(),
                entity.getTotalKills(),
                entity.getId()
        };
    }

    /**
     * Sauvegarde complete du perso. Les objets modifies (quantites, positions) sont ecrits dans la MEME transaction
     * que la ligne du perso et sa liste d'objets (audit 2-consistance C1).
     */
    @Override
    public void update(Player entity) {
        sauver(entity);
    }

    /** @return true si la ligne du perso et les objets modifies ont ete ecrits */
    public boolean sauver(Player entity) {
        if (entity == null) return false;
        Object[] valeurs;
        try {
            marquerObjetsModifies(entity);
            valeurs = valeursUpdate(entity);
        } catch (RuntimeException e) { // ConcurrentModificationException possible : on reessaiera
            super.sendError(e);
            return false;
        }
        boolean ok = ecrireAvecObjets(SQL_UPDATE, valeurs, entity);
        try {
            if (entity.getGuildMember() != null)
                ((GuildMemberData) DatabaseManager.get(GuildMemberData.class)).update(entity);
            if (entity.getMount() != null)
                ((MountData) DatabaseManager.get(MountData.class)).update(entity.getMount());
            entity.saveQuestProgress();
        } catch (Exception e) {
            super.sendError(e);
        }
        return ok;
    }

    /**
     * Sauvegarde ciblee apres un deplacement d'objets ou de kamas (banque, coffre, magasin, HDV, echange) :
     * kamas + listes d'objets du perso + objets modifies, dans une seule transaction.
     * Bien moins couteux que {@link #update(Player)} (46 colonnes, guilde, monture, quetes) et suffisant pour la coherence.
     */
    public boolean updateObjets(Player entity) {
        if (entity == null) return false;
        Object[] valeurs;
        try {
            valeurs = new Object[]{entity.getKamas(), entity.parseObjetsToDB(), entity.parseStoreItemstoBD(), entity.getId()};
        } catch (RuntimeException e) {
            super.sendError(e);
            return false;
        }
        return ecrireAvecObjets(SQL_UPDATE_OBJETS, valeurs, entity);
    }

    /** Les objets du sac dont la ligne en base est perimee (stats, familier...) sont ajoutes aux objets sales. */
    private void marquerObjetsModifies(Player entity) {
        try {
            for (GameObject o : new ArrayList<>(entity.getItems().values()))
                if (o != null && o.aChange()) ObjetsSales.marquer(o);
        } catch (RuntimeException ignore) { // parcours concurrent : la sauvegarde du monde rattrapera
        }
    }

    private boolean ecrireAvecObjets(String sql, Object[] valeurs, Player entity) {
        synchronized (ObjetsSales.VERROU) { // verrou pris AVANT la connexion (voir ObjetsSales)
            ObjetsSales.Lot ecrits = null;
            try (Connection c = getConnection()) {
                c.setAutoCommit(false);
                try (PreparedStatement p = c.prepareStatement(sql)) {
                    ecrits = ObjetsSales.ecrire(c);
                    for (int i = 0; i < valeurs.length; i++)
                        p.setObject(i + 1, valeurs[i]);
                    p.executeUpdate();
                    c.commit();
                    ObjetsSales.valider(ecrits);
                    return true;
                } catch (SQLException | RuntimeException e) {
                    try { c.rollback(); } catch (SQLException ignore) {}
                    ObjetsSales.remettre(ecrits);
                    throw e;
                } finally {
                    try { c.setAutoCommit(true); } catch (SQLException ignore) {}
                }
            } catch (SQLException | RuntimeException e) {
                super.sendError(e);
                JournalMouvements.alerte("Sauvegarde du perso " + entity.getId() + " (" + entity.getName() + ") en echec : " + e.getMessage());
                return false;
            }
        }
    }

    @Override
    public Class<?> getReferencedClass() {
        return PlayerData.class;
    }

    private HashMap<Integer, Integer> getStats(ResultSet result) throws SQLException {
        HashMap<Integer, Integer> stats = new HashMap<>();
        stats.put(Constant.STATS_ADD_VITA, result.getInt("vitalite"));
        stats.put(Constant.STATS_ADD_FORC, result.getInt("force"));
        stats.put(Constant.STATS_ADD_SAGE, result.getInt("sagesse"));
        stats.put(Constant.STATS_ADD_INTE, result.getInt("intelligence"));
        stats.put(Constant.STATS_ADD_CHAN, result.getInt("chance"));
        stats.put(Constant.STATS_ADD_AGIL, result.getInt("agilite"));
        return stats;
    }

    public void loadByAccountId(int id) {
        try {
            Account account = World.world.ensureAccountLoaded(id);
            if (account != null && account.getPlayers() != null)
                    account.getPlayers().values().stream().filter(Objects::nonNull).forEach(World.world::verifyClone);
        } catch (Exception e) {
            super.sendError(e);
        }

        try {
            getData("SELECT * FROM " + getTableName() + " WHERE account = '" + id + "' AND server = '"+Config.gameServerId+"'", result -> {
                while (result.next()) {
                    Player p = World.world.getPlayer(result.getInt("id"));
                    if (p != null) {
                        if (p.getFight() != null) {
                            continue;
                        }
                    }

                    HashMap<Integer, Integer> stats = new HashMap<>();
                    stats.put(Constant.STATS_ADD_VITA, result.getInt("vitalite"));
                    stats.put(Constant.STATS_ADD_FORC, result.getInt("force"));
                    stats.put(Constant.STATS_ADD_SAGE, result.getInt("sagesse"));
                    stats.put(Constant.STATS_ADD_INTE, result.getInt("intelligence"));
                    stats.put(Constant.STATS_ADD_CHAN, result.getInt("chance"));
                    stats.put(Constant.STATS_ADD_AGIL, result.getInt("agilite"));

                    Player player = new Player(result.getInt("id"), result.getString("name"), result.getInt("groupe"), result.getInt("sexe"), result.getInt("class"), result.getInt("color1"), result.getInt("color2"), result.getInt("color3"), result.getLong("kamas"), result.getInt("spellboost"), result.getInt("capital"), result.getInt("energy"), result.getInt("level"), result.getLong("xp"), result.getInt("size"), result.getInt("gfx"), result.getByte("alignement"), result.getInt("account"), stats, result.getByte("seeFriend"), result.getByte("seeAlign"), result.getByte("seeSeller"), result.getString("canaux"), result.getShort("map"), result.getInt("cell"), result.getString("objets"), result.getString("storeObjets"), result.getInt("pdvper"), result.getString("spells"), result.getString("savepos"), result.getString("jobs"), result.getInt("mountxpgive"), result.getInt("mount"), result.getInt("honor"), result.getInt("deshonor"), result.getInt("alvl"), result.getString("zaaps"), result.getByte("title"), result.getInt("wife"), result.getString("morphMode"), result.getString("allTitle"), result.getString("emotes"), result.getLong("prison"), false, result.getString("parcho"), result.getLong("timeDeblo"), result.getBoolean("noall"), result.getString("deadInformation"), result.getByte("deathCount"), result.getLong("totalKills"));

                    if(p != null)
                        player.setLastFightForEndFightAction(p.getLastFight());
                    player.VerifAndChangeItemPlace();

                    // Find player's guild
                    World.world.getGuilds().values().stream().map(g -> g.getMember(player.getId())).filter(Objects::nonNull).findFirst().ifPresent(player::setGuildMember);

                    World.world.addPlayer(player);
                }
            });
            // Une seule lecture des quetes pour tout le compte (avant : une par perso, requetes identiques).
            if (World.world.getAccount(id) != null)
                DatabaseManager.get(QuestProgressData.class).load(id);
        } catch (SQLException e) {
            super.sendError(e);
            Main.stop("unknown");
        }
    }

    public String loadTitles(int guid) {
        try {
            return getData("SELECT * FROM " + getTableName() + " WHERE id = '" + guid + "';", result -> {
                if (!result.next()) return "";
                return result.getString("allTitle");
            });
        } catch (SQLException e) {
            super.sendError(e);
        }
        return "";
    }

    public void updateInfos(Player perso) {
        PreparedStatement p = null;
        try {
            p = getPreparedStatement("UPDATE " + getTableName() + " SET `name` = ?, `sexe`=?, `class`= ?, `color1` = ?, `color2` = ?, `color3` = ? WHERE `id`= ?;");
            p.setString(1, perso.getName());
            p.setInt(2, perso.getSexe());
            p.setInt(3, perso.getClasse());
            p.setInt(4, perso.getColor1());
            p.setInt(5, perso.getColor2());
            p.setInt(6, perso.getColor3());
            p.setInt(7, perso.getId());
            execute(p);
        } catch (SQLException e) {
            super.sendError(e);
        } finally {
            close(p);
        }
    }

    public void updateGroupe(int group, String name) {
        PreparedStatement p = null;
        try {
            p = getPreparedStatement("UPDATE " + getTableName() + " SET `groupe` = ? WHERE `name` = ?;");

            p.setInt(1, group);
            p.setString(2, name);
            execute(p);
        } catch (SQLException e) {
            super.sendError(e);
        } finally {
            close(p);
        }
    }

    public void updateGroupe(Player perso) {
        PreparedStatement p = null;
        try {
            p = getPreparedStatement("UPDATE " + getTableName() + " SET `groupe` = ? WHERE `id`= ?");
            int id = (perso.getGroup() != null) ? perso.getGroup().getId() : -1;
            p.setInt(1, id);
            p.setInt(2, perso.getId());
            execute(p);
        } catch (SQLException e) {
            super.sendError(e);
        } finally {
            close(p);
        }
    }

    public void updateTimeTaverne(Player player) {
        PreparedStatement p = null;
        try {
            p = getPreparedStatement("UPDATE " + getTableName() + " SET `timeDeblo` = ? WHERE `id` = ?");
            p.setLong(1, player.getTimeTaverne());
            p.setInt(2, player.getId());
            execute(p);
        } catch (SQLException e) {
            super.sendError(e);
        } finally {
            close(p);
        }
    }

    public void updateTitles(int guid, String title) {
        PreparedStatement p = null;
        try {
            p = getPreparedStatement("UPDATE " + getTableName() + " SET `allTitle` = ? WHERE `id` = ?");
            p.setString(1, title);
            p.setInt(2, guid);
            execute(p);
        } catch (SQLException e) {
            super.sendError(e);
        } finally {
            close(p);
        }
    }

    public void updateLogged(int guid, int logged) {
        PreparedStatement p = null;
        try {
            p = getPreparedStatement("UPDATE " + getTableName() + " SET `logged` = ? WHERE `id` = ?");
            p.setInt(1, logged);
            p.setInt(2, guid);
            execute(p);
        } catch (SQLException e) {
            super.sendError(e);
        } finally {
            close(p);
        }
    }

    // Mode heros une fenetre : compte d'un perso par son nom (-1 si inconnu)
    public int abrakCompteDuPerso(String name) {
        if (name == null || !name.matches("[A-Za-z\\-]{2,30}")) return -1;
        try {
            return getData("SELECT account FROM " + getTableName() + " WHERE name = '" + name + "' AND server = '" + Config.gameServerId + "';", result -> {
                if(!result.next()) return -1;
                return result.getInt("account");
            });
        } catch (SQLException e) {
            super.sendError(e);
        }
        return -1;
    }

    // Mode heros une fenetre : persos (nom, classe, sexe, niveau, compte) des comptes deja joues depuis cette IP
    public java.util.List<String[]> abrakPersosDeIp(String ip) {
        java.util.List<String[]> l = new java.util.ArrayList<>();
        if (ip == null || !ip.matches("[0-9A-Fa-f.:]{3,45}")) return l;
        try {
            getData("SELECT name, class, sexe, level, account, color1, color2, color3, (SELECT a.account FROM world_accounts a WHERE a.guid = " + getTableName() + ".account) AS nomCompte FROM " + getTableName() + " WHERE server = '" + Config.gameServerId
                    + "' AND account IN (SELECT guid FROM world_accounts WHERE lastIP = '" + ip + "') ORDER BY level DESC;", result -> {
                while (result.next())
                    l.add(new String[]{result.getString("name"), result.getString("class"), result.getString("sexe"), result.getString("level"), result.getString("account"), result.getString("nomCompte"), result.getString("color1"), result.getString("color2"), result.getString("color3")});
                return null;
            });
        } catch (SQLException e) {
            super.sendError(e);
        }
        return l;
    }

    public boolean exist(String name) {
        try {
            return getData("SELECT COUNT(*) AS exist FROM " + getTableName() + " WHERE name LIKE '" + name + "';", result -> {
                if(!result.next()) return false;
                return result.getInt("exist")>0;
            });
        } catch (SQLException e) {
            super.sendError(e);
        }
        return false;
    }

    public void reloadGroup(Player p) {
        try {
            getData("SELECT groupe FROM " + getTableName() + " WHERE id = '" + p.getId() + "'", result -> {
                if (result.next()) {
                    int group = result.getInt("groupe");
                    p.setGroupe(group, false);
                }
            });
        } catch (SQLException e) {
            super.sendError(e);
        }
    }

    public int canRevive(Player player) {
        try {
            return getData("SELECT id, revive FROM " + getTableName() + " WHERE `id` = '" + player.getId() + "';", result -> {
                if(!result.next()) return 0;
                return result.getInt("revive");
            });
        } catch (SQLException e) {
            super.sendError(e);
        }
        return 0;
    }

    public void setRevive(Player player) {
        try {
            PreparedStatement p = getPreparedStatement("UPDATE " + getTableName() + " SET `revive` = 0 WHERE `id` = '" + player.getId() + "';");
            execute(p);
            close(p);
        } catch (SQLException e) {
            super.sendError(e);
        }
    }
}
