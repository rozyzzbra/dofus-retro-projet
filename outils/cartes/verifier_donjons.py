"""Verifie entrees / sorties / enchainement de tous les donjons (lecture seule)."""
import sys, os, re, glob
from collections import defaultdict, deque
sys.path.insert(0, 'C:/DofusLocal/outils/cartes')
from mapio import lire_lua, dechiffrer, info

S = 'C:/DofusLocal/serveur/game/scripts/data'
FOCUS = set(int(x) for x in sys.argv[1:])

# ---------- cartes
cartes = {}
for f in glob.glob(S + '/maps/**/*.lua', recursive=True):
    m = re.match(r'(\d+)_', os.path.basename(f))
    if not m: continue
    mid = int(m.group(1))
    cartes.setdefault(mid, []).append(f)

_cells = {}
def cells(mid):
    if mid in _cells: return _cells[mid]
    fs = cartes.get(mid)
    if not fs or len(fs) != 1: _cells[mid] = None; return None
    t, d, k, data = lire_lua(fs[0])
    clair = dechiffrer(data, k) if k and re.fullmatch(r'[0-9a-fA-F]+', data) else data
    _cells[mid] = [clair[i:i + 10] for i in range(0, len(clair), 10)]
    return _cells[mid]

def marchable(mid, c):
    cs = cells(mid)
    if cs is None: return None
    try: return 0 <= c < len(cs) and info(cs[c])['mov'] > 0
    except Exception: return False

def dossier(mid):
    fs = cartes.get(mid)
    return os.path.relpath(os.path.dirname(fs[0]), S + '/maps').replace('\\', '/') if fs else '?'

aretes = []   # (src, type, dst, cell, origine)
walk = defaultdict(dict)     # src -> {cell: (dst, c, origine)}
npc_pos = defaultdict(dict)  # map -> {npc: cell}
for mid, fs in cartes.items():
    for f in fs:
        txt = open(f, encoding='utf-8', errors='replace').read()
        for c, d, dc in re.findall(r'\[(\d+)\]\s*=\s*moveEndTeleport\((\d+),\s*(\d+)\)', txt):
            walk[mid][int(c)] = (int(d), int(dc), os.path.basename(f))
        m = re.search(r'map\.npcs\s*=\s*\{(.*?)\n\}', txt, re.S)
        if m:
            for n, c in re.findall(r'\[(\d+)\]\s*=\s*\{(\d+)', m.group(1)):
                npc_pos[mid][int(n)] = int(c)

# ---------- scripts (hors cartes)
scripts = [f for f in glob.glob(S + '/**/*.lua', recursive=True) if '/maps/' not in f.replace('\\', '/') and '\\maps\\' not in f]
ordre = lambda f: (0 if 'dungeons' in f.replace('\\', '/').split('/data/')[-1].split('/')[0] else 1 if 'Abrak' not in f else 2, f)
scripts.sort(key=ordre)

dungeon_tp = {}
for f in scripts:
    for nom, m, c in re.findall(r'(\w+)\s*=\s*Dungeon\([^{]*\{(\d+),\s*(\d+)\}\)', open(f, encoding='utf-8', errors='replace').read()):
        dungeon_tp[nom] = (int(m), int(c))

