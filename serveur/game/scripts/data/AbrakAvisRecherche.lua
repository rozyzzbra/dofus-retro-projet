-- Abrak : avis de recherche. Les quetes (Wanted.lua, garde d'Astrub 606) existaient,
-- mais aucun bandit recherche n'apparaissait sur une carte. Chacun est pose seul, sans aggro,
-- sur une carte autour d'Astrub (case libre au hasard) et reapparait apres sa mort.
-- Le butin (objet de capture) ne tombe que si la quete est en cours (table drops, action 4).
local bandits = {
    -- sud d'Astrub
    {map = 7369, mob = 463}, -- Fouduglen l'Ecureuil (niv. 5)     [1,-13]
    {map = 7385, mob = 460}, -- Frakacia Leukocytine (niv. 20)    [2,-13]
    {map = 7401, mob = 550}, -- Rok Gnorok (niv. 24)              [3,-13]
    {map = 7417, mob = 446}, -- Aermyne 'Braco' Scalptaras (50)   [4,-13]
    {map = 8534, mob = 555}, -- Zatoishwan (niv. 150)             [2,-12]
    -- nord d'Astrub
    {map = 7391, mob = 462}, -- Ogivol Scarlarcin (niv. 50)       [3,-23]
    {map = 7390, mob = 554}, -- Marzwel le Gobelin (niv. 50)      [3,-24]
    {map = 7375, mob = 464}, -- Brumen Tinctorias (niv. 58)       [2,-23]
    {map = 7374, mob = 481}, -- Qil Bil (niv. 62)                 [2,-24]
    {map = 7359, mob = 552}, -- Musha l'Oni (niv. 80)             [1,-23]
    {map = 7358, mob = 459}, -- Padgref Demoel (niv. 126)         [1,-24]
}

for _, b in ipairs(bandits) do
    local map = MAPS[b.map]
    if map then
        map.staticGroups = map.staticGroups or {}
        table.insert(map.staticGroups, {-1, {{b.mob, {1}}}})
    end
end
