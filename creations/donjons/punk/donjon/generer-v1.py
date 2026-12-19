# Genere tout le donjon "La Casse Engloutie" depuis une seule description :
#   casse.sql            -> base starloco_game (monstres, sorts, clef, butin)
#   CasseEngloutie.lua   -> serveur (salles, groupes, PNJ gardien, clef)
#   LangPerso.as         -> client (noms et textes des monstres, sorts, clef, PNJ, dialogue)
# python generer.py   (ecrit les 3 fichiers a cote de ce script)
import os, json
ICI = os.path.dirname(os.path.abspath(__file__))

# ---------------------------------------------------------------- identifiants
RIV, BID, ROU, MOU = 3950, 3951, 3952, 3953
CLEF = 20400
PNJ = 1600
QUESTION, REP_CLEF, REP_TROUSSEAU = 10200, 103100, 6602
CARTE_PNJ, CELLULE_PNJ = 7411, 392           # zaap d'Astrub
ENTREE = (10203, 332)
SORTIE = (10213, 452)                        # sortie des egouts de Bonta

# ---------------------------------------------------------------- sorts
# effet = (id, min, max, tours, special) ; zone par effet ; niveaux 1..5 : degats x (0.75 .. 1.0)
def dmg(eid, a, b, tours=0):
    return dict(e=eid, a=a, b=b, t=tours)

SORTS = [
    dict(id=3600, n="Rivet Incandescent", d="Tire un rivet chauffé à blanc qui occasionne des dommages Feu.",
         eff=[dmg(99, 26, 35)], crit=[dmg(99, 36, 45)], pa=4, po=(2, 8), ligne=False, ldv=True, modpo=True,
         tour=0, cible=2, cd=0, zone="Pa", type=0),
    dict(id=3601, n="Rivet Explosif", d="Un rivet bourré de poudre qui explose et brûle tout autour de la cible.",
         eff=[dmg(99, 21, 30)], crit=[dmg(99, 31, 40)], pa=5, po=(3, 7), ligne=False, ldv=True, modpo=True,
         tour=1, cible=0, cd=0, zone="Cb", type=0),
    dict(id=3602, n="Fiole Toxique", d="Lance une fiole de jus de ferraille : dommages Air, puis poison pendant 3 tours.",
         eff=[dmg(98, 21, 30), dmg(98, 11, 15, 3)], crit=[dmg(98, 31, 40), dmg(98, 16, 20, 3)], pa=4, po=(1, 6),
         ligne=False, ldv=True, modpo=True, tour=0, cible=1, cd=0, zone="PaPa", type=0),
    dict(id=3603, n="Fumée Corrosive", d="Un nuage âcre qui ronge l'armure et colle aux bottes : dommages Air et perte de PM.",
         eff=[dmg(98, 16, 25), dmg(127, 1, 2, 1)], crit=[dmg(98, 26, 35), dmg(127, 2, 2, 1)], pa=5, po=(2, 5),
         ligne=False, ldv=True, modpo=False, tour=1, cible=0, cd=2, zone="CbCb", type=0),
    dict(id=3604, n="Vapeur Réparatrice", d="Une bouffée de vapeur tiède qui remet un allié d'aplomb.",
         eff=[dmg(108, 151, 250)], crit=[dmg(108, 251, 350)], pa=3, po=(0, 6), ligne=False, ldv=False, modpo=False,
         tour=2, cible=0, cd=0, zone="Pa", type=3, fixe=True),
    dict(id=3605, n="Bulle de Mousse", d="Enveloppe un allié d'une mousse épaisse qui réduit les dommages reçus.",
         eff=[dmg(265, 40, -1, 2)], crit=[dmg(265, 60, -1, 2)], pa=3, po=(0, 5), ligne=False, ldv=False, modpo=False,
         tour=1, cible=0, cd=3, zone="Pa", type=1, fixe=True),
    dict(id=3606, n="Jet d'Eau Croupie", d="Un jet d'eau rouillée sous pression : dommages Eau.",
         eff=[dmg(96, 21, 30)], crit=[dmg(96, 31, 40)], pa=4, po=(1, 5), ligne=False, ldv=True, modpo=True,
         tour=0, cible=2, cd=0, zone="Pa", type=0),
    dict(id=3607, n="Poing Rouillé", d="Un coup de poing blindé qui occasionne de lourds dommages Terre.",
         eff=[dmg(97, 46, 65)], crit=[dmg(97, 66, 85)], pa=5, po=(1, 1), ligne=False, ldv=True, modpo=False,
         tour=0, cible=2, cd=0, zone="Pa", type=0),
    dict(id=3608, n="Séisme de Ferraille", d="Pépé frappe le sol : la ferraille vole et blesse tout le monde autour de lui.",
         eff=[dmg(97, 31, 45)], crit=[dmg(97, 46, 60)], pa=6, po=(0, 0), ligne=False, ldv=False, modpo=False,
         tour=1, cible=0, cd=2, zone="Cc", type=0),
    dict(id=3609, n="Appel des Mousses", d="Pépé siffle et un Mousse Pompiste accourt pour l'aider.",
         invoc=MOU, pa=4, po=(1, 1), ligne=False, ldv=False, modpo=False, tour=1, cible=0, cd=3, zone="Pa", type=-1),
    dict(id=3610, n="Armure de Rouille", d="Pépé se couvre de plaques rouillées : il réduit fortement les dommages reçus.",
         eff=[dmg(265, 80, -1, 2)], crit=[dmg(265, 120, -1, 2)], pa=3, po=(0, 0), ligne=False, ldv=False, modpo=False,
         tour=1, cible=0, cd=4, zone="Pa", type=1, fixe=True),
]
ECH_NIV = [0.75, 0.81, 0.87, 0.94, 1.0, 1.0]