fight = {}       # salle -> (dst, cell, origine)
groupes = {}     # salle -> (cell, origine)
npc_tp = defaultdict(list)   # npc -> [(mapCondition|None, dst, cell, origine)]
for f in scripts:
    base = os.path.relpath(f, S).replace('\\', '/')
    lignes = open(f, encoding='utf-8', errors='replace').read().split('\n')
    txt = '\n'.join(lignes)
    locs = {n: (int(a), int(b)) for n, a, b in re.findall(r'local\s+(\w+)\s*=\s*\{(\d+),\s*(\d+)\}', txt)}
    alias = {a: b for a, b in re.findall(r'local\s+(\w+)\s*=\s*(\w+Dungeon)\b', txt)}
    est_suite = 'AbrakDonjons' in f
    zone = None
    derniere_cle = None
    npc_courant = None
    cond = None
    for i, l in enumerate(lignes, 1):
        o = '%s:%d' % (base, i)
        if est_suite:
            if 'local suite' in l: zone = 'suite'
            elif 'local groupes' in l: zone = 'groupes'
            elif l.startswith('}'): zone = None
            m = re.match(r'\s*\[(\d+)\]\s*=\s*\{(\d+),\s*(\d+)\},', l)
            if m and zone == 'suite': fight[int(m.group(1))] = (int(m.group(2)), int(m.group(3)), o)
            m = re.match(r'\s*\[(\d+)\]\s*=\s*\{(\d+),\s*\{', l)
            if m and zone == 'groupes': groupes[int(m.group(1))] = (int(m.group(2)), o)
        m = re.match(r'\s*(?:mapInfos)?\[(\d+)\]\s*=\s*\{(?:(?:groupCell|cell)\s*=\s*(\d+))?.*?(?:winDest\s*=\s*\{(\d+),\s*(\d+)\})?\}?,?\s*(?:--.*)?$', l)
        mk = re.match(r'\s*(?:mapInfos)?\[(\d+)\]\s*=\s*\{', l)
        if mk: derniere_cle = int(mk.group(1))
        mw = re.match(r'\s*\}\s*,\s*winDest\s*=\s*\{(\d+),\s*(\d+)\}', l)
        if mw and derniere_cle is not None: fight[derniere_cle] = (int(mw.group(1)), int(mw.group(2)), o)
        mg = re.match(r'\s*(?:mapInfos)?\[(\d+)\]\s*=\s*\{\s*groupCell\s*=\s*(\d+)\s*,\s*group\s*=\s*\{\s*$', l)
        if mg: groupes[int(mg.group(1))] = (int(mg.group(2)), o)
        if m and (m.group(2) or m.group(3)):
            if m.group(2): groupes[int(m.group(1))] = (int(m.group(2)), o)
            if m.group(3): fight[int(m.group(1))] = (int(m.group(3)), int(m.group(4)), o)
        m = re.search(r'MAPS\[(\d+)\]\.onMovementEnd\[(\d+)\]\s*=\s*(nil|moveEndTeleport\((\d+),\s*(\d+)\))', l)
        if m:
            if m.group(3) == 'nil': walk[int(m.group(1))].pop(int(m.group(2)), None)
            else: walk[int(m.group(1))][int(m.group(2))] = (int(m.group(4)), int(m.group(5)), o)
        m = re.search(r'MAPS\[(\d+)\]\.onMovementEnd\s*=\s*\{\}', l)
        if m: walk[int(m.group(1))].clear()
        m = re.search(r'MAPS\[(\d+)\]\.npcs\[(\d+)\]\s*=\s*(nil|\{(\d+))', l)
        if m:
            if m.group(3) == 'nil': npc_pos[int(m.group(1))].pop(int(m.group(2)), None)
            else: npc_pos[int(m.group(1))][int(m.group(2))] = int(m.group(4))
        m = re.search(r'Npc\((\d+)', l)
        if m: npc_courant = int(m.group(1))
        m = re.search(r'mapID\(\)\s*==\s*(\d+)', l)
        if m: cond = int(m.group(1))
        if npc_courant is None: continue
        dsts = []
        m = re.search(r'teleport\((\d+),\s*(\d+)\)', l)
        if m: dsts.append((int(m.group(1)), int(m.group(2))))
        m = re.search(r'teleport\((\w+)\[1\]', l)
        if m and m.group(1) in locs: dsts.append(locs[m.group(1)])
        m = re.search(r'(\w+)\.tpDest\[1\]', l)
        if m and alias.get(m.group(1), m.group(1)) in dungeon_tp: dsts.append(dungeon_tp[alias.get(m.group(1), m.group(1))])
        elif m and m.group(1) in dungeon_tp: dsts.append(dungeon_tp[m.group(1)])
        m = re.search(r'(\w+):onTalkToGateKeeper', l)
        if m and alias.get(m.group(1), m.group(1)) in dungeon_tp: dsts.append(dungeon_tp[alias.get(m.group(1), m.group(1))])
        for d in dsts: npc_tp[npc_courant].append((cond, d[0], d[1], o))
    # entree.npcs[...] dans les scripts de donjons perso
    for var, mp in re.findall(r'local\s+(\w+)\s*=\s*MAPS\[(\d+)\]', txt):
        for n, c in re.findall(r'\b%s\.npcs\[(\d+)\]\s*=\s*\{(\d+)' % var, txt):
            npc_pos[int(mp)][int(n)] = int(c)

