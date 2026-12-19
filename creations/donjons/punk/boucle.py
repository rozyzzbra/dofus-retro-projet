# Cherche la meilleure boucle de marche (masques des jambes alignes sur les pieds).
import sys, numpy as np
from PIL import Image
D = sys.argv[1]; a0, a1 = int(sys.argv[2]), int(sys.argv[3])
d = {l.split()[0]: (int(l.split()[1]), int(l.split()[2])) for l in open(D + '/pieds.txt')}
def m(k):
    f = 'f%03d.png' % k; px, py = d[f]; a = np.asarray(Image.open(D + '/' + f).getchannel('A')) > 80
    c = np.zeros((300, 360), bool); y0, x0 = py - 299, px - 180
    ys, xs = np.nonzero(a); ok = (ys >= y0) & (ys < y0 + 300) & (xs >= x0) & (xs < x0 + 360)
    c[ys[ok] - y0, xs[ok] - x0] = True; return c
M = {k: m(k) for k in range(a0, a1 + 1)}
r = sorted((((M[i] & M[j]).sum() / max(1, (M[i] | M[j]).sum()), i, j) for i in range(a0, a1) for j in range(i + 8, min(i + 24, a1 + 1))), reverse=True)
print([(round(x, 3), i, j) for x, i, j in r[:6]])
