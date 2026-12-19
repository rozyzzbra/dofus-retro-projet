-- recettes des clefs de Frigost (creations/donjons/frigost/clefs_monstres/clefs_monstres.py)
SET NAMES utf8;
DELETE FROM crafts WHERE id IN (11174,11180,11181);
INSERT INTO crafts (id,craft) VALUES (11174,'20416*2;20414*2;20412*2;20410*2;8498*2;1801*2;7059*2;405*2');
INSERT INTO crafts (id,craft) VALUES (11180,'11924*2;11927*2;11925*2;11919*2;11922*2;8498*2;602*2;594*3');
INSERT INTO crafts (id,craft) VALUES (11181,'20421*2;20423*2;20429*2;20425*2;20430*2;8498*2;602*2;594*3');
UPDATE jobs_data SET crafts=CONCAT('171;11174,', SUBSTRING(crafts,5)) WHERE id=65 AND crafts LIKE '171;%' AND CONCAT(',',REPLACE(REPLACE(crafts,';',','),'|',','),',') NOT LIKE '%,11174,%';
UPDATE jobs_data SET crafts=CONCAT('171;11180,', SUBSTRING(crafts,5)) WHERE id=65 AND crafts LIKE '171;%' AND CONCAT(',',REPLACE(REPLACE(crafts,';',','),'|',','),',') NOT LIKE '%,11180,%';
UPDATE jobs_data SET crafts=CONCAT('171;11181,', SUBSTRING(crafts,5)) WHERE id=65 AND crafts LIKE '171;%' AND CONCAT(',',REPLACE(REPLACE(crafts,';',','),'|',','),',') NOT LIKE '%,11181,%';
