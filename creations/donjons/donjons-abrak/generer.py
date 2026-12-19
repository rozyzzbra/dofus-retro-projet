# Donjons "comme Abrak" : ordre des salles (liste DU de leur client, 17/11/2026), Minotoror en 4 salles, taux de butin.
#   python -I generer.py -> sortie\ (AbrakDonjons.lua, LordCrow.lua, butin.sql, LangDonjons.as, rapport.txt) ; n'installe rien. Puis installer.py
import sys, re, glob, json, subprocess, os
ICI = 'C:/DofusLocal/creations/donjons/donjons-abrak/'; sys.path.insert(0, ICI); from cartes import zone, carte, F
P = 'C:/DofusLocal/travail/abrak-recuperation/textes/retro/ANKXTRASO_0_%s.json'
ab = lambda n: json.load(open(P % n, encoding='utf-8'))['_Data'][n]
def sql(r):
    x = subprocess.run(['C:/DofusLocal/outils/mariadb/bin/mariadb.exe', '--defaults-extra-file=C:/DofusLocal/secrets/client-starloco.cnf', '--default-character-set=utf8', '-N', 'starloco_game', '-e', r], capture_output=True); assert x.returncode == 0, x.stderr
    return [l.rstrip('\r').split('\t') for l in x.stdout.decode('utf-8', 'replace').split('\n') if l]
rap, mal = [], []
DU = ab('DU'); AVANT = {}
for l in open(ICI + 'salles-avant.txt', encoding='utf-8'):
    p = l.rstrip('\n').split('|'); AVANT[int(p[1])] = dict(sg=json.loads(re.sub(r'[a-z]+: ?\w+|nil|true|false', '0', p[4])), pos=p[8:10])
H = 'abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789-_'
dec = lambda t: [H.index(t[k]) * 64 + H.index(t[k + 1]) for k in range(0, len(t) - 1, 2)]
ARR = {}
for f in glob.glob('C:/DofusLocal/serveur/game/scripts/data/dungeons/*.lua') + [ICI + 'LordCrow-avant.lua']:
    if not os.path.exists(f): continue
    for m in re.finditer(r'(?:winDest|down|right)\s*=\s*\{\s*(\d+)\s*,\s*(\d+)', open(f, encoding='utf-8', errors='replace').read()): ARR.setdefault(int(m[1]), set()).add(int(m[2]))
# case d'arrivee de chaque salle : celles des fichiers d'origine, ou choisies a la main ; une salle oubliee fait tout arreter
MAIN = {}
for t in """2076,409 2077,409 2082,409 2083,409 2084,395|9770,308 9772,394 9773,289 9774,276 9786,276|9590,394 9591,117 9593,453 9724,363 9602,305 9599,173 9595,32 9604,50
8542,198 8545,320 8543,403 8544,345 8546,245 8547,393 8548,407 8549,422 9989,422|10099,450 10100,450 10101,450 10102,450 10103,450 10106,450 10107,450 10109,450 10110,403
10158,334 10161,424 10163,454 10164,193 10165,223|9523,436 9524,436 9765,436 9766,436 9522,436|9529,422 9532,436 9534,434 9535,436|2114,118 2115,118 2116,118 2118,118 2119,191
2102,422 2094,422 2086,422 2104,422 2087,422 2096,422 2105,422 2088,422 2097,422 2089,422 2098,422 2090,422 2099,422 2163,366|8295,422 8290,102 8293,40 8296,392 8351,392
6722,380 6721,380 6811,443 8203,297 6684,339|10815,450 11075,451 11079,453 11234,453|9751,399 9752,366 9758,366 9760,403 9767,403|9778,436 9782,436 9781,394 9784,436 9785,436
9583,338 9584,36 9587,360 9588,407 9579,138|8709,112 8721,96 8711,423 10234,437 10235,437|11068,62 11072,196 11073,427 11235,170 11069,413|9650,394 9656,462 9657,393 9647,255 9648,145 9649,144
10191,421 10193,450 10196,450 10198,450 10199,450|11264,450 11265,450 11266,463 11267,418 11517,418|8326,433 8329,433 8330,231 8331,273 8497,42|10808,62 10809,107 10811,155 10812,216 10813,216
9125,452 9126,423 10153,423|11113,332 11121,376 11128,421 11133,247 11518,216|11932,378 11933,306 11940,431 11941,276 11942,150|7531,433|11973,404 11972,384 11974,160 11970,324
11966,381 11967,381 11968,450 11969,366|1768,394 1769,394 1770,394 1774,394|10142,433 10147,433 10148,231 10149,273 10150,436|11880,433 11881,433 11882,433 11886,231|11096,448 11095,0 10700,35
9880,394 9877,394 9531,434 9879,437""".replace('|', ' ').split():
    a, b = t.split(','); MAIN[int(a)] = int(b)
