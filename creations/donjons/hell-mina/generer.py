# Donjon "Antre d'Hell Mina" comme Abrak (2026-12-14) pour le serveur Retro local + client 1.50.
#   python -I generer.py -> sortie\ ; n'installe rien (ensuite installer.py --vraiment, serveur arrete).
#   Repris d'Abrak (client recupere) : 5 salles 32440-32444 (decor d'origine, tout existe dans le client 1.50), sous-zone 872 + musique 261,
#   boss Hell Mina 10224 (PV, PA/PM, niveau, resistances, initiative, 6 sorts), apparence 50406 -> 9690 (sprites\9690.swf),
#   Clef 43754, Meche Rebelle 43753, stats des objets d'Abrak (ISTA), panoplie 221 (bonus d'Abrak), recettes d'Abrak, butin d'Abrak, texte du gardien (q31448 / a31449).
#   Choisi ici (Abrak ne le met pas dans son client) : monstres des salles, statistiques du boss et des 3 objets de la panoplie,
#   ordre des salles (par numero), case et apparence du gardien. Voir sortie\rapport.txt.
import os, sys, json, subprocess, unicodedata
ICI = os.path.dirname(os.path.abspath(__file__)).replace('\\', '/'); S = ICI + '/sortie'
sys.path[:0] = ['C:/DofusLocal/creations/monde/cartes-abrak', 'C:/DofusLocal/outils/cartes']
import abrak as A, mapio
import importlib.util as U
sp = U.spec_from_file_location('cartes_abrak_gen', 'C:/DofusLocal/creations/monde/cartes-abrak/generer.py'); G = U.module_from_spec(sp); sp.loader.exec_module(G)
P = 'C:/DofusLocal/travail/abrak-recuperation/textes/retro/ANKXTRASO_0_%s.json'
ab = lambda n: json.load(open(P % n, encoding='utf-8'))['_Data'][n]
def sql(r):
    x = subprocess.run(['C:/DofusLocal/outils/mariadb/bin/mariadb.exe', '--defaults-extra-file=C:/DofusLocal/secrets/client-starloco.cnf', '--default-character-set=utf8', '-N', 'starloco_game', '-e', r], capture_output=True); assert x.returncode == 0, x.stderr
    return [l.rstrip('\r').split('\t') for l in x.stdout.decode('utf-8', 'replace').split('\n') if l]
w = lambda n, t: open(S + '/' + n, 'w', encoding='utf-8', newline='\n').write(t)
q = lambda s: "'" + s.replace('\\', '\\\\').replace("'", "''") + "'"
def s_as(t): return '"' + t.replace('\u2019', "'").replace('\u2026', '...').replace('\\', '\\\\').replace('"', '\\"').replace("'", "\\'").replace('\r', '').replace('\n', '\\n') + '"'
def de(a, b): return '0d0+%d' % a if b in (-1, a) else '1d%d+%d' % (b - a + 1, a - 1)
os.makedirs(S + '/cartes', exist_ok=True); rap = []

# ---------------------------------------------------------------- identifiants (ceux d'Abrak, verifies libres dans la base locale le 14/12)
BOSS, GFX_BOSS = 10224, 9690
ALLIANCE, CAPE, PERTUISANE, MECHE, CLEF, PANO = 43750, 43751, 43752, 43753, 43754, 221
PNJ, PNJ_GFX, QUESTION, REP_CLEF, REP_TROUSSEAU = 1650, 30, 31448, 31449, 6602
SALLES = [32440, 32441, 32442, 32443, 32444]
ENTREE_CARTE = 348                       # Foret malefique [-4,18] (chemin du Dark Vlad), comme Abrak (memes coordonnees)
SA_SERVEUR, SA_CLIENT = 9, 872           # 872 n'existe pas dans subarea_data du serveur : sous-zone de la foret cote serveur
DARK_VLAD = 107
# monstres de la Foret malefique (sous-zone 9, ceux que le serveur y fait apparaitre) ; 8 par salle, boss compris
BWORK_MAGE, CHAFER, BWORK_ARCHER, INVISIBLE, NOEUL, CITWOUILLE, ONI, ARAKNE, CHAFER_ARCHER, BWORK = 53, 54, 74, 110, 150, 207, 249, 259, 291, 876
GROUPES = [[CITWOUILLE, CITWOUILLE, NOEUL, NOEUL, BWORK_ARCHER, BWORK_ARCHER, BWORK_MAGE, BWORK_MAGE],
           [NOEUL, CITWOUILLE, BWORK, BWORK, BWORK_ARCHER, BWORK_MAGE, INVISIBLE, INVISIBLE],
           [CHAFER, CHAFER, INVISIBLE, INVISIBLE, CHAFER_ARCHER, CHAFER_ARCHER, ARAKNE, ARAKNE],
           [ONI, ONI, CHAFER_ARCHER, CHAFER_ARCHER, ARAKNE, ARAKNE, BWORK, NOEUL],
           [BOSS, ONI, ONI, ONI, CHAFER_ARCHER, CHAFER_ARCHER, ARAKNE, ARAKNE]]
