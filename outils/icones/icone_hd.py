# Icones d'objets HD pour Dofus Retro : transforme une image en icone VECTORIELLE (aplats + courbes), comme les
# icones officielles. Nette a toutes les tailles, au lieu d'un bitmap 54 x 54 agrandi.
#
#   python -I icone_hd.py --essai                 liste les icones creees en bitmap et leur image d'origine ; planche avant/apres ; n'installe rien
#   python -I icone_hd.py                         sauvegarde, convertit et installe (creations\*\sortie, overlay-local, dist)
#   python -I icone_hd.py image.png icone.swf     une seule image -> une icone
#   options : --couleurs 32   (nombre max d'aplats)      --types 16,17   (seulement ces types d'objet)
# Dans un generateur de contenu :
#   sys.path.insert(0, 'C:/DofusLocal/outils/icones'); from icone_hd import icone_swf ; icone_swf(png, sortie)
import os, sys, struct, zlib, glob, shutil, time, subprocess, tempfile
import numpy as np, cv2
from PIL import Image
from scipy import ndimage as nd
from skimage import measure

RACINE = 'C:/DofusLocal'
ITEMS = 'resources/app/retroclient/clips/items/'
OVERLAY = 'C:/RetroClient/overlay-local/' + ITEMS
DIST = 'C:/RetroClient/dist/windows/' + ITEMS
SOURCES = [RACINE + '/creations/*/donnees/icones/*.png', RACINE + '/creations/*/*/donnees/icones/*.png', RACINE + '/creations/*/*/*/donnees/icones/*.png']
SORTIES = [RACINE + '/creations/*/sortie/clips/items/', RACINE + '/creations/*/*/sortie/clips/items/', RACINE + '/creations/*/*/*/sortie/clips/items/']
SCENE, DESSIN = 54, 50          # cadre et taille du dessin, en pixels du jeu (identiques aux anciennes icones)
FIN = 10                        # precision : la forme est ecrite 10x plus grande puis reduite par une matrice
COTE = 600                      # taille de travail (pixels)
COULEURS = 32
TRAIT = 1.3                     # epaisseur du contour sombre exterieur, en pixels de l'image d'origine (0 = sans)
LISSAGE = 1.1                   # force du lissage des contours, en pixels de l'image d'origine


