"""Convertit toutes les icones listees dans sortie/objets.json (icones) -> sortie/clips/items/<t>/<g>.swf. python -I icones_tout.py [n]"""
import sys, os, json, time
from multiprocessing import Pool
ICI = 'C:/DofusLocal/creations/monstres/abrak-monstres'
def init():
    global icones, idx
    sys.path.insert(0, 'C:/DofusLocal/creations/monde/sakai-ile'); sys.path.insert(0, 'C:/DofusLocal/creations/donjons/hell-mina')
    import icones as ic; ic.ICI = ICI; icones = ic
    idx = json.load(open(ICI + '/donnees/index-atlas.json'))
def un(tg):
    t, g = tg
    if os.path.exists('%s/sortie/clips/items/%d/%d.swf' % (ICI, t, g)): return tg, 'deja'
    at = sorted(idx.get(str(g), []), key=lambda a: (a != str(t) and not a.startswith('%d_' % t), a))
    err = 'absent des atlas'
    for a in at:
        try: icones.icone((t, a), g); return tg, 'ok'
        except Exception as e: err = repr(e)[:80]
    return tg, err
if __name__ == '__main__':
    sys.path.insert(0, 'C:/DofusLocal/creations/monde/sakai-ile'); sys.path.insert(0, 'C:/DofusLocal/creations/donjons/hell-mina'); import icones; from tester import charger
    idx = {}
    for f in os.listdir('C:/extraction/abrak_brut/assets/icons/items/'):
        try: d, j, *_ = charger(f[:-4])
        except Exception: continue
        for n in j['names']:
            if n.isdigit(): idx.setdefault(n, []).append(f[:-4])
    json.dump(idx, open(ICI + '/donnees/index-atlas.json', 'w'))
    L = [tuple(x) for x in json.load(open(ICI + '/sortie/objets.json'))['icones']]; t0 = time.time(); rates = []
    with Pool(int(sys.argv[1]) if len(sys.argv) > 1 else 4, initializer=init) as p:
        for n, (tg, r) in enumerate(p.imap_unordered(un, L, chunksize=8), 1):
            if r not in ('ok', 'deja'): rates.append((tg, r))
            if n % 100 == 0: print(n, len(L), int(time.time() - t0), 's', len(rates), 'ratees', flush=True)
    json.dump(rates, open(ICI + '/sortie/icones-ratees.json', 'w'), indent=0); print('fini', len(L), 'ratees', len(rates))
