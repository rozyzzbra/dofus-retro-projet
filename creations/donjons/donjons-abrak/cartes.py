# geometrie des cartes serveur : cases marchables et chemins
import sys, glob, os, re
sys.path.insert(0, 'C:/DofusLocal/outils/cartes'); import mapio
D = 'C:/DofusLocal/serveur/game/scripts/data/maps/'
F = {os.path.basename(f).split('_')[0].split('.')[0]: f for f in glob.glob(D + '**/*.lua', recursive=True)}
_c = {}
def carte(i):
    if i in _c: return _c[i]
    s, date, key, data = mapio.lire_lua(F[str(i)])
    if re.fullmatch(r'[0-9a-fA-F]+', data[:400]): data = mapio.dechiffrer(data, key)
    w = int(re.search(r'\n\s*(\d+),\s*\n?\s*(\d+),', s.split(data[:30])[-1] if data[:30] in s else s[s.rindex('"', 0, s.index(')')):])[1])
    cells = [mapio.info(data[k:k + 10]) for k in range(0, len(data) - 9, 10)]
    ok = {k for k, c in enumerate(cells) if c['active'] and c['mov'] > 1}
    _c[i] = (w, ok, cells); return _c[i]
def ij(c, w):
    r = c // (2 * w - 1); q = c % (2 * w - 1)
    return (2 * q, 2 * r) if q < w else (2 * (q - w) + 1, 2 * r + 1)
def voisins(c, w, ok):
    x, y = ij(c, w)
    for d in (w, w - 1, -w, 1 - w):
        n = c + d
        if n in ok:
            a, b = ij(n, w)
            if abs(a - x) == 1 and abs(b - y) == 1: yield n
def zone(i, dep):
    w, ok, _ = carte(i); vu = {dep: 0}; f = [dep]
    for c in f:
        for n in voisins(c, w, ok):
            if n not in vu: vu[n] = vu[c] + 1; f.append(n)
    return vu if dep in ok else {}
