-- Quetes reconstruites d'apres l'ancienne base et les textes du client.

-- 139 : De la viande de Dragodinde pour la tablee d'Allister (Haraquiri)
local qs253 = QuestStep(253, 3053)
qs253.objectives = { BringItemObjective(526, 740, 2014, 25) }
qs253.rewardFn = function(p)
    p:addXP(5000)
    p:modKamas(2500)
    p:addItem(10384, 15)
end
Quest(139, {qs253})

-- 168 : Manque de peaux (Bworkepik)
local qs330 = QuestStep(330, 3551)
qs330.objectives = { BringItemObjective(699, 842, 2264, 22) }
qs330.rewardFn = QuestBasicReward(45000, 30000)
Quest(168, {qs330})

-- 230 : Le Gardien du Pont de la Mort
local qs421 = QuestStep(421, 4115)
qs421.objectives = { GenericQuestObjective(940, {}) }
qs421.rewardFn = QuestBasicReward(30000, 0)
Quest(230, {qs421})