MAIN.update({10200: 182, 10203: 332, 10204: 176, 10211: 165, 10212: 50, 10213: 452}); MAIN[6691] = 365; MAIN[11095] = next(iter(ARR.get(11095, {0}))); MAIN[11076] = next(iter(ARR.get(11076, {0})))
for a, b in MAIN.items():
    if len(ARR.get(a, ())) == 1 and b not in ARR[a]: rap.append('note : salle %d arrivee %d, fichier d origine %s' % (a, b, ARR[a]))
arrivee = lambda i: MAIN[i]

# ------------------------------------------------------------- enchainements : liste d'Abrak, sauf ids de cartes qu'on n'a pas
MINO = [21210, 21211, 21212, 21213]                      # les vraies salles d'Abrak (creations\\donjons\\cochon-tot\\generer.py, a lancer avant)
VIEUX_MINO = [9553, 9574, 9576, 9573]                    # 4 salles de l'ancien labyrinthe utilisees avant, plus visitees
for f in glob.glob('C:/DofusLocal/creations/donjons/cochon-tot/sortie/cartes/*.lua'):
    i = int(os.path.basename(f).split('_')[0]); F[str(i)] = f
    AVANT[i] = dict(sg=[], pos=re.search(r'positions = "([^"]*)"', open(f, encoding='utf-8').read())[1].split('|'))
def loin(i):             # arrivee joueurs / case du groupe les plus eloignees
    return max(((zone(i, a).get(g, -1), a, g) for a in dec(AVANT[i]['pos'][0]) for g in dec(AVANT[i]['pos'][1])))
MCASE = {}
for i in MINO: _, MAIN[i], MCASE[i] = loin(i)
liste = {k: [int(m) for m in v['m']] for k, v in DU.items()}
assert liste['4'] == MINO + [9880, 9877, 9879]; liste['45'][-1] = 9522
LIGNES = {k: liste[k] for k in '1 2 7 9 10 11 12 13 14 15 16 17 19 20 23 24 25 26 28 30 31 32 36 39 40 45'.split()}
LIGNES['3'] = liste['3']; LIGNES['4'] = liste['4'][:6]; LIGNES['6'] = liste['6']; LIGNES['18'] = liste['18']; LIGNES['21'] = liste['21']
LIGNES['35'] = liste['35'][:5]; LIGNES['36'] = liste['36'][:5]; LIGNES['43'] = liste['43'][:5]; LIGNES['34'] = liste['34']
LIGNES['14'] = liste['14'] + [6684]; LIGNES['3'] = LIGNES['3'] + [9604]; LIGNES['34'] = LIGNES['34'] + [10700]
SANS_COMBAT = {9589, 9645, 9588}                          # on en sort par une porte, deja en place
SUITE = {}
for k, l in LIGNES.items():
    for a, b in zip(l, l[1:]):
        if a not in SANS_COMBAT: SUITE[a] = (b, arrivee(b), DU[k]['n'])