assert all(len(g) == 8 for g in GROUPES)
for m in {DARK_VLAD} | {x for g in GROUPES for x in g if x != BOSS}: assert sql('select count(*) from monsters where id=%d' % m)[0][0] == '1', m
for i in [BOSS]: assert sql('select count(*) from monsters where id=%d and name<>%s' % (i, q('Hell Mina')))[0][0] == '0'
for i in (ALLIANCE, CAPE, PERTUISANE, MECHE, CLEF): assert sql('select count(*) from item_template where id=%d and name not like %s' % (i, q('%Hell Mina%')))[0][0] == '0', i
assert sql('select count(*) from itemsets where id=%d and name not like %s' % (PANO, q('%Hell Mina%')))[0][0] == '0'
assert sql('select count(*) from sorts where id between 9747 and 9752 and nom not like %s and nom not like %s and nom not like %s and nom not like %s and nom not like %s and nom not like %s'
           % tuple(q(x) for x in ('%Hell Mina%', 'Bond%', 'Fatalit%', 'Extermination%', 'Folie%', 'Temp%')))[0][0] == '0'

# ---------------------------------------------------------------- cartes (cochon-tot\generer.py)
MA = A.ma()['m']; _, _, CLE, _ = mapio.lire_lua(G.CLE_SOURCE); lang_ma = []; ARR, GRC = {}, {}
def chemins(cs, depart):
    d = {depart: 0}; f = [depart]
    for n in f:
        for v in mapio.voisins(n):
            if 0 <= v < len(cs) and A.libre(cs[v]) and v not in d: d[v] = d[n] + 1; f.append(v)
    return d
for k, mid in enumerate(SALLES):
    d = A.carte(mid); cs = A.infos(d['mapData']); m = MA[str(mid)]; assert (d['width'], d['height'], len(cs)) == (15, 17, 479), mid
    a = [n for n in mapio.decoder_pos(m['p1']) if A.libre(cs[n])]; b = [n for n in mapio.decoder_pos(m['p2']) if A.libre(cs[n]) and n not in a]
    assert len(a) >= 6 and len(b) >= 8 and m['sa'] == SA_CLIENT and (m['x'], m['y']) == (-4, 18), (mid, a, b)
    bord = lambda n: (lambda I, J: I < 2 or I > 26 or J < 3 or J > 29)(*mapio.xy(n))
    arr = next(n for n in a if not bord(n)); dist = chemins(cs, arr)
    gr = max((n for n in b if n in dist and not bord(n)), key=lambda n: dist[n])        # groupe : case de depart monstre la plus loin (atteignable)
    ARR[mid], GRC[mid] = arr, gr
    p1, p2 = mapio.coder_pos(a), mapio.coder_pos(b); hexa = mapio.chiffrer(d['mapData'], CLE).lower(); assert mapio.dechiffrer(hexa, CLE) == d['mapData']
    w('cartes/%d_HellMina_%d.lua' % (mid, k + 1), '''-- Antre d'Hell Mina, salle %d : carte reprise du jeu Abrak, version %s.
-- Generee par C:\\DofusLocal\\creations\\donjons\\hell-mina\\generer.py : ne pas modifier a la main. Groupe et suite : data/HellMina.lua
local map = MapDef(
        %d,
        "%s",
        "%s",
        "%s",
        15,
        17,
        %d,
        %d,
        %d
)

map.positions = "%s|%s"
map.capabilities = 46
map.mobGroupsCount = 0
map.mobGroupsMaxSize = 0
''' % (k + 1, d['version_abrak'], mid, d['date'], CLE, hexa, m['x'], m['y'], SA_SERVEUR, p1, p2))
    open(S + '/cartes/%d_%sX.swf' % (mid, d['date']), 'wb').write(G.swf(mid, 15, 17, d['backgroundNum'], d['ambianceId'], d['musicId'], d['bOutdoor'], 46, hexa, d.get('canAggro', True)))
    lang_ma.append('               o.m[%d] = {x:%d,y:%d,sa:%d,d:4,p1:"%s",p2:"%s",ep:2};' % (mid, m['x'], m['y'], SA_CLIENT, p1, p2))
    rap.append('salle %d (%s) : arrivee %d, groupe %d (%d pas), %d/%d cases de depart, musique %s' % (mid, d['version_abrak'], arr, gr, dist[gr], len(a), len(b), d['musicId']))

