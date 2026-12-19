# Moteur d'animation "decoupe" facon Retro : chaque morceau (jambes, buste, tete, bras)
# est une image separee qui tourne autour d'un pivot. Sert a l'apercu GIF et au SWF.
import math
import numpy as np
from PIL import Image, ImageDraw, ImageFilter

def mat(a=1, b=0, c=0, d=1, tx=0, ty=0):
    return np.array([[a, c, tx], [b, d, ty], [0, 0, 1]], float)
def rot(deg, px, py):
    r = math.radians(deg); co, si = math.cos(r), math.sin(r)
    return mat(1, 0, 0, 1, px, py) @ mat(co, si, -si, co) @ mat(1, 0, 0, 1, -px, -py)
def trans(dx, dy): return mat(1, 0, 0, 1, dx, dy)
def scale(sx, sy, px, py): return mat(1, 0, 0, 1, px, py) @ mat(sx, 0, 0, sy) @ mat(1, 0, 0, 1, -px, -py)

def decouper(img, parts):
    """parts: liste de dict {nom, poly (ou None = le reste), pivot, parent}. Retourne {nom: image RGBA plein cadre}."""
    a = np.asarray(img).copy(); H, W = a.shape[:2]; pris = np.zeros((H, W), bool); out = {}
    for p in parts:
        if p.get('poly') is None: continue
        m = Image.new('L', (W, H), 0); ImageDraw.Draw(m).polygon(p['poly'], fill=255)
        m = np.asarray(m) > 0
        m &= ~pris; pris |= m
        b = a.copy(); b[..., 3] = np.where(m, b[..., 3], 0); out[p['nom']] = Image.fromarray(b)
    for p in parts:
        if p.get('poly') is None:
            b = a.copy(); b[..., 3] = np.where(pris, 0, b[..., 3]); out[p['nom']] = Image.fromarray(b)
    return out

def matrices(parts, pose):
    """pose: {nom: M locale} + 'racine'. Chaque morceau = racine @ parent... @ locale."""
    par = {p['nom']: p for p in parts}; res = {}
    def m(n):
        if n in res: return res[n]
        p = par[n]; loc = pose.get(n, mat())
        base = m(p['parent']) if p.get('parent') else pose.get('racine', mat())
        res[n] = base @ loc; return res[n]
    for p in parts: m(p['nom'])
    return res

def rendre(morceaux, parts, pose, taille, ech, origine, teinte=None, alpha=1.0):
    """Compose une image : ech = echelle de sortie, origine = point (pieds) place en (taille[0]/2, taille[1]-marge)."""
    W, H = taille; ms = matrices(parts, pose); out = Image.new('RGBA', (W, H), (0, 0, 0, 0))
    place = mat(1, 0, 0, 1, W / 2, H - 12) @ mat(ech, 0, 0, ech) @ mat(1, 0, 0, 1, -origine[0], -origine[1])
    for p in sorted(parts, key=lambda p: p['z']):
        M = place @ ms[p['nom']]; inv = np.linalg.inv(M)
        im = morceaux[p['nom']].transform((W, H), Image.AFFINE, tuple(inv[:2].reshape(-1)), resample=Image.BICUBIC)
        out.alpha_composite(im)
    if teinte:
        r = Image.new('RGBA', (W, H), teinte[:3] + (0,)); r.putalpha(out.getchannel('A').point(lambda v: int(v * teinte[3])))
        out = Image.alpha_composite(out, r)
    if alpha < 1: out.putalpha(out.getchannel('A').point(lambda v: int(v * alpha)))
    return out