SUITE[7519] = (7531, 433, DU['33']['n'])
# ------------------------------------------------------------- groupes a poser (salles sans groupe, ou groupe faux)
G = lambda *ids: [(i, '{1, 2, 3, 4, 5}') for i in ids]
def ancien(i, n=0): s = AVANT[i]['sg'][n]; return s[0], [(g[0], '{%s}' % ', '.join(map(str, g[1]))) for g in s[1]]
GR = {}
# compositions relevees dans les paquets du client Abrak (capture 2026-12-14) : 21210 entree, 21211 Mominotor, 21212 Deminoboule, 21213 les deux mini-boss
for i, ids in zip(MINO, ([668, 668, 668, 830, 830, 830], [831, 830, 829, 834, 835, 836, 668, 668], [832, 830, 829, 834, 835, 836, 668, 668], [831, 832, 829, 834, 835, 836, 668, 668])):
    GR[i] = (MCASE[i], G(*ids))
tynril = re.search(r'group7 = \{(.*?)\n\}', open('C:/DofusLocal/serveur/game/scripts/data/dungeons/TynrilLab.lua', encoding='utf-8').read(), re.S)[1]
arche = re.search(r'group7 = \{(.*?)\n\}', open('C:/DofusLocal/serveur/game/scripts/data/dungeons/OtomaiArk.lua', encoding='utf-8').read(), re.S)[1]
ids = lambda t: [int(x) for x in re.findall(r'\{(\d+), \{', t)]
GR[10812] = (342, G(*ids(tynril))); GR[11235] = (383, G(*ids(arche)))       # le groupe du Tynril ecrasait le boss de l'Arche
GR[9126] = (next(c for c in dec(AVANT[9126]['pos'][1])), ancien(10153)[1]); GR[10153] = None      # boss du Chene Mou dans la salle 3, 10153 = sortie
GR[8545] = ancien(8545, 0)                                                   # Dragon Cochon : cette salle ne se visite plus qu'une fois
for i, t in ((6691, [31, 31, 31, 34, 34]), (6722, [31, 34, 34, 34, 46, 46]), (6811, [34, 34, 46, 46, 46, 412]), (6721, [46, 46, 412, 412, 414, 414]), (8203, [457, 412, 413, 414, 456])):
    z = zone(i, MAIN[i]); GR[i] = (max((z.get(c, -1), c) for c in dec(AVANT[i]['pos'][1]))[1], G(*t))
corbac = [[281, 281, 281, 818, 818], [281, 281, 281, 818, 818, 820], [281, 281, 818, 818, 819, 820], [281, 281, 281, 818, 818, 820, 820], [281, 281, 281, 818, 818, 819, 819], [281, 281, 818, 818, 819, 819, 820, 820]]
for i, t in zip(liste['3'][1:7], corbac): GR[i] = (AVANT[i]['sg'][0][0], G(*t))
GR[9595] = (266, G(289, 823, 824, 825))
z = zone(10203, MAIN[10203]); GR[10203] = (max((z.get(c, -1), c) for c in dec(AVANT[10203]['pos'][1]))[1], ancien(10203)[1])   # Rats de Bonta : case d'origine (97) dans un mur

# cases d'origine posees dans le decor : on prend la case libre la plus proche (ou on deplace le groupe)
from cartes import ij
GR[11068] = (loin(11068)[2], ancien(11068)[1])
for a, (b, c, n) in list(SUITE.items()):
    if len(zone(b, c)) < 12:
        w_, ok, _ = carte(b); g = GR[b] if b in GR else (ancien(b) if AVANT[b]['sg'] else None)
        x, y = ij(c, w_); dep = g[0] if g else max(ok, key=lambda k: len(zone(b, k))); z = zone(b, dep)
        c2 = min((k for k in z if z[k] > 4 or not g), key=lambda k: ((ij(k, w_)[0] - x) ** 2 + (ij(k, w_)[1] - y) ** 2, k))
        SUITE[a] = (b, c2, n); rap.append('note : %d -> %d : case %d dans le decor, remplacee par %d' % (a, b, c, c2))