# entree : case libre au centre de la carte 348, loin des sorties
f348 = [os.path.join(r, x) for r, _, fs in os.walk('C:/DofusLocal/serveur/game/scripts/data/maps') for x in fs if x.startswith('%d_' % ENTREE_CARTE)]; assert len(f348) == 1, f348
t348 = open(f348[0], encoding='utf-8').read(); _, _, k348, d348 = mapio.lire_lua(f348[0]); c348 = A.infos(mapio.dechiffrer(d348, k348))
import re
sorties = {int(x) for x in re.findall(r'\[(\d+)\]\s*=\s*moveEndTeleport', t348)}
proche = lambda n: min(abs(mapio.xy(n)[0] - mapio.xy(s)[0]) + abs(mapio.xy(n)[1] - mapio.xy(s)[1]) for s in sorties)
ok = [n for n in range(len(c348)) if A.libre(c348[n]) and all(A.libre(c348[v]) for v in mapio.voisins(n) if 0 <= v < len(c348))
      and 3 <= mapio.xy(n)[0] <= 25 and 5 <= mapio.xy(n)[1] <= 27 and proche(n) > 6]
acc = chemins(c348, min(sorties))
ok = [n for n in ok if n in acc]
CASE_PNJ = min(ok, key=lambda n: abs(mapio.xy(n)[0] - 14) + abs(mapio.xy(n)[1] - 16))
SORTIE = next(v for v in sorted(acc, key=lambda v: acc[v]) if v != CASE_PNJ and v in ok and abs(mapio.xy(v)[0] - mapio.xy(CASE_PNJ)[0]) + abs(mapio.xy(v)[1] - mapio.xy(CASE_PNJ)[1]) == 2)
rap.append('entree : carte %d, gardien case %d, retour apres le boss case %d (sorties de la carte : %s)' % (ENTREE_CARTE, CASE_PNJ, SORTIE, sorted(sorties)))

# ---------------------------------------------------------------- sorts du boss : chiffres d'Abrak (S 9747-9752), effets Retro
def R(e, p1=-1, p2=-1, p3=-1, tours=0, de_=False, zone='Pa', cible=0): return dict(e=e, p=(p1, p2, p3), t=tours, de=de_, zone=zone, cible=cible)
def DMG(e, a, b, zone='Pa', cible=0): return R(e, a, b, de_=True, zone=zone, cible=cible)
def SORT(id, n, d, eff, crit=None, pa=4, po=(1, 1), ligne=False, ldv=True, libre=False, tour=0, cible=0, cd=0, type=0, cc=0, ec=0):
    return dict(id=id, n=n, d=d, eff=eff, crit=crit, pa=pa, po=po, ligne=ligne, ldv=ldv, libre=libre, tour=tour, cible=cible, cd=cd, type=type, cc=cc, ec=ec)
