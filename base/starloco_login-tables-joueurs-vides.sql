/*M!999999\- enable the sandbox mode */ 
-- MariaDB dump 10.19-11.4.14-MariaDB, for Win64 (AMD64)
--
-- Host: 127.0.0.1    Database: starloco_login
-- ------------------------------------------------------
-- Server version	11.4.14-MariaDB

/*!40101 SET @OLD_CHARACTER_SET_CLIENT=@@CHARACTER_SET_CLIENT */;
/*!40101 SET @OLD_CHARACTER_SET_RESULTS=@@CHARACTER_SET_RESULTS */;
/*!40101 SET @OLD_COLLATION_CONNECTION=@@COLLATION_CONNECTION */;
/*!40101 SET NAMES utf8 */;
/*!40103 SET @OLD_TIME_ZONE=@@TIME_ZONE */;
/*!40103 SET TIME_ZONE='+00:00' */;
/*!40014 SET @OLD_UNIQUE_CHECKS=@@UNIQUE_CHECKS, UNIQUE_CHECKS=0 */;
/*!40014 SET @OLD_FOREIGN_KEY_CHECKS=@@FOREIGN_KEY_CHECKS, FOREIGN_KEY_CHECKS=0 */;
/*!40101 SET @OLD_SQL_MODE=@@SQL_MODE, SQL_MODE='NO_AUTO_VALUE_ON_ZERO' */;
/*M!100616 SET @OLD_NOTE_VERBOSITY=@@NOTE_VERBOSITY, NOTE_VERBOSITY=0 */;

--
-- Table structure for table `administration_ban_ip`
--

DROP TABLE IF EXISTS `administration_ban_ip`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `administration_ban_ip` (
  `ip` varchar(15) CHARACTER SET latin1 COLLATE latin1_swedish_ci NOT NULL,
  PRIMARY KEY (`ip`) USING BTREE
) ENGINE=MyISAM DEFAULT CHARSET=utf8mb3 COLLATE=utf8mb3_general_ci ROW_FORMAT=DYNAMIC;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `client_rss_news`
--

DROP TABLE IF EXISTS `client_rss_news`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `client_rss_news` (
  `id` int(11) NOT NULL,
  `title_fr` varchar(50) NOT NULL DEFAULT '',
  `title_en` varchar(50) NOT NULL DEFAULT '',
  `date` bigint(20) NOT NULL,
  `icon` text NOT NULL,
  `link` text NOT NULL,
  PRIMARY KEY (`id`) USING BTREE
) ENGINE=InnoDB DEFAULT CHARSET=latin1 COLLATE=latin1_swedish_ci ROW_FORMAT=DYNAMIC;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `website_shop_objects_purchases`
--

DROP TABLE IF EXISTS `website_shop_objects_purchases`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `website_shop_objects_purchases` (
  `account` int(11) DEFAULT NULL,
  `template` int(11) DEFAULT NULL,
  `quantite` int(11) NOT NULL DEFAULT 1,
  `server` int(11) DEFAULT NULL,
  `date` datetime DEFAULT NULL
) ENGINE=MyISAM DEFAULT CHARSET=utf8mb3 COLLATE=utf8mb3_general_ci ROW_FORMAT=FIXED;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `website_shop_points_purchases`
--

DROP TABLE IF EXISTS `website_shop_points_purchases`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `website_shop_points_purchases` (
  `account` varchar(255) CHARACTER SET latin1 COLLATE latin1_swedish_ci DEFAULT NULL,
  `points` int(11) NOT NULL DEFAULT 0,
  `code` varchar(255) CHARACTER SET latin1 COLLATE latin1_swedish_ci DEFAULT NULL,
  `pays` text CHARACTER SET latin1 COLLATE latin1_swedish_ci DEFAULT NULL,
  `type` text CHARACTER SET latin1 COLLATE latin1_swedish_ci DEFAULT NULL,
  `date` datetime DEFAULT NULL
) ENGINE=MyISAM DEFAULT CHARSET=utf8mb3 COLLATE=utf8mb3_general_ci ROW_FORMAT=DYNAMIC;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `website_timeline_news`
--

