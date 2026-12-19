local npc = Npc(297, 9005)
--TODO: Lié à la quête d'Alignement 64 Bonta & Brâkm:ar
npc.accessories = {0, 0, 0, 7519, 0}

npc.sales = {
    {item = 8319},
    {item = 8316},
    {item = 8318},
    {item = 8317},
    {item = 2092},
    {item = 7529},
    {item = 7530},
    {item = 7528},
    {item = 7531},
    {item = 2091},
    {item = 2093},
    {item = 2239}
}

-- Fantome de familier + Poudre d'Eniripsa (2239) => familier
npc.barters = {
    {to = {itemID = 1711, quantity = 1}, from = {{itemID = 2239, quantity = 1}, {itemID = 7536, quantity = 1}}},
    {to = {itemID = 1728, quantity = 1}, from = {{itemID = 2239, quantity = 1}, {itemID = 7537, quantity = 1}}},
    {to = {itemID = 1748, quantity = 1}, from = {{itemID = 2239, quantity = 1}, {itemID = 7538, quantity = 1}}},
    {to = {itemID = 2074, quantity = 1}, from = {{itemID = 2239, quantity = 1}, {itemID = 7539, quantity = 1}}},
    {to = {itemID = 2075, quantity = 1}, from = {{itemID = 2239, quantity = 1}, {itemID = 7540, quantity = 1}}},
    {to = {itemID = 2076, quantity = 1}, from = {{itemID = 2239, quantity = 1}, {itemID = 7541, quantity = 1}}},
    {to = {itemID = 2077, quantity = 1}, from = {{itemID = 2239, quantity = 1}, {itemID = 7542, quantity = 1}}},
    {to = {itemID = 6604, quantity = 1}, from = {{itemID = 2239, quantity = 1}, {itemID = 7543, quantity = 1}}},
    {to = {itemID = 6716, quantity = 1}, from = {{itemID = 2239, quantity = 1}, {itemID = 7544, quantity = 1}}},
    {to = {itemID = 6978, quantity = 1}, from = {{itemID = 2239, quantity = 1}, {itemID = 7545, quantity = 1}}},
    {to = {itemID = 7414, quantity = 1}, from = {{itemID = 2239, quantity = 1}, {itemID = 7546, quantity = 1}}},
    {to = {itemID = 7415, quantity = 1}, from = {{itemID = 2239, quantity = 1}, {itemID = 7547, quantity = 1}}},
    {to = {itemID = 7518, quantity = 1}, from = {{itemID = 2239, quantity = 1}, {itemID = 7548, quantity = 1}}},
    {to = {itemID = 7519, quantity = 1}, from = {{itemID = 2239, quantity = 1}, {itemID = 7549, quantity = 1}}},
    {to = {itemID = 7520, quantity = 1}, from = {{itemID = 2239, quantity = 1}, {itemID = 7550, quantity = 1}}},
    {to = {itemID = 7522, quantity = 1}, from = {{itemID = 2239, quantity = 1}, {itemID = 7551, quantity = 1}}},
    {to = {itemID = 7524, quantity = 1}, from = {{itemID = 2239, quantity = 1}, {itemID = 8885, quantity = 1}}},
    {to = {itemID = 7703, quantity = 1}, from = {{itemID = 2239, quantity = 1}, {itemID = 7721, quantity = 1}}},
    {to = {itemID = 7704, quantity = 1}, from = {{itemID = 2239, quantity = 1}, {itemID = 7722, quantity = 1}}},
    {to = {itemID = 7705, quantity = 1}, from = {{itemID = 2239, quantity = 1}, {itemID = 7723, quantity = 1}}},
    {to = {itemID = 7706, quantity = 1}, from = {{itemID = 2239, quantity = 1}, {itemID = 7724, quantity = 1}}},
    {to = {itemID = 7707, quantity = 1}, from = {{itemID = 2239, quantity = 1}, {itemID = 7725, quantity = 1}}},
    {to = {itemID = 7708, quantity = 1}, from = {{itemID = 2239, quantity = 1}, {itemID = 7726, quantity = 1}}},
    {to = {itemID = 7709, quantity = 1}, from = {{itemID = 2239, quantity = 1}, {itemID = 7727, quantity = 1}}},
    {to = {itemID = 7710, quantity = 1}, from = {{itemID = 2239, quantity = 1}, {itemID = 7728, quantity = 1}}},
    {to = {itemID = 7711, quantity = 1}, from = {{itemID = 2239, quantity = 1}, {itemID = 7729, quantity = 1}}},
    {to = {itemID = 7712, quantity = 1}, from = {{itemID = 2239, quantity = 1}, {itemID = 7730, quantity = 1}}},
    {to = {itemID = 7713, quantity = 1}, from = {{itemID = 2239, quantity = 1}, {itemID = 7731, quantity = 1}}},
    {to = {itemID = 7714, quantity = 1}, from = {{itemID = 2239, quantity = 1}, {itemID = 8020, quantity = 1}}},
    {to = {itemID = 7891, quantity = 1}, from = {{itemID = 2239, quantity = 1}, {itemID = 7893, quantity = 1}}},
    {to = {itemID = 7892, quantity = 1}, from = {{itemID = 2239, quantity = 1}, {itemID = 7894, quantity = 1}}},
    {to = {itemID = 7911, quantity = 1}, from = {{itemID = 2239, quantity = 1}, {itemID = 8016, quantity = 1}}},
    {to = {itemID = 8000, quantity = 1}, from = {{itemID = 2239, quantity = 1}, {itemID = 8017, quantity = 1}}},
    {to = {itemID = 8151, quantity = 1}, from = {{itemID = 2239, quantity = 1}, {itemID = 8172, quantity = 1}}},
    {to = {itemID = 8153, quantity = 1}, from = {{itemID = 2239, quantity = 1}, {itemID = 8171, quantity = 1}}},
    {to = {itemID = 8154, quantity = 1}, from = {{itemID = 2239, quantity = 1}, {itemID = 8173, quantity = 1}}},
    {to = {itemID = 8155, quantity = 1}, from = {{itemID = 2239, quantity = 1}, {itemID = 8174, quantity = 1}}},
    {to = {itemID = 8211, quantity = 1}, from = {{itemID = 2239, quantity = 1}, {itemID = 8524, quantity = 1}}},
    {to = {itemID = 8561, quantity = 1}, from = {{itemID = 2239, quantity = 1}, {itemID = 8565, quantity = 1}}},
    {to = {itemID = 8677, quantity = 1}, from = {{itemID = 2239, quantity = 1}, {itemID = 8679, quantity = 1}}},
    {to = {itemID = 8693, quantity = 1}, from = {{itemID = 2239, quantity = 1}, {itemID = 8706, quantity = 1}}},
    {to = {itemID = 9594, quantity = 1}, from = {{itemID = 2239, quantity = 1}, {itemID = 9595, quantity = 1}}},
    {to = {itemID = 9617, quantity = 1}, from = {{itemID = 2239, quantity = 1}, {itemID = 9661, quantity = 1}}},
    {to = {itemID = 9619, quantity = 1}, from = {{itemID = 2239, quantity = 1}, {itemID = 9664, quantity = 1}}},
    {to = {itemID = 9620, quantity = 1}, from = {{itemID = 2239, quantity = 1}, {itemID = 9665, quantity = 1}}},
    {to = {itemID = 9623, quantity = 1}, from = {{itemID = 2239, quantity = 1}, {itemID = 9671, quantity = 1}}},
    {to = {itemID = 9624, quantity = 1}, from = {{itemID = 2239, quantity = 1}, {itemID = 9666, quantity = 1}}},
    {to = {itemID = 9785, quantity = 1}, from = {{itemID = 2239, quantity = 1}, {itemID = 9786, quantity = 1}}},
    {to = {itemID = 10106, quantity = 1}, from = {{itemID = 2239, quantity = 1}, {itemID = 10108, quantity = 1}}},
    {to = {itemID = 10107, quantity = 1}, from = {{itemID = 2239, quantity = 1}, {itemID = 10109, quantity = 1}}},
    {to = {itemID = 10802, quantity = 1}, from = {{itemID = 2239, quantity = 1}, {itemID = 10807, quantity = 1}}},
}

local price = 1000
---@param p Player
---@param answer number
function npc:onTalk(p, answer)
    if answer == 0 then p:ask(1150, {819, 818, 1239})
    elseif answer == 818 then p:ask(1151, {820, 3576})
    elseif answer == 820 then p:ask(1154, {822})
    elseif answer == 822 then p:ask(1156)
    elseif answer == 3576 then p:ask(4102)
    elseif answer == 819 then p:ask(1152)
    elseif answer == 1239 then
        local responses = p:kamas() >= price and {1240} or {}
        p:ask(1606, responses)
    elseif answer == 1240 then
        if p:modKamas(-price) then
            p:addItem(2239)
            p:ask(1607)
        end
    end
end

RegisterNPCDef(npc)
