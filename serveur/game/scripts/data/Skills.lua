local GATHER_SKILL_BASE_DURATION = 12000

---@type table<number, fun(p:Player, cellId:number)>
SKILLS = {}

---@class SkillRequirements
---@field jobID number
---@field jobLvl number
---@field toolIDs number[]
---@field toolType number

---@class GatherJobSkillDef
---@field id number
---@field obj InteractiveObjectDef
---@field minLvl number
---@field itemID number
---@field rewardFn fun(p):table{number, ItemStack}
---@field xp number
---@field respawn number[2]

---@param p Player
---@param requirements SkillRequirements
---@return boolean passed
local function checkRequirements(p, requirements)
    if not requirements then return true end

    local jobLvl = 0
    if requirements.jobID then
        jobLvl = p:jobLevel(requirements.jobID)
        -- Doesn't know the job
        -- TODO: Chat message ?
        if jobLvl == 0 then
            print("PLAYER DOESN'T KNOW JOB")
            return false end
    end

    if requirements.jobLvl and jobLvl < requirements.jobLvl then
        print("PLAYER TOO LOW LEVEL AT JOB")
        -- Not high level enough
        -- TODO: Chat message ?
        return false
    end

    -- Choix du joueur : aucun outil requis pour aucun metier (chasseur compris)
    if true then return true end
    local tool = p:gearAt(WeaponSlot)
    if (requirements.toolIDs or requirements.toolType) and not tool then
        return false
    end
    if requirements.toolIDs and not table.contains(requirements.toolIDs, tool:id()) then
        print("WRONG TOOL FOR JOB")
        -- Wrong tool
        -- TODO: Chat message ?
        return false
    end

    if requirements.toolType and tool:type() ~= requirements.toolType then
        print("WRONG TOOL TYPE FOR JOB")
        -- Wrong tool
        -- TODO: Chat message ?
        return false
    end

    return true
end

---@alias GatherRewardFn fun(p:Player)
---@alias GatherDurationFn fun(p:Player):number

---@param skillId number
---@param requirements SkillRequirements
---@param ingredientCountFn fun(p:Player):number
function registerCraftSkill(skillId,  requirements, ingredientCountFn)
    -- Choix du joueur : aucun outil pour crafter / forgemager, sauf le chasseur
    if requirements then
        requirements = {jobID = requirements.jobID, jobLvl = requirements.jobLvl}
    end
    SKILLS[skillId] = function(p, cellId)
        if not checkRequirements(p, requirements) then return end

        -- Animation
        local map = p:map()

        if map:getAnimationState(cellId) == AnimStates.READY then
            -- Official: sends LOCKED(F=2) then IN_USE (F=3) in the same packet
            -- Official: sends READYING(F=5) after ~55 seconds

            -- map:setAnimationState(cellId, AnimStates.LOCKED)
            map:setAnimationState(cellId, AnimStates.IN_USE)
            World:delayForMs(55000, function()
                map:setAnimationState(cellId, AnimStates.READYING)
            end)
        end

        local countFn = ingredientCountFn or (requirements and requirements.jobID and ingredientsForCraftJob(requirements.jobID)) or function() return 2 end
        return p:useCraftSkill(skillId, math.floor(countFn(p)))
    end
end

---@param minTime number
---@param maxTime number
---@return fun():number
function respawnBetweenMillis(minTime, maxTime)
    return function()
        return math.random(minTime, maxTime)
    end
end

---@param skillId number
---@param durationFn GatherDurationFn
---@param rewardFn GatherRewardFn
---@param respawnIntervalFn fun():number
---@param requirements SkillRequirements
function registerGatherSkill(skillId, actorAnimID, durationFn, rewardFn, respawnIntervalFn, requirements)
    ---@param p Player
    SKILLS[skillId] = function(p, cellId)
        if not checkRequirements(p, requirements) then return end

        local map = p:map()
        if map:getAnimationState(cellId) ~= AnimStates.READY then
            print("OBJECT NOT READY")
            -- TODO: Chat message ?
            return
        end

        map:setAnimationState(cellId, AnimStates.LOCKED)
        p:setExchangeAction(UsingObjectAction)

        local duration = durationFn(p)

        -- Actor animation
        local actionParams = tostring(cellId)..","..tostring(duration)
        if actorAnimID then
            actionParams = actionParams .. "," .. tostring(actorAnimID)
        end
        p:map():sendAction(p, 0, 501, actionParams)

        World:delayForMs(duration, function()
            -- Done Gathering, reward
            rewardFn(p)

            -- animate object
            map:setAnimationState(cellId, AnimStates.IN_USE)

            p:clearExchangeAction(UsingObjectAction)
            -- Respawn
            if not respawnIntervalFn then return end

            local respawnDelay = respawnIntervalFn()
            World:delayForMs(respawnDelay, function()
                if map:getAnimationState(cellId) ~= AnimStates.NOT_READY then return end

                map:setAnimationState(cellId, AnimStates.READYING)
            end)
        end)
    end
