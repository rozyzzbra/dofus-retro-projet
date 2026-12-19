"""Rendu des images d'un sprite d'Abrak (pieces decoupees placees par une matrice 2x3)."""
import sys, numpy as np, cv2
from PIL import Image
sys.path.insert(0, 'C:/DofusLocal/creations/extraction/sprites-abrak'); import lire
ATLAS = 'C:/extraction/recup/assets/sprites/pieces/%d/%d_%d.png'

class Sprite:
    def __init__(self, gfx):
        self.P = lire.pieces(gfx)
        self.atlas = [np.asarray(Image.open(ATLAS % (gfx, gfx, i)).convert('RGBA')).astype(np.float32) / 255 for i in range(len(self.P['atlas']))]
        for a in self.atlas: a[..., :3] *= a[..., 3:4]          # alpha premultiplie

    def etats(self, anim):
        """pour chaque image : [(noeud, matrice, rect, mult, add)] des pieces visibles, dans l'ordre de dessin"""
        v = self.P['anims'][anim]; off, cmd, f = v[0], v[1], v[2]; st = [dict() for _ in self.P['nodes']]; out = []
        for i in range(len(off) - 1):
            for j in range(off[i], off[i + 1]): st[cmd[2 * j] // 8][cmd[2 * j] % 8] = cmd[2 * j + 1]
            img = []
            for n, s in enumerate(st):
                if not s.get(0) or 2 not in s or 1 not in s: continue
                c = lambda k, d: tuple(f[s[k]:s[k] + 4]) if k in s else d
                m1, m5 = c(3, (1, 1, 1, 1)), c(5, (1, 1, 1, 1))
                img.append((n, tuple(f[s[1]:s[1] + 6]), c(2, None), tuple(a * b for a, b in zip(m1, m5)), c(6, (0, 0, 0, 0))))
            out.append(img)
        return out

    def dessiner(self, image, ech):
        """renvoie (PIL RGBA rognee, (x, y) des pieds dans l'image) ; ech = pixels par unite Abrak"""
        pieces = []; X = [-1., 1.]; Y = [-1., 1.]
        for n, (a, b, c, d, tx, ty), (u, v, w, h), mu, ad in image:
            w, h = int(w), int(h)
            if w < 1 or h < 1 or mu[3] <= 0: continue
            M = np.array([[a * ech, c * ech, tx * ech], [b * ech, d * ech, ty * ech]])
            coins = M[:, :2] @ np.array([[0, w, 0, w], [0, 0, h, h]]) + M[:, 2:]
            X += list(coins[0]); Y += list(coins[1]); pieces.append((n, M, int(u), int(v), w, h, mu, ad))
        x0, y0 = int(np.floor(min(X))) - 2, int(np.floor(min(Y))) - 2
        W, H = int(np.ceil(max(X))) - x0 + 2, int(np.ceil(max(Y))) - y0 + 2
        S = 3; can = np.zeros((H * S, W * S, 4), np.float32)           # sur-echantillonnage : pas de crenelage
        masques = {}
        for n, M, u, v, w, h, mu, ad in pieces:
            src = self.atlas[0][v:v + h, u:u + w]
            N = M * S; N[0, 2] -= x0 * S; N[1, 2] -= y0 * S
            N[:, 2] += N[:, :2] @ (0.5, 0.5) - 0.5                       # centres de pixels
            C = N[:, :2] @ np.array([[-1, w, -1, w], [-1, -1, h, h]]) + N[:, 2:]      # seulement la zone touchee par la piece
            ax, ay = max(0, int(C[0].min()) - 1), max(0, int(C[1].min()) - 1)
            bx, by = min(W * S, int(C[0].max()) + 3), min(H * S, int(C[1].max()) + 3)
            if bx <= ax or by <= ay: continue
            N[:, 2] -= (ax, ay)
            p = cv2.warpAffine(src, N, (bx - ax, by - ay), flags=cv2.INTER_LINEAR, borderValue=0)
            if p.ndim == 2: p = p[..., None]
            _, parent, genre = self.P['nodes'][n]
            if genre == 1:                                               # masque : decoupe ses enfants, jamais dessine
                m = np.zeros((H * S, W * S, 1), np.float32); m[ay:by, ax:bx] = p[..., 3:4]; masques[n] = m; continue
            if parent in masques: p *= masques[parent][ay:by, ax:bx]
            al = p[..., 3:4].copy()
            p[..., :3] = np.clip(p[..., :3] * mu[:3] + np.array(ad[:3], np.float32) * al, 0, al) * mu[3]
            p[..., 3:4] = al * mu[3]
            zone = can[ay:by, ax:bx]; zone *= 1 - p[..., 3:4]; zone += p
        can = cv2.resize(can, (W, H), interpolation=cv2.INTER_AREA)
        al = can[..., 3:4]; can[..., :3] = np.divide(can[..., :3], al, out=np.zeros_like(can[..., :3]), where=al > 1e-4)
        im = Image.fromarray((np.clip(can, 0, 1) * 255 + .5).astype(np.uint8), 'RGBA')
        bb = im.getbbox() or (0, 0, 1, 1)
        bb = (bb[0] - 1, bb[1] - 1, bb[2] + 1, bb[3] + 1)          # bord transparent : contour lisse
        return im.crop(bb), (-x0 - bb[0], -y0 - bb[1])