def niveau(s, nv):
    """effets (liste) et coup critique pour le niveau nv (1..6)"""
    if 'invoc' in s:
        return [(181, s['invoc'], min(nv, 5), -1, 0, None)], None
    k = 1.0 if s.get('fixe') else ECH_NIV[nv - 1]
    def conv(lst):
        out = []
        for x in lst:
            a = max(1, int(round(x['a'] * k)))
            b = -1 if x['b'] == -1 else max(a, int(round(x['b'] * k)))
            out.append((x['e'], a, b, -1, x['t'], (a, b)))
        return out
    return conv(s['eff']), conv(s['crit'])


def de(a, b):
    if b == -1 or b == a: return '0d0+%d' % a
    return '1d%d+%d' % (b - a + 1, a - 1)


def sql_effets(lst):
    if lst is None: return '-1'
    parts = []
    for eid, a, b, sp, t, ab in lst:
        if ab is None: parts.append('%d;%d;%d;%d;%d;0' % (eid, a, b, sp, t))
        else: parts.append('%d;%d;%d;%d;%d;0;%s' % (eid, a, b, sp, t, de(*ab)))
    return '|'.join(parts)


def sql_niveau(s, nv):
    e, c = niveau(s, nv)
    zones = s['zone'] if c is None else s['zone'] + s['zone']
    cc = '0, 0' if 'invoc' in s else '50, 100'
    return '%s,%s, %d, %d, %d, %s, %s, %s, %s, %s, 0, %d, %d, %d, %s,-1,18; 19; 3; 1; 41, 0, false' % (
        sql_effets(e), sql_effets(c), s['pa'], s['po'][0], s['po'][1], cc,
        str(s['ligne']).lower(), str(s['ldv']).lower(), 'true' if 'invoc' in s else 'false', str(s['modpo']).lower(),
        s['tour'], s['cible'], s['cd'], zones)


def as_effets(lst):
    if lst is None: return 'null'
    parts = []
    for eid, a, b, sp, t, ab in lst:
        bb = 'null' if b == -1 else str(b)
        if ab is None: parts.append('[%d,%d,%s,null,%d,0,"",true]' % (eid, a, bb, t))
        else: parts.append('[%d,%d,%s,null,%d,0,"",true,"%s"]' % (eid, a, bb, t, de(*ab)))
    return '[' + ','.join(parts) + ']'