# ------------------------------------------------------------- controles sur les vraies cartes
for a, (b, c, n) in sorted(SUITE.items()):
    z = zone(b, c)
    if len(z) < 12: mal.append('%s : %d -> %d@%d : case non marchable ou isolee (%d)' % (n, a, b, c, len(z)))
    g = GR[b] if b in GR else (ancien(b) if AVANT[b]['sg'] else None)
    if g and g[0] not in z: mal.append('%s : salle %d, groupe case %d inaccessible depuis %d' % (n, b, g[0], c))
    if g and 0 < z.get(g[0], 99) < 3: mal.append('%s : salle %d, groupe trop pres' % (n, b))
monstres = {int(x[0]): x[1] for x in sql('select id,name from monsters')}
for i, g in GR.items():
    if not g: continue
    for m, _ in g[1]:
        if m not in monstres: mal.append('monstre inconnu %d' % m)
    if len(g[1]) > len(dec(AVANT[i]['pos'][1])): mal.append('salle %d : %d monstres pour %d places' % (i, len(g[1]), len(dec(AVANT[i]['pos'][1]))))
for k, l in LIGNES.items(): rap.append('%s : %s' % (DU[k]['n'], ' > '.join('%d' % x for x in l)))

PORTE = {i: [] for i in MINO}
for l in open(ICI + 'salles-avant.txt', encoding='utf-8'):
    p = l.split('|'); PORTE[int(p[1])] = [int(x) for x in re.findall(r'\[(\d+),\d+,\d+\]', p[6])]
for a, (b, c, n) in sorted(SUITE.items()):
    z = zone(b, c)
    for d in PORTE[b]:
        if b not in MINO and z.get(d, 9) < 2: mal.append('%s : salle %d, arrivee %d collee a la porte %d' % (n, b, c, d))
if 151 not in zone(10153, 423): mal.append('case de Josette')
# ------------------------------------------------------------- Lua
vieux = open(ICI + 'AbrakDonjons-avant.lua', encoding='utf-8').read()
GARDE = {1785: (1795, 394), 8981: (9716, 438), 10019: (10025, 73), 11945: (11951, 73), 11955: (11961, 73)}   # donjons sans liste chez Abrak : raccourcis d'avant
fin = vieux[vieux.index('-- monstres boss'):]
lua = '''-- Donjons comme Abrak : meme ordre de salles que la liste de leur client, boss toujours au grade max.
-- Genere par C:\\DofusLocal\\creations\\donjons\\donjons-abrak\\generer.py (ne pas modifier a la main).
-- Charge apres data/dungeons (voir Data.lua). Pour annuler : remettre AbrakDonjons.lua, LordCrow.lua et les PNJ depuis la sauvegarde.

-- salle -> {salle suivante, case d'arrivee}
local suite = {
%s
    -- donjons sans liste chez Abrak : raccourcis gardes
%s
}
for mapId, dest in pairs(suite) do
    local map = MAPS[mapId]
    if map then
        map.onFightEnd[PVMFightType] = fightEndTeleportWinnerPlayer(dest[1], dest[2])
    end
end

-- salle -> {case, groupe}
local groupes = {
%s
}
for mapId, g in pairs(groupes) do
    local map = MAPS[mapId]
    if map then map.staticGroups = {g} end
end
MAPS[10153].staticGroups = {}
MAPS[10153].onFightEnd = {}
MAPS[10153].npcs[797] = {151, 1} -- Josette : sortie du Chene Mou
MAPS[9126].npcs[797] = nil

-- Minotoror : les 4 salles d'Abrak (21210 a 21213) ; salles de l'ancien labyrinthe neutralisees (portes, leviers, monstres)
for _, mapId in ipairs({%s}) do
    local map = MAPS[mapId]
    map.onMovementEnd = {}
    map.switches = {}
    map.onObjectUse = {}
    map.allowedMobGrades = {}
    map.staticGroups = {}
end
MAPS[9876].onMovementEnd = {}

-- Koulosse : grottes 8959, 8960 et 8961 fermees
MAPS[8954].onMovementEnd[173] = nil
MAPS[8962].onMovementEnd[24] = nil
MAPS[8958].onMovementEnd[21] = nil
MAPS[8958].onMovementEnd[260] = nil
-- Bworker : 7520, 7521 et 7523 retirees
MAPS[7536].onMovementEnd[313] = moveEndTeleport(7524, 432)

''' % ('\n'.join('    [%d] = {%d, %d},' % (a, b, c) for a, (b, c, n) in sorted(SUITE.items())), '\n'.join('    [%d] = {%d, %d},' % (a, *b) for a, b in GARDE.items()),
       '\n'.join('    [%d] = {%d, {%s}},' % (i, g[0], ', '.join('{%d, %s}' % m for m in g[1])) for i, g in sorted(GR.items()) if g),
       ', '.join(map(str, VIEUX_MINO)))