ENNEMI, LANCEUR = 1, 32
SORTS = [
    SORT(9747, "Colère d'Hell Mina", "Hell Mina entre dans une colère noire : ses dommages augmentent de 25 % jusqu'à la fin du combat. Une seule fois par combat.",
         [R(138, 25, tours=63, de_=True, cible=LANCEUR)], pa=0, po=(0, 0), ldv=False, tour=1, cd=63, type=1),
    SORT(9748, "Bond Maléfique", "Hell Mina bondit, repousse de 3 cases les ennemis autour d'elle, leur inflige des dommages Feu et réduit leur vitalité de 20 % pendant 1 tour.",
         [R(4), R(5, 3, zone='Xb', cible=ENNEMI), DMG(99, 34, 48, 'Xb', ENNEMI), R(776, 20, tours=1, de_=True, zone='Xb', cible=ENNEMI)],
         pa=1, po=(1, 6), ldv=False, libre=True, tour=1, cd=3, type=4),
    SORT(9749, "Fatalité", "Dommages Feu en ligne ; attire la cible de 4 cases.",
         [DMG(99, 36, 42), R(6, 4)], [DMG(99, 42, 54), R(6, 4)], pa=4, po=(2, 5), ligne=True, tour=1, cible=1, cc=50, ec=100),
    SORT(9750, "Extermination Iopesque", "Dommages Terre au corps à corps ; repousse de 6 cases.",
         [DMG(97, 25, 29), R(5, 6)], [DMG(97, 30, 35), R(5, 6)], pa=3, po=(1, 1), ldv=False, tour=3, cc=50, ec=100),
    SORT(9751, "Folie à deux", "Hell Mina appelle son promis, le Dark Vlad, à ses côtés. Une seule fois par combat.",
         [R(181, DARK_VLAD, 5)], pa=1, po=(1, 1), ldv=False, libre=True, tour=1, cd=63, type=-1),
    SORT(9752, "Tempête d'Hell Mina", "Dommages Air dans un grand cercle.",
         [DMG(98, 35, 48, 'Cd', ENNEMI)], pa=4, po=(2, 6), ligne=True, tour=1),
]
rap += ["sort 9747 Colere : effets 2008 (25) et 5021 (125) propres a Abrak -> +25 % dommages (138) pour tout le combat ; etats 63/113 retires (inconnus du 1.50).",
        "sort 9751 Folie a deux : invoque le Dark Vlad (Abrak : monstre 107), grade 5 ; etat 113 retire.",
        "sorts : PA, portee, zones, critiques, relances et degats = Abrak."]
def sql_eff(lst):
    if lst is None: return '-1'
    return '|'.join('%d;%s;%d;%d;%d;0' % (x['e'], x['p'][0], x['p'][1], x['p'][2], x['t']) + (';' + de(x['p'][0], x['p'][1]) if x['de'] else '') for x in lst)
zones = lambda s: ''.join(x['zone'] for x in s['eff']) + ('' if s['crit'] is None else ''.join(x['zone'] for x in s['crit']))
cibles = lambda s: ';'.join(str(x['cible']) for x in s['eff']) + ':' + ';'.join(str(x['cible']) for x in (s['crit'] or s['eff']))
def sql_niveau(s):
    return '%s,%s, %d, %d, %d, %d, %d, %s, %s, %s, false, 0, %d, %d, %d, %s,-1,18; 19; 3; 1; 41, 0, false' % (
        sql_eff(s['eff']), sql_eff(s['crit']), s['pa'], s['po'][0], s['po'][1], s['cc'] if s['crit'] else 0, s['ec'],
        str(s['ligne']).lower(), str(s['ldv']).lower(), str(s['libre']).lower(), s['tour'], s['cible'], s['cd'], zones(s))

# ---------------------------------------------------------------- monstre (Abrak M 10224 ; stats, xp et kamas choisis ici)
AM = ab('M')[str(BOSS)]; g1 = AM['g1']; r = g1['r']
GRADE = '%d@%s' % (g1['l'], ';'.join(str(r[str(i)]) for i in range(7)))
STATS = '250,100,300,0,250'              # force, sagesse, intelligence, chance, agilite (Abrak ne les donne pas)
info_vlad = sql('select statsInfos from monsters where id=%d' % DARK_VLAD)[0][0]
ordre = [9750, 9749, 9752, 9748, 9751, 9747]
assert sorted(ordre) == sorted(int(x['i']) for x in g1['s'].values())

