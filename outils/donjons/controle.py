"""controle.py : controle les donjons (salles, groupes, boss) et compare les boss a Abrak. LECTURE SEULE.

Usage :
  python -I C:/DofusLocal/outils/donjons/controle.py                 donjons de niveau >= 140 (tres haut niveau)
  python -I C:/DofusLocal/outils/donjons/controle.py --min 1         tous les donjons de la liste Abrak
  python -I C:/DofusLocal/outils/donjons/controle.py --donjon kimbo  un seul donjon (morceau du nom)
  options : --sans-cartes (saute verifier_carte.py), --tout (affiche aussi le detail des monstres non boss)

Reference = textes du client Abrak (travail/abrak-recuperation/textes/retro) : salles (DU), monstres (M), sorts (S).
Serveur = base starloco_game (monsters, sorts, mobgroups_fix) + scripts Lua (staticGroups, winDest, suite).
Ecrit le rapport complet dans outils/donjons/rapport.txt ; affiche un resume court. Code 1 s'il y a une ERREUR.
Limite : l'IA et les scripts speciaux du serveur officiel ne sont pas dans le client Abrak : l'outil liste
seulement ou ils sont codes chez toi (Java / Lua), sans pouvoir les comparer.
"""
import sys, os, re, json, glob, subprocess
from collections import defaultdict

R = 'C:/DofusLocal/'
TX = R + 'travail/abrak-recuperation/textes/retro/'
LUA = R + 'serveur/game/scripts/data/'
SRC = R + 'serveur/game/src/'
ICI = R + 'outils/donjons/'
args = sys.argv[1:]
sys.stdout.reconfigure(encoding='utf-8')
def opt(n, d=None):
    return args[args.index(n) + 1] if n in args else d
MIN = int(opt('--min', 140)); FILTRE = (opt('--donjon') or '').lower(); TOUT = '--tout' in args

def ab(n):
    d = json.load(open(TX + 'ANKXTRASO_0_%s.json' % n, encoding='utf-8'))['_Data']; return d[next(iter(d))]
def sql(r):
    x = subprocess.run([R + 'outils/mariadb/bin/mariadb.exe', '--defaults-extra-file=' + R + 'secrets/client-starloco.cnf',
                        '--default-character-set=utf8', '-N', 'starloco_game', '-e', r], capture_output=True)
    if x.returncode: sys.exit('base inaccessible (demarrer_base.ps1 ?) : ' + x.stderr.decode('utf-8', 'replace')[:200])
    return [l.rstrip('\r').split('\t') for l in x.stdout.decode('utf-8', 'replace').split('\n') if l]
joli = lambda s: (s or '').replace('\ufffd', '?')

DU, AM, AS = ab('DU'), {int(k): v for k, v in ab('M').items()}, {int(k): v for k, v in ab('S').items()}
SM = {int(r[0]): dict(zip('id name grades pdvs points inits spells isBoss AI'.split(), r))
      for r in sql('SELECT id,name,grades,pdvs,points,inits,spells,isBoss,AI_Type FROM monsters')}
SS = {int(r[0]): r for r in sql('SELECT id,nom,lvl1,lvl2,lvl3,lvl4,lvl5,lvl6 FROM sorts')}
FIX = defaultdict(list)
for m, c, g in sql('SELECT mapid,cellid,groupData FROM mobgroups_fix'):
    FIX[int(m)].append([int(x.split(',')[0]) for x in g.split(';') if x.split(',')[0].isdigit()])

