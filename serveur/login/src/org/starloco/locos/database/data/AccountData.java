package org.starloco.locos.database.data;

import ch.qos.logback.classic.Level;
import ch.qos.logback.classic.Logger;
import com.zaxxer.hikari.HikariDataSource;
import org.slf4j.LoggerFactory;
import org.starloco.locos.database.AbstractDAO;
import org.starloco.locos.database.Result;
import org.starloco.locos.object.Account;

import java.sql.PreparedStatement;
import java.sql.ResultSet;
import java.sql.SQLException;

public class AccountData extends AbstractDAO<Account> {

    public AccountData(HikariDataSource source) {
        super(source);
        logger = (Logger) LoggerFactory.getLogger("factory.Account");
        logger.setLevel(Level.OFF);
    }

    @Override
    public Account load(Object id) {
        Account account = null;
        try {
            Result result = super.getDataParam("SELECT * FROM `world_accounts` WHERE guid = ?;", Integer.parseInt(String.valueOf(id)));
            account = loadFromResultSet(result.resultSet);
            close(result);
            if (account != null)
                super.executeParam("UPDATE `accounts` SET reload_needed = 0 WHERE guid = ?;", account.getUUID());
            logger.debug("Account with id {} successfully loaded", id);
        } catch (Exception e) {
            logger.error("Can't load account with guid" + id, e);
        }
        return account;
    }

    public Account load(String name) {
        Account account = null;
        try {
            Result result = super.getDataParam("SELECT * FROM `world_accounts` WHERE account = ?;", name);
            account = loadFromResultSet(result.resultSet);
            close(result);
            if (account != null) {
                logger.debug("Account with name {} successfully loaded", name);
            } else {
                logger.debug("Account with name {} failed to load", name);
            }
        } catch (Exception e) {
            logger.error("Can't load account with name " + name, e);
        }
        return account;
    }

    @Override
    public boolean update(Account obj) {
        try {
            // securite : requete parametree ; le mot de passe n'est plus reecrit ici (voir updatePass)
            return executeParam("UPDATE `world_accounts` SET account = ?, banned = ?, bannedTime = ?, pseudo = ?, question = ?, logged = ?, subscribe = ? WHERE guid = ?;",
                    obj.getName(), obj.isBanned() ? 1 : 0, obj.getBannedTime(), obj.getPseudo(), obj.getQuestion(), (int) obj.getState(), obj.getSubscribe(), obj.getUUID());
        } catch (Exception e) {
            logger.error("SQL ERROR, trying rollback", e);
        }
        return false;
    }

    /** Securite : nouveau hachage du mot de passe (migration vers PBKDF2 a la connexion). */
    public boolean updatePass(int guid, String hash) {
        return executeParam("UPDATE `world_accounts` SET pass = ? WHERE guid = ?;", hash, guid);
    }

    public String exist(String nickname) {
        String name = null;
        try {
            Result result = super.getDataParam("SELECT * FROM `world_accounts` WHERE pseudo = ?;", nickname);
            if (result.resultSet.next())
                name = result.resultSet.getString("account");
            close(result);
            logger.debug("Account with pseudo {} exist", nickname);
        } catch (Exception e) {
            logger.error("Can't load account with pseudo like {}" + nickname, e);
        }
        return name;
    }

    public void resetLogged(int guid, int server) {
        try {
            executeParam("UPDATE `world_accounts` SET logged = 0 WHERE guid = ?;", guid);
            executeParam("UPDATE players SET logged = 0 WHERE server = ? AND account = ?;", server, guid);

        } catch (Exception e) {
            logger.error("SQL ERROR, trying rollback", e);
        }
    }

    public boolean isBanned(String ip) {
        boolean banned = false;
        try {
            // securite : `ip` (colonne) et non 'ip' (chaine) : le ban d'IP ne marchait jamais
            Result result = super.getDataParam("SELECT * FROM `administration_ban_ip` WHERE `ip` = ?;", ip);
            ResultSet resultSet = result.resultSet;

            if (resultSet.next())
                banned = true;

            close(result);
        } catch (Exception e) {
            logger.error("Can't know if ip {} is banned", ip);
        }
        return banned;
    }

    Account loadFromResultSet(ResultSet resultSet)
            throws SQLException {
        if (resultSet.next())
            return new Account(resultSet.getInt("guid"), resultSet.getString("account").toLowerCase(), resultSet.getString("pass"), resultSet.getString("pseudo"), resultSet.getString("question"), resultSet.getByte("logged"), resultSet.getLong("subscribe"), resultSet.getByte("banned"), resultSet.getLong("bannedTime"));
        return null;
    }
}
