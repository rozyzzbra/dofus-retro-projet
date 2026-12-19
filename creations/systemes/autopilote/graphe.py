# Prototype (lecture seule) : graphe des sorties de cartes (moveEndTeleport des .lua) + plus court trajet.
#   python -I graphe.py <carte_depart> <x> <y>
import os, re, sys, collections
R = 'C:/DofusLocal/serveur/game/scripts/data/maps'
MD = re.compile(r'MapDef\(\s*(\d+)\s*,\s*"[^"]*"\s*,\s*"[^"]*"\s*,\s*"[^"]*"\s*,\s*(-?\d+)\s*,\s*(-?\d+)\s*,\s*(-?\d+)\s*,\s*(-?\d+)\s*,\s*(-?\d+)', re.S)
TP = re.compile(r'\[(\d+)\]\s*=\s*moveEndTeleport\(\s*(\d+)\s*,\s*(\d+)\s*\)')
info, arcs = {}, collections.defaultdict(list)
for d, _, fs in os.walk(R):
    for f in fs:
        if not f.endswith('.lua'): continue
        t = open(os.path.join(d, f), encoding='utf-8', errors='replace').read(); m = MD.search(t)
        if not m: continue
        mid = int(m.group(1)); info[mid] = tuple(int(m.group(i)) for i in (4, 5, 6))  # x, y, sous-zone
        for c, dm, dc in TP.findall(t): arcs[mid].append((int(c), int(dm), int(dc)))
def trajet(a, x, y):
    cibles = {m for m, v in info.items() if v[0] == x and v[1] == y}
    prec = {a: None}; q = collections.deque([a])
    while q:
        m = q.popleft()
        if m in cibles: 
            r = []
            while prec[m]: r.append(prec[m]); m = prec[m][0]
            return r[::-1]
        for c, dm, dc in arcs.get(m, []):
            if dm not in prec and dm in info: prec[dm] = (m, c, dm, dc); q.append(dm)
    return None
print(len(info), 'cartes', sum(map(len, arcs.values())), 'sorties')
if len(sys.argv) > 3:
    r = trajet(int(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]))
    print('pas de trajet' if r is None else '%d cartes : %s' % (len(r), ' > '.join('%d(%d,%d)' % (s[2], info[s[2]][0], info[s[2]][1]) for s in r)))