# ---------------------------------------------------------------- Lua : groupes et destinations apres combat
GRP, DEST, LUA_TXT = defaultdict(list), {}, {}
for f in sorted(glob.glob(LUA + '**/*.lua', recursive=True), key=lambda x: 'AbrakDonjons' in x):   # AbrakDonjons charge en dernier : il gagne
    if os.sep + 'maps' + os.sep in f or '/maps/' in f.replace('\\', '/'): continue
    t = open(f, encoding='utf-8', errors='replace').read(); LUA_TXT[f] = t
    var = {m[1]: [int(x) for x in re.findall(r'\{\s*(\d+)\s*,\s*\{', m[2])]
           for m in re.finditer(r'local\s+(\w+)\s*=\s*(\{\s*\{\s*\d+\s*,\s*\{.*?\}\s*\}\s*\})\s*\n', t, re.S)}
    for m in re.finditer(r'\[(\d+)\]\s*=\s*\{([^\n]*)', t):
        mid, ligne = int(m[1]), m[2]
        g = re.search(r'group\s*=\s*(\w+)', ligne)
        if g and g[1] in var: GRP[mid].append(var[g[1]])
        w = re.search(r'winDest\s*=\s*\{\s*(\d+)\s*,\s*(\d+)', ligne)
        if w: DEST[mid] = int(w[1])
    for m in re.finditer(r'\[(\d+)\]\s*=\s*\{\s*\d+\s*,\s*(\{\s*\{.*?\}\s*\})\s*\}\s*,?\s*\n', t):   # AbrakDonjons : {case, {{id,{g}}}}
        ids = [int(x) for x in re.findall(r'\{\s*(\d+)\s*,\s*\{', m[2])]
        if ids: GRP[int(m[1])] = [ids]                                                            # charge en dernier : remplace
    bl = list(re.finditer(r'(?:\[(\d+)\]\s*=\s*\{\s*|\{\s*mapId\s*=\s*(\d+)\s*,\s*)groupCell', t))   # [id] = {groupCell..} ou {mapId = id, groupCell..}   # blocs sur plusieurs lignes (mapInfos[id] = {groupCell = .., group = {..}, winDest = {..}})
    for n, m in enumerate(bl):
        x = t[m.start(): bl[n + 1].start() if n + 1 < len(bl) else len(t)]; mid = int(m[1] or m[2])
        w = re.search(r'winDest\s*=\s*\{\s*(\d+)', x)
        if w: DEST[mid] = int(w[1])
        g = re.search(r'group\s*=\s*(\w+)', x)
        ids = var.get(g[1]) if g and g[1] in var else [int(y) for y in re.findall(r'\{\s*(\d+)\s*,\s*\{', x.split('winDest')[0])]
        if ids and ids not in GRP[mid]: GRP[mid] = [ids]   # le dernier script charge remplace (staticGroups)
    mv = {m[1]: int(m[2]) for m in re.finditer(r'local\s+(\w+)\s*=\s*MAPS\[(\d+)\]', t)}   # local x = MAPS[id] ; x.staticGroups = {{case, {{id,{g}}}}}
    for m in re.finditer(r'(?:MAPS\[(\d+)\]|(\w+))\.staticGroups\s*=\s*\{\s*\{\s*\d+\s*,\s*(\{.*?\})\s*\}\s*\}', t, re.S):
        mid = int(m[1]) if m[1] else mv.get(m[2])
        ids = [int(y) for y in re.findall(r'\{\s*(\d+)\s*,\s*\{', m[3])]
        if mid and ids: GRP[mid] = [ids]
    s = re.search(r'local suite = \{(.*?)\n\}', t, re.S)
    if s:
        for a, b in re.findall(r'\[(\d+)\]\s*=\s*\{\s*(\d+)\s*,', s[1]): DEST[int(a)] = int(b)
def groupes(mid):
    return GRP.get(mid) or []          # mobgroups_fix n'est pas charge par le serveur : seuls les staticGroups Lua comptent

# ---------------------------------------------------------------- effets codes dans SpellEffect.java
se = open(glob.glob(SRC + '**/SpellEffect.java', recursive=True)[0], encoding='utf-8', errors='replace').read()
i0 = se.index('switch (effectID)'); CODES = {int(x) for x in re.findall(r'case (\d+)\s*:', se[i0:se.index('default:', i0)])}
JAVA = {f: open(f, encoding='utf-8', errors='replace').read().split('\n') for f in glob.glob(SRC + '**/*.java', recursive=True)}
def special(mid):
    """endroits du Java / Lua ou ce monstre a un comportement propre (id cite avec Mob/Template/boss)."""
    p = re.compile(r'(\b%d\b)' % mid); out = set()
    for f, ls in JAVA.items():
        for n, l in enumerate(ls):
            if p.search(l) and re.search(r'Mob|Template|mob|boss|Boss|monst', l) and not l.strip().startswith('//'):
                out.add('%s:%d' % (os.path.basename(f), n + 1))
    return sorted(out)

