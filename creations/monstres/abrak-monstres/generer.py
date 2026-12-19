"""Monstres d'Abrak absents chez moi -> SQL serveur + patch client (LangMonstresAbrak.as) + liste des sprites a convertir.
   python -I generer.py      (lecture seule de la base via donnees\\*.tsv ; n'installe rien)
Sortie : sortie\\monstres-abrak.sql, sortie\\annuler.sql, sortie\\LangMonstresAbrak.as, sortie\\gfx.json, sortie\\RAPPORT.md
Regles :
 - candidats = monstres Abrak dont l'id est libre chez moi, avec stats connues (PV/PA/PM), nom absent chez moi,
   hors zones exclues (Chocolatee/Pwak, Kanniboul, Kwakwa, Maison Fantome), avec un sprite (local ou convertible) ;
 - sorts absents chez moi repris d'Abrak, effets inconnus de mon serveur retires (liste dans le rapport) ;
 - force/sagesse/intel/chance/agi, XP, kamas, initiative manquante : medianes de mes monstres du meme niveau (Abrak ne les donne pas)."""
import json, csv, os, re, collections, unicodedata, statistics
ICI = os.path.dirname(os.path.abspath(__file__)); os.chdir(ICI); os.makedirs('sortie', exist_ok=True)
R = 'C:/DofusLocal/travail/abrak-recuperation/textes/retro/'
L = lambda n: json.load(open(R + n, encoding='utf-8'))['_Data']
M = L('ANKXTRASO_0_M.json')['M']; MA = L('ANKXTRASO_0_MA.json')['MA']; S = L('ANKXTRASO_0_S.json')['S']
MD = L('ANKXTRASO_0_MD.json')['MD']; MR = L('ANKXTRASO_0_MR.json')['MR']; MR_OFC = L('TEMPANKXTRASO_ofc_MR.json'); MR_OFC = MR_OFC.get('MR', MR_OFC)
def tsv(f): return [r for r in csv.reader(open('donnees/' + f, encoding='utf-8'), delimiter='\t') if r and r[0].lstrip('-').isdigit()]
def norm(s): return re.sub(r'[^a-z0-9]', '', unicodedata.normalize('NFKD', s).encode('ascii', 'ignore').decode().lower())
def ascii_fr(s): return unicodedata.normalize('NFKD', s.replace('Œ', 'Oe').replace('œ', 'oe')).encode('ascii', 'ignore').decode().replace('?', 'e')
q = lambda s: "'" + s.replace('\\', '\\\\').replace("'", "''") + "'"

loc = {int(r[0]): r for r in tsv('monstres_locaux.tsv')}; noms_loc = {norm(r[1]) for r in loc.values()}
sorts_loc = {int(r[0]) for r in tsv('sorts_locaux.tsv')}
objets_loc = {int(r[0]) for r in tsv('objets_locaux.tsv')}
if os.path.exists('sortie/objets.json'): objets_loc |= set(json.load(open('sortie/objets.json'))['objets'])   # importes par generer_objets.py
EFF_OK = {275, 276, 277, 278, 279}          # ajoutes a mon serveur (% vie manquante), pas encore dans ma table
for r in csv.reader(open('donnees/sorts_niveaux.tsv', encoding='utf-8'), delimiter='\t'):
    for lv in r:
        ch = lv.split(',')
        for part in ch[:2]:
            for e in part.split('|'):
                x = e.strip().split(';')[0]
                if x.isdigit(): EFF_OK.add(int(x))
SPR = [p + '/resources/app/retroclient/clips/sprites/' for p in ('C:/RetroClient/overlay-local', 'C:/RetroClient/dist/windows')]
gfx_loc = {int(f[:-4]) for d in SPR for f in os.listdir(d) if f[:-4].isdigit()}
gfx_ab = {int(f) for f in os.listdir('C:/extraction/recup/assets/sprites/pieces') if f.isdigit()}
EXCL = ('chocolat', 'kanniboul', 'kwakwa', 'pwak', 'maisonfantome')

def zone(m):
    a = list((m.get('spawn') or {}).get('a', {}).values())
    if not a: return ''
    s = MA['sa'].get(str(a[0]), {}); return '%s / %s' % (MA['a'].get(str(s.get('a')), {}).get('n', '?'), s.get('n', '?'))
