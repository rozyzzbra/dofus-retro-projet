# compare l'ancien et le nouveau lecteur : morceaux par image, morceaux impossibles, filtres rencontres
import sys, glob, os, re, struct, collections
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import anim_d3, anim_d3_avant
for d in sorted(glob.glob('d3_*')):
    i = int(d[3:]); res = {}
    for nom, M in (('avant', anim_d3_avant), ('apres', anim_d3)):
        C = [c for c in vars(M).values() if isinstance(c, type) and hasattr(c, 'lire')][0]
        a = C.__new__(C); a.d = d; a.id = i; nb = faux = err = 0; mel = collections.Counter(); msg = set()
        for f in glob.glob(d + '/%d_Anim*.bin' % i):
            n = os.path.basename(f)[len(str(i)) + 1:-4]
            try: im, ev = a.lire(n)
            except Exception as ex: err += 1; msg.add(str(ex)[:50]); continue
            for L in im:
                ids = [e['node'] for e in L]; nb += len(L); faux += len(ids) - len(set(ids)) + sum(x > 2000 for x in ids)
                for e in L:
                    if e.get('melange'): mel[e['melange']] += 1
        res[nom] = (nb, faux, err, dict(mel), list(msg)[:2])
    print(d, '| avant', res['avant'][:3], '| apres', res['apres'])