# ------------------------------------------------------------------ ecriture SWF
class Bits:
    def __init__(self): self.t = []
    def u(self, v, n):
        if n: self.t.append(format(v, '0%db' % n))
    def s(self, v, n): self.u(v & ((1 << n) - 1), n)
    def bytes(self):
        t = ''.join(self.t); t += '0' * (-len(t) % 8); return int(t, 2).to_bytes(len(t) // 8, 'big') if t else b''

def nbs(*v): return max((x if x >= 0 else ~x).bit_length() + 1 for x in v)
def rect(x0, x1, y0, y1):
    b = Bits(); n = nbs(x0, x1, y0, y1); b.u(n, 5)
    for v in (x0, x1, y0, y1): b.s(v, n)
    return b.bytes()
def tag(code, d):
    return (struct.pack('<HI', code << 6 | 63, len(d)) if len(d) >= 63 else struct.pack('<H', code << 6 | len(d))) + d

def forme(sid, couches):
    """DefineShape3 : une couche = (rvb, [contours]) ; contour = (depart, [(controle ou None, fin)]). Un style par couche,
    chaque couche dans son propre jeu de styles (NewStyles) pour que les couches se recouvrent dans l'ordre."""
    pts = np.array([p for _, cs in couches for d, segs in cs for p in [d] + [q for s in segs for q in s if q is not None]])
    x0, y0 = pts.min(0); x1, y1 = pts.max(0)
    out = struct.pack('<H', sid) + rect(int(x0), int(x1), int(y0), int(y1))
    style = lambda c: bytes([1, 0, c[0], c[1], c[2], 255, 0])
    out += style(couches[0][0]); b = Bits(); b.u(1, 4); b.u(0, 4)
    for k, (c, cs) in enumerate(couches):
        for j, (dep, segs) in enumerate(cs):
            neuf = k > 0 and j == 0
            b.u(0, 1); b.u(int(neuf), 1); b.u(0, 1); b.u(int(j == 0), 1); b.u(0, 1); b.u(1, 1)
            n = nbs(*dep); b.u(n, 5); b.s(dep[0], n); b.s(dep[1], n)
            if j == 0: b.u(0 if neuf else 1, 0 if neuf else 1)
            if neuf:                                   # FillStyle1 se lit avec l'ancien nombre de bits (1), puis nouveaux styles
                b.u(1, 1); tete = b.bytes(); out += tete + style(c); b = Bits(); b.u(1, 4); b.u(0, 4)
            p = dep
            for q, r in segs:
                if q is None:
                    dx, dy = r[0] - p[0], r[1] - p[1]
                    if dx or dy:
                        n = max(2, nbs(dx, dy)); b.u(3, 2); b.u(n - 2, 4); b.u(1, 1); b.s(dx, n); b.s(dy, n)
                else:
                    d = (q[0] - p[0], q[1] - p[1], r[0] - q[0], r[1] - q[1]); n = max(2, nbs(*d)); b.u(2, 2); b.u(n - 2, 4)
                    for v in d: b.s(v, n)
                p = r
    b.u(0, 6); return tag(32, out + b.bytes())

def ecrire_swf(couches, sortie):
    m = Bits(); e = round(65536 / FIN); n = nbs(e); m.u(1, 1); m.u(n, 5); m.s(e, n); m.s(e, n); m.u(0, 1); m.u(0, 5)
    clip = struct.pack('<HH', 2, 1) + tag(26, struct.pack('<BHH', 6, 1, 1) + m.bytes()) + tag(1, b'') + tag(0, b'')
    body = rect(0, SCENE * 20, 0, SCENE * 20) + struct.pack('<HH', 24 << 8, 1) + forme(1, couches) + tag(39, clip)
    body += tag(26, struct.pack('<BHH', 6, 1, 2) + b'\0') + tag(1, b'') + tag(0, b'')
    if os.path.dirname(sortie): os.makedirs(os.path.dirname(sortie), exist_ok=True)
    open(sortie, 'wb').write(b'CWS\x07' + struct.pack('<I', 8 + len(body)) + zlib.compress(body, 9))


# ------------------------------------------------------------------ image -> aplats
def preparer(png):
    """agrandit (couleurs premultipliees) puis durcit les bords : chaque pixel prend la couleur de la zone plate voisine"""
    im = Image.open(png).convert('RGBA'); a = np.asarray(im).astype(np.float32) / 255
    ys, xs = np.nonzero(a[..., 3] > .5)                # sans les halos et ombres portees transparents
    if not len(xs): raise ValueError('image vide : %s' % png)
    a = np.pad(a[ys.min():ys.max() + 1, xs.min():xs.max() + 1], ((2, 2), (2, 2), (0, 0)))
    f = COTE / max(a.shape[0] - 4, a.shape[1] - 4)     # f = pixels de travail par pixel source
    pm = a.copy(); pm[..., :3] *= a[..., 3:]
    t = (max(1, round(a.shape[1] * f)), max(1, round(a.shape[0] * f)))
    g = np.clip(cv2.resize(pm, t, interpolation=cv2.INTER_CUBIC if f > 1 else cv2.INTER_AREA), 0, 1)
    plein = g[..., 3] > .5
    tr, _ = nd.label(~plein); n = np.bincount(tr.ravel()); plein |= (tr > 0) & (n[tr] <= 8 * f * f)      # micro-trous : bouches
    rgb = np.clip(g[..., :3] / np.maximum(g[..., 3:], .05), 0, 1).astype(np.float32)
    ind = nd.distance_transform_edt(g[..., 3] < .85, return_distances=False, return_indices=True)   # bord : couleur de l'interieur
    rgb = rgb[ind[0], ind[1]]
    lab = cv2.cvtColor(rgb, cv2.COLOR_RGB2LAB)
    r = max(1, round(min(f, 6) * .4)); disque = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * r + 1,) * 2) > 0
    dy, dx = np.nonzero(disque); dy -= r; dx -= r
    for _ in range(3):
        s = cv2.GaussianBlur(lab, (0, 0), max(.6, f * .12))
        G = np.sqrt((cv2.Sobel(s, cv2.CV_32F, 1, 0) ** 2 + cv2.Sobel(s, cv2.CV_32F, 0, 1) ** 2).sum(2))
        G[~plein] = 1e6; H, W = G.shape; mieux = G.copy(); Y, X = np.mgrid[:H, :W]; by, bx = Y.copy(), X.copy()
        for j, i in zip(dy, dx):
            yy, xx = np.clip(Y + j, 0, H - 1), np.clip(X + i, 0, W - 1); g2 = G[yy, xx] + .02 * (i * i + j * j) ** .5
            q = g2 < mieux; mieux[q] = g2[q]; by[q] = yy[q]; bx[q] = xx[q]
        lab = lab[by, bx]
    return lab, plein, f