def grades(m): return [m['g%d' % i] for i in range(1, 13) if isinstance(m.get('g%d' % i), dict)]
def liste(d): return [] if not d else [d[k] for k in sorted(d, key=int)] if isinstance(d, dict) else list(d)

# ------------------------------------------------------------------ tri des monstres
tri = collections.defaultdict(list); RAISON = {}
for k, m in M.items():
    i = int(k)
    if i in loc: continue
    z = zone(m)
    if any(e in norm(m['n'] + z) for e in EXCL): tri['exclu'].append(i); RAISON[i] = 'zone exclue (%s)' % (z or m['n'])
    elif norm(m['n']) in noms_loc: tri['doublon'].append(i); RAISON[i] = 'meme nom deja chez moi'
    elif not grades(m) or any('lp' not in g for g in grades(m)): tri['cache'].append(i); RAISON[i] = 'PV/PA/PM caches par Abrak'
    elif m['g'] not in gfx_loc and m['g'] not in gfx_ab: tri['sprite'].append(i); RAISON[i] = 'aucun sprite (gfx %d)' % m['g']
    else: tri['ok'].append(i)
PRIS = set(tri['ok'])

# ------------------------------------------------------------------ sorts
rap_sorts = []; SORTS = {}      # id -> {niveau: (effets, crit, reste)} pour les sorts importes
def effets_ok(lst, sid):
    out = []
    for e in liste(lst):
        ei = e['0']
        if ei not in EFF_OK: rap_sorts.append('sort %d : effet %d retire (inconnu de mon serveur)' % (sid, ei)); continue
        if ei in (180, 181, 405) and e['1'] is not None and ei != 180 and e['1'] not in loc and e['1'] not in PRIS:
            rap_sorts.append('sort %d : invocation du monstre %s retiree (absent)' % (sid, e['1'])); continue
        out.append(e)
    return out
def eff_txt(lst): return '|'.join(';'.join(str(-1 if e[str(j)] is None else e[str(j)]) for j in range(6)) + (';' + e['6'] if e.get('6') else '') for e in lst) or '-1'
for sid in sorted({s['i'] for i in PRIS for g in grades(M[str(i)]) for s in liste(g.get('s'))}):
    if sid in sorts_loc or str(sid) not in S: continue
    sp = S[str(sid)]; niv = {}
    for n in range(1, 7):
        lv = sp.get('l%d' % n)
        if not isinstance(lv, dict): continue
        ne, ce = effets_ok(lv['0'], sid), effets_ok(lv['1'], sid)
        if not ne and not ce: continue
        niv[n] = (ne, ce, lv)
    if niv: SORTS[sid] = niv
    else: rap_sorts.append('sort %d (%s) : plus aucun effet, non importe' % (sid, ascii_fr(sp['n'])))
sorts_dispo = sorts_loc | set(SORTS)
DEGATS = set(range(91, 101)) | {82, 85, 86, 87, 88, 89, 275, 276, 277, 278, 279, 672}
MALUS = {77, 84, 101, 116, 127, 145, 152, 153, 154, 155, 156, 157, 168, 169, 215, 216, 217, 218, 219, 5, 6, 132}
def type_ia(effs):
    ids = {e['0'] for e in effs}
    if ids & {180, 181, 405}: return -1
    if ids & DEGATS: return 0
    if ids & {400, 401, 402}: return 5
    if ids & {108, 81, 143}: return 3
    if ids & {4, 8}: return 0
    return 0 if ids & MALUS else 1

def sql_niveau(ne, ce, lv):
    b = lambda v: 'true' if v else 'false'
    z = lv.get('15') or 'Pa'
    l17 = '; '.join(str(x) for x in liste(lv.get('17'))) or '-1'
    return '%s,%s, %d, %d, %d, %d, %d, %s, %s, %s, %s, 0, %d, %d, %d, %s,-1,%s, %d, %s' % (
        eff_txt(ne), eff_txt(ce) if ce else '-1', lv['2'], lv['3'], lv['4'], lv['5'] or 0, lv['6'] or 0, b(lv['7']), b(lv['8']), b(lv['9']), b(lv['10']),
        lv['12'] or 0, lv['13'] or 0, lv['14'] or 0, z, l17, lv.get('18') or 0, b(lv.get('19')))

