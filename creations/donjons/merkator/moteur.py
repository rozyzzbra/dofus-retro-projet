# MOTEUR COMMUN de Sakai et Merkator (copie identique dans merkator\) + : chiffres d'Abrak (stats, recettes, butin fixes), armes (c['ARMES']), dommages en 121, rares remplacees par 1 piece chacune.
# Moteur commun pour refaire un donjon Dofus 3 sur le serveur Retro (StarLoco) + client 1.50.
# Tire de creations\donjons\frigost\glours\generer.py (meme SQL, Lua, AS), rendu generique :
#   - generer.py du donjon ne contient que les DONNEES (ids, sorts adaptes, salles, butin) et appelle fabriquer(cfg).
#   - panoplies, bonus, recettes et butin sont convertis AUTOMATIQUEMENT depuis donnees\textes.json (donnees\extraire.py),
#     les effets Dofus 3 sans equivalent Retro sont retires et listes dans sortie\adaptations.txt.
# Pour un autre donjon : copier donnees\extraire.py + generer.py, changer les parametres ; importer ce fichier tel quel.
import os, sys, json, csv, unicodedata, struct, zlib
sys.path.insert(0, 'C:/DofusLocal/outils/cartes'); sys.path.insert(0, 'C:/DofusLocal/creations/donjons/punk/swf')
import d3_carte as D
from swfgen import Swf, tag, rect
from PIL import Image

# ================================================================= sorts (aides pour ecrire les sorts adaptes)
ECH = 1.0       # degats comme sur Abrak (avant : 0.4)
def j(a, b): return max(1, int(round(a * ECH))), max(1, int(round(b * ECH)))
def R(eid, p1=-1, p2=-1, p3=-1, tours=0, de=False, zone='Pa', cible=0, ch=0):
    return dict(e=eid, p=(p1, p2, p3), t=tours, de=de, zone=zone, cible=cible, ch=ch)
def DMG(eid, a, b, zone='Pa', cible=0):
    x, y = j(a, b); return R(eid, x, y, de=True, zone=zone, cible=cible)
def S(id, n, d, eff, crit=None, pa=4, po=(1, 1), ligne=False, ldv=True, modpo=False, tour=0, cible=0, cd=0,
      type=0, cc=20, ec=100, libre=False, etat='', interdit=''):
    return dict(id=id, n=n, d=d, eff=eff, crit=crit, pa=pa, po=po, ligne=ligne, ldv=ldv, modpo=modpo, tour=tour,
                cible=cible, cd=cd, type=type, cc=cc, ec=ec, libre=libre, etat=etat, interdit=interdit)
ALLIE, ALLIES, ENNEMI, LANCEUR = 6, 4, 1, 32     # effectTarget

# ================================================================= objets : conversion des effets Dofus 3 -> Retro
GARDES = {125, 118, 123, 124, 126, 119, 117, 128, 111, 115, 138, 182, 174, 176, 178, 112, 220, 225,
          210, 211, 212, 213, 214, 240, 241, 242, 243, 244, 160, 161}
DOM_ELEM = {422, 424, 426, 428, 430}            # dommages Terre/Feu/Eau/Air/Neutre -> 112 (dommages), une seule fois
NOMS_RETIRES = {412: 'retrait PM', 410: 'retrait PA', 752: 'fuite', 753: 'tacle', 754: 'esquive PM/PA (Dofus 3)',
                416: 'res. poussee', 421: 'res. critiques', 418: 'dommages critiques', 419: 'res. dommages critiques',
                420: 'res. critiques', 414: 'dommages poussee', 162: 'esquive PA (Dofus 3)', 163: 'esquive PM (Dofus 3)',
                2800: '% dommages melee', 2803: '% res melee', 2804: '% dommages distance', 2807: '% res distance',
                2812: '% dommages sorts', 2815: '% dommages armes'}
TYPES_RETRO = set(range(1, 132)) - {67, 91, 92, 101, 117, 118, 124, 125, 127, 128, 129, 130}
METIER = {16: (27, 63), 17: (27, 64), 1: (16, 12), 9: (16, 11), 11: (15, 13), 10: (15, 14), 4: (18, 17)}   # type -> (metier, skill) Retro