def aplats(lab, plein, f, couleurs):
    """reduit a quelques couleurs puis fond les miettes dans la zone voisine la plus proche en couleur"""
    lab = cv2.bilateralFilter(lab, -1, 7, f * .8)        # efface le grain de compression, garde les bords
    v = lab[plein]; cv2.setRNGSeed(7); rng = np.random.default_rng(7)
    ech = v[rng.choice(len(v), min(len(v), 30000), replace=False)]
    k = min(couleurs, len(np.unique(ech.round(), axis=0)))
    if k > 1:
        _, _, cen = cv2.kmeans(ech, k, None, (3, 40, .3), 2, cv2.KMEANS_PP_CENTERS)
    else: cen = ech[:1]
    garde = []                                          # couleurs presque identiques : une seule
    for c in cen:
        if all(np.linalg.norm(c - d) > 3.0 for d in garde): garde.append(c)
    cen = np.array(garde, np.float32)
    lib = np.full(plein.shape, -1, np.int32); lib[plein] = np.concatenate([((p[:, None] - cen[None]) ** 2).sum(2).argmin(1) for p in np.array_split(v, 40)])
    mini = 1.6 * f * f                                  # miette = moins de 1,6 pixel source
    for _ in range(6):
        comp = measure.label(lib, connectivity=1, background=-1); tailles = np.bincount(comp.ravel()); tailles[0] = 1 << 30
        petites = np.nonzero(tailles < mini)[0]
        if not len(petites): break
        boites = nd.find_objects(comp)
        for c in petites[np.argsort(tailles[petites])]:
            b = boites[c - 1]; b = tuple(slice(max(0, s.start - 1), s.stop + 1) for s in b)
            m = comp[b] == c; bord = cv2.dilate(m.astype(np.uint8), np.ones((3, 3), np.uint8)).astype(bool) & ~m
            vo = lib[b][bord]; vo = vo[vo >= 0]
            if not len(vo): lib[b][m] = -1; continue     # poussiere isolee
            u, n = np.unique(vo, return_counts=True); d = np.linalg.norm(cen[u] - cen[lib[b][m][0]], axis=1)
            lib[b][m] = u[(d - 12 * n / n.sum()).argmin()]
    return lib, cen


# ------------------------------------------------------------------ aplats -> courbes
def courbes(p, tol):
    """suite de points -> courbes quadratiques (moindres carres, coupe a l'endroit de la plus grosse erreur)"""
    out = []; pile = [(0, len(p) - 1)]
    while pile:
        i, j = pile.pop(); A, B = p[i], p[j]; q = p[i:j + 1]
        if j - i < 2: out.append((None, B)); continue
        d = np.r_[0, np.cumsum(np.hypot(*np.diff(q, axis=0).T))]; t = d / max(d[-1], 1e-9)
        corde = B - A; L = np.hypot(*corde)
        e = np.abs(corde[0] * (q[:, 1] - A[1]) - corde[1] * (q[:, 0] - A[0])) / L if L > 1e-6 else np.hypot(*(q - A).T)
        if e.max() <= tol * .6 and L > 1e-6: out.append((None, B)); continue
        w = 2 * t * (1 - t); reste = q - np.outer((1 - t) ** 2, A) - np.outer(t ** 2, B)
        C = (w[:, None] * reste).sum(0) / max((w * w).sum(), 1e-9); e = np.hypot(*(reste - np.outer(w, C)).T)
        if e.max() <= tol: out.append((C, B)); continue
        m = i + int(np.clip(e.argmax(), 1, j - i - 1)); pile += [(m, j), (i, m)]
    return out