# ---------------------------------------------------------------- objets, stats, panoplie, recettes, butin (Abrak)
I = ab('I')['u']; CR = ab('CR'); MD = ab('MD')[str(BOSS)]; IS = ab('IS')[str(PANO)]
STATS_OBJ = {int(o): [(int(e, 16), int(m, 16), int(M, 16)) for e, m, M, _, _ in (y.split('#') for y in ab('ISTA')[str(o)].split(','))]
             for o in (ALLIANCE, CAPE, PERTUISANE)}   # vraies stats d'Abrak (ISTA)
ARME = {PERTUISANE: ('%d;%d;%d;%d;%d;%d;0' % (I[str(PERTUISANE)]['e']['1'], I[str(PERTUISANE)]['e']['2'], I[str(PERTUISANE)]['e']['3'],
                                              I[str(PERTUISANE)]['e']['4'], I[str(PERTUISANE)]['e']['5'], I[str(PERTUISANE)]['e']['0']))}
METIER = {9: (16, 11), 17: (27, 64), 4: (18, 17), 84: (65, 182)}       # type -> (metier, skill), comme merkator\moteur.py et cochon-tot
PRIX = {CLEF: 20000, MECHE: 100}
BONUS = {int(k[1:]): [(int(a, 16), int(b, 16)) for a, b, _, _ in (x.split('#') for x in v.split(','))] for k, v in IS['b'].items()}
rec = lambda o: [(int(x['0']), int(x['1'])) for _, x in sorted(CR[str(o)].items(), key=lambda k: int(k[0]))]
RECETTES = {o: rec(o) for o in (ALLIANCE, CAPE, PERTUISANE, CLEF)}
noms = {int(a) for a, in sql('select id from item_template')}
for o, ing in RECETTES.items():
    for i, _ in ing: assert i in noms or i == MECHE, (o, i)
BUTIN = [(int(o), float(v['t']['0'])) for o, v in MD.items()]; assert {o for o, _ in BUTIN} <= noms | {MECHE}, BUTIN
st_tpl = lambda ef: ','.join('%x#%x#%x#0#%s' % (121 if e == 112 else e, a, b if b > a else 0, de(a, b if b > a else -1)) for e, a, b in ef)

# ---------------------------------------------------------------- SQL
SQ = ["-- Antre d'Hell Mina (genere par C:\\DofusLocal\\creations\\donjons\\hell-mina\\generer.py)", 'SET NAMES utf8;', 'START TRANSACTION;',
      'DELETE FROM sorts WHERE id BETWEEN 9747 AND 9752;', 'DELETE FROM monsters WHERE id=%d;' % BOSS, 'DELETE FROM drops WHERE monsterId=%d;' % BOSS,
      'DELETE FROM item_template WHERE id BETWEEN %d AND %d;' % (ALLIANCE, CLEF), 'DELETE FROM itemsets WHERE id=%d;' % PANO,
      'DELETE FROM crafts WHERE id IN (%s);' % ','.join(map(str, RECETTES))]
for s in SORTS:
    SQ.append("INSERT INTO sorts (id,nom,sprite,spriteInfos,lvl1,lvl2,lvl3,lvl4,lvl5,lvl6,effectTarget,type,duration,invalid_state,needed_state) VALUES "
              "(%d,%s,-1,'0,0,0',%s,%s,%d,300,'','');" % (s['id'], q(s['n']), ','.join([q(sql_niveau(s))] * 6), q(cibles(s)), s['type']))
SQ.append("INSERT INTO monsters (id,name,gfxID,align,grades,colors,stats,statsInfos,spells,pdvs,points,inits,minKamas,maxKamas,exps,AI_Type,capturable,type,aggroDistance,isBoss,isArchmonster) VALUES "
          "(%d,'Hell Mina',%d,-1,%s,'-1,-1,-1',%s,%s,%s,%s,%s,%s,1500,3000,%s,2,0,1,0,1,0);" % (
              BOSS, GFX_BOSS, q('|'.join([GRADE] * 5)), q('|'.join([STATS] * 5)), q(info_vlad), q('|'.join([';'.join('%d@1' % i for i in ordre)] * 5)),
              q('|'.join([str(g1['lp'])] * 5)), q('|'.join(['%d;%d' % (g1['ap'], g1['mp'])] * 5)), q('|'.join([str(g1['i'])] * 5)), q('|'.join(['900000'] * 5))))