# ---------------------------------------------------------------- comparaisons
def grades_serveur(m):
    g = []
    niv = m['grades'].split('|'); pv = m['pdvs'].split('|'); pt = m['points'].split('|'); ini = m['inits'].split('|'); sp = m['spells'].split('|')
    for k, x in enumerate(niv):
        if not x: continue
        lv, _, res = x.partition('@'); res = [int(v) for v in res.split(';') if v.lstrip('-').isdigit()]
        pa, pm = (pt[k].split(';') + ['', ''])[:2] if k < len(pt) else ('', '')
        g.append(dict(niv=int(lv), pv=int(pv[k]) if k < len(pv) and pv[k].isdigit() else None,
                      pa=int(pa) if pa.lstrip('-').isdigit() else None, pm=int(pm) if pm.lstrip('-').isdigit() else None,
                      ini=int(ini[k]) if k < len(ini) and ini[k].isdigit() else None, res=res,
                      sorts=sorted((int(a), int(b)) for a, b in re.findall(r'(\d+)@(\d+)', sp[k] if k < len(sp) else ''))))
    return g
def grades_abrak(v):
    g = []
    for n in range(1, 13):
        x = v.get('g%d' % n)
        if not x: break
        g.append(dict(niv=x.get('l'), pv=x.get('lp'), pa=x.get('ap'), pm=x.get('mp'), ini=x.get('i'),
                      res=[x.get('r', {}).get(str(k)) for k in range(7)],
                      sorts=sorted((s['i'], s['l']) for s in (x.get('s') or {}).values())))
    return g
NOMS_RES = ['neutre', 'terre', 'feu', 'eau', 'air', 'esq PA', 'esq PM']
def compare_monstre(mid, detail):
    """liste de differences serveur -> Abrak, et sorts utilises (id, niveau)."""
    d, sorts = [], set()
    if mid not in SM: return ['ERREUR monstre %d absent du serveur' % mid], sorts
    if mid not in AM: return ['note : monstre %d (%s) inconnu d Abrak, rien a comparer' % (mid, SM[mid]['name'])], sorts
    gs, ga = grades_serveur(SM[mid]), grades_abrak(AM[mid])
    if len(gs) != len(ga): d.append('nombre de grades %d -> %d' % (len(gs), len(ga)))
    for k, (s, a) in enumerate(zip(gs, ga)):
        sorts.update(s['sorts']); sorts.update(a['sorts']); ch = []
        for c, nom in (('niv', 'niveau'), ('pv', 'PV'), ('pa', 'PA'), ('pm', 'PM')):
            if a[c] is not None and s[c] is not None and a[c] != s[c]: ch.append('%s %s->%s' % (nom, s[c], a[c]))
        for j, nom in enumerate(NOMS_RES):
            if j < len(s['res']) and a['res'][j] is not None and s['res'][j] != a['res'][j]: ch.append('res %s %s->%s' % (nom, s['res'][j], a['res'][j]))
        if ch: d.append('grade %d : %s' % (k + 1, ', '.join(ch)))
    if not detail and d: d = ['%d grade(s) differents d Abrak (--tout pour le detail)' % len(d)]
    ids_s = {x for g in gs for x, _ in g['sorts']}; ids_a = {x for g in ga for x, _ in g['sorts']}
    nm = lambda x: '%d %s' % (x, SS[x][1] if x in SS else '(sort absent du serveur)')
    if ids_a - ids_s: d.append('MECANIQUE sorts d Abrak absents de ce monstre : ' + ', '.join(nm(x) for x in sorted(ids_a - ids_s)))
    if ids_s - ids_a: d.append('MECANIQUE sorts en plus (pas chez Abrak) : ' + ', '.join(nm(x) for x in sorted(ids_s - ids_a)))
    if not (ids_a ^ ids_s) and any(g['sorts'] != h['sorts'] for g, h in zip(gs, ga)): d.append('note : niveaux de sorts differents selon le grade')
    sorts = {x for x in sorts if x[0] in ids_s and x[0] in ids_a}       # contenu compare seulement si le sort est des deux cotes
    return d, sorts

