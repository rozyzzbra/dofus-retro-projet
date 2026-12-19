# Lecture et rendu des animations Dofus 3 (format "bone" d'Ankama : atlas + maillages + images clefs).
# Les fichiers sont extraits dans un dossier (atlas.png, mb_graphics.json, mb_<os>.json, <os>_<Anim>.bin)
# par extraire_os.py. Lecture seule de Dofus 3.
import os, json, struct
import numpy as np
import cv2
from PIL import Image


def filtres(d, q, e):
    """drapeau 0x80 : filtres et mode de melange (structure comparee a PyDofus/d3-ts-renderer) ; renvoie la position apres"""
    fl, e['melange'] = d[q], d[q + 1]; q += 4
    if fl & 0x40: e['matrice'] = struct.unpack_from('<20f', d, q); q += 80
    n = d[q]; q += 1
    for _ in range(n):
        v = d[q]; q = (q + 4) & ~3
        if v & ~7: raise ValueError('filtre inconnu %x a %x' % (v, q))
        q += (32 if v & 1 else 0) + (12 if v & 2 else 0) + (24 if v & 4 else 0)
    return (q + 3) & ~3


class Os:
    def __init__(self, dossier, os_id):
        self.d = dossier; self.id = os_id
        g = json.load(open(os.path.join(dossier, 'mb_graphics.json')))
        self.parts = g['m_values']; self.tri = np.array(g['triangles'], dtype=np.int64)
        V = g['vertices']
        self.pos = np.array([(v['pos']['x'], v['pos']['y']) for v in V], dtype=np.float64)
        self.uv = np.array([(v['uv']['x'], v['uv']['y']) for v in V], dtype=np.float64)
        self.atlas = np.asarray(Image.open(os.path.join(dossier, 'atlas.png')).convert('RGBA')).astype(np.float32) / 255
        # Unity : uv avec y vers le haut, l'image PNG a y vers le bas
        self.H, self.W = self.atlas.shape[:2]
        b = json.load(open(os.path.join(dossier, 'mb_%d.json' % os_id)))
        self.bounds = {a['name']: a['bounds'] for a in b['animations']}

    # ------------------------------------------------------------ animation
    def lire(self, nom):
        d = open(os.path.join(self.d, '%d_%s.bin' % (self.id, nom)), 'rb').read()
        nf, nn, nev, _ = struct.unpack_from('<4H', d, 0)
        # evenements : texte suivi ou non d'un octet nul (variable d'un evenement a l'autre selon les fichiers)
        # -> on essaie les combinaisons et on garde celle qui donne une table d'images valide
        import itertools
        for nuls in itertools.product((1, 0), repeat=nev):
            p = 8; ev = []
            try:
                for k in range(nev):
                    fr, L = struct.unpack_from('<HB', d, p); p += 3; ev.append((fr, d[p:p + L].decode('latin-1'))); p += L + nuls[k]
            except struct.error: continue
            p = (p + 3) & ~3
            if p + 4 * nf > len(d): continue
            offs = list(struct.unpack_from('<%dI' % nf, d, p))
            if offs and offs[0] == p + 4 * nf and all(x < y for x, y in zip(offs, offs[1:])) and offs[-1] < len(d): break
        else:
            raise ValueError('table des images introuvable : ' + nom)
        fins = offs[1:] + [len(d)]
        images = []; etat = {}
        for o, f in zip(offs, fins):
            q = o; L = []
            while q + 4 <= f:
                node, fl, x = struct.unpack_from('<HBB', d, q); q += 4
                e = dict(etat.get(node, dict(spr=-1, mult=None, add=None, m=(1, 0, 0, 0, 1, 0))))
                if fl & 0x21: e['spr'], e['sym'], e['z'] = struct.unpack_from('<hhI', d, q); q += 8
                if fl & 0x04: e['mult'] = d[q:q + 4]; q += 4
                if fl & 0x08: e['add'] = d[q:q + 4]; q += 4
                if fl & 0x10: e['m'] = struct.unpack_from('<6f', d, q); q += 24
                if fl & 0x40: e['masque'] = d[q]; q += 4
                if fl & 0x80: q = filtres(d, q, e)
                e['fl'] = fl; e['x'] = x; e['node'] = node; etat[node] = e; L.append(e)
            images.append(L)
        return images, ev

    # ------------------------------------------------------------ rendu
    def rendre(self, image, taille, origine, echelle, ombre=True):
        """image = liste de noeuds ; origine = position (px) du point 0,0 de l'animation ; renvoie PIL RGBA"""
        W, H = taille; can = np.zeros((H, W, 4), np.float32)
        for n in image:
            if n['spr'] < 0 or n.get('cache') and n['spr'] < 0: continue
            if n['spr'] == 0 and not ombre: continue
            a, b, tx, c, dd, ty = n['m']
            mul = np.ones(4, np.float32); ad = np.zeros(4, np.float32)
            if n['mult']: mul = np.frombuffer(n['mult'], np.uint8).astype(np.float32) / 127
            if n['add']: ad = np.frombuffer(n['add'], np.uint8).astype(np.float32) / 255; ad[3] = 0
            part = self.parts[n['spr']]
            couche = np.zeros_like(can); vu = np.zeros((H, W), bool)
            for ch in part['skinChunks']:
                i0, ni = ch['startIndexIndex'], ch['indexCount']
                tris = self.tri[i0:i0 + ni].reshape(-1, 3) + ch['startVertexIndex']
                for t in tris:
                    P = self.pos[t]
                    X = (a * P[:, 0] + b * P[:, 1] + tx) * echelle + origine[0]
                    Y = -(c * P[:, 0] + dd * P[:, 1] + ty) * echelle + origine[1]
                    U = self.uv[t, 0] * self.W; Vv = (1 - self.uv[t, 1]) * self.H
                    self._tri(couche, vu, np.c_[U, Vv], np.c_[X, Y])
            rgb = np.clip(couche[..., :3] * mul[:3] + ad[:3], 0, 1); al = couche[..., 3] * min(mul[3], 1)
            if n.get('melange') == 8:      # lumiere (ajout)
                can[..., :3] += rgb * al[..., None]; can[..., 3] = np.maximum(can[..., 3], al * rgb.max(-1)); continue
            if n.get('melange') == 3:      # produit : assombrit ce qui est dessous
                fond = can[..., 3:4]; rgb = rgb * (1 - fond) + rgb * np.where(fond > 0, can[..., :3] / np.maximum(fond, 1e-4), 1) * fond
            can[..., :3] = rgb * al[..., None] + can[..., :3] * (1 - al[..., None])
            can[..., 3] = al + can[..., 3] * (1 - al)
        return Image.fromarray((np.clip(can, 0, 1) * 255).astype(np.uint8), 'RGBA')

    def _tri(self, couche, vu, src, dst):
        H, W = couche.shape[:2]
        x0, y0 = np.floor(dst.min(0)).astype(int) - 1; x1, y1 = np.ceil(dst.max(0)).astype(int) + 2
        x0, y0 = max(x0, 0), max(y0, 0); x1, y1 = min(x1, W), min(y1, H)
        if x1 <= x0 or y1 <= y0: return
        sx0, sy0 = np.floor(src.min(0)).astype(int) - 2; sx1, sy1 = np.ceil(src.max(0)).astype(int) + 2
        sx0, sy0 = max(sx0, 0), max(sy0, 0); sx1, sy1 = min(sx1, self.W), min(sy1, self.H)
        patch = self.atlas[sy0:sy1, sx0:sx1]
        if patch.size == 0: return
        M = cv2.getAffineTransform((src - (sx0, sy0)).astype(np.float32), (dst - (x0, y0)).astype(np.float32))
        w = cv2.warpAffine(patch, M, (x1 - x0, y1 - y0), flags=cv2.INTER_LINEAR, borderMode=cv2.BORDER_CONSTANT)
        mask = np.zeros((y1 - y0, x1 - x0), np.uint8)
        # triangle legerement agrandi pour ne pas laisser de joints
        g = dst.mean(0); d2 = g + (dst - g) * 1.0 + np.sign(dst - g) * 0.5
        cv2.fillConvexPoly(mask, np.round((d2 - (x0, y0)) * 16).astype(np.int32), 1, lineType=cv2.LINE_8, shift=4)
        m = mask.astype(bool) & ~vu[y0:y1, x0:x1]
        couche[y0:y1, x0:x1][m] = w[m]; vu[y0:y1, x0:x1] |= m