os.makedirs(ICI + 'sortie', exist_ok=True)
w = lambda n, t: open(ICI + 'sortie/' + n, 'w', encoding='utf-8', newline='\n').write(t)
w('AbrakDonjons.lua', lua + fin)
D = 'C:/DofusLocal/serveur/game/scripts/data/npcs/dungeons/'
def patch(nom, *paires):
    f = ICI + 'avant/' + nom; t = open(f, encoding='utf-8', newline='').read(); crlf = '\r\n' in t; t = t.replace('\r\n', '\n')
    for a, b in paires: assert t.count(a) == 1, (nom, a, t.count(a)); t = t.replace(a, b)
    open(ICI + 'sortie/' + nom, 'w', encoding='utf-8', newline='\r\n' if crlf else '\n').write(t)
patch('783_Lorkos.lua',
      ('local enterMazeDest = {9876, 437}', 'local enterMazeDest = {%d, %d} -- Abrak : 4 salles a la suite, plus de labyrinthe' % (MINO[0], MAIN[MINO[0]])),
      ('local showKeyResponse = 2844\n', 'local showKeyResponse = 30987 -- Abrak : clef ou trousseau, une seule reponse\n'),
      ('p:ask(3214)', 'p:ask(3205) -- 3214 parle du Dragon Cochon chez Abrak'),
      ("""        p:ask(3219, {2843})
    elseif answer == 2843 then
        p:ask(3206, {2835})
    elseif answer == 2835 then""", """        p:ask(3213, {2843})
    elseif answer == 2843 then"""),
      ("""    local showKeyResponse = 2841
    local showKeyChainResponse = 6625

    if answer == 0 then
        local responses = {}
        if hasKey and hasKeyChain then
            responses = {showKeyResponse, showKeyChainResponse, 2840, 2839}
        elseif hasKey then
            responses = {showKeyResponse, 2840, 2839}
        elseif hasKeyChain then
            responses = {showKeyChainResponse, 2840, 2839}
        else
            responses = {2840, 2839}
        end
        p:ask(3210, responses)""", """    local showKeyResponse = 2841 -- Abrak : clef ou trousseau, une seule reponse

    if answer == 0 then
        p:ask(3210, (hasKey or hasKeyChain) and {showKeyResponse, 2840, 2839} or {2840, 2839})"""),
      ("""    elseif answer == showKeyResponse and hasKey then
        if p:consumeItem(dungeonKeyId, 1) then
            p:teleport(enterDungeonDest[1], enterDungeonDest[2])
            p:endDialog()
        end
    elseif answer == showKeyChainResponse and hasKeyChain then
        if useKeyChainFor(p, dungeonKeyId) then
            p:teleport(enterDungeonDest[1], enterDungeonDest[2])
            p:endDialog()
        end
        p:endDialog()""", """    elseif answer == showKeyResponse then
        if useKeyChainFor(p, dungeonKeyId) or p:consumeItem(dungeonKeyId, 1) then
            p:teleport(enterDungeonDest[1], enterDungeonDest[2])
        end
        p:endDialog()"""),
      ("""for i = 9553, 9577 do
    onTalkMaps[i] = talkInsideMaze
end

""", """-- les 4 salles d'Abrak : Lorkos fait seulement sortir
for i = 21210, 21213 do
    onTalkMaps[i] = talkInsideMaze
end
"""),
      ("""        if hasDungeonKey then
            p:teleport(enterMazeDest[1], enterMazeDest[2])
            p:endDialog()
        else
            p:endDialog()
        end""", """        if hasDungeonKey and (useKeyChainFor(p, mazeKeyId) or p:consumeItem(mazeKeyId, 1)) then
            p:teleport(enterMazeDest[1], enterMazeDest[2])
        end
        p:endDialog()"""),
      ("""        p:ask(3207, {2836})
    elseif answer == 2836 then
        p:teleport(9876, 287)
""", """        p:ask(3206, {2835})
    elseif answer == 2835 then
        p:teleport(exitMazeOrDungeon[1], exitMazeOrDungeon[2])
"""),
      ("""-- Override maze central room
onTalkMaps[9557] = talkMapDungeonEntrance
""", ''))
patch('784_Fwoued.lua',
      ("""local mazeKeyId = 7511
local dungeonKeyId = 8320
""", """-- Abrak : une seule clef (44649, faite par le Bricoleur avec les deux anciennes), plus de labyrinthe.
-- Le trousseau donne la Clef du Dragon Cochon (44649) : c'est elle qu'on y prend (avant : 7511, la clef du labyrinthe du Minotoror).
local keyId = 44649
local keyChainKeyId = 44649
"""),
      ('local enterMazeDest = {9396, 387}\n', ''),
      ("""    -- Player needs the dungeon key AND either the maze keychain or key
    local hasDungeonKey = p:getItem(dungeonKeyId)
    local hasMazeKeyOrKeyChain = p:getItem(mazeKeyId) or hasKeyChainFor(p, mazeKeyId)

    if answer == 0 then
        local responses = (hasDungeonKey and hasMazeKeyOrKeyChain) and {2856} or {}
        p:ask(3223, responses)
    elseif answer == 2856 then
        if not hasDungeonKey or not hasMazeKeyOrKeyChain then
            -- Should not happen (cheat?)
            p:endDialog()
            return
        end

        if not useKeyChainFor(p, mazeKeyId) then
            if not p:consumeItem(mazeKeyId, 1) then
                -- Should not happen (cheat?)
                p:endDialog()
                return
            end
        end

        -- We consumed the maze key(chain), let's consume the dungeon key too
        if p:consumeItem(dungeonKeyId, 1) then
            p:teleport(enterDungeonDest[1], enterDungeonDest[2])
            p:endDialog()
            return
        end
        -- Should not happen (cheat?)
        p:endDialog()
    end
end
""", """    if answer == 0 then
        p:ask(3223, hasEntryKey(p) and {2856} or {2855})
    elseif answer == 2856 then
        enterDungeon(p)
    elseif answer == 2855 then
        p:teleport(9397, 90)
        p:endDialog()
    end
end
"""),
      ("""---@param p Player
---@param answer number
local function dungeonInfoDialog(p, answer)""", """---@param p Player
---@return boolean
local function hasEntryKey(p)
    return p:getItem(keyId) or hasKeyChainFor(p, keyChainKeyId)
end

---@param p Player
local function enterDungeon(p)
    if useKeyChainFor(p, keyChainKeyId) or p:consumeItem(keyId, 1) then
        p:teleport(enterDungeonDest[1], enterDungeonDest[2])
    end
    p:endDialog()
end

---@param p Player
---@param answer number
local function dungeonInfoDialog(p, answer)"""),
      ('    local showKeyResponse = 2847\n\n', ''),
      ("""        if p:getItem(mazeKeyId) or hasKeyChainFor(p, mazeKeyId) then
            table.insert(responses, showKeyResponse)
        end
        table.insert(responses, 2849)
""", """        if hasEntryKey(p) then
            table.insert(responses, 2847)
        end
        table.insert(responses, 2845)
        table.insert(responses, 2849)
"""),
      ("""    elseif answer == showKeyResponse then
        p:teleport(enterMazeDest[1], enterMazeDest[2])
        p:endDialog()
""", """    elseif answer == 2847 then
        enterDungeon(p)
    elseif answer == 2845 then
        p:ask(3214)
"""),
      ("""        p:ask(3220, {2853, 2852})
    elseif answer == 2853 then
        p:teleport(9396, 387)
""", """        p:ask(3221, {2855, 2852})
    elseif answer == 2855 then
        p:teleport(9397, 90)
"""))
patch('778_Kazy_Ingalsse.lua', ('{9528, 462}', '{9531, 434}'), ('{9529, 422}', '{9531, 434}'))
patch('797_Josette_Taplane.lua', ('    [9126] = talkMapSoftOakExit', '    [10153] = talkMapSoftOakExit'))
w('LordCrow.lua', '''-- Bibliotheque du Maitre Corbac, comme Abrak : 8 salles a la suite, Maitre Corbac fixe dans la derniere (9595).
-- Salles, groupes et sorties : data/AbrakDonjons.lua (genere par creations\\donjons\\donjons-abrak\\generer.py).
''')

