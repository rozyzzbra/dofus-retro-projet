-- Potions d'autopilotage (Abrak 43605 / 19349 / 43604), type 12 potion ; effet gere par AbrakAutopilote.java
SET NAMES utf8;
DELETE FROM item_template WHERE id IN (43605,19349,43604);
INSERT INTO item_template (id,type,name,level,statsTemplate,pod,panoplie,prix,conditions,armesInfos,sold,avgPrice,points,exchangesObject,newPrice) VALUES
(43605,12,'Petite Potion d''autopilotage',1,'',1,-1,2500,'','',0,0,0,0,0),
(19349,12,'Potion d''autopilotage',1,'',1,-1,7500,'','',0,0,0,0,0),
(43604,12,'Grande Potion d''autopilotage',1,'',1,-1,25000,'','',0,0,0,0,0);