def lisser(q, f):
    """enleve les marches d'escalier d'un contour ferme (lissage le long de la courbe, sans retrecir) en gardant les vrais angles"""
    d = np.r_[0, np.cumsum(np.hypot(*np.diff(q, axis=0).T))]
    n = max(12, int(d[-1] / (f * .2))); t = np.linspace(0, d[-1], n, endpoint=False)
    p = np.c_[np.interp(t, d, q[:, 0]), np.interp(t, d, q[:, 1])]; pas = d[-1] / n / f          # pas en pixels source
    g = lambda v, s: nd.gaussian_filter1d(v, s / pas, axis=0, mode='wrap')
    e = LISSAGE * min(1, d[-1] / f / 14); u = g(p, e); u = u + (u - g(u, e))                      # petit contour : moins de lissage
    doux = g(p, .5); w = max(1, round(2.2 / pas)); a = doux - np.roll(doux, w, 0); b = np.roll(doux, -w, 0) - doux
    cs = (a * b).sum(1) / np.maximum(np.hypot(*a.T) * np.hypot(*b.T), 1e-9); ang = np.degrees(np.arccos(np.clip(cs, -1, 1)))
    pic = ang * (ang >= nd.maximum_filter1d(ang, 2 * w + 1, mode='wrap') - 1e-9)                  # seulement le sommet de l'angle
    k = np.clip((pic - 50) / 25, 0, 1); k = nd.maximum_filter1d(k, 3, mode='wrap'); k = np.clip(g(k, .45) * 1.5, 0, 1)[:, None]
    p = k * doux + (1 - k) * u
    i = int(ang.argmax()); p = np.roll(p, -i, 0); return np.vstack([p, p[:1]])                    # depart sur l'angle le plus vif

def vectoriser(png, couleurs=COULEURS):
    lab, plein, f = preparer(png); lib, cen = aplats(lab, plein, f, couleurs)
    morceaux, _ = nd.label(lib >= 0); t = np.bincount(morceaux.ravel()); t[0] = 0
    lib[t[morceaux] < t.max() * .012] = -1               # eclats brillants detaches de l'objet
    H, W = lib.shape; visible = lib >= 0; ys, xs = np.nonzero(visible)
    ech = DESSIN / max(np.ptp(xs) + 1, np.ptp(ys) + 1) * 20 * FIN; cx, cy = (xs.min() + xs.max()) / 2, (ys.min() + ys.max()) / 2; M = SCENE * 10 * FIN
    place = lambda q: (int(round((q[0] - cx) * ech + M)), int(round((q[1] - cy) * ech + M)))
    comp = measure.label(lib, connectivity=1, background=-1); zones = []
    lisse = min(f, 6) * .30; marge = max(1, round(min(f, 6) * .3)); tol = min(f, 6) * .10
    noyau = cv2.getStructuringElement(cv2.MORPH_ELLIPSE, (2 * marge + 1,) * 2)
    # silhouette lissee d'un seul trait : sert de limite aux zones et porte le contour sombre
    bord = 4 * marge + 6; sil = np.zeros((H + 2 * bord, W + 2 * bord), np.uint8); c = cv2.GaussianBlur(np.pad(visible, bord).astype(np.float32), (0, 0), lisse)
    polys = [np.round(lisser(q[:, ::-1], f) * 16).astype(np.int32) for q in measure.find_contours(c, .5) if len(q) >= 8]
    cv2.fillPoly(sil, polys, 1, cv2.LINE_8, 4); dist = nd.distance_transform_edt(sil)
    def contour(m, coul, oy, ox, gonfle=True):
        d = bord; m = np.pad(m, d).astype(np.uint8)
        if gonfle:                                       # les zones se chevauchent un peu (pas de fente) mais restent sous le contour
            m = cv2.dilate(m, noyau)
            if TRAIT: m &= dist[oy:oy + m.shape[0], ox:ox + m.shape[1]] > TRAIT * f * .35
        c = cv2.GaussianBlur(m.astype(np.float32), (0, 0), lisse); L = []
        for q in measure.find_contours(c, .5):
            q = q[:, ::-1] + (ox - d, oy - d)
            if len(q) < 8: continue
            # (find_contours tourne toujours dans le meme sens autour du plein : exterieur horaire, trous inverses)
            q = lisser(q, f); segs = courbes(q, tol); dep = place(q[0])
            L.append((dep, [(None if a is None else place(a), place(b)) for a, b in segs]))
        return (coul, L) if L else None
    for r in measure.regionprops(comp):
        y, x = r.bbox[:2]; pleine = nd.binary_fill_holes(r.image)
        trou_vrai = pleine & ~visible[r.bbox[0]:r.bbox[2], r.bbox[1]:r.bbox[3]]   # vrais trous (anneau) : on les laisse ouverts
        c = cen[lib[r.coords[0][0], r.coords[0][1]]].reshape(1, 1, 3)
        rvb = tuple(int(v) for v in (np.clip(cv2.cvtColor(c, cv2.COLOR_LAB2RGB)[0, 0], 0, 1) * 255).round())
        zones.append((-int(pleine.sum()), contour(pleine & ~trou_vrai, rvb, y, x)))
    zones.sort(key=lambda z: z[0])
    zones = [z for _, z in zones if z]
    if TRAIT:
        anneau = (sil > 0) & (dist <= TRAIT * f); rim = lab[(anneau[bord:-bord, bord:-bord]) & plein]
        c = np.median(rim, 0); c = np.array([[[min(c[0] * .38, 24), c[1] * .5, c[2] * .5]]], np.float32)   # teinte du bord, tres assombrie
        rvb = tuple(int(v) for v in (np.clip(cv2.cvtColor(c, cv2.COLOR_LAB2RGB)[0, 0], 0, 1) * 255).round())
        zones.append(contour(anneau[bord:-bord, bord:-bord], rvb, 0, 0, False))
    return [z for z in zones if z]