DROP TABLE IF EXISTS `website_timeline_news`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `website_timeline_news` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `author` varchar(50) NOT NULL,
  `title` varchar(100) NOT NULL,
  `title_en` varchar(100) NOT NULL,
  `title_es` varchar(100) NOT NULL,
  `content` text NOT NULL,
  `content_en` text NOT NULL,
  `content_es` text NOT NULL,
  `date` datetime NOT NULL,
  `img` varchar(50) NOT NULL DEFAULT '',
  PRIMARY KEY (`id`) USING BTREE
) ENGINE=MyISAM AUTO_INCREMENT=21 DEFAULT CHARSET=latin1 COLLATE=latin1_swedish_ci ROW_FORMAT=DYNAMIC;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `website_timeline_news_comments`
--

DROP TABLE IF EXISTS `website_timeline_news_comments`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `website_timeline_news_comments` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `id_news` int(11) DEFAULT NULL,
  `username` varchar(50) DEFAULT NULL,
  `comment` varchar(255) DEFAULT NULL,
  `date` datetime DEFAULT NULL,
  PRIMARY KEY (`id`) USING BTREE
) ENGINE=InnoDB AUTO_INCREMENT=6 DEFAULT CHARSET=latin1 COLLATE=latin1_swedish_ci ROW_FORMAT=DYNAMIC;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `website_users_votes`
--

DROP TABLE IF EXISTS `website_users_votes`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `website_users_votes` (
  `ip` varchar(20) NOT NULL,
  `date` bigint(20) NOT NULL
) ENGINE=MyISAM DEFAULT CHARSET=latin1 COLLATE=latin1_swedish_ci ROW_FORMAT=DYNAMIC;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `world_accounts`
--

DROP TABLE IF EXISTS `world_accounts`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `world_accounts` (
  `guid` int(11) NOT NULL AUTO_INCREMENT,
  `account` varchar(30) DEFAULT NULL,
  `pass` text DEFAULT NULL,
  `muteTime` int(11) NOT NULL DEFAULT 0,
  `email` varchar(100) DEFAULT NULL,
  `lastIP` varchar(25) DEFAULT NULL,
  `lastConnectionDate` varchar(100) DEFAULT NULL,
  `migration` tinyint(1) NOT NULL DEFAULT 0,
  `question` varchar(100) NOT NULL DEFAULT 'supprimer ?',
  `reponse` varchar(100) NOT NULL DEFAULT 'oui',
  `pseudo` varchar(30) DEFAULT NULL,
  `banned` tinyint(4) NOT NULL DEFAULT 0,
  `bannedTime` bigint(20) NOT NULL DEFAULT 0,
  `reload_needed` tinyint(1) DEFAULT 1,
  `friends` varchar(255) DEFAULT NULL,
  `enemy` varchar(255) DEFAULT NULL,
  `points` int(11) NOT NULL DEFAULT 0,
  `logged` int(11) NOT NULL DEFAULT 0,
  `subscribe` bigint(20) NOT NULL DEFAULT 4102444800000,
  `vip` int(11) NOT NULL DEFAULT 0,
  `muteRaison` text DEFAULT NULL,
  `mutePseudo` text DEFAULT NULL,
  `lastConnectDay` text DEFAULT NULL,
  `dateRegister` varchar(10) DEFAULT NULL,
  `lastVoteIP` varchar(255) DEFAULT NULL,
  `heurevote` bigint(20) NOT NULL DEFAULT 0,
  `totalVotes` int(11) NOT NULL DEFAULT 0,
  `twitter` text DEFAULT NULL,
  `facebook` text DEFAULT NULL,
  `google` text DEFAULT NULL,
  `votes` int(11) NOT NULL DEFAULT 0,
  PRIMARY KEY (`guid`) USING BTREE,
  UNIQUE KEY `account` (`account`) USING BTREE
) ENGINE=InnoDB AUTO_INCREMENT=108 DEFAULT CHARSET=latin1 COLLATE=latin1_swedish_ci ROW_FORMAT=DYNAMIC;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `world_guilds`
--