# ------------------------------------------------------------------ valeurs estimees (mes monstres du meme niveau)
par_niv = collections.defaultdict(list)
for r in tsv('monstres_valeurs.tsv'):
    try:
        gs, st, xp, ini = r[1].split('|'), r[2].split('|'), r[3].split('|'), r[4].split('|')
        for n, g in enumerate(gs):
            lvl = int(g.split('@')[0])
            par_niv[lvl].append(([int(x) for x in st[n].split(',')[:5]], int(xp[n]), int(ini[n]), int(r[5]), int(r[6])))
    except (ValueError, IndexError): pass
def estime(lvl):
    rayon = max(2, lvl // 10); v = []
    while len(v) < 5 and rayon < 3000:
        v = [x for l in range(lvl - rayon, lvl + rayon + 1) for x in par_niv.get(l, [])]; rayon += 3
    med = lambda f: int(statistics.median(f(x) for x in v))
    return [med(lambda x, k=k: x[0][k]) for k in range(5)], med(lambda x: x[1]), med(lambda x: x[2]), med(lambda x: x[3]), med(lambda x: x[4])

# ------------------------------------------------------------------ monstres
sql = ['-- Monstres d\'Abrak absents (genere par creations\\monstres\\abrak-monstres\\generer.py)', 'SET NAMES utf8;']
ids_m = sorted(PRIS); rap_m = []
sql.append('DELETE FROM sorts WHERE id IN (%s);' % ','.join(map(str, sorted(SORTS))))
sql.append('DELETE FROM monsters WHERE id IN (%s);' % ','.join(map(str, ids_m)))
sql.append('DELETE FROM drops WHERE monsterId IN (%s);' % ','.join(map(str, ids_m)))
for sid, niv in sorted(SORTS.items()):
    lv = [q(sql_niveau(*niv[n])) if n in niv else "'-1'" for n in range(1, 7)]
    t = type_ia(niv[min(niv)][0] + niv[min(niv)][1])
    sql.append("INSERT INTO sorts (id,nom,sprite,spriteInfos,lvl1,lvl2,lvl3,lvl4,lvl5,lvl6,effectTarget,type,duration,invalid_state,needed_state) VALUES "
               "(%d,%s,-1,'0,0,0',%s,'0',%d,300,'','');" % (sid, q(ascii_fr(S[str(sid)]['n'])), ','.join(lv), t))
NIV_LOC = {int(r[0]): [n + 1 for n, x in enumerate(r[1:]) if x == '1'] for r in tsv('sorts_niv_locaux.tsv')}
def niveau(sid, l):
    """niveau du sort a utiliser : celui demande s'il existe, sinon le plus haut en dessous (0 = aucun)"""
    dispo = sorted(SORTS[sid]) if sid in SORTS else NIV_LOC.get(sid, [])
    ok = [n for n in dispo if n <= l]
    return l if l in dispo else (ok[-1] if ok else 0)
BUTIN = []
for i in ids_m:
    m = M[str(i)]; gs = grades(m); lvls = [g['l'] for g in gs]
    est = [estime(l) for l in lvls]
    grades_s = '|'.join('%d@%s' % (g['l'], ';'.join(str(x) for x in liste(g['r'])[:7])) for g in gs)
    stats_s = '|'.join(','.join(map(str, e[0])) for e in est)
    sp = []
    for g in gs:
        lst = [s for s in liste(g.get('s')) if s['i'] in sorts_dispo and niveau(s['i'], s['l'])]
        sp.append(';'.join('%d@%d' % (s['i'], niveau(s['i'], s['l'])) for s in lst) or '-1')
        for s in liste(g.get('s')):
            if s['i'] not in sorts_dispo: rap_m.append('%d %s : sort %d absent, retire' % (i, ascii_fr(m['n']), s['i']))
    pdv = '|'.join(str(g['lp']) for g in gs); pts = '|'.join('%d;%d' % (g['ap'], g['mp']) for g in gs)
    ini = '|'.join(str(g.get('i') or e[2]) for g, e in zip(gs, est)); xp = '|'.join(str(e[1]) for e in est)
    kmin, kmax = est[0][3], est[-1][4]
    col = m.get('colors') or {}; cols = ','.join(str(col.get(c, -1)) for c in ('c1', 'c2', 'c3'))
    boss = bool(m.get('d'))
    sql.append("INSERT INTO monsters (id,name,gfxID,align,grades,colors,stats,statsInfos,spells,pdvs,points,inits,minKamas,maxKamas,exps,AI_Type,capturable,type,aggroDistance,isBoss,isArchmonster) VALUES "
               "(%d,%s,%d,%d,%s,%s,%s,'0;0;0;0',%s,%s,%s,%s,%d,%d,%s,2,%d,1,0,%d,0);" % (
                   i, q(ascii_fr(m['n']).strip()), m['g'], m.get('a', -1), q(grades_s), q(cols), q(stats_s), q('|'.join(sp)), q(pdv), q(pts), q(ini),
                   kmin, kmax, q(xp), 0 if boss else 1, 1 if boss else 0))
    for oid, d in (MD.get(str(i)) or {}).items():
        oid = int(oid); t = liste(d.get('t')) + [0] * 5
        if oid in objets_loc: BUTIN.append((i, oid, t[:5], d.get('pp') or 0))
        else: rap_m.append('%d %s : butin objet %d absent chez moi, ignore' % (i, ascii_fr(m['n']), oid))
for i, oid, t, pp in BUTIN:
    sql.append("INSERT INTO drops (monsterName,monsterId,objectName,objectId,percentGrade1,percentGrade2,percentGrade3,percentGrade4,percentGrade5,ceil,action,level) VALUES "
               "(%s,%d,'',%d,%s,%d,'-1',-1);" % (q(ascii_fr(M[str(i)]['n']).strip()), i, oid, ','.join('%.3f' % x for x in t), pp))
open('sortie/monstres-abrak.sql', 'w', encoding='utf-8', newline='\n').write('\n'.join(sql) + '\n')
open('sortie/annuler.sql', 'w', encoding='utf-8', newline='\n').write('SET NAMES utf8;\n' + '\n'.join(sql[2:5]) + '\n')

# ------------------------------------------------------------------ client (AS2)
def as_val(v):
    if v is None: return 'null'
    if v is True: return 'true'
    if v is False: return 'false'
    if isinstance(v, (int, float)): return repr(v)
    if isinstance(v, str): return '"' + v.replace('\\', '\\\\').replace('"', '\\"').replace('\n', '\\n').replace('\r', '') + '"'
    if isinstance(v, list): return '[' + ','.join(as_val(x) for x in v) + ']'
    if isinstance(v, dict):
        if not v: return '[]'
        if all(k.isdigit() for k in v) and sorted(map(int, v)) == list(range(len(v))): return as_val(liste(v))
        return '{' + ','.join('%s:%s' % (k, as_val(x)) for k, x in v.items()) + '}'
    raise TypeError(v)
def m_client(i):
    m = dict(M[str(i)]); m['spawn'] = {'a': [], 'sa': []}
    for g in range(1, 13):
        k = 'g%d' % g
        if isinstance(m.get(k), dict):
            gg = dict(m[k]); gg['s'] = [dict(s, l=niveau(s['i'], s['l'])) for s in liste(gg.get('s')) if s['i'] in sorts_dispo and niveau(s['i'], s['l'])]; m[k] = gg
    return as_val(m)
def s_client(sid):
    sp = dict(S[str(sid)]); niv = SORTS[sid]
    for n in range(1, 7):
        k = 'l%d' % n
        if n in niv:
            lv = dict(niv[n][2]); lv['0'] = niv[n][0]; lv['1'] = niv[n][1] or None; sp[k] = lv
        else: sp.pop(k, None)
    return as_val(sp)
lignes_m = ['      M[%d] = %s;' % (i, m_client(i)) for i in ids_m]
lignes_s = ['      S[%d] = %s;' % (sid, s_client(sid)) for sid in sorted(SORTS)]
lignes_md = []
for i in ids_m:
    b = [x for x in BUTIN if x[0] == i]
    if b: lignes_md.append('      D[%d] = new Object();\n' % i + '\n'.join('      D[%d][%d] = {t:[%s],pp:%d,c:false};' % (i, o, ','.join('%g' % v for v in t), pp) for _, o, t, pp in b))
races = ['      R[%s] = %s;' % (k, as_val(v)) for k, v in MR.items() if k not in MR_OFC]
def morceaux(nom, lignes, arg, taille=10):
    fn, appels = [], []
    for n in range(0, len(lignes), taille):
        fn.append('   static function %s%d(%s)\n   {\n%s\n   }' % (nom, n // taille, arg, '\n'.join(lignes[n:n + taille])))
        appels.append('dofus.LangMonstresAbrak.%s%d(o);' % (nom, n // taille))
    return '\n'.join(fn), '\n            '.join(appels) or ';'
fm, am = morceaux('m', lignes_m, 'M'); fs, a_s = morceaux('s', lignes_s, 'S'); fd, ad = morceaux('d', lignes_md, 'D'); fr, ar = morceaux('r', races, 'R')
AS = '''// Monstres d'Abrak absents du serveur local (%d monstres, %d sorts). Genere par C:\\\\DofusLocal\\\\creations\\\\abrak-monstres\\\\generer.py
class dofus.LangMonstresAbrak
{
   static var _oFait = {};
   function LangMonstresAbrak()
   {
   }
   static function appliquer(sKey, o)
   {
      if(o == undefined || o == null || dofus.LangMonstresAbrak._oFait[sKey] == o)
      {
         return undefined;
      }
      switch(sKey)
      {
         case "M":
            dofus.LangMonstresAbrak._oFait[sKey] = o;
            %s
            break;
         case "S":
            dofus.LangMonstresAbrak._oFait[sKey] = o;
            %s
            break;
         case "MD":
            dofus.LangMonstresAbrak._oFait[sKey] = o;
            %s
            break;
         case "MR":
            dofus.LangMonstresAbrak._oFait[sKey] = o;
            %s
      }
      return undefined;
   }
%s
%s
%s
%s
}
''' % (len(ids_m), len(SORTS), am, a_s, ad, ar, fm, fs, fd, fr)
open('sortie/LangMonstresAbrak.as', 'w', encoding='utf-8', newline='\n').write(AS)

# ------------------------------------------------------------------ sprites + rapport
a_faire = sorted({M[str(i)]['g'] for i in ids_m if M[str(i)]['g'] not in gfx_loc})
json.dump(dict(monstres=ids_m, sorts=sorted(SORTS), gfx_a_convertir=a_faire, butin=len(BUTIN)), open('sortie/gfx.json', 'w'), indent=1)
zones = collections.Counter(zone(M[str(i)]) or '(sans zone : invocations, evenements, donjons)' for i in ids_m)
rap = ['# Monstres d\'Abrak importes', '', 'Genere par `generer.py`. Base lue : export du %s.' % 'jour', '',
       '| | nombre |', '|---|---|'] + ['| %s | %d |' % (k, len(v)) for k, v in [('importes', tri['ok']), ('ecartes : stats cachees par Abrak', tri['cache']),
       ('ecartes : meme nom deja chez moi', tri['doublon']), ('ecartes : zone exclue', tri['exclu']), ('ecartes : aucun sprite', tri['sprite'])]] + [
       '', 'Sorts importes : %d. Butins : %d. Sprites a convertir : %d.' % (len(SORTS), len(BUTIN), len(a_faire)), '',
       'Valeurs estimees (Abrak ne les donne pas) : force/sagesse/intel/chance/agi, XP, kamas (medianes de mes monstres du meme niveau).', '',
       '## Par zone Abrak', ''] + ['- %s : %d' % (ascii_fr(k), v) for k, v in zones.most_common()] + [
       '', '## Importes', ''] + ['- %d %s (niv %s)' % (i, ascii_fr(M[str(i)]['n']).strip(), '/'.join(str(g['l']) for g in grades(M[str(i)]))) for i in ids_m] + [
       '', '## Ecartes', ''] + ['- %d %s : %s' % (i, ascii_fr(M[str(i)]['n']).strip(), RAISON[i]) for i in sorted(RAISON)] + [
       '', '## Sorts : effets retires', ''] + ['- ' + x for x in sorted(set(rap_sorts))] + ['', '## Monstres : details', ''] + ['- ' + x for x in rap_m]
open('sortie/RAPPORT.md', 'w', encoding='utf-8').write('\n'.join(rap) + '\n')
print({k: len(v) for k, v in tri.items()}, 'sorts', len(SORTS), 'butins', len(BUTIN), 'gfx a convertir', len(a_faire),
      'AS %.0f Ko' % (len(AS) / 1024), 'effets retires', len(set(rap_sorts)))
