-- =====================================================================================
-- Migration persistance (audits 2-consistance C1/M3, 3-performances C1/M4) : base starloco_login
-- Tables d'etat des joueurs en InnoDB (transactions, verrous de ligne, reprise apres arret brutal)
-- + index manquants.
--
-- A FAIRE AVANT : serveur de jeu ARRETE, puis sauvegarde complete de la base :
--   mariadb-dump --defaults-extra-file=secrets\client-root.cnf --single-transaction --routines starloco_login > sauvegarde_login.sql
-- Puis : mariadb --defaults-extra-file=secrets\client-root.cnf starloco_login < 2026-12-persistance-1-login.sql
-- Le script peut etre relance : seule l'etape 4 echoue alors (deja faite).
-- =====================================================================================

-- 1. Verifications (doivent renvoyer 0 ligne ; sinon corriger a la main avant de continuer).
--    Objets en double (meme id) : impossible normalement (index unique existant).
SELECT id, COUNT(*) AS n FROM world_objects GROUP BY id HAVING n > 1;

-- 2. Passage en InnoDB. ROW_FORMAT=DYNAMIC car InnoDB refuse ROW_FORMAT=FIXED (world_obvijevans).
ALTER TABLE `world_accounts`       ENGINE=InnoDB ROW_FORMAT=DYNAMIC;
ALTER TABLE `world_players`        ENGINE=InnoDB ROW_FORMAT=DYNAMIC;
ALTER TABLE `world_objects`        ENGINE=InnoDB ROW_FORMAT=DYNAMIC;
ALTER TABLE `world_mounts`         ENGINE=InnoDB ROW_FORMAT=DYNAMIC;
ALTER TABLE `world_guilds`         ENGINE=InnoDB ROW_FORMAT=DYNAMIC;
ALTER TABLE `world_pets`           ENGINE=InnoDB ROW_FORMAT=DYNAMIC;
ALTER TABLE `world_obvijevans`     ENGINE=InnoDB ROW_FORMAT=DYNAMIC;
ALTER TABLE `world_players_quests` ENGINE=InnoDB ROW_FORMAT=DYNAMIC;

-- 3. Index pour les requetes du jeu :
--    PlayerData.loadByAccountId : WHERE account = ? AND server = ?   (connexion / choix du perso)
--    PlayerData.exist / abrakCompteDuPerso : WHERE name LIKE ?       (creation de perso, commandes)
ALTER TABLE `world_players` ADD INDEX IF NOT EXISTS `idx_account_server` (`account`, `server`);
ALTER TABLE `world_players` ADD INDEX IF NOT EXISTS `idx_name` (`name`);

-- 4. world_objects : la cle unique `guid` devient la cle primaire (InnoDB range les lignes par cle primaire).
--    Si le script est relance, cette ligne echoue (« Multiple primary key defined ») : sans consequence, c'est deja fait.
ALTER TABLE `world_objects` DROP INDEX IF EXISTS `guid`, ADD PRIMARY KEY (`id`);

-- 5. Controle : toutes ces tables doivent afficher InnoDB.
SELECT TABLE_NAME, ENGINE FROM information_schema.TABLES
WHERE TABLE_SCHEMA = DATABASE()
  AND TABLE_NAME IN ('world_accounts','world_players','world_objects','world_mounts','world_guilds','world_pets','world_obvijevans','world_players_quests');