for o in (ALLIANCE, CAPE, PERTUISANE, MECHE, CLEF):
    x = I[str(o)]; ef = STATS_OBJ.get(o, [])
    SQ.append("INSERT INTO item_template (id,type,name,level,statsTemplate,pod,panoplie,prix,conditions,armesInfos,sold,avgPrice,points,exchangesObject,newPrice) VALUES "
              "(%d,%d,%s,%d,%s,%d,%d,%d,'',%s,0,0,0,0,0);" % (o, x['t'], q(x['n']), x['l'], q(st_tpl(ef)), x['w'], PANO if x.get('s') == PANO else -1,
                                                           PRIX.get(o, 100 * x['l']), q(ARME.get(o, ''))))
SQ.append("INSERT INTO itemsets VALUES (%d, %s, %s, %s);" % (PANO, q(IS['n']), q(', '.join(str(v) for _, v in sorted(IS['i'].items()))),
                                                         q(';'.join(','.join('%d:%d' % e for e in BONUS.get(n, [])) for n in range(2, 10)))))
for o, ing in RECETTES.items():
    job, sk = METIER[I[str(o)]['t']]
    SQ.append('INSERT INTO crafts (id,craft) VALUES (%d,%s);' % (o, q(';'.join('%d*%d' % y for y in ing))))
    SQ.append("UPDATE jobs_data SET crafts=SUBSTRING(REPLACE(CONCAT('|',crafts),'|%d;','|%d;%d,'),2) WHERE id=%d "
              "AND CONCAT(',',REPLACE(REPLACE(crafts,';',','),'|',','),',') NOT LIKE '%%,%d,%%';" % (sk, sk, o, job, o))
    assert sql("select count(*) from jobs_data where id=%d and concat('|',crafts) like '%%|%d;%%'" % (job, sk))[0][0] == '1', (o, job, sk)
for o, pc in BUTIN:
    nom = I[str(o)]['n'] if str(o) in I else sql('select name from item_template where id=%d' % o)[0][0]
    SQ.append("INSERT INTO drops (monsterName,monsterId,objectName,objectId,percentGrade1,percentGrade2,percentGrade3,percentGrade4,percentGrade5,ceil,action,level) VALUES "
              "('Hell Mina',%d,%s,%d,%s,0,'-1',-1);" % (BOSS, q(nom), o, ','.join(['%.3f' % pc] * 5)))
SQ.append('COMMIT;'); w('hell-mina.sql', '\n'.join(SQ) + '\n')

# ---------------------------------------------------------------- Lua serveur (comme merkator\sortie\AquadomeMerkator.lua)
D = ab('D')
grp = lambda l: '{' + ', '.join('{%d, {1, 2, 3, 4, 5}}' % m for m in l) + '}'
suite = [(SALLES[k + 1], ARR[SALLES[k + 1]]) for k in range(4)] + [(ENTREE_CARTE, SORTIE)]
lua = '''-- Donjon "Antre d'Hell Mina" (comme Abrak) : 5 salles 32440-32444, boss Hell Mina (10224).
-- Genere par C:\\DofusLocal\\creations\\donjons\\hell-mina\\generer.py (ne pas modifier a la main).
-- Entree : gardien (PNJ %d) carte %d case %d, Clef de l'Antre d'Hell Mina (%d) ou trousseau.
-- Pour annuler : retirer la ligne requireReload("data/HellMina") de Data.lua.
require("./data/Dungeons")

local salles = {
%s
}

for mapId, s in pairs(salles) do
    local map = MAPS[mapId]
    if map then
        map.onFightEnd[PVMFightType] = fightEndTeleportWinnerPlayer(s.winDest[1], s.winDest[2])
        map.staticGroups = {
            {s.cell, s.group}
        }
    end
end

HellMinaDungeon = Dungeon(%d, %d, %d, %d, {%d, %d})

local npc = Npc(%d, %d)
npc.sales = {
    {item = %d}
}

---@param p Player
---@param answer number
function npc:onTalk(p, answer)
    HellMinaDungeon:onTalkToGateKeeper(p, answer)
end

RegisterNPCDef(npc)

local entree = MAPS[%d]
if entree then
    entree.npcs[%d] = {%d, 1}
end
''' % (PNJ, ENTREE_CARTE, CASE_PNJ, CLEF,
       '\n'.join('    [%d] = {cell = %d, group = %s, winDest = {%d, %d}},' % (mid, GRC[mid], grp(GROUPES[k]), *suite[k]) for k, mid in enumerate(SALLES)),
       CLEF, QUESTION, REP_TROUSSEAU, REP_CLEF, SALLES[0], ARR[SALLES[0]], PNJ, PNJ_GFX, CLEF, ENTREE_CARTE, PNJ, CASE_PNJ)