def icone_swf(png, sortie, couleurs=COULEURS):
    """image (fond transparent) -> icone vectorielle 54 x 54. Retourne le nombre de formes."""
    c = vectoriser(png, couleurs); ecrire_swf(c, sortie); return len(c)


# ------------------------------------------------------------------ retrouver l'image d'origine des icones bitmap
def lire_bitmap(swf):
    """pixels (BGRA premultiplie) si l'icone n'est faite QUE d'un bitmap, sinon None"""
    d = open(swf, 'rb').read(); b = zlib.decompress(d[8:]) if d[:1] == b'C' else d[8:]
    o = (5 + 4 * (b[0] >> 3) + 7) // 8 + 4; bm = []; formes = 0
    while o < len(b):
        h = struct.unpack_from('<H', b, o)[0]; o += 2; l = h & 63; t = h >> 6
        if l == 63: l = struct.unpack_from('<I', b, o)[0]; o += 4
        x = b[o:o + l]; o += l; formes += t in (2, 22, 32, 83)
        if t in (6, 20, 21, 35, 90): return None
        if t == 36: bm.append(x)
        if t == 0: break
    if len(bm) != 1 or formes != 1 or bm[0][2] != 5: return None
    w, h = struct.unpack_from('<HH', bm[0], 3)
    return np.frombuffer(zlib.decompress(bm[0][7:]), np.uint8).reshape(h, w, 4).astype(np.float32)

