"""Objet de decor d'Abrak -> image RGBA. python -I rendu.py planche.png"""
import sys, numpy as np, cv2
from PIL import Image, ImageDraw
sys.path.insert(0, 'C:/DofusLocal/creations/monde/decor-abrak'); from o17 import *

def contours(vb, pts, M):
    out, cur, i = [], [], 0
    P = (np.c_[np.array(pts, np.float64).reshape(-1, 2), np.ones(len(pts) // 2)] @ M.T)[:, :2]
    for b in vb:
        if b == 1:
            if len(cur) > 2: out.append(cur)
            cur = [P[i]]; i += 1
        elif b == 2: cur.append(P[i]); i += 1
        elif b == 3:
            p0, c1, c2, p1 = cur[-1], P[i], P[i + 1], P[i + 2]; i += 3
            t = np.linspace(0, 1, 12)[1:, None]
            cur += list((1 - t) ** 3 * p0 + 3 * (1 - t) ** 2 * t * c1 + 3 * (1 - t) * t ** 2 * c2 + t ** 3 * p1)
    if len(cur) > 2: out.append(cur)
    return out

def dessiner(g, ech=1.0, S=3):
    """ech = facteur sur le canevas d'Abrak. -> (PIL RGBA, ox, oy) : (ox, oy) = position du coin haut-gauche"""
    racine, w, h, ox, oy = image(g)
    W, H = int(np.ceil(w * ech)), int(np.ceil(h * ech)); taille = (H * S, W * S)
    def mat(n, M):
        if n['m'] is None: return M
        a, c, x, b, d, y = n['m']; return M @ np.array([[a, c, x], [b, d, y], [0, 0, 1]], np.float64)
    def masque(n, M):
        M = mat(n, M)
        if 'vb' in n:
            m = np.zeros(taille, np.uint8)
            K = [np.round(np.array(c) * 16).astype(np.int32) for c in contours(n['vb'], n['pts'], M)]
            if K: cv2.fillPoly(m, K, 255, cv2.LINE_8, 4)
            return m
        m = np.zeros(taille, np.uint8)
        for e in n['enfants']: m |= masque(e, M)
        return m
    def rendre(n, M, can, clip):
        for k in n['masques']:
            mk = masque(k, mat(n, M)); clip = mk if clip is None else np.minimum(clip, mk)
        M = mat(n, M)
        if 'vb' in n:
            K = [np.round(np.array(c) * 16).astype(np.int32) for c in contours(n['vb'], n['pts'], M)]
            if not K: return
            tout = np.concatenate(K) // 16
            x0, y0 = np.maximum(tout.min(0) - 1, 0); x1, y1 = np.minimum(tout.max(0) + 2, (taille[1], taille[0]))
            if x1 <= x0 or y1 <= y0: return
            m = np.zeros((y1 - y0, x1 - x0), np.uint8)
            cv2.fillPoly(m, [k - np.int32([x0 * 16, y0 * 16]) for k in K], 255, cv2.LINE_8, 4)
            if clip is not None: m = np.minimum(m, clip[y0:y1, x0:x1])
            r, v, b, a = n['rgba']
            al = m.astype(np.float32)[..., None] / 255 * (a / 255)
            z = can[y0:y1, x0:x1]; z *= 1 - al; z += al * np.array([r / 255, v / 255, b / 255, 1], np.float32)
            return
        for e in n['enfants']: rendre(e, M, can, clip)
    can = np.zeros(taille + (4,), np.float32)
    rendre(racine, np.diag([ech * S, ech * S, 1.0]), can, None)
    can = cv2.resize(can, (W, H), interpolation=cv2.INTER_AREA)
    al = can[..., 3:4]; can[..., :3] = np.divide(can[..., :3], al, out=np.zeros_like(can[..., :3]), where=al > 1e-4)
    return Image.fromarray((np.clip(can, 0, 1) * 255 + .5).astype(np.uint8), 'RGBA'), ox, oy

if __name__ == '__main__':
    pl = Image.new('RGB', (1750, 900), (120, 60, 120)); d = ImageDraw.Draw(pl)
    for i, g in enumerate(range(9500, 9514)):
        im = dessiner(g, 1)[0]; im.thumbnail((245, 440)); x, y = (i % 7) * 250, (i // 7) * 450
        pl.paste(im, (x + 2, y + 12), im); d.text((x + 3, y), str(g), fill=(255, 255, 255))
    pl.save(sys.argv[1])