def as_niveau(s, nv):
    e, c = niveau(s, nv)
    zones = s['zone'] if c is None else s['zone'] + s['zone']
    cc = '0,0' if 'invoc' in s else '50,100'
    return '[%s,%s,%d,%d,%d,%s,%s,%s,%s,%s,0,%d,%d,%d,"%s",[],[1,3,18,19,41],0,false,%d]' % (
        as_effets(e), as_effets(c), s['pa'], s['po'][0], s['po'][1], cc,
        str(s['ligne']).lower(), str(s['ldv']).lower(), 'true' if 'invoc' in s else 'false', str(s['modpo']).lower(),
        s['tour'], s['cible'], s['cd'], zones, 900000 + (s['id'] - 3600) * 10 + nv)

# ---------------------------------------------------------------- monstres
# res = neutre;terre;feu;eau;air ; stats = force,sagesse,intelligence,chance,agilite ; +pas par grade
MONSTRES = [
    dict(id=RIV, n="Riveteur Crête-Rouge", gfx=9150, niv=[152, 158, 164, 170, 176],
         res=[10, 10, 30, -10, 10], esq=60, stats=[60, 100, 400, 60, 60], pas=[10, 10, 40, 10, 10],
         pdv=[2800, 3200, 3600, 4000, 4400], pts=(10, 4), init=1500, xp=[52000, 60000, 68000, 76000, 84000],
         kamas=(60, 180), infos="20;20;0;0", sorts=[3600, 3601], boss=False),
    dict(id=BID, n="Bidouilleur Anarchiste", gfx=9151, niv=[154, 160, 166, 172, 178],
         res=[10, -10, 10, 20, 30], esq=70, stats=[60, 100, 60, 60, 400], pas=[10, 10, 10, 10, 40],
         pdv=[2600, 3000, 3400, 3800, 4200], pts=(10, 5), init=1700, xp=[54000, 62000, 70000, 78000, 86000],
         kamas=(60, 180), infos="20;20;0;0", sorts=[3602, 3603], boss=False),
    dict(id=MOU, n="Mousse Pompiste", gfx=9153, niv=[150, 156, 162, 168, 174],
         res=[20, 20, 0, 30, 0], esq=50, stats=[40, 200, 300, 300, 40], pas=[5, 20, 30, 30, 5],
         pdv=[3000, 3400, 3800, 4200, 4600], pts=(8, 3), init=1300, xp=[50000, 57500, 65000, 72500, 80000],
         kamas=(60, 180), infos="0;0;60;0", sorts=[3604, 3605, 3606], boss=False),
    dict(id=ROU, n="Pépé Rouillard", gfx=9152, niv=[180, 185, 190, 195, 200],
         res=[25, 40, 15, -10, 15], esq=100, stats=[400, 200, 60, 60, 60], pas=[50, 25, 10, 10, 10],
         pdv=[9000, 10000, 11000, 12000, 13000], pts=(12, 3), init=1000, xp=[300000, 350000, 400000, 450000, 500000],
         kamas=(800, 1500), infos="20;30;0;3", sorts=[3607, 3608, 3609, 3610], boss=True),
]


def grade(m, g):
    r = [v + 2 * g for v in m['res']] + [m['esq'] + 10 * g, m['esq'] + 10 * g]
    st = [s + p * g for s, p in zip(m['stats'], m['pas'])]
    return r, st

# ---------------------------------------------------------------- butin (monstre, objet, % par grade)
BUTIN = [
    (RIV, 312, 20), (RIV, 441, 15), (RIV, 442, 10), (RIV, CLEF, 2),
    (BID, 443, 15), (BID, 444, 12), (BID, 445, 12), (BID, CLEF, 2),
    (MOU, 350, 12), (MOU, 446, 10), (MOU, 7032, 8), (MOU, CLEF, 2),
    (ROU, 313, 60), (ROU, 7033, 40), (ROU, 7032, 40), (ROU, CLEF, 10),
]
NOMS_OBJETS = {312: "Fer", 441: "Cuivre", 442: "Bronze", 443: "Kobalte", 444: "Etain", 445: "Manganese",
               350: "Argent", 446: "Bauxite", 7032: "Silicate", 313: "Or", 7033: "Dolomite", CLEF: "Clef de la Casse Engloutie"}