DROP TABLE IF EXISTS `world_guilds`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `world_guilds` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `name` varchar(50) CHARACTER SET latin1 COLLATE latin1_swedish_ci NOT NULL,
  `emblem` varchar(20) CHARACTER SET latin1 COLLATE latin1_swedish_ci NOT NULL,
  `lvl` int(11) NOT NULL DEFAULT 1,
  `xp` bigint(20) NOT NULL DEFAULT 0,
  `capital` int(11) NOT NULL DEFAULT 0,
  `maxCollectors` int(11) NOT NULL DEFAULT 1,
  `spells` varchar(255) CHARACTER SET latin1 COLLATE latin1_swedish_ci NOT NULL DEFAULT '462;0|461;0|460;0|459;0|458;0|457;0|456;0|455;0|454;0|453;0|452;0|451;0|',
  `stats` varchar(255) CHARACTER SET latin1 COLLATE latin1_swedish_ci NOT NULL DEFAULT '176;100|158;1000|124;100|',
  `date` bigint(20) NOT NULL,
  PRIMARY KEY (`id`) USING BTREE,
  KEY `id` (`id`) USING BTREE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb3 COLLATE=utf8mb3_general_ci ROW_FORMAT=DYNAMIC;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `world_mounts`
--

DROP TABLE IF EXISTS `world_mounts`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `world_mounts` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `color` int(11) NOT NULL,
  `sex` int(11) NOT NULL,
  `name` varchar(30) CHARACTER SET latin1 COLLATE latin1_swedish_ci NOT NULL,
  `xp` int(11) NOT NULL,
  `level` int(11) NOT NULL,
  `endurance` int(11) NOT NULL,
  `amour` int(11) NOT NULL,
  `maturity` int(11) NOT NULL,
  `serenity` int(11) NOT NULL,
  `reproductions` int(11) NOT NULL,
  `fatigue` int(11) NOT NULL,
  `energy` int(11) NOT NULL,
  `objects` text CHARACTER SET latin1 COLLATE latin1_swedish_ci NOT NULL,
  `ancestors` varchar(50) CHARACTER SET latin1 COLLATE latin1_swedish_ci NOT NULL DEFAULT ',,,,,,,,,,,,,',
  `capacitys` varchar(50) CHARACTER SET latin1 COLLATE latin1_swedish_ci NOT NULL DEFAULT '0',
  `size` int(11) NOT NULL,
  `map` int(11) NOT NULL,
  `cell` int(11) NOT NULL,
  `owner` int(11) unsigned zerofill NOT NULL,
  `orientation` int(11) NOT NULL,
  `fecundatedDate` bigint(20) NOT NULL,
  `couple` int(11) NOT NULL,
  `savage` int(11) NOT NULL,
  PRIMARY KEY (`id`) USING BTREE,
  UNIQUE KEY `id` (`id`) USING BTREE
) ENGINE=InnoDB AUTO_INCREMENT=9 DEFAULT CHARSET=utf8mb3 COLLATE=utf8mb3_general_ci ROW_FORMAT=DYNAMIC;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `world_objects`
--

DROP TABLE IF EXISTS `world_objects`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `world_objects` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `template` int(11) NOT NULL,
  `quantity` int(11) NOT NULL,
  `position` int(11) NOT NULL,
  `stats` text CHARACTER SET latin1 COLLATE latin1_swedish_ci NOT NULL,
  `puit` int(11) NOT NULL DEFAULT 0,
  PRIMARY KEY (`id`) USING BTREE
) ENGINE=InnoDB AUTO_INCREMENT=5765 DEFAULT CHARSET=utf8mb3 COLLATE=utf8mb3_general_ci ROW_FORMAT=DYNAMIC;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `world_obvijevans`
--