ARME = {91, 92, 93, 94, 95, 96, 97, 98, 99, 100, 101}        # degats / retrait PA au coup d'arme
def effets_retro(effets, retires, arme=False):
    """[(id, min, max)] Retro depuis les effets Dofus 3 {id,min,max} ; max 0 = valeur fixe"""
    out, dom = [], 0
    for e in effets:
        a, b = e['min'] or 0, e['max'] or 0
        if b < a: b = a
        if e['id'] in GARDES or (arme and e['id'] in ARME): out.append((e['id'], a, b))
        elif e['id'] in DOM_ELEM: dom = max(dom, b)
        else: retires.add(NOMS_RETIRES.get(e['id'], 'effet %d' % e['id']))
    if dom: out.append((112, max(1, dom * 3 // 4), dom))
    return out

# ================================================================= icones (Dofus 3 -> icone Retro vectorielle HD)
sys.path.append('C:/DofusLocal/outils/icones')
from icone_hd import icone_swf            # icone_swf(png, sortie)

# ================================================================= monstres (monstres.csv, format du Glours)
def lire_monstres(chemin):
    L = []
    with open(chemin, encoding='utf-8-sig', newline='') as f:
        for r in csv.DictReader(f, delimiter=';'):
            li = lambda k: [int(x) for x in r[k].split('/')]
            L.append(dict(id=int(r['id']), n=r['nom'], gfx=int(r['sprite']), niv=li('niveaux'), res=li('res_neutre_terre_feu_eau_air'),
                          esq=int(r['esquive']), stats=li('stats_for_sag_int_cha_agi'), pas=li('pas_par_grade'), pdv=li('pdv'),
                          pts=(int(r['pa']), int(r['pm'])), init=int(r['initiative']), xp=li('xp'),
                          kamas=(int(r['kamas_min']), int(r['kamas_max'])), infos=r['infos'].replace('/', ';'), sorts=li('sorts'),
                          boss=r['boss'] == 'oui', res_fixes=r['res_fixes'] == 'oui'))
    return L
def grade(m, g):
    if m['res_fixes']: return m['res'] + [m['esq'], m['esq']], [x + p * g for x, p in zip(m['stats'], m['pas'])]
    return [v + 2 * g for v in m['res']] + [m['esq'] + 10 * g] * 2, [s + p * g for s, p in zip(m['stats'], m['pas'])]

# ================================================================= textes
def q(s): return "'" + s.replace("\\", "\\\\").replace("'", "''") + "'"
def ascii_fr(s): return unicodedata.normalize('NFKD', s.replace('Œ', 'Oe').replace('œ', 'oe')).encode('ascii', 'ignore').decode()
def s_as(t): return '"' + t.replace('\\', '\\\\').replace('"', '\\"').replace("'", "\\'").replace('\n', '\\n') + '"'
def de(a, b):
    if b == -1 or b == a: return '0d0+%d' % a
    return '1d%d+%d' % (b - a + 1, a - 1)


# ================================================================= decor peint de Dofus 3 (outil de Frigost, lu sans le modifier)
def fond_d3(mid, d3id, cv, OUT):
    """rend le decor Dofus 3 -> sortie/clips/fonds/<mid>.swf et met backgroundNum = mid dans le swf de la carte
    (MapHandler.as charge clips/fonds/<n>.swf pour 16000 <= n < 17000). Ne PAS mettre la carte en mode tactique force."""
    assert 16000 <= mid < 17000, 'fond peint : id de carte hors 16000-16999 (hook MapHandler.as)'
    sys.path.insert(0, 'C:/DofusLocal/creations/donjons/frigost/visuels_d3'); sys.path.insert(0, 'C:/DofusLocal/creations/donjons/sakai/visuels')
    import rendu_d3 as RD            # copie corrigee (lumieres + rotation) : sakai\visuels\rendu_d3.py
    import frigost_d3 as F3          # seulement fond_swf (outil Frigost, non modifie)
    assert RD.__file__.replace('\\', '/').find('sakai/visuels') > 0, RD.__file__
    img, manque = RD.rendre(D.charger_d3(d3id))
    fond = RD.vers_retro(img, cv['off']).convert('RGB')
    os.makedirs(os.path.join(OUT, 'apercus'), exist_ok=True); fond.save(os.path.join(OUT, 'apercus', 'fond_%d.png' % mid))
    F3.fond_swf(fond, os.path.join(OUT, 'clips', 'fonds', '%d.swf' % mid))
    f = os.path.join(OUT, 'cartes', '%d_0706131721X.swf' % mid)
    b = open(f, 'rb').read(); u = bytearray(b[:8] + zlib.decompress(b[8:])); n = 0
    for _, vals in D.pushes(bytes(u)):
        if len(vals) == 2 and vals[0][1] == 'c8' and vals[0][2] == 8 and vals[1][1] == 'i':
            u[vals[1][0]:vals[1][0] + 4] = struct.pack('<i', mid); n += 1      # backgroundNum -> fond Dofus 3
    assert n == 1, 'backgroundNum introuvable dans %s' % f
    open(f, 'wb').write(b'CWS' + u[3:4] + struct.pack('<I', len(u)) + zlib.compress(bytes(u[8:]), 9))
    return '  %d : decor peint Dofus 3 -> clips/fonds/%d.swf%s' % (mid, mid, (' (elements manquants : %s)' % manque) if manque else '')


def fabriquer(c):
    """c : dict de configuration (voir generer.py). Ecrit tout dans c['OUT'] ; n'installe rien."""
    OUT, DON, NOM = c['OUT'], c['DON'], c['NOM']
    os.makedirs(os.path.join(OUT, 'cartes'), exist_ok=True)
    TX = json.load(open(os.path.join(DON, 'textes.json'), encoding='utf-8'))
    OB = {int(k): v for k, v in TX['objets'].items()}
    OB.update(c.get('OBJETS_PERSO', {}))
    MONSTRES = lire_monstres(c['CSV']); SORTS = c['SORTS']; CLEF = c['CLEF']
    adapt = ['Adaptations Retro (generees) :'] + ['  sort ' + x for x in c.get('ADAPTATIONS_SORTS', [])]

    # ---------------------------------------------------------- objets : ressources, clef, panoplies (auto)
    OBJETS, ICO, ici = {}, {}, c['ICONE_DEBUT']
    def ajoute(oid, ef, pano):
        nonlocal ici
        o = OB[oid]; ef = c.get('STATS_FIXES', {}).get(oid, ef); t = o['type'] if o['type'] in TYPES_RETRO else 15
        num = o.get('gfx', ici)               # gfx = icone deja dans le client
        OBJETS[oid] = (t, o['nom'], c.get('NIVEAUX', {}).get(oid, o['niv']), num, o['desc'], c.get('POIDS', {}).get(oid, o['poids'] or 1), ef, pano)
        if 'gfx' not in o: ICO[oid] = (t, ici, o['icone'])
        ici += 1
    ajoute(CLEF, [], -1)
    for oid in c['RESSOURCES']: ajoute(oid, [], -1)
    PANOS = {}
    for sid, pid in c['PANOPLIES'].items():          # id panoplie Dofus 3 -> id itemsets Retro
        p = TX['panoplies'][str(sid)]; ret = set()
        for oid in p['objets']: ajoute(oid, effets_retro(OB[oid]['effets'], ret, oid in c.get('ARMES', {})), pid)
        bonus = {n + 1: effets_retro(b, ret) for n, b in enumerate(p['bonus']) if b}
        bonus = c.get('BONUS_FIXES', {}).get(pid, bonus)
        PANOS[pid] = (p['nom'], p['objets'], bonus)
        if ret: adapt.append('  panoplie %s : retire %s ; dommages elementaires -> dommages (112)' % (p['nom'], ', '.join(sorted(ret))))
    for pid in c.get('PANOPLIES_RETIREES', []):      # absentes chez Abrak (retirees apres coup : les numeros d'icones ne bougent pas)
        for oid in PANOS.pop(pid)[1]: del OBJETS[oid]; ICO.pop(oid, None)
    # recettes : ingredients absents du donjon remplaces (rares -> c['SUBST_RARE'], autres -> c['SUBST_COMMUN'])
    RECETTES, subst = {}, set()
    for pid, (n, objs, b) in PANOS.items():
        for oid in objs:
            if oid in c.get('RECETTES_FIXES', {}): continue
            r = OB[oid]['recette']
            if not r or OB[oid]['type'] not in METIER: continue
            ing = {}
            for i, n_ in r['ing']:
                if i not in OBJETS and i not in c['INGREDIENTS_GARDES']:
                    subst.add(OB[i]['nom'] if i in OB else str(i))
                    i, n_ = (c['SUBST_RARE'], 1) if n_ <= 3 else (c['SUBST_COMMUN'], min(n_, c.get('SUBST_MAX', 10)))
                ing[i] = ing.get(i, 0) + n_
            RECETTES[oid] = METIER[OB[oid]['type']] + (sorted(ing.items()),)
    for oid, (job, sk, ing) in c.get('RECETTES_FIXES', {}).items(): RECETTES[oid] = (job, sk, sorted(ing))
    if subst: adapt.append('  recettes : ingredients absents de Retro remplaces (-> %s si quantite <= 3, sinon %s, quantite plafonnee a %d) : %s'
                           % (OB[c['SUBST_RARE']]['nom'], OB[c['SUBST_COMMUN']]['nom'], c.get('SUBST_MAX', 10), ', '.join(sorted(subst))))
    # butin = taux Dofus 3 (grade 1), seulement les objets du donjon ; + clef ajoutee (Retro)
    BUTIN = []
    for m in MONSTRES:
        for d in TX['butin'].get(str(m['id']), []):
            if d['objet'] in OBJETS and d['objet'] != CLEF:
                BUTIN.append((m['id'], d['objet'], min(d['pc'][0], c.get('BUTIN_MAX', 100))))
        if c.get('CLEF_BUTIN') and m['id'] in c['CLEF_BUTIN']: BUTIN.append((m['id'], CLEF, c['CLEF_BUTIN'][m['id']]))
    BUTIN += c.get('BUTIN_EN_PLUS', [])
    if 'BUTIN_FIXE' in c: BUTIN = c['BUTIN_FIXE']          # taux d'Abrak, les memes a tous les grades

    # ---------------------------------------------------------- icones
    for oid, (t, num, ico_d3) in ICO.items():
        png = os.path.join(DON, 'icones', '%d_Sprite.png' % ico_d3)
        png = c.get('ICONES_PNG', {}).get(oid, png)          # image d'Abrak quand l'extraction l'a
        if os.path.exists(png): icone_swf(png, os.path.join(OUT, 'clips', 'items', str(t), '%d.swf' % num))
        else: adapt.append('  ICONE MANQUANTE objet %d (%s)' % (oid, OB[oid]['nom']))

    # ---------------------------------------------------------- cartes
    CONV, rapport = {}, []
    for mid, d3id, nom, x, y, gr in c['SALLES']:
        if c.get('CARTES'):                   # module avec salle(mid) et ecrire(...) : disposition fournie (cartes_abrak.py)
            cv = CONV[mid] = c['CARTES'].salle(mid)
            c['CARTES'].ecrire(mid, x, y, c['SA_SERVEUR'], cv, c['NOM_DONJON'] + ', ' + nom, os.path.join(OUT, 'cartes'))
        else:
            cv = D.convertir(mid, D.charger_d3(d3id), c['THEME']); CONV[mid] = cv
            D.ecrire(mid, x, y, c['SA_SERVEUR'], cv, d3id, c['NOM_DONJON'] + ', ' + nom, os.path.join(OUT, 'cartes'))
        if c.get('FOND_D3'): rapport.append(fond_d3(mid, d3id, cv, OUT))
        assert len(cv['p_m']) >= len(gr), 'pas assez de cases pour le groupe de %d' % mid
        rapport.append('%d <- D3 %d %-25s decalage %d, %3d cases marchables, placements %d/%d, equipes reliees : %s'
                       % (mid, d3id, nom, cv['off'], len(cv['walk']), len(cv['p_j']), len(cv['p_m']), 'oui' if cv['relies'] else 'NON'))
    arrivee = lambda mid: CONV[mid]['p_j'][0]

    # ---------------------------------------------------------- SQL
    def sql_effets(lst):
        if lst is None: return '-1'
        out = []
        for x in lst:
            p = x['p']; s = '%d;%s;%d;%d;%d;%d' % (x['e'], p[0], p[1], p[2], x['t'], x['ch'])
            if x['de']: s += ';' + de(p[0], p[1])
            out.append(s)
        return '|'.join(out)
    zones = lambda s: ''.join(x['zone'] for x in s['eff']) + ('' if s['crit'] is None else ''.join(x['zone'] for x in s['crit']))
    cibles = lambda s: ';'.join(str(x['cible']) for x in s['eff']) + ':' + ';'.join(str(x['cible']) for x in (s['crit'] or s['eff']))
    def sql_niveau(s):
        cc = '%d, %d' % (s['cc'] if s['crit'] is not None else 0, s['ec'])
        return '%s,%s, %d, %d, %d, %s, %s, %s, %s, %s, 0, %d, %d, %d, %s,-1,18; 19; 3; 1; 41, 0, false' % (
            sql_effets(s['eff']), sql_effets(s['crit']), s['pa'], s['po'][0], s['po'][1], cc,
            str(s['ligne']).lower(), str(s['ldv']).lower(), str(s['libre']).lower(), str(s['modpo']).lower(),
            s['tour'], s['cible'], s['cd'], zones(s))
    stats_template = lambda ef: ','.join('%x#%x#%x#0#%s' % (121 if e == 112 else e, a, b if b > a else 0, de(a, b)) for e, a, b in ef)

    ids_m = ','.join(str(i) for i in [m['id'] for m in MONSTRES] + c.get('MONSTRES_ANCIENS', [])); ids_o = ','.join(str(i) for i in OBJETS)
    ids_s = ','.join(str(i) for i in [s['id'] for s in SORTS] + c.get('SORTS_ANCIENS', []))
    sql = ["-- %s (genere par %s)" % (c['NOM_DONJON'], c['SOURCE']), "SET NAMES utf8;",
           "DELETE FROM sorts WHERE id IN (%s);" % ids_s, "DELETE FROM monsters WHERE id IN (%s);" % ids_m,
           "DELETE FROM drops WHERE monsterId IN (%s);" % ids_m, "DELETE FROM item_template WHERE id IN (%s);" % ids_o,
           "DELETE FROM itemsets WHERE id IN (%s);" % ','.join(str(p) for p in PANOS)]
    if RECETTES: sql.append("DELETE FROM crafts WHERE id IN (%s);" % ','.join(str(i) for i in RECETTES))
    for s in SORTS:
        lv = [sql_niveau(s)] * 6
        sql.append("INSERT INTO sorts (id,nom,sprite,spriteInfos,lvl1,lvl2,lvl3,lvl4,lvl5,lvl6,effectTarget,type,duration,invalid_state,needed_state) VALUES "
                   "(%d,%s,-1,'0,0,0',%s,%s,%d,300,%s,%s);" % (s['id'], q(ascii_fr(s['n'])), ','.join(q(x) for x in lv), q(cibles(s)), s['type'], q(s['interdit']), q(s['etat'])))
    for m in MONSTRES:
        grades, stats = [], []
        for g in range(5):
            r, st = grade(m, g); grades.append('%d@%s' % (m['niv'][g], ';'.join(map(str, r)))); stats.append(','.join(map(str, st)))
        spells = '|'.join(';'.join('%d@%d' % (sid, g + 1) for sid in m['sorts']) for g in range(5))
        sql.append("INSERT INTO monsters (id,name,gfxID,align,grades,colors,stats,statsInfos,spells,pdvs,points,inits,minKamas,maxKamas,exps,AI_Type,capturable,type,aggroDistance,isBoss,isArchmonster) VALUES "
                   "(%d,%s,%d,-1,%s,'-1,-1,-1',%s,%s,%s,%s,%s,%s,%d,%d,%s,3,%d,1,%d,%d,0);" % (
                       m['id'], q(ascii_fr(m['n'])), m['gfx'], q('|'.join(grades)), q('|'.join(stats)), q(m['infos']),
                       q(spells), q('|'.join(map(str, m['pdv']))), q('|'.join(['%d;%d' % m['pts']] * 5)),
                       q('|'.join([str(m['init'])] * 5)), m['kamas'][0], m['kamas'][1],
                       q('|'.join(map(str, m['xp']))), 0 if m['boss'] else 1, 0, 1 if m['boss'] else 0))
    for oid, (typ, nom, niv, ico, desc, pod, ef, pano) in OBJETS.items():
        prix = c.get('PRIX_CLEF', 20000) if oid == CLEF else (100 * niv if ef else 50 * niv)
        sql.append("INSERT INTO item_template (id,type,name,level,statsTemplate,pod,panoplie,prix,conditions,armesInfos,sold,avgPrice,points,exchangesObject,newPrice) VALUES "
                   "(%d,%d,%s,%d,%s,%d,%d,%d,'',%s,0,0,0,0,0);" % (oid, typ, q(ascii_fr(nom)), niv, q(stats_template(ef)), pod, pano, prix, q(c.get('ARMES', {}).get(oid, ('', ''))[0])))
    for pid, (nom, objs, bonus) in PANOS.items():
        b = ';'.join(','.join('%d:%d' % (e, b2 or a2) for e, a2, b2 in bonus.get(n, [])) for n in range(2, 10))   # 8 champs : 2 a 9 objets (comme le Glours)
        sql.append("INSERT INTO itemsets VALUES (%d, %s, %s, %s);" % (pid, q(ascii_fr(nom)), q(', '.join(map(str, objs))), q(b)))
    nom_m = {m['id']: ascii_fr(m['n']) for m in MONSTRES}
    for mid, oid, pc in BUTIN:
        sql.append("INSERT INTO drops (monsterName,monsterId,objectName,objectId,percentGrade1,percentGrade2,percentGrade3,percentGrade4,percentGrade5,ceil,action,level) VALUES "
                   "(%s,%d,%s,%d,%s,%s,%s,%s,%s,0,'-1',-1);" % (q(nom_m[mid]), mid, q(ascii_fr(OBJETS[oid][1])), oid, *['%.3f' % pc] * 5))
    for oid, (job, sk, ing) in RECETTES.items():
        sql.append("INSERT INTO crafts (id,craft) VALUES (%d,%s);" % (oid, q(';'.join('%d*%d' % (i, n) for i, n in ing))))
        sql.append("UPDATE jobs_data SET crafts=SUBSTRING(REPLACE(CONCAT('|',crafts),'|%d;','|%d;%d,'),2) WHERE id=%d "
                   "AND CONCAT(',',REPLACE(REPLACE(crafts,';',','),'|',','),',') NOT LIKE '%%,%d,%%';" % (sk, sk, oid, job, oid))
    open(os.path.join(OUT, NOM + '.sql'), 'w', encoding='utf-8', newline='\n').write('\n'.join(sql) + '\n')

    # ---------------------------------------------------------- Lua serveur
    G = '{1, 2, 3, 4, 5}'
    groupe = lambda liste: '{' + ', '.join('{%d, %s}' % (mid, G) for mid in liste) + '}'
    SAL = c['SALLES']; lignes = []
    for i, (mid, d3id, nom, x, y, gr) in enumerate(SAL):
        suiv = (SAL[i + 1][0], arrivee(SAL[i + 1][0])) if i + 1 < len(SAL) else c['SORTIE']
        lignes.append('    [%d] = {cell = %d, group = %s, winDest = {%d, %d}}, -- %s'
                      % (mid, CONV[mid]['p_m'][0], groupe(gr), suiv[0], suiv[1], ascii_fr(nom)))
    V = c['LUA_VAR']; E = c['ENTREE']
    lua = '''-- Donjon "%(nom)s" : %(n)d salles.
-- Genere par %(src)s (ne pas modifier a la main).
-- Entree : PNJ "%(pnj_n)s" (vend la clef) ; %(entree)s
-- Pour annuler : retirer la ligne requireReload("data/%(fic)s") de Data.lua.
require("./data/Dungeons")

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

%(var)sDungeon = Dungeon(%(clef)d, %(question)d, %(trousseau)d, %(rep)d, {%(t_map)d, %(t_cell)d})

local npc = Npc(%(pnj)d, %(pnj_gfx)d)
npc.sales = {
    {item = %(clef)d}
}

---@param p Player
---@param answer number
function npc:onTalk(p, answer)
    if answer == 0 and p:getItem(%(clef)d, 1) and p:consumeItem(%(clef)d, 1) then
        p:endDialog()
        p:teleport(%(t_map)d, %(t_cell)d)
        return
    end
    %(var)sDungeon:onTalkToGateKeeper(p, answer)
end

RegisterNPCDef(npc)
''' % dict(nom=ascii_fr(c['NOM_DONJON']), n=len(SAL), src=c['SOURCE'], pnj_n=ascii_fr(c['TXT']['pnj_n']), fic=c['LUA_FICHIER'],
           entree=('carte %d case %d' % E) if E else 'PAS ENCORE PLACE (voir la note : entree.npcs a ajouter)',
           salles='\n'.join(lignes), var=V, clef=CLEF, question=c['QUESTION'], trousseau=c['REP_TROUSSEAU'], rep=c['REP_CLEF'],
           t_map=SAL[0][0], t_cell=arrivee(SAL[0][0]), pnj=c['PNJ'], pnj_gfx=c['PNJ_GFX'])
    if E:
        lua += '\nlocal entree = MAPS[%d]\nif entree then\n    entree.npcs[%d] = {%d, 1}\nend\n' % (E[0], c['PNJ'], E[1])
    open(os.path.join(OUT, c['LUA_FICHIER'] + '.lua'), 'w', encoding='utf-8', newline='\n').write(lua)

    # ---------------------------------------------------------- AS2 client
    I_SORT = '{up:-1,pc:[16777215,16777215,6573677,15921906],b:1,fc:[16777215,16777215,3677252,15527148],bc:[6972745,7105644,16777215,2039581]}'
    def as_effets(lst):
        if lst is None: return 'null'
        # invocation au hasard ("a:b:c") : une ligne par monstre possible dans la fiche du sort
        lst = [dict(x, p=(int(i),) + tuple(x['p'][1:])) for x in lst for i in str(x['p'][0]).split(':')]
        out = []
        for x in lst:
            p = ['null' if v == -1 else str(v) for v in x['p']]
            s = '[%d,%s,%s,%s,%d,%d,""' % (x['e'], p[0], p[1], p[2], x['t'], x['ch'])
            s += ',true,"%s"]' % de(x['p'][0], x['p'][1]) if x['de'] else ',true]'
            out.append(s)
        return '[' + ','.join(out) + ']'
    def as_niveau(s, nv):
        cc = '%d,%d' % (s['cc'] if s['crit'] is not None else 0, s['ec'])
        return '[%s,%s,%d,%d,%d,%s,%s,%s,%s,%s,0,%d,%d,%d,"%s",[],[1,3,18,19,41],0,false,%d]' % (
            as_effets(s['eff']), as_effets(s['crit']), s['pa'], s['po'][0], s['po'][1], cc,
            str(s['ligne']).lower(), str(s['ldv']).lower(), str(s['libre']).lower(), str(s['modpo']).lower(),
            s['tour'], s['cible'], s['cd'], zones(s), 900000 + (s['id'] - 3600) * 10 + nv)
    lm = []
    for m in MONSTRES:
        gs = []
        for g in range(5):
            r, st = grade(m, g)
            gs.append('g%d:{l:%d,r:[%s],e:true,lp:%d,ap:%d,mp:%d,i:%d,s:[%s]}' % (
                g + 1, m['niv'][g], ','.join(map(str, r)), m['pdv'][g], m['pts'][0], m['pts'][1], m['init'],
                ','.join('{i:%d,l:%d}' % (sid, g + 1) for sid in m['sorts'])))
        lm.append('      M[%d] = {n:%s,nn:%s,g:%d,b:31,a:-1,k:false,d:%s,s:true,e:true,colors:{acc:"0,0,0,0",c1:-1,c2:-1,c3:-1},spawn:{a:[],sa:[]},%s};' % (
            m['id'], s_as(m['n']), s_as(m['n'].upper()), m['gfx'], 'true' if m['boss'] else 'false', ','.join(gs)))
    ls = ['      S[%d] = {n:%s,d:%s,i:%s,p:false,g:false,b:0,t:0,o:0,c:0,%s};' % (
        s['id'], s_as(s['n']), s_as(s['d']), I_SORT, ','.join('l%d:%s' % (n, as_niveau(s, n)) for n in range(1, 7))) for s in SORTS]
    li = []
    for oid, (typ, nom, niv, ico, desc, pod, ef, pano) in OBJETS.items():
        drop = '[' + ','.join(sorted({str(m) for m, o, _ in BUTIN if o == oid})) + ']'
        s_pano = (',s:%d' % pano if pano > 0 else '') + c.get('ARMES', {}).get(oid, ('', ''))[1]
        li.append('            o.u[%d] = {n:%s,nn:%s,t:%d,d:%s,ep:1,g:%d,l:%d,wd:true,fm:true,es:true,w:%d,drop:%s%s,ef:{}};' % (
            oid, s_as(nom), s_as(nom.upper()), typ, s_as(desc), ico, niv, pod, drop, s_pano))
    lis = []
    for pid, (nom, objs, bonus) in PANOS.items():
        b = ','.join('e%d:"%s"' % (n, ','.join('%x#%x#0#0' % (e, b2 or a2) for e, a2, b2 in bonus[n])) for n in sorted(bonus))
        lis.append('            o[%d] = {n:%s,i:[%s],b:{%s}};' % (
            pid, s_as(nom), ','.join(map(str, objs)), b))
    lc = ['      o.m[%d] = {x:%d,y:%d,sa:%d,p1:"%s",p2:"%s",o:true,ep:2};' % (mid, x, y, c['SA_CLIENT'], D.code(CONV[mid]['p_j']), D.code(CONV[mid]['p_m']))
          for mid, d3id, nom, x, y, gr in SAL]
    K = c['CLASSE_AS']
    AS = '''// Textes du client pour le donjon "%(nom)s" (monstres, sorts, objets, panoplies, recettes, PNJ, dialogue, sous-zone, cartes).
// Genere par %(src)s : ne pas modifier a la main.
// Appele par DofusTranslator.getValueFromSOXtra (ligne dofus.%(K)s.appliquer ajoutee par l'installeur).
class dofus.%(K)s
{
   static var _oFait = {};
   function %(K)s()
   {
   }
   static function appliquer(sKey, o)
   {
      if(o == undefined || o == null)
      {
         return undefined;
      }
      if(dofus.%(K)s._oFait[sKey] == o)
      {
         return undefined;
      }
      dofus.%(K)s._oFait[sKey] = o;
      var _loc2_;
      switch(sKey)
      {
         case "M":
            dofus.%(K)s.monstres(o);
%(anciens)s            break;
         case "MD":
%(md)s
            break;
         case "E":
%(effets)s
            break;
         case "S":
            dofus.%(K)s.sorts(o);
            break;
         case "I":
            if(o.u != undefined)
            {
%(objets)s
            }
            break;
         case "IS":
%(panos)s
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
               o.d[%(pnj)d] = {n:%(pnj_n)s,a:[1,3]};
            }
            break;
         case "D":
            if(o.q != undefined)
            {
               o.q[%(question)d] = %(question_t)s;
               o.a[%(rep)d] = %(rep_t)s;
            }
            break;
         case "MA":
            if(o.m != undefined)
            {
               dofus.%(K)s.cartes(o);
            }
      }
      return undefined;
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
   static function cartes(o)
   {
      o.sa[%(sa)d] = {n:%(sa_n)s,a:%(area)d,m:[128],v:[],tc:["708321","9dc7c8","6fa1a1","e6f4f5"],tt:"neige"};
%(cartes)s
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
''' % dict(nom=c['NOM_DONJON'], src=c['SOURCE'], K=K,
           cr='\n'.join('            o[%d] = [%s];' % (oid, ','.join('[%d,%d]' % x for x in ing)) for oid, (jb, sk, ing) in RECETTES.items()),
           sk='\n'.join('            if(o[%d] != undefined && o[%d].cl != undefined && !dofus.%s.contient(o[%d].cl,%d))\n            {\n               o[%d].cl.push(%d);\n            }' % (sk, sk, K, sk, oid, sk, oid) for oid, (jb, sk, ing) in RECETTES.items()),
           anciens=''.join('            _loc2_ = %d;\n            delete o[_loc2_];\n' % i for i in c.get('MONSTRES_ANCIENS', [])),
           md='\n'.join('            o[%d] = new Object();\n' % m['id'] + '\n'.join('            o[%d][%d] = {t:[%s],pp:0,c:false};' % (m['id'], o_, ','.join(['%g' % pc] * 5)) for m_, o_, pc in BUTIN if m_ == m['id']) for m in MONSTRES)
              + ''.join('\n            _loc2_ = %d;\n            delete o[_loc2_];' % i for i in c.get('MONSTRES_ANCIENS', [])),
           effets='\n'.join('            o[%d] = {d:%s,c:0,p:-100,o:"/",t:true};' % (i, s_as(x)) for i, x in sorted(c.get('EFFETS', {}).items())) or '            ;',
           clef=CLEF, objets='\n'.join(li), panos='\n'.join(lis), pnj=c['PNJ'], pnj_n=s_as(c['TXT']['pnj_n']),
           question=c['QUESTION'], question_t=s_as(c['TXT']['question']), rep=c['REP_CLEF'], rep_t=s_as(c['TXT']['rep_clef']),
           sa=c['SA_CLIENT'], sa_n=s_as(TX['sous_zone']), area=c['AREA_CLIENT'], cartes='\n'.join(lc),
           monstres='\n'.join(lm), sorts='\n'.join(ls))
    open(os.path.join(OUT, K + '.as'), 'w', encoding='utf-8', newline='\n').write(AS)

    open(os.path.join(OUT, 'rapport_cartes.txt'), 'w', encoding='utf-8').write('\n'.join(rapport) + '\n')
    open(os.path.join(OUT, 'adaptations.txt'), 'w', encoding='utf-8').write('\n'.join(adapt) + '\n')
    resume = dict(monstres=[m['id'] for m in MONSTRES], sorts=[s['id'] for s in SORTS], objets=sorted(OBJETS), panoplies=sorted(PANOS),
                  recettes=sorted(RECETTES), cartes=[s[0] for s in SAL], gfx=sorted({m['gfx'] for m in MONSTRES}),
                  icones={str(k): v[:2] for k, v in ICO.items()}, butin=BUTIN)
    json.dump(resume, open(os.path.join(OUT, 'ids.json'), 'w'), indent=1)
    print('\n'.join(rapport)); print('\n'.join(adapt))
    print('ok : %d lignes SQL, %d sorts, %d monstres, %d objets, %d panoplies, %d recettes, %d butins'
          % (len(sql), len(SORTS), len(MONSTRES), len(OBJETS), len(PANOS), len(RECETTES), len(BUTIN)))
    return resume
