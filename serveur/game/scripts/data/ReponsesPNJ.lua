-- Abrak : reponses de PNJ qui ne faisaient rien (audit du 12/12/2026).
-- Chaque entree passe avant le onTalk du PNJ. Les actions viennent de l'ancienne base (npc_reponses_actions).

local fin = function(p) p:endDialog() end

-- Affiche une autre question
local dit = function(question, reponses)
    return function(p) p:ask(question, reponses or {}) end
end

-- Lance une ancienne action du serveur (Action.java) puis ferme le dialogue
local action = function(id, params)
    return function(p)
        p:endDialog()
        p:legacyAction(id, params or "")
    end
end

local metier = function(job, reussi, rate)
    return function(p)
        if p:tryLearnJob(job) then p:ask(reussi) else p:ask(rate) end
    end
end

local va = function(map, cell)
    return function(p)
        p:teleport(map, cell)
        p:endDialog()
    end
end

local gelee = function(reponse, couleur)
    return {
        [1215] = action(507, "5"),
        [1216] = action(507, "6"),
        [reponse] = action(507, couleur),
    }
end

-- Test du Chasseur : la cuisse (2041) ne tombe que si on porte la Marque de test (2039), carte 7388
local testChasseur = function(p)
    if not p:getItem(2039) then p:addItem(2039) end
    p:endDialog()
    p:legacyAction(991, "7388,2039,101,12")
end

local mercenaire = { [1972] = dit(2371) }

local REPONSES = {
    [37] = { [79] = dit(83) },
    [60] = { [363] = fin },
    [736] = { [2686] = fin },
    [729] = { [2612] = dit(2982) },
    [741] = { [2739] = fin },  -- quete 138 : son PNJ suivant (Gemfe Labelle) n'est place nulle part
    [878] = { [3325] = dit(3789) },
    [1045] = { [4743] = dit(5628, {4748, 4747}), [4744] = dit(5629, {4749, 4750}) },
    [525] = mercenaire, [526] = mercenaire, [603] = mercenaire, [604] = mercenaire,

    -- Metiers
    [462] = { [2010] = metier(16, 2388, 1489) },
    [463] = { [358] = metier(25, 335, 336) },
    [482] = {
        [1999] = metier(11, 2390, 1489), [2001] = metier(17, 2390, 1489), [2003] = metier(20, 2390, 1489),
        [2005] = metier(14, 2390, 1489), [2007] = metier(31, 2390, 1489),
    },
    [484] = { [2017] = metier(2, 2397, 1489) },
    [503] = { [1986] = metier(13, 2393, 336), [1988] = metier(18, 2393, 336), [1990] = metier(19, 2393, 336) },
    [914] = { [353] = metier(19, 335, 336), [534] = fin },
    [1077] = { [530] = fin },
    [594] = { [2037] = function(p)
        -- Appats speciaux contre le metier de pecheur
        if p:getItem(2107) and p:tryLearnJob(36) then
            p:consumeItem(2107, 1)
            p:ask(1171)
        else
            p:endDialog()
        end
    end },
    [765] = { [2771] = function(p)
        if p:getItem(459, 20) and p:getItem(7657, 15) and p:tryLearnJob(65) then
            p:consumeItem(459, 20)
            p:consumeItem(7657, 15)
            p:ask(3153)
        else
            p:ask(3151)
        end
    end },
    [167] = { [531] = action(986, "578,1470,1471,26") },
    [168] = { [530] = action(986, "708,1469,1470,26") },
    [169] = { [534] = action(985, "1472,1473,1191,26") },
    [170] = { [532] = action(986, "1405,1471,1472,26") },
    [176] = {
        [2909] = action(997, "62,2198"), [2910] = action(997, "64,2198"), [2911] = action(997, "63,2198"),
        [2912] = action(997, "47,2198"), [2914] = action(997, "48,2198"), [2915] = action(997, "43,2198"),
        [2916] = action(997, "45,2198"), [2918] = action(997, "46,2198"), [2919] = action(997, "50,2198"),
        [2920] = action(997, "44,2198"), [2921] = action(997, "49,2198"),
    },

    -- Ile de Moon
    [153] = { [504] = action(457), [3807] = action(226) },
    [155] = { [496] = fin },
    [156] = { [488] = action(455) },
    [157] = { [482] = dit(571) },
    [444] = { [1597] = va(167, 273) },

    -- Services
    [163] = { [518] = action(102), [2591] = action(103) },
    [164] = { [527] = fin },
    [608] = { [2121] = action(510) },
    [757] = { [2761] = action(521) },
    -- 710 (Peki Peki) : voir npcs/dungeons/710_Peki_Peki.lua
    [1217] = { [7464] = function(p)
        p:endDialog()
        p:teleport(12231, 314)
        if not p:getItem(10667) then p:addItem(10667) end
    end },

    -- Combats
    [374] = gelee(1217, "4"),
    [375] = gelee(1219, "3"),
    [376] = gelee(1221, "2"),
    [377] = gelee(1223, "1"),
    [564] = {
        [1966] = testChasseur,
        [1967] = testChasseur,
        [1968] = function(p)
            -- La cuisse malodorante prouve la victoire
            if p:getItem(2041) and p:tryLearnJob(HunterJob) then
                p:consumeItem(2041, 1)
                if p:getItem(2039) then p:consumeItem(2039, 1) end
            end
            p:endDialog()
        end,
    },
}

-- Quetes simples : apporter des objets
local function quete(npcId, questId, accepte, encours, merci, apres)
    local npc = NPCS[npcId]
    local ancien = npc.onTalk
    npc.quests = {questId}
    npc.onTalk = function(self, p, answer)
        local q = QUESTS[questId]
        if q:ongoingFor(p) then
            if answer ~= 0 then p:endDialog()
            elseif q:tryCompleteBringItemObjectives(p, npcId) then p:ask(merci)
            else p:ask(encours) end
        elseif q:finishedBy(p) then
            if answer == 0 then p:ask(apres) else p:endDialog() end
        elseif accepte[answer] then
            q:startFor(p, npcId)
            p:endDialog()
            if accepte[answer] ~= true then accepte[answer](p) end
        else
            ancien(self, p, answer)
        end
    end
end

quete(740, 139, {[2721] = true}, 3055, 3054, 3056)
quete(842, 168, {
    [3116] = true,
    [3117] = function(p)
        p:legacyAction(27, "479,98|479,98|479,98|479,98|479,98|479,98|479,98|986,43:1657")
    end,
}, 3556, 3554, 3555)

for npcId, reponses in pairs(REPONSES) do
    local npc = NPCS[npcId]
    if not npc then error("ReponsesPNJ : PNJ inconnu " .. npcId) end
    local ancien = npc.onTalk
    npc.onTalk = function(self, p, answer)
        local fn = reponses[answer]
        if fn then return fn(p) end
        return ancien(self, p, answer)
    end
end
