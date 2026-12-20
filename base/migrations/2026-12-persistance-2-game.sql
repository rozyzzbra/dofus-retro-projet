-- =====================================================================================
-- Migration persistance (audits 2-consistance C1/M3, 3-performances C1/M4) : base starloco_game
-- Tables d'etat des joueurs en InnoDB + cle primaire sur `banks` (avant : aucune cle, WHERE id = balayage complet).
--
-- A FAIRE AVANT : serveur de jeu ARRETE, puis sauvegarde complete de la base :
--   mariadb-dump --defaults-extra-file=secrets\client-root.cnf --single-transaction --routines starloco_game > sauvegarde_game.sql
-- Puis : mariadb --defaults-extra-file=secrets\client-root.cnf starloco_game < 2026-12-persistance-2-game.sql
-- =====================================================================================

-- 1. Verification : banques en double (doit renvoyer 0 ligne).
--    S'il y en a : le jeu ne lit que la premiere ligne trouvee. Comparer les lignes
--    (SELECT * FROM banks WHERE id = ...), garder la bonne, supprimer les autres, PUIS relancer ce script.
--    Sinon l'ajout de la cle primaire (etape 3) echoue, sans rien casser.
SELECT id, COUNT(*) AS n FROM banks GROUP BY id HAVING n > 1;

-- 2. Passage en InnoDB (coffres et houses le sont deja). ROW_FORMAT=DYNAMIC : InnoDB refuse FIXED (auctions).
ALTER TABLE `banks`          ENGINE=InnoDB ROW_FORMAT=DYNAMIC;
ALTER TABLE `guild_members`  ENGINE=InnoDB ROW_FORMAT=DYNAMIC;
ALTER TABLE `hdvs_items`     ENGINE=InnoDB ROW_FORMAT=DYNAMIC;
ALTER TABLE `percepteurs`    ENGINE=InnoDB ROW_FORMAT=DYNAMIC;
ALTER TABLE `auctions`       ENGINE=InnoDB ROW_FORMAT=DYNAMIC;
ALTER TABLE `gifts`          ENGINE=InnoDB ROW_FORMAT=DYNAMIC;
ALTER TABLE `mountpark_data` ENGINE=InnoDB ROW_FORMAT=DYNAMIC;
ALTER TABLE `coffres`        ENGINE=InnoDB;

-- 3. Cle primaire de `banks` (BankData : WHERE id = ?). Si le script est relance, cette ligne echoue
--    (« Multiple primary key defined ») : sans consequence, c'est deja fait.
ALTER TABLE `banks` ADD PRIMARY KEY (`id`);

-- 4. Controle.
SELECT TABLE_NAME, ENGINE FROM information_schema.TABLES
WHERE TABLE_SCHEMA = DATABASE()
  AND TABLE_NAME IN ('banks','guild_members','hdvs_items','percepteurs','auctions','gifts','mountpark_data','coffres');
SHOW INDEX FROM `banks`;
