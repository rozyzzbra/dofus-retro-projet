-- Init script for static data VM

---@type table<fun>
POST_INITS = {}

-- Load constant data
requireReload("data/AdminCommands")
requireReload("data/AdminGroups")
requireReload("data/Breed")
requireReload("data/ExchangeActions")
requireReload("data/Experience")
requireReload("data/FightTypes")
requireReload("data/GearSlots")
requireReload("data/Animations")
requireReload("data/InteractiveObjects")
requireReload("data/Jobs")
requireReload("data/ObjectiveTypes")
requireReload("data/Skills")

-- Define classes
requireReload("models/NPC")
requireReload("models/MapDef")
requireReload("models/Quest")
requireReload("models/QuestObjectives")
requireReload("models/InteractiveObjectDef")

-- Load instances
loadPack("data/animations")
loadPack("data/objects") -- Always load after animations
loadPack("data/skills") -- Always load after objects
loadPack("data/npcs")
loadPack("data/maps")
loadPack("data/quests")
loadPack("data/dungeons") -- Always load after maps
requireReload("data/AbrakDonjons") -- Abrak : 3 salles + boss niveau max
requireReload("data/SerreRoyalmouth") -- Frigost : donjon Serre du Royalmouth (120)
requireReload("data/FrigostAcces") -- Frigost : Capitaine Ardier, bateau Baie de Cania <-> Frigost
requireReload("data/SakaiAcces") -- cartes reprises d'Abrak (sakai) : passeur
requireReload("data/VulkaniaAcces") -- cartes reprises d'Abrak (vulkania) : passeur
requireReload("data/AntichambreGloursons") -- Frigost : donjon Antichambre des Gloursons (Glourseleste)
requireReload("data/CavernesKolosso") -- Frigost : donjon Cavernes du Kolosso (Kolosso, Professeur Xa)
requireReload("data/AquadomeMerkator") -- donjon Aquadome de Merkator (Merkator, niveau 200)
requireReload("data/HellMina") -- donjon Antre d'Hell Mina (comme Abrak, boss niveau 400)
requireReload("data/MineSakai") -- donjon Mine de Sakai (Grolloum, niveau 190)
requireReload("data/CartesLainu") -- Lainu Prof : classeur de cartes, recycleur, quete (Abrak)
requireReload("data/KosmeTik") -- Kosme Tik : PNJ de test, donne 22 cosmetiques Abrak

-- Load other gameplay features
requireReload("data/Dopples")
requireReload("data/ReponsesPNJ") -- Abrak : reponses de PNJ reparees
requireReload("data/Wanted")
requireReload("data/AbrakAvisRecherche") -- Abrak : bandits recherches autour d'Astrub


-- Load event handlers
loadPack("eventhandlers")

-- Register Maps to Java
for _, map in pairs(MAPS) do
    RegisterMapDef(map)
end

-- Run POST_INITS handlers
for _, fn in ipairs(POST_INITS) do
    fn()
end