DROP TABLE IF EXISTS `world_obvijevans`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `world_obvijevans` (
  `id` int(11) NOT NULL,
  `template` int(11) NOT NULL
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb3 COLLATE=utf8mb3_general_ci ROW_FORMAT=DYNAMIC;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `world_pets`
--

DROP TABLE IF EXISTS `world_pets`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `world_pets` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `template` int(11) NOT NULL,
  `lastEatDate` longtext CHARACTER SET latin1 COLLATE latin1_swedish_ci NOT NULL,
  `quantityEat` int(11) NOT NULL,
  `pdv` int(11) NOT NULL,
  `corpulence` int(11) NOT NULL,
  `isEPO` int(11) NOT NULL DEFAULT 0,
  PRIMARY KEY (`id`) USING BTREE,
  UNIQUE KEY `id` (`id`) USING BTREE
) ENGINE=InnoDB AUTO_INCREMENT=5239 DEFAULT CHARSET=utf8mb3 COLLATE=utf8mb3_general_ci ROW_FORMAT=DYNAMIC;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `world_players`
--

DROP TABLE IF EXISTS `world_players`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `world_players` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `name` varchar(30) CHARACTER SET latin1 COLLATE latin1_swedish_ci NOT NULL,
  `account` int(11) NOT NULL,
  `groupe` int(11) NOT NULL DEFAULT 0,
  `sexe` tinyint(4) NOT NULL,
  `class` smallint(6) NOT NULL,
  `color1` int(11) NOT NULL,
  `color2` int(11) NOT NULL,
  `color3` int(11) NOT NULL,
  `kamas` bigint(20) NOT NULL,
  `spellboost` int(11) NOT NULL,
  `capital` int(11) NOT NULL,
  `energy` int(11) NOT NULL DEFAULT 10000,
  `level` int(11) NOT NULL,
  `xp` bigint(20) NOT NULL DEFAULT 0,
  `size` int(11) NOT NULL,
  `gfx` int(11) NOT NULL,
  `alignement` int(11) NOT NULL DEFAULT 0,
  `honor` int(11) NOT NULL DEFAULT 0,
  `deshonor` int(11) NOT NULL DEFAULT 0,
  `alvl` int(11) NOT NULL DEFAULT 0 COMMENT 'Niveau alignement',
  `vitalite` int(11) NOT NULL DEFAULT 101,
  `force` int(11) NOT NULL DEFAULT 101,
  `sagesse` int(11) NOT NULL DEFAULT 101,
  `intelligence` int(11) NOT NULL DEFAULT 101,
  `chance` int(11) NOT NULL DEFAULT 101,
  `agilite` int(11) NOT NULL DEFAULT 101,
  `seeFriend` tinyint(4) NOT NULL DEFAULT 1,
  `seeAlign` tinyint(4) NOT NULL DEFAULT 0,
  `seeSeller` tinyint(4) NOT NULL DEFAULT 0,
  `canaux` varchar(15) CHARACTER SET latin1 COLLATE latin1_swedish_ci NOT NULL DEFAULT '*#%!pi$:?',
  `map` int(11) NOT NULL,
  `cell` int(11) NOT NULL,
  `pdvper` int(11) NOT NULL DEFAULT 100,
  `spells` text CHARACTER SET latin1 COLLATE latin1_swedish_ci NOT NULL,
  `objets` text CHARACTER SET latin1 COLLATE latin1_swedish_ci NOT NULL,
  `storeObjets` text CHARACTER SET latin1 COLLATE latin1_swedish_ci NOT NULL,
  `savepos` varchar(20) CHARACTER SET latin1 COLLATE latin1_swedish_ci NOT NULL DEFAULT '10298,314',
  `zaaps` varchar(250) CHARACTER SET latin1 COLLATE latin1_swedish_ci NOT NULL DEFAULT '',
  `jobs` text CHARACTER SET latin1 COLLATE latin1_swedish_ci NOT NULL DEFAULT '',
  `mountxpgive` int(11) NOT NULL DEFAULT 0,
  `mount` int(11) NOT NULL DEFAULT -1,
  `title` int(11) NOT NULL DEFAULT 0,
  `wife` int(11) NOT NULL DEFAULT 0,
  `morphMode` text CHARACTER SET latin1 COLLATE latin1_swedish_ci DEFAULT NULL,
  `emotes` varchar(500) CHARACTER SET latin1 COLLATE latin1_swedish_ci DEFAULT '',
  `prison` bigint(20) NOT NULL DEFAULT 0,
  `server` int(11) NOT NULL,
  `logged` int(11) DEFAULT 0,
  `allTitle` varchar(500) CHARACTER SET latin1 COLLATE latin1_swedish_ci DEFAULT NULL,
  `parcho` varchar(50) CHARACTER SET latin1 COLLATE latin1_swedish_ci DEFAULT NULL,
  `timeDeblo` bigint(20) DEFAULT NULL,
  `noall` tinyint(4) NOT NULL DEFAULT 0,
  `cms_view_armor` tinyint(1) DEFAULT 0,
  `cms_message` varchar(255) DEFAULT 'Aucun message',
  `cms_price` int(11) DEFAULT 0,
  `cms_on_market` tinyint(1) DEFAULT 0,
  `deadInformation` varchar(255) NOT NULL DEFAULT '0,0,0,0',
  `deathCount` int(11) NOT NULL DEFAULT 0,
  `totalKills` int(11) NOT NULL DEFAULT 0,
  `revive` tinyint(4) NOT NULL DEFAULT 0,
  PRIMARY KEY (`id`) USING BTREE,
  KEY `idx_account_server` (`account`,`server`),
  KEY `idx_name` (`name`)
) ENGINE=InnoDB AUTO_INCREMENT=10010 DEFAULT CHARSET=utf8mb3 COLLATE=utf8mb3_general_ci ROW_FORMAT=DYNAMIC;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `world_players_quests`
--

