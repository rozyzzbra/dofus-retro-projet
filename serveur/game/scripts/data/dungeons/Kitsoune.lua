-- Donjon des Kitsounes : genere depuis game.sql (mobgroups_fix + endfight_action)
local mapInfos = {}
mapInfos[8303] = {groupCell = 267, group = {
    {523, {5}},
    {530, {4}},
    {530, {4}},
}, winDest = {8304,359}}
mapInfos[8304] = {groupCell = 221, group = {
    {523, {5}},
    {523, {5}},
    {530, {4}},
    {530, {4}},
    {531, {3}},
    {531, {3}},
}, winDest = {8310,395}}
mapInfos[8306] = {groupCell = 181, group = {
    {523, {5}},
    {531, {3}},
    {530, {4}},
    {532, {4}},
}, winDest = {8313,394}}
mapInfos[8311] = {groupCell = 311, group = {
    {523, {5}},
    {531, {3}},
    {530, {4}},
    {532, {4}},
}, winDest = {8313,394}}
mapInfos[8310] = {groupCell = 268, group = {
    {523, {5}},
    {531, {3}},
    {530, {4}},
    {532, {4}},
}, winDest = {8313,394}}
mapInfos[8313] = {groupCell = 183, group = {
    {523, {2}},
    {523, {2}},
    {530, {2}},
    {532, {4}},
    {531, {3}},
    {531, {3}},
}, winDest = {8305,380}}
mapInfos[8305] = {groupCell = 237, group = {
    {523, {1}},
    {523, {1}},
    {530, {1}},
    {530, {1}},
    {532, {1}},
    {532, {1}},
    {531, {1}},
    {531, {1}},
}, winDest = {8314,403}}
mapInfos[8314] = {groupCell = 269, group = {
    {568, {1, 2, 3, 4, 5}},
    {523, {2}},
    {531, {5}},
    {530, {2}},
    {532, {1}},
}, winDest = {8317,403}}

for k, v in pairs(mapInfos) do
    local map = MAPS[k]
    if map then
        if v.winDest then map.onFightEnd[PVMFightType] = fightEndTeleportWinnerPlayer(v.winDest[1], v.winDest[2]) end
        map.staticGroups = {{v.groupCell, v.group}}
    end
end