TXT = dict(
    clef_n="Clef de la Casse Engloutie",
    clef_d="Une grosse clef rouillée qui ouvre la bouche d'égout menant à la Casse Engloutie, le repaire de Pépé Rouillard. Elle sera détruite après utilisation.",
    pnj_n="Gardien de la Casse",
    question="Psst ! Sous cette bouche d'égout s'étend la Casse Engloutie, le repaire de Pépé Rouillard et de sa bande de punks. \n \nPour passer, il te faut la Clef de la Casse. Je peux t'en vendre une, si t'as les kamas... Et méfie-toi du vieux : tant que ses Mousses le soignent, il ne tombe pas !",
    rep_clef="Donner la Clef de la Casse Engloutie.",
)

# ================================================================= SQL
def q(s): return "'" + s.replace("\\", "\\\\").replace("'", "''") + "'"

def ascii_fr(s):
    import unicodedata
    return unicodedata.normalize('NFKD', s).encode('ascii', 'ignore').decode()

sql = ["-- La Casse Engloutie (genere par creations/donjons/punk/donjon/generer.py)", "SET NAMES utf8;"]
ids_s = ','.join(str(s['id']) for s in SORTS); ids_m = ','.join(str(m['id']) for m in MONSTRES)
sql += ["DELETE FROM sorts WHERE id IN (%s);" % ids_s, "DELETE FROM monsters WHERE id IN (%s);" % ids_m,
        "DELETE FROM drops WHERE monsterId IN (%s);" % ids_m, "DELETE FROM item_template WHERE id=%d;" % CLEF]
for s in SORTS:
    lv = [sql_niveau(s, n) for n in range(1, 7)]
    sql.append("INSERT INTO sorts (id,nom,sprite,spriteInfos,lvl1,lvl2,lvl3,lvl4,lvl5,lvl6,effectTarget,type,duration,invalid_state,needed_state) VALUES "
               "(%d,%s,-1,'0,0,0',%s,'0',%d,300,'','');" % (s['id'], q(ascii_fr(s['n'])), ','.join(q(x) for x in lv), s['type']))
for m in MONSTRES:
    grades, stats = [], []
    for g in range(5):
        r, st = grade(m, g); grades.append('%d@%s' % (m['niv'][g], ';'.join(map(str, r)))); stats.append(','.join(map(str, st)))
    spells = '|'.join(';'.join('%d@%d' % (sid, g + 1) for sid in m['sorts']) for g in range(5))
    sql.append("INSERT INTO monsters (id,name,gfxID,align,grades,colors,stats,statsInfos,spells,pdvs,points,inits,minKamas,maxKamas,exps,AI_Type,capturable,type,aggroDistance,isBoss,isArchmonster) VALUES "
               "(%d,%s,%d,-1,%s,'-1,-1,-1',%s,%s,%s,%s,%s,%s,%d,%d,%s,3,%d,1,%d,%d,0);" % (
                   m['id'], q(ascii_fr(m['n'])), m['gfx'], q('|'.join(grades)), q('|'.join(stats)), q('|'.join([m['infos']] * 5)),
                   q(spells), q('|'.join(map(str, m['pdv']))), q('|'.join(['%d;%d' % m['pts']] * 5)),
                   q('|'.join(str(m['init'] + 200 * g) for g in range(5))), m['kamas'][0], m['kamas'][1],
                   q('|'.join(map(str, m['xp']))), 0 if m['boss'] else 1, 0, 1 if m['boss'] else 0))
sql.append("INSERT INTO item_template (id,type,name,level,statsTemplate,pod,panoplie,prix,conditions,armesInfos,sold,avgPrice,points,exchangesObject,newPrice) VALUES "
           "(%d,84,%s,150,'',1,-1,15000,'','',0,0,0,0,0);" % (CLEF, q(TXT['clef_n'])))