def eff_abrak(d):
    return sorted((e['0'], e['1'] if e['1'] is not None else -1, e['2'] if e['2'] is not None else -1,
                   (e['3'] or 0) if e['0'] in (950, 951) else 0, 0 if 91 <= e['0'] <= 100 else (e['4'] or 0))
                  for e in d.values()) if isinstance(d, dict) else []
def eff_serveur(s):
    r = []
    for p in (s or '').split('|'):
        f = p.split(';')
        if len(f) >= 5 and all(x.lstrip('-').isdigit() for x in f[:5]):
            f = [int(x) for x in f[:5]]
            r.append((f[0], f[1], f[2], f[3] if f[0] in (950, 951) else 0, 0 if 91 <= f[0] <= 100 else f[4]))
    return sorted(r)
CHAMPS = ((2, 'PA'), (3, 'PO min'), (4, 'PO max'), (5, 'crit 1/'), (6, 'echec 1/'), (7, 'en ligne'), (8, 'ligne de vue'),
          (9, 'case libre'), (10, 'PO modif'), (12, 'par tour'), (13, 'par cible'), (14, 'relance'), (15, 'zones'))
INVOC = (180, 181, 185, 405)
SANS_JEU = {201}   # 201 : pose un objet au sol (decor)
def norm(v):
    return str(v).lower() if v is not None else ''
def compare_sort(sid, lv):
    """differences du sort a ce niveau + effets non codes + monstres invoques."""
    d, invocs = [], set()
    a = (AS.get(sid) or {}).get('l%d' % lv); s = SS.get(sid)
    if not s: return (['sort %d d Abrak absent du serveur (a creer pour etre comme Abrak)' % sid] if a else ['ERREUR sort %d absent du serveur et d Abrak' % sid]), invocs
    txt = s[1 + lv] if 1 + lv < len(s) else ''
    if not txt or txt == '-1': return ['ERREUR sort %d (%s) niveau %d vide sur le serveur' % (sid, s[1], lv)], invocs
    f = [x.strip() for x in txt.split(',')]
    for e in eff_serveur(f[0]) + eff_serveur(f[1] if len(f) > 1 else ''):
        if e[0] in SANS_JEU: d.append('note : effet %d sans effet de jeu (decor)' % e[0])
        elif e[0] not in CODES: d.append('ERREUR effet %d non code dans SpellEffect.java (le serveur l ignore)' % e[0])
        if e[0] in INVOC: invocs.add(e[1])
    if not a: return d + ['note : sort inconnu d Abrak'], invocs
    for e in eff_abrak(a.get('0')) + eff_abrak(a.get('1')):
        if e[0] not in CODES: d.append('Abrak utilise l effet %d, non code chez toi' % e[0])
        if e[0] in INVOC: invocs.add(e[1])
    if eff_serveur(f[0]) != eff_abrak(a.get('0')): d.append('effets %s -> %s' % (eff_serveur(f[0]), eff_abrak(a.get('0'))))
    if len(f) > 1 and eff_serveur(f[1]) != eff_abrak(a.get('1')): d.append('critiques %s -> %s' % (eff_serveur(f[1]), eff_abrak(a.get('1'))))
    for k, nom in CHAMPS:
        if k < len(f) and a.get(str(k)) is not None and norm(f[k]) != norm(a.get(str(k))):
            if f[k].lstrip('-').isdigit() and str(a.get(str(k))).lstrip('-').isdigit() and int(f[k]) == int(a.get(str(k))): continue
            d.append('%s %s->%s' % (nom, f[k], a.get(str(k))))
    return sorted(set(d), key=d.index), invocs

# ---------------------------------------------------------------- cartes (verifier_carte.py)
def verifier_cartes(ids):
    if '--sans-cartes' in args or not ids: return {}
    x = subprocess.run([sys.executable, '-I', R + 'outils/cartes/verifier_carte.py'] + [str(i) for i in ids], capture_output=True)
    out = defaultdict(list)
    for l in x.stdout.decode('utf-8', 'replace').split('\n'):
        m = re.match(r'(ERREUR|ALERTE) carte (\d+) \([^)]*\) : (.*)', l.strip())
        if not m: continue
        bruit = 'ne correspond pas au swf' in m[3] or 'absent de overlay-local' in m[3] or 'cases invalides' in m[3]   # cases invalides = carte plus grande que 15x17   # normal pour les cartes officielles
        out[int(m[2])].append(('note' if bruit or m[1] == 'ALERTE' else 'ERREUR') + ' ' + m[3])
    return out