w('HellMina.lua', lua)

# ---------------------------------------------------------------- client (LangHellMina.as)
I_SORT = '{up:-1,pc:[16777215,16777215,6573677,15921906],b:1,fc:[16777215,16777215,3677252,15527148],bc:[6972745,7105644,16777215,2039581]}'
def as_eff(lst):
    if lst is None: return 'null'
    out = []
    for x in lst:
        p = ['null' if v == -1 else str(v) for v in x['p']]
        out.append('[%d,%s,%s,%s,%d,0,""' % (x['e'], p[0], p[1], p[2], x['t']) + (',true,"%s"]' % de(x['p'][0], x['p'][1]) if x['de'] else ',true]'))
    return '[' + ','.join(out) + ']'
def as_niveau(s, nv):
    return '[%s,%s,%d,%d,%d,%d,%d,%s,%s,%s,false,0,%d,%d,%d,"%s",[],[1,3,18,19,41],0,false,%d]' % (
        as_eff(s['eff']), as_eff(s['crit']), s['pa'], s['po'][0], s['po'][1], s['cc'] if s['crit'] else 0, s['ec'],
        str(s['ligne']).lower(), str(s['ldv']).lower(), str(s['libre']).lower(), s['tour'], s['cible'], s['cd'], zones(s), 970000 + (s['id'] - 9747) * 10 + nv)
gm = ','.join('g%d:{l:%d,r:[%s],e:true,lp:%d,ap:%d,mp:%d,i:%d,s:[%s]}' % (g, g1['l'], ','.join(str(r[str(i)]) for i in range(7)), g1['lp'], g1['ap'], g1['mp'], g1['i'],
                                                                     ','.join('{i:%d,l:1}' % i for i in ordre)) for g in range(1, 6))
obj = []
for o in (ALLIANCE, CAPE, PERTUISANE, MECHE, CLEF):
    x = I[str(o)]; e = x.get('e')
    obj.append('               o.u[%d] = {n:%s,nn:%s,t:%d,d:%s,ep:1,g:%d,l:%d,wd:true,fm:true,es:true,w:%d,p:%d,drop:[%s]%s%s,ef:{}};' % (
        o, s_as(x['n']), s_as(x['nn']), x['t'], s_as(x['d']), x['g'], x['l'], x['w'], x['p'], str(BOSS) if o in dict(BUTIN) else '',
        ',s:%d' % PANO if x.get('s') == PANO else '', ',e:[%s]' % ','.join(str(e[str(i)]).lower() for i in range(8)) if e else ''))