# ---------- graphe
graphe = defaultdict(list)
for s, d in walk.items():
    for c, (dm, dc, o) in d.items(): graphe[s].append(('pied case %d' % c, dm, dc, o))
for s, (dm, dc, o) in fight.items(): graphe[s].append(('apres combat', dm, dc, o))
for mp, npcs in npc_pos.items():
    for n in npcs:
        for cond, dm, dc, o in npc_tp.get(n, []):
            if cond is None or cond == mp: graphe[mp].append(('PNJ %d' % n, dm, dc, o))

def est_donjon(mid):
    d = dossier(mid)
    return d.startswith('dungeons') or mid in fight or mid in groupes

erreurs = []
for s, es in graphe.items():
    for t, dm, dc, o in es:
        if not (est_donjon(s) or est_donjon(dm)): continue
        if dm not in cartes: erreurs.append('%d -> %s -> carte %d INEXISTANTE (%s)' % (s, t, dm, o)); continue
        if len(cartes[dm]) > 1: erreurs.append('%d -> carte %d en %d exemplaires' % (s, dm, len(cartes[dm])))
        mk = marchable(dm, dc)
        if not mk: erreurs.append('%d [%s] -> %s -> %d case %d NON MARCHABLE (%s)' % (s, dossier(s), t, dm, dc, o))
for s, (c, o) in groupes.items():
    if s not in cartes: erreurs.append('groupe sur carte %d inexistante (%s)' % (s, o)); continue
    if not marchable(s, c): erreurs.append('%d [%s] : case du groupe %d NON MARCHABLE (%s)' % (s, dossier(s), c, o))

# portee : depuis le monde
monde = [m for m in cartes if not est_donjon(m)]
vu = set(monde); f = deque(monde)
while f:
    n = f.popleft()
    for t, dm, dc, o in graphe.get(n, []):
        if dm not in vu: vu.add(dm); f.append(dm)
# retour vers le monde (graphe inverse)
inv = defaultdict(set)
for s, es in graphe.items():
    for t, dm, dc, o in es: inv[dm].add(s)
ret = set(monde); f = deque(monde)
while f:
    n = f.popleft()
    for s in inv.get(n, ()):
        if s not in ret: ret.add(s); f.append(s)

par_dossier = defaultdict(list)
for m in cartes:
    if est_donjon(m) and len(cartes[m]) == 1: par_dossier[dossier(m)].append(m)
print('=== Erreurs de destination (%d)' % len(erreurs))
for e in sorted(erreurs): print(' ', e)
print('\n=== Donjons : salles inaccessibles / sans issue')
for d in sorted(par_dossier):
    ms = sorted(par_dossier[d])
    inacc = [m for m in ms if m not in vu]
    piege = [m for m in ms if m in vu and m not in ret]
    if inacc or piege:
        print('  %-30s inaccessibles=%s  sans_issue=%s' % (d, inacc, piege))

for m in sorted(FOCUS):
    print('\n--- carte %d [%s]  groupe=%s' % (m, dossier(m), groupes.get(m)))
    for t, dm, dc, o in graphe.get(m, []):
        print('    %-16s -> %d case %d  marchable=%s  (%s)' % (t, dm, dc, marchable(dm, dc), o))
    print('    PNJ :', dict(npc_pos.get(m, {})), ' entrees depuis :', sorted(inv.get(m, ())))

print('\n=== Salles d\'une chaine active (cible d\'un combat ou d\'une entree) mais inaccessibles')
cibles = set(d for d, c, o in fight.values()) | set(d for v in npc_tp.values() for _, d, c, o in v)
for d in sorted(par_dossier):
    x = [m for m in par_dossier[d] if m not in vu and (m in cibles or m in fight)]
    actives = [m for m in x if m in cibles]
    if actives: print('  %-30s %s' % (d, actives))
print('\n=== Fins de chaine (salle atteinte sans combat suivant) et leurs issues')
for d in sorted(par_dossier):
    for m in sorted(par_dossier[d]):
        if m in vu and m not in ret:
            print('  %-30s %d issues=%s pnj=%s' % (d, m, [(t, dm) for t, dm, dc, o in graphe.get(m, [])], dict(npc_pos.get(m, {}))))