end

---@param p Player
---@param itemID number
---@param quantity number
function gatherSkillAddItem(p, itemID, quantity)
    p:addItem(itemID, quantity)
    p:showReceivedItem(p:id(), quantity)
end

-- Abrak : pendant une recolte, des le niveau 20 du metier, 10 pour cent de chances d'etre agresse
-- par le protecteur de la ressource (grade selon le niveau du metier). Liste reprise de JobConstant.JOB_PROTECTORS.
local ABRAK_PROTECTEURS = {[289]=684, [303]=711, [312]=693, [313]=702, [350]=700, [380]=707, [395]=706, [400]=685, [401]=687, [405]=691, [421]=704, [423]=688, [425]=692, [428]=705, [441]=694, [442]=695, [443]=696, [444]=698, [445]=697, [446]=701, [449]=722, [460]=714, [461]=718, [470]=724, [471]=717, [472]=782, [473]=712, [474]=721, [476]=713, [532]=689, [533]=686, [593]=708, [594]=709, [598]=729, [600]=735, [602]=739, [603]=728, [607]=727, [1671]=686, [1749]=732, [1750]=731, [1757]=730, [1759]=730, [1779]=736, [1782]=726, [1784]=737, [1788]=737, [1790]=726, [1792]=736, [1794]=733, [1796]=733, [1799]=735, [1801]=738, [1803]=738, [1805]=734, [1807]=734, [1844]=727, [1846]=727, [1847]=732, [1853]=739, [2018]=684, [2021]=687, [2026]=688, [2029]=689, [2032]=685, [2035]=692, [2357]=716, [2358]=715, [7013]=719, [7014]=725, [7016]=723, [7018]=690, [7032]=699, [7033]=703, [7059]=710, [7925]=720}

function abrakAgressionRecolte(p, jobID, itemID)
    local lvl = p:jobLevel(jobID)
    if lvl < 20 then return end
    local mob = ABRAK_PROTECTEURS[itemID]
    if not mob or math.random(1, 100) > 10 then return end
    local grade = (lvl < 40 and 1) or (lvl < 80 and 2) or (lvl < 120 and 3) or (lvl < 160 and 4) or 5
    local carte = p:mapID()
    World:delayForMs(600, function()
        -- le serveur refuse deja si le joueur est en combat ; on ne lance rien s'il a change de carte
        pcall(function()
            if p:mapID() == carte then p:forceFight({-1, {{mob, {grade}}}}) end
        end)
    end)
end

---@param jobID number
---@param toolInfo table<>
---@param skills GatherJobSkillDef[]
function registerGatherJobSkills(jobID, toolInfo, skills)
    for _, sk in pairs(skills) do
        local durationForPlayer = function(p)
            local lvlDiff = p:jobLevel(jobID) - sk.minLvl
            return GATHER_SKILL_BASE_DURATION - 100 * lvlDiff
        end

        ---@param p Player
        local rewardFn = function(p)
            local lvlDiff = p:jobLevel(jobID) - sk.minLvl
            local quantity = math.random(1, 2 + math.floor(lvlDiff / 5))

            local itemID = sk.itemID
            local xp = sk.xp
            if sk.rewardFn then
                local rXp, rStack = sk:rewardFn(p)
                xp = rXp
                itemID = rStack.itemID
                quantity = rStack.quantity
            end

            gatherSkillAddItem(p, itemID, quantity)
            if xp >0 then p:addJobXP(jobID, xp) end
            abrakAgressionRecolte(p, jobID, itemID)
        end


        local req = {jobID = jobID, jobLvl =  sk.minLvl}
        if toolInfo.toolType then req.toolType = toolInfo.toolType end
        if toolInfo.toolID then req.toolID = toolInfo.toolID end

        registerGatherSkill(
            sk.id,
            nil,
            durationForPlayer,
            rewardFn,
            respawnBetweenMillis(sk.respawn[1], sk.respawn[2]),
            req
        )
    end
end

---@param jobID number
function ingredientsForCraftJob(jobID)
    ---@param p Player
    return function(p)
        local lvl = p:jobLevel(jobID)

        if lvl == 100 then return 9
        elseif lvl < 10 then return 2
        else return lvl/20 + 4 end
    end
end

function successRateForCraftJob(jobID)
    ---@param p Player
    return function(p)
        local lvl = p:jobLevel(jobID)

        if lvl == 100 then  return 99
        elseif lvl < 10 then return 50
        else return 54 + ((lvl / 10) - 1) * 5 end
    end
end