nom_m = {m['id']: ascii_fr(m['n']) for m in MONSTRES}
for mid, oid, pc in BUTIN:
    sql.append("INSERT INTO drops (monsterName,monsterId,objectName,objectId,percentGrade1,percentGrade2,percentGrade3,percentGrade4,percentGrade5,ceil,action,level) VALUES "
               "(%s,%d,%s,%d,%s,%s,%s,%s,%s,0,'-1',-1);" % (q(nom_m[mid]), mid, q(NOMS_OBJETS[oid]), oid, *['%.3f' % (pc * (0.8 + 0.05 * g)) for g in range(5)]))
open(os.path.join(ICI, 'casse.sql'), 'w', encoding='utf-8', newline='\n').write('\n'.join(sql) + '\n')

# ================================================================= Lua serveur
G = '{1, 2, 3, 4, 5}'
def groupe(liste):
    return '{' + ', '.join('{%s, %s}' % (mid, gr) for mid, gr in liste) + '}'
R, B, M_, P = 'RIVETEUR', 'BIDOUILLEUR', 'MOUSSE', 'ROUILLARD'
SALLES = [
    (10203, 252, [(R, G), (R, G), (B, G), (B, G), (M_, G)], (10204, 176)),
    (10204, 268, [(R, G), (R, G), (B, G), (B, G), (M_, G), (M_, G)], (10205, 165)),
    (10205, 269, [(R, G), (R, G), (R, G), (B, G), (B, G), (M_, G), (M_, G)], (10211, 165)),
    (10211, 269, [(P, '{5}'), (R, G), (R, G), (B, G), (B, G), (M_, G), (M_, G)], SORTIE),
]
lua = '''-- Abrak : donjon "La Casse Engloutie" (niveau 150-200) : 3 salles + Pepe Rouillard.
-- Genere par C:\\DofusLocal\\creations\\donjons\\punk\\donjon\\generer.py (ne pas modifier a la main).
-- Salles reprises des egouts de Bonta (salles 4, 5, 6 et 8, que les raccourcis Abrak ne visitent plus).
-- Entree : PNJ "%(pnj_n)s" au zaap d'Astrub (il vend la clef). Pour annuler : retirer la ligne
-- requireReload("data/CasseEngloutie") de Data.lua.
require("./data/Dungeons")

local RIVETEUR, BIDOUILLEUR, ROUILLARD, MOUSSE = %(riv)d, %(bid)d, %(rou)d, %(mou)d

local salles = {
%(salles)s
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

CasseEngloutieDungeon = Dungeon(%(clef)d, %(question)d, %(trousseau)d, %(rep)d, {%(e_map)d, %(e_cell)d})

local npc = Npc(%(pnj)d, %(pnj_gfx)d)
npc.sales = {
    {item = %(clef)d}
}

---@param p Player
---@param answer number
function npc:onTalk(p, answer)
    CasseEngloutieDungeon:onTalkToGateKeeper(p, answer)
end

RegisterNPCDef(npc)

local zaap = MAPS[%(c_map)d]
if zaap then
    zaap.npcs[%(pnj)d] = {%(c_cell)d, 1}
end
''' % dict(pnj_n=ascii_fr(TXT['pnj_n']), riv=RIV, bid=BID, rou=ROU, mou=MOU, clef=CLEF, question=QUESTION,
           trousseau=REP_TROUSSEAU, rep=REP_CLEF, e_map=ENTREE[0], e_cell=ENTREE[1], pnj=PNJ, pnj_gfx=9153,
           c_map=CARTE_PNJ, c_cell=CELLULE_PNJ,
           salles='\n'.join('    [%d] = {cell = %d, group = %s, winDest = {%d, %d}},' % (mid, cell, groupe(gr), wd[0], wd[1]) for mid, cell, gr, wd in SALLES))
open(os.path.join(ICI, 'CasseEngloutie.lua'), 'w', encoding='utf-8', newline='\n').write(lua)