DROP TABLE IF EXISTS `world_players_quests`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `world_players_quests` (
  `id` int(11) NOT NULL AUTO_INCREMENT,
  `quest` int(11) NOT NULL,
  `finish` int(11) NOT NULL,
  `player` int(11) NOT NULL,
  `stepsValidation` text CHARACTER SET latin1 COLLATE latin1_swedish_ci DEFAULT NULL,
  PRIMARY KEY (`id`) USING BTREE
) ENGINE=InnoDB DEFAULT CHARSET=utf8mb3 COLLATE=utf8mb3_general_ci ROW_FORMAT=DYNAMIC;
/*!40101 SET character_set_client = @saved_cs_client */;

--
-- Table structure for table `world_pubs`
--

DROP TABLE IF EXISTS `world_pubs`;
/*!40101 SET @saved_cs_client     = @@character_set_client */;
/*!40101 SET character_set_client = utf8mb4 */;
CREATE TABLE `world_pubs` (
  `data` text CHARACTER SET utf8mb3 COLLATE utf8mb3_general_ci NOT NULL,
  `server` int(11) NOT NULL DEFAULT 1
) ENGINE=InnoDB DEFAULT CHARSET=latin1 COLLATE=latin1_swedish_ci ROW_FORMAT=DYNAMIC;
/*!40101 SET character_set_client = @saved_cs_client */;
/*!40103 SET TIME_ZONE=@OLD_TIME_ZONE */;

/*!40101 SET SQL_MODE=@OLD_SQL_MODE */;
/*!40014 SET FOREIGN_KEY_CHECKS=@OLD_FOREIGN_KEY_CHECKS */;
/*!40014 SET UNIQUE_CHECKS=@OLD_UNIQUE_CHECKS */;
/*!40101 SET CHARACTER_SET_CLIENT=@OLD_CHARACTER_SET_CLIENT */;
/*!40101 SET CHARACTER_SET_RESULTS=@OLD_CHARACTER_SET_RESULTS */;
/*!40101 SET COLLATION_CONNECTION=@OLD_COLLATION_CONNECTION */;
/*M!100616 SET NOTE_VERBOSITY=@OLD_NOTE_VERBOSITY */;

-- Dump completed
