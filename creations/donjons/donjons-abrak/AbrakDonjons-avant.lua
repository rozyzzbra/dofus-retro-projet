-- Abrak : donjons raccourcis a 3 salles + boss, boss toujours au grade max.
-- Charge apres data/dungeons (voir Data.lua). Pour annuler : retirer la ligne requireReload("data/AbrakDonjons") de Data.lua.

-- salle (3e) -> destination apres victoire : salle du boss, ou sortie de la derniere salle
local raccourcis = {
    [1769] = {1774, 394},
    [1785] = {1795, 394},
    [2075] = {2083, 409},
    [2094] = {2163, 366},
    [2112] = {2119, 191},
    [8290] = {8286, 422},
    [8322] = {8331, 273},
    [8723] = {10234, 437},
    [8981] = {9716, 438},
    [9582] = {9588, 407},
    [9656] = {9646, 408},
    [9758] = {9760, 403},
    [9770] = {9774, 276},
    [9780] = {9784, 436},
    [10019] = {10025, 73},
    [10100] = {10109, 450},
    [10143] = {10149, 273},
    [10158] = {10164, 193},
    [10192] = {10198, 450},
    [10202] = {10212, 50},
    [10809] = {10812, 216},
    [11074] = {11235, 170},
    [11075] = {11079, 453},
    [11095] = {10812, 216},
    [11113] = {11133, 247},
    [11263] = {11267, 418},
    [11881] = {11886, 231},
    [11945] = {11951, 73},
    [11955] = {11961, 73},
    [11967] = {11969, 366},
    [11972] = {11970, 324},
}

for mapId, dest in pairs(raccourcis) do
    local map = MAPS[mapId]
    if map then
        map.onFightEnd[PVMFightType] = fightEndTeleportWinnerPlayer(dest[1], dest[2])
    end
end

-- monstres boss (monsters.isBoss = 1)
local boss = {}
for _, id in ipairs({58, 85, 86, 107, 113, 121, 147, 173, 180, 182, 226, 230, 232, 252, 257, 289, 382, 423, 430, 457, 478, 499, 568, 605, 612, 669, 670, 780, 792, 797, 799, 800, 827, 831, 832, 854, 872, 874, 928, 939, 940, 943, 1001, 1027, 1045, 1051, 1071, 1072, 1085, 1086, 1087, 1159, 1170, 1179, 1184, 1185, 1186, 1187, 1188, 1194, 1195, 1196, 1197, 2772, 2786, 2793, 2802, 2819, 2821, 2836, 2837, 2838, 2839}) do boss[id] = true end

local fait = {}
for _, map in pairs(MAPS) do
    if map.staticGroups then
        for _, sg in ipairs(map.staticGroups) do
            local groupe = sg[2]
            if type(groupe) == "table" and not fait[groupe] then
                fait[groupe] = true
                for _, m in ipairs(groupe) do
                    if type(m) == "table" and boss[m[1]] and type(m[2]) == "table" and #m[2] > 1 then
                        local max = m[2][1]
                        for _, g in ipairs(m[2]) do if g > max then max = g end end
                        m[2] = {max}
                    end
                end
            end
        end
    end
end