# ------------------------------------------------------------- butin
I = ab('I')['u']; MD = ab('MD'); objets = {int(x[0]): (x[1], int(x[2])) for x in sql('select id,name,type from item_template')}
base = {(int(r[0]), int(r[1])): r for r in sql('select monsterId,objectId,percentGrade1,percentGrade2,percentGrade3,percentGrade4,percentGrade5,action,level from drops')}
import unicodedata
nrm = lambda t: re.sub(r'[^a-z0-9]', '', unicodedata.normalize('NFD', t or '').encode('ascii', 'ignore').decode().lower())
import difflib
def meme(a, b):
    a, b = nrm(a), nrm(b)
    if not a or not b or re.findall(r'\d+', a) != re.findall(r'\d+', b): return False
    return a == b or (min(len(a), len(b)) >= 8 and (a.startswith(b) or b.startswith(a))) or difflib.SequenceMatcher(None, a, b).ratio() >= .85
AM = ab('M'); autres = []; met = {}
for (m, o), r in base.items():
    if r[7] == '1': met[o] = max(int(r[8]), met.get(o, -1))
S = ['SET NAMES utf8;', 'START TRANSACTION;']; maj = add = quete = absent = pareil = 0
q = lambda s: "'" + s.replace('\\', '\\\\').replace("'", "''") + "'"
for m, d in MD.items():
    for o, v in d.items():
        k = (int(m), int(o))
        if k[0] not in monstres or k[1] not in objets: absent += 1; continue
        if not meme(monstres[k[0]], AM.get(m, {}).get('n')) or not meme(objets[k[1]][0], I.get(o, {}).get('n')):
            autres.append((k, monstres[k[0]], AM.get(m, {}).get('n'), objets[k[1]][0], I.get(o, {}).get('n'))); continue
        t, der = [], None
        for g in range(5):
            x = v['t'].get(str(g)); der = x if x is not None else der; t.append(der)
        if t[0] is None: t = [next((x for x in t if x is not None), 0)] * 5
        t = [round(min(100, max(.001 if x and x > 0 else 0, x or 0)), 3) for x in t]
        if not any(t): continue
        if k in base:
            if any(abs(float(a) - b) > max(.0015, b * .01) for a, b in zip(base[k][2:7], t)):
                maj += 1; S.append('UPDATE drops SET %s WHERE monsterId=%d AND objectId=%d;' % (','.join('percentGrade%d=%s' % (n + 1, x) for n, x in enumerate(t)), *k))
            else: pareil += 1
        elif objets[k[1]][1] == 24: quete += 1                # objets de quete / cadeaux d'evenement : sans condition ils tomberaient a chaque combat
        else:
            add += 1; a, n = ('1', met.get(k[1], 1)) if objets[k[1]][1] == 63 else ('-1', -1)
            S.append('INSERT INTO drops VALUES (%s,%d,%s,%d,%s,%d,%s,%d);' % (q(monstres[k[0]]), k[0], q(objets[k[1]][0]), k[1], ','.join(map(str, t)), min(v.get('pp') or 0, 900), q(a), n))