# ---------------------------------------------------------------- donjons
IGNORES = ('gladiatrool',)   # donjons laisses de cote a la demande de l'utilisateur (14/12/2026)
choix = sorted(((k, v) for k, v in DU.items() if (v.get('lvl') or 0) >= MIN and FILTRE in joli(v['n']).lower()
                and not any(x in joli(v['n']).lower() for x in IGNORES)),
               key=lambda x: -(x[1].get('lvl') or 0))
CARTES_SRV = {int(os.path.basename(f).split('_')[0]) for f in glob.glob(LUA + 'maps/**/*.lua', recursive=True)
              if os.path.basename(f).split('_')[0].isdigit()}
rapport, resume, nb_err, nb_meca = [], [], 0, 0
for k, v in choix:
    nom = joli(v['n']); salles = list(v.get('m', {}).items())
    ids = [int(m) for m, _ in salles]
    lg = ['', '=' * 70, '%s (niveau %s, Abrak n°%s) : %d salle(s)' % (nom, v.get('lvl'), k, len(ids))]
    err, meca = [], []
    if not ids:
        lg.append('  note : Abrak ne donne aucune salle pour ce donjon (pas de liste client)'); rapport += lg
        resume.append('%-42s  -  pas de salles chez Abrak' % nom[:42]); continue
    cartes = verifier_cartes([i for i in ids if i in CARTES_SRV])
    boss_salle = next((int(m) for m, x in salles if x.get('i') == 905), None)
    sortie = {int(m) for m, x in salles if x.get('i') == 901}
    boss_ids, autres = [], set()
    lg.append('-- salles')
    for m, x in salles:
        mid = int(m); g = groupes(mid); tags = []
        if mid not in CARTES_SRV and mid not in sortie: err.append('salle %d (%s) : carte absente du serveur' % (mid, joli(x.get('n')))); tags.append('CARTE ABSENTE')
        if mid in sortie: tags.append('sortie')
        elif not g: tags.append('aucun groupe')
        if g:
            mons = sorted({i for gg in g for i in gg})
            tags.append('groupe ' + ' '.join('%d %s' % (i, SM[i]['name'] if i in SM else '?') for i in mons))
            for i in mons:
                if mid == boss_salle and (AM.get(i, {}).get('d') or (i in SM and SM[i]['isBoss'] == '1')): boss_ids.append(i)
                else: autres.add(i)
        if mid not in sortie and mid != boss_salle and g and mid not in DEST:
            tags.append('pas de destination apres combat ?')
        for c in cartes.get(mid, []):
            if c.startswith('ERREUR') and (not g and ('depart' in c or 'map.positions' in c) or 'objets inexistants' in c):
                c = 'note' + c[6:]        # pas de combat dans la salle, ou simple decor manquant
            if c.startswith('ERREUR') and 'introuvable' in c and mid == 9395:
                c = 'note' + c[6:] + ' (labyrinthe retire comme chez Abrak, salle inaccessible)'
            tags.append(c)
            if c.startswith('ERREUR'): err.append('salle %d : %s' % (mid, c[7:]))
        lg.append('  %-6d %-10s %s' % (mid, joli(x.get('n'))[:10], ' | '.join(tags)))
    if not boss_ids:
        boss_ids = [i for i in sorted(autres) if AM.get(i, {}).get('d')]
        if boss_ids: lg.append('  note : boss trouve(s) dans une autre salle que celle d Abrak (%s)' % boss_salle); autres -= set(boss_ids)
    if boss_ids: pass
    elif boss_salle is None: err.append('Abrak ne marque pas de salle de boss')
    elif not groupes(boss_salle) and len(ids) == 1: lg.append('  note : une seule salle sans combat chez toi (labyrinthe / acces)')
    elif not groupes(boss_salle): err.append('salle du boss %d : aucun groupe sur le serveur' % boss_salle)
    elif not boss_ids: lg.append('  note : aucun monstre de la salle %d n est un boss, chez Abrak non plus (donjon sans boss)' % boss_salle)
    # ---- boss en detail
    vus = set()
    for b in dict.fromkeys(boss_ids):
        lg += ['-- BOSS %d %s (IA type %s)' % (b, SM.get(b, {}).get('name', '?'), SM.get(b, {}).get('AI', '?'))]
        d, sorts = compare_monstre(b, True)
        lg += ['   ' + x for x in d] or ['   stats identiques a Abrak']
        err += ['boss %d : %s' % (b, x[7:]) for x in d if x.startswith('ERREUR')]
        meca += ['boss %d %s : %s' % (b, SM.get(b, {}).get('name', '?'), x[10:]) for x in d if x.startswith('MECANIQUE')]
        file_ = sorted(sorts); invocs = set()
        par = {}
        for sid, lv in file_:
            if (sid, lv) in vus: continue
            vus.add((sid, lv)); dd, inv = compare_sort(sid, lv); invocs |= inv
            par.setdefault((sid, ' ; '.join(dd) if dd else 'identique a Abrak'), []).append(lv)
            err += ['boss %d sort %d : %s' % (b, sid, x[7:]) for x in dd if x.startswith('ERREUR')]
        for (sid, txt), lvs in par.items():
            lg.append('   sort %d %s niv %s : %s' % (sid, SS[sid][1] if sid in SS else '?', ','.join(map(str, lvs)), txt))
        for i in sorted(invocs - {b, -1, 0}):
            d2, s2 = compare_monstre(i, TOUT)
            lg.append('   invocation %d %s : %s' % (i, SM.get(i, {}).get('name', '?'), ' ; '.join(d2) if d2 else 'identique a Abrak'))
            err += ['invocation %d : %s' % (i, x[7:]) for x in d2 if x.startswith('ERREUR')]
            meca += ['invocation %d %s : %s' % (i, SM.get(i, {}).get('name', '?'), x[10:]) for x in d2 if x.startswith('MECANIQUE')]
            for sid, lv in sorted(s2):
                if (sid, lv) in vus: continue
                vus.add((sid, lv)); dd, _ = compare_sort(sid, lv)
                if [x for x in dd if x.startswith('ERREUR')]:
                    err += ['invocation %d sort %d : %s' % (i, sid, x[7:]) for x in dd if x.startswith('ERREUR')]
                    lg.append('      sort %d niv %d : %s' % (sid, lv, ' ; '.join(dd)))
        sp = special(b)
        lg.append('   mecanique propre codee (Java, a verifier en jeu, absente du client Abrak) : ' + (', '.join(sp[:12]) if sp else 'aucune trouvee'))
    # ---- autres monstres (resume)
    diff = []
    for i in sorted(autres - set(boss_ids)):
        d, _ = compare_monstre(i, TOUT)
        err += ['monstre %d : %s' % (i, x[7:]) for x in d if x.startswith('ERREUR')]
        if d: diff.append('   %d %s : %s' % (i, SM.get(i, {}).get('name', '?'), ' ; '.join(d)))
    lg += ['-- autres monstres (%d) : %s' % (len(autres - set(boss_ids)), 'identiques a Abrak' if not diff else '%d differents' % len(diff))] + diff
    err = list(dict.fromkeys(err))
    if meca: lg += ['-- MECANIQUES DIFFERENTES D ABRAK'] + ['   ' + e for e in meca]
    if err: lg += ['-- ERREURS'] + ['   ' + e for e in err]
    nb_err += len(err); rapport += lg
    nb_meca += len(meca)
    resume.append('%-42s  %s' % (nom[:42], ' '.join(x for x in ('ERREUR x%d' % len(err) if err else '', 'MECANIQUE x%d' % len(meca) if meca else '') if x) or 'OK'))

open(ICI + 'rapport.txt', 'w', encoding='utf-8').write('\n'.join(rapport).lstrip() + '\n')
print('Donjons niveau >= %d compares a Abrak (%d) :' % (MIN, len(choix)))
print('\n'.join('  ' + r for r in resume))
print('=> %d erreur(s), %d mecanique(s) de boss differente(s) d Abrak. Detail : %srapport.txt' % (nb_err, nb_meca, ICI))
sys.exit(1 if nb_err else 0)