# ================================================================= AS2 client
def s_as(t): return '"' + t.replace('\\', '\\\\').replace('"', '\\"').replace("'", "\\'").replace('\n', '\\n') + '"'
I_SORT = '{up:-1,pc:[16777215,16777215,6573677,15921906],b:1,fc:[16777215,16777215,3677252,15527148],bc:[6972745,7105644,16777215,2039581]}'
lignes_m = []
for m in MONSTRES:
    gs = []
    for g in range(5):
        r, st = grade(m, g)
        gs.append('g%d:{l:%d,r:[%s],e:true,lp:%d,ap:%d,mp:%d,i:%d,s:[%s]}' % (
            g + 1, m['niv'][g], ','.join(map(str, r)), m['pdv'][g], m['pts'][0], m['pts'][1], m['init'] + 200 * g,
            ','.join('{i:%d,l:%d}' % (sid, g + 1) for sid in m['sorts'])))
    lignes_m.append('      M[%d] = {n:%s,nn:%s,g:%d,b:31,a:-1,k:false,d:%s,s:true,e:true,colors:{acc:"0,0,0,0",c1:-1,c2:-1,c3:-1},spawn:{a:[],sa:[]},%s};' % (
        m['id'], s_as(m['n']), s_as(m['n'].upper()), m['gfx'], 'true' if m['boss'] else 'false', ','.join(gs)))
lignes_s = []
for s in SORTS:
    lv = ','.join('l%d:%s' % (n, as_niveau(s, n)) for n in range(1, 7))
    lignes_s.append('      S[%d] = {n:%s,d:%s,i:%s,p:false,g:false,b:0,t:0,o:0,c:0,%s};' % (s['id'], s_as(s['n']), s_as(s['d']), I_SORT, lv))
drop_clef = '[' + ','.join(str(m['id']) for m in MONSTRES) + ']'
AS = '''// Textes du client pour le donjon "La Casse Engloutie" (monstres, sorts, clef, PNJ, dialogue).
// Genere par C:\\DofusLocal\\creations\\donjons\\punk\\donjon\\generer.py : ne pas modifier a la main.
// Ajoute en memoire aux donnees de langue (DofusTranslator.getValueFromSOXtra), une seule fois par donnee.
class dofus.LangPerso
{
   function LangPerso()
   {
   }
   static function appliquer(sKey, o)
   {
      if(o == undefined || o == null)
      {
         return undefined;
      }
      switch(sKey)
      {
         case "M":
            if(o[%(riv)d] == undefined)
            {
               dofus.LangPerso.monstres(o);
            }
            break;
         case "S":
            if(o[%(s0)d] == undefined)
            {
               dofus.LangPerso.sorts(o);
            }
            break;
         case "I":
            if(o.u != undefined && o.u[%(clef)d] == undefined)
            {
               o.u[%(clef)d] = {n:%(clef_n)s,nn:%(clef_nn)s,t:84,d:%(clef_d)s,ep:1,g:239,l:150,wd:true,fm:true,es:true,w:1,drop:%(drop)s,ef:{}};
            }
            break;
         case "N":
            if(o.d != undefined && o.d[%(pnj)d] == undefined)
            {
               o.d[%(pnj)d] = {n:%(pnj_n)s,a:[1,3]};
            }
            break;
         case "D":
            if(o.q != undefined && o.q[%(question)d] == undefined)
            {
               o.q[%(question)d] = %(question_t)s;
               o.a[%(rep)d] = %(rep_t)s;
            }
      }
      return undefined;
   }
   static function monstres(M)
   {
%(monstres)s
   }
   static function sorts(S)
   {
%(sorts)s
   }
}
''' % dict(riv=RIV, s0=SORTS[0]['id'], clef=CLEF, clef_n=s_as(TXT['clef_n']), clef_nn=s_as(TXT['clef_n'].upper()),
           clef_d=s_as(TXT['clef_d']), drop=drop_clef, pnj=PNJ, pnj_n=s_as(TXT['pnj_n']), question=QUESTION,
           question_t=s_as(TXT['question']), rep=REP_CLEF, rep_t=s_as(TXT['rep_clef']),
           monstres='\n'.join(lignes_m), sorts='\n'.join(lignes_s))
open(os.path.join(ICI, 'LangPerso.as'), 'w', encoding='utf-8', newline='\r\n').write(AS)
print('ok', len(sql), 'lignes SQL')