S.append('COMMIT;'); w('butin.sql', '\n'.join(S) + '\n')
enplus = [k for k in base if str(k[0]) in MD and str(k[1]) not in MD[str(k[0])] and k[1] != 12804]
rap.append('butin : %d paires ecartees (nom different)' % len(autres)); w('butin-ecarte.txt', '\n'.join(map(str, autres)))
rap.append('butin : %d deja pareils, %d taux corriges, %d ajoutes, %d objets de quete non ajoutes, %d monstre ou objet absent ici ; en plus chez moi : %d' % (pareil, maj, add, quete, absent, len(enplus)))

# ------------------------------------------------------------- client : plan du donjon et nom des salles
L = []
for k, l in liste.items():
    if int(k) > 54 or k in ('8', '47') or not l: continue
    t = []
    for n, i in enumerate(l):
        sortie = DU[k]['m'].get(str(i), {}).get('n') == 'Sortie' or i in (9522, 10213); r = n // 5; x = n % 5 if r % 2 == 0 else 4 - n % 5
        ico = 901 if sortie else 905 if n == len(l) - 1 or DU[k]['m'].get(str(i), {}).get('i') == 905 else 900 if n == 0 else 0
        t.append('%d,%d,%d,%d' % (i, x, r, ico))
    L.append(k + ':' + ';'.join(t))