AS = '''// Antre d'Hell Mina comme Abrak : salles 32440-32444 (sous-zone 872), boss Hell Mina, sorts, objets, panoplie, recettes, gardien.
// Genere par C:\\DofusLocal\\creations\\donjons\\hell-mina\\generer.py : ne pas modifier a la main. Appele par DofusTranslator.getValueFromSOXtra.
class dofus.LangHellMina
{
   static var _oFait = {};
   function LangHellMina()
   {
   }
   static function contient(a, v)
   {
      var _loc3_ = 0;
      while(_loc3_ < a.length)
      {
         if(a[_loc3_] == v)
         {
            return true;
         }
         _loc3_ = _loc3_ + 1;
      }
      return false;
   }
   static function appliquer(sKey, o)
   {
      if(o == undefined || o == null)
      {
         return undefined;
      }
      if(dofus.LangHellMina._oFait[sKey] == o)
      {
         return undefined;
      }
      dofus.LangHellMina._oFait[sKey] = o;
      switch(sKey)
      {
         case "M":
            o[%(boss)d] = {n:"Hell Mina",nn:"HELL MINA",g:%(gfx)d,b:%(race)d,a:-1,k:false,d:true,s:true,e:true,colors:{acc:"0,0,0,0",c1:-1,c2:-1,c3:-1},spawn:{a:[],sa:[]},%(gm)s};
            break;
         case "MD":
            o[%(boss)d] = new Object();
%(md)s
            break;
         case "S":
%(sorts)s
            break;
         case "I":
            if(o.u != undefined)
            {
%(obj)s
            }
            break;
         case "IS":
            o[%(pano)d] = {n:%(pano_n)s,i:[%(pano_i)s],b:{%(pano_b)s}};
            break;
         case "CR":
%(cr)s
            break;
         case "SK":
%(sk)s
            break;
         case "N":
            if(o.d != undefined)
            {
               o.d[%(pnj)d] = {n:"Gardien de l\\'Antre d\\'Hell Mina",a:[1,3]};
            }
            break;
         case "D":
            if(o.q != undefined && o.a != undefined)
            {
               o.q[%(qu)d] = %(qu_t)s;
               o.a[%(rep)d] = %(rep_t)s;
            }
            break;
         case "MA":
            if(o.m != undefined && o.sa != undefined)
            {
               o.sa[%(sa)d] = {n:%(sa_n)s,a:%(area)d,m:[%(mus)s],v:[%(v)s],tc:[%(tc)s],tt:"%(tt)s"};
%(cartes)s
            }
      }
      return undefined;
   }
}
'''
SA = ab('MA')['sa'][str(SA_CLIENT)]
AS = AS % dict(boss=BOSS, gfx=GFX_BOSS, race=AM['b'], gm=gm,
               md='\n'.join('            o[%d][%d] = {t:[%s],pp:0,c:false};' % (BOSS, o, ','.join(['%g' % pc] * 5)) for o, pc in BUTIN),
               sorts='\n'.join('            o[%d] = {n:%s,d:%s,i:%s,p:false,g:false,b:0,t:0,o:0,c:0,%s};' % (
                   s['id'], s_as(s['n']), s_as(s['d']), I_SORT, ','.join('l%d:%s' % (n, as_niveau(s, n)) for n in range(1, 7))) for s in SORTS),
               obj='\n'.join(obj), pano=PANO, pano_n=s_as(IS['n']), pano_i=','.join(str(v) for _, v in sorted(IS['i'].items())),
               pano_b=','.join('%s:"%s"' % (k, v) for k, v in sorted(IS['b'].items())),
               cr='\n'.join('            o[%d] = [%s];' % (o, ','.join('[%d,%d]' % y for y in ing)) for o, ing in RECETTES.items()),
               sk='\n'.join('            if(o[%d] != undefined && o[%d].cl != undefined && !dofus.LangHellMina.contient(o[%d].cl,%d))\n            {\n               o[%d].cl.push(%d);\n            }'
                            % (sk, sk, sk, o, sk, o) for o, (j_, sk) in ((o, METIER[I[str(o)]['t']]) for o in RECETTES)),
               pnj=PNJ, qu=QUESTION, qu_t=s_as(D['q'][str(QUESTION)]), rep=REP_CLEF, rep_t=s_as(D['a'][str(REP_CLEF)]),
               sa=SA_CLIENT, sa_n=s_as(SA['n']), area=SA['a'], mus=','.join(str(v) for _, v in sorted(SA['m'].items())),
               v=','.join(str(v) for _, v in sorted(SA['v'].items())), tc=','.join('"%s"' % v for _, v in sorted(SA['tc'].items())), tt=SA['tt'],
               cartes='\n'.join(lang_ma))
w('LangHellMina.as', AS)
rap += ['boss : niveau %d, %d PV, %d PA / %d PM, initiative %d, res %s (Abrak) ; stats %s (choisies : Abrak ne les donne pas)' % (g1['l'], g1['lp'], g1['ap'], g1['mp'], g1['i'], GRADE, STATS),
        'groupes (choisis : Abrak ne les met pas dans son client) : monstres de la Foret malefique (sous-zone 9), 8 par salle ; salle 5 = boss + 7',
        'objets : stats Abrak (ISTA) ; recettes, niveaux, poids, bonus de panoplie = Abrak',
        'butin du boss (Abrak) : %s' % BUTIN]
w('rapport.txt', '\n'.join(rap) + '\n'); print('\n'.join(rap)); print('ok : %d lignes SQL' % len(SQ))