def ancien(png):
    """refait l'ancienne icone 54 x 54 d'une image, pour la comparer"""
    im = Image.open(png).convert('RGBA'); im = im.crop(im.getbbox()); k = 50 / max(im.size)
    im = im.resize((max(1, round(im.width * k)), max(1, round(im.height * k))), Image.LANCZOS)
    fond = Image.new('RGBA', (54, 54)); fond.alpha_composite(im, ((54 - im.width) // 2, (54 - im.height) // 2))
    a = np.asarray(fond).astype(np.float32); return np.dstack([a[..., 3], a[..., :3] * a[..., 3:] / 255])

def chercher(types=None):
    """-> [(chemin relatif type/n.swf, image d'origine ou None)] pour les icones bitmap ajoutees (overlay-local)"""
    src = {}
    for g in SOURCES:
        for p in glob.glob(g):
            if not p.endswith('_Texture2D.png'): src[p] = ancien(p)
    L = []
    for p in sorted(glob.glob(OVERLAY + '*/*.swf')):
        rel = os.path.relpath(p, OVERLAY).replace('\\', '/')
        if types and rel.split('/')[0] not in types: continue
        b = lire_bitmap(p)
        if b is None: continue
        ec = {s: float(np.abs(a - b).mean()) for s, a in src.items()} if b.shape == (54, 54, 4) else {}
        m = min(ec, key=ec.get) if ec else None
        L.append((rel, m if m and ec[m] < 1.5 else None))
    return L

def rendre(paires, zoom):
    """{nom: swf} -> {nom: image} via ffdec"""
    with tempfile.TemporaryDirectory() as t:
        os.makedirs(t + '/in'); out = {}
        for n, p in paires.items(): shutil.copy(p, t + '/in/%s.swf' % n)
        r = subprocess.run([RACINE + '/outils/jdk/bin/java.exe', '-jar', RACINE + '/outils/ffdec/ffdec.jar', '-cli', '-zoom', str(zoom),
                            '-format', 'frame:png', '-export', 'frame', t + '/out', t + '/in'], capture_output=True, text=True)
        for n in paires:
            g = glob.glob(t + '/out/%s.swf/*.png' % n) or glob.glob(t + '/out/%s/*.png' % n) or (glob.glob(t + '/out/*.png') if len(paires) == 1 else [])
            if not g: raise RuntimeError('rendu ffdec absent pour %s : %s' % (n, (r.stdout + r.stderr)[-400:]))
            out[n] = Image.open(g[0]).convert('RGBA').copy()
        return out

def planche(paires, sortie, zoom=3):
    """paires = [(nom, avant.swf, apres.swf)] -> PNG avant | apres"""
    av = rendre({'i%d' % i: a for i, (_, a, _) in enumerate(paires)}, zoom); ap = rendre({'i%d' % i: b for i, (_, _, b) in enumerate(paires)}, zoom)
    c = SCENE * zoom; n = 4; im = Image.new('RGB', (n * (2 * c + 16), -(-len(paires) // n) * (c + 8)), (214, 203, 170))
    for i in range(len(paires)):
        x, y = i % n * (2 * c + 16), i // n * (c + 8)
        for j, d in enumerate((av, ap)):
            q = d['i%d' % i]; im.paste(q, (x + j * c, y + 4), q)
    im.save(sortie)


def main():
    a = sys.argv[1:]; essai = '--essai' in a
    def opt(n):
        if n not in a: return None
        i = a.index(n); v = a[i + 1]; del a[i:i + 2]; return v
    k = int(opt('--couleurs') or COULEURS); types = opt('--types'); libres = [x for x in a if not x.startswith('--')]
    if libres:
        if len(libres) != 2: sys.exit('usage : icone_hd.py image.png icone.swf')
        print('%d formes, %d octets' % (icone_swf(libres[0], libres[1], k), os.path.getsize(libres[1]))); return
    L = chercher(types.split(',') if types else None); ici = os.path.dirname(os.path.abspath(__file__))
    for rel, s in L:
        if not s: print('SANS IMAGE D\'ORIGINE (laissee telle quelle) :', rel)
    L = [x for x in L if x[1]]
    if not L: print('rien a convertir : aucune icone bitmap avec image d\'origine'); return
    with tempfile.TemporaryDirectory() as t:
        tot = 0
        for rel, s in L:
            n = icone_swf(s, t + '/' + rel, k); o = os.path.getsize(t + '/' + rel); tot += o
            print('%-12s <- %-60s %4d formes %6d octets' % (rel, os.path.relpath(s, RACINE + '/creations'), n, o))
        p = ici + '/avant-apres.png'; planche([(rel, OVERLAY + rel, t + '/' + rel) for rel, _ in L], p)
        print('%d icones, %d Ko ; planche : %s' % (len(L), tot // 1024, p))
        if essai: print('ESSAI : rien installe'); return
        sauv = RACINE + '/sauvegardes/icones-avant-hd/' + time.strftime('%Y%m%d-%H%M%S') + '/'; nb = 0
        dossiers = [d.replace('\\', '/') for g in SORTIES for d in glob.glob(g)] + [OVERLAY, DIST]
        for rel, _ in L:
            vieux = open(OVERLAY + rel, 'rb').read()
            for d in dossiers:                          # ne remplace que la copie identique de la meme icone
                if os.path.exists(d + rel) and open(d + rel, 'rb').read() == vieux:
                    b = sauv + d.replace(':', '') + rel; os.makedirs(os.path.dirname(b), exist_ok=True); shutil.copy2(d + rel, b)
            for d in dossiers:
                if os.path.exists(sauv + d.replace(':', '') + rel): shutil.copy(t + '/' + rel, d + rel); nb += 1
        print('INSTALLE : %d fichiers ; sauvegarde : %s ; relancer le client (pas le serveur)' % (nb, sauv))

if __name__ == '__main__': main()