blocs = ['']
for x in L:
    if len(blocs[-1]) + len(x) > 1500: blocs.append('')
    blocs[-1] += ('|' if blocs[-1] else '') + x
w('LangDonjons.as', """// Plan des donjons (salles dans l'ordre d'Abrak). Genere par C:\\DofusLocal\\creations\\donjons\\donjons-abrak\\generer.py
class dofus.LangDonjons
{
   static var _oFait = {};
   function LangDonjons()
   {
   }
   // "donjon:carte,x,y,icone;carte,x,y,icone|donjon:..."
   static function appliquer(sKey, o)
   {
      if(sKey != "DU" && sKey != "MA")
      {
         return undefined;
      }
      if(o == undefined || o == null || dofus.LangDonjons._oFait[sKey] == o)
      {
         return undefined;
      }
      dofus.LangDonjons._oFait[sKey] = o;
      var s = "";
%s
      var aD = s.split("|");
      var i = 0;
      while(i < aD.length)
      {
         var p = aD[i].split(":");
         var aS = p[1].split(";");
         var m = new Object();
         var j = 0;
         while(j < aS.length)
         {
            var c = aS[j].split(",");
            if(sKey == "DU")
            {
               var e = {x:Number(c[1]),y:Number(c[2]),z:0,n:"Salle " + (j + 1)};
               if(c[3] == "901")
               {
                  e.n = "Sortie";
               }
               if(c[3] != "0")
               {
                  e.i = Number(c[3]);
               }
               m[c[0]] = e;
            }
            else if(o.m[c[0]] != undefined && (p[0] != "49"))
            {
               o.m[c[0]].d = Number(p[0]);
            }
            j = j + 1;
         }
         if(sKey == "DU" && o[p[0]] != undefined)
         {
            o[p[0]].m = m;
         }
         i = i + 1;
      }
      return undefined;
   }
}
""" % '\n'.join('      s = s + "%s%s";' % ('|' if n else '', b) for n, b in enumerate(blocs)))
w('rapport.txt', '\n'.join(rap + ['PROBLEMES :'] + (mal or ['aucun'])) + '\n'); print('\n'.join(rap + ['PROBLEMES :'] + (mal or ['aucun'])))
