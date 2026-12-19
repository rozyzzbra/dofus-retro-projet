# Fabrique les sprites SWF des 4 monstres punk : python fabrique.py [nom...]
# Images a 60 i/s (vitesse du client Retro). R = de 3/4 vers la droite ; L = R en miroir.
import os, sys, math, importlib
import numpy as np
from PIL import Image
ICI = os.path.dirname(os.path.abspath(__file__)); PUNK = os.path.dirname(ICI)
sys.path.insert(0, ICI); sys.path.insert(0, os.path.join(PUNK, 'rig'))
from swfgen import Swf, act_sound, act_gac, ACT_STOP

RES = 2.0  # pixels d'image par pixel du jeu (net quand on zoome)

MONSTRES = {
    'riveteur': dict(gfx=9150, src='video/detoure', hauteur=88, miroir=False,
                     static=list(range(1, 25)) + list(range(23, 1, -1)), static_hold=5,
                     walk=list(range(62, 74)), walk_hold=4,
                     anim0=[91, 93, 94, 95, 97, 99, 101, 102, 103, 104, 105, 106, 107, 108, 109, 110, 111, 112, 113, 114, 94, 93, 92],
                     anim0_hold=3, anim0_end=103),
    'bidouilleur': dict(gfx=9151, src='video-bidouilleur/detoure', hauteur=88, miroir=False,
                        static=list(range(1, 25)) + list(range(23, 1, -1)), static_hold=5,
                        walk=list(range(42, 58)), walk_hold=3,
                        anim0=[93, 94, 95, 96, 97, 98, 99, 100, 101, 102, 103, 104, 105, 106, 107, 108],
                        anim0_hold=3, anim0_end=100),
    'rouillard': dict(gfx=9152, src='video-rouillard/detoure', hauteur=125, miroir=True,
                      static=list(range(1, 25)) + list(range(23, 1, -1)), static_hold=5,
                      walk=list(range(64, 79)), walk_hold=4,
                      anim0=[86, 88, 90, 93, 96, 98, 99, 100, 101, 102, 103, 104, 105, 106, 107, 108, 109, 110, 111, 112, 113, 114],
                      anim0_hold=3, anim0_end=100),
    'mousse': dict(gfx=9152 + 1, rig='mousse', hauteur=62),
    'eskoglyphe': dict(gfx=9154, rig='eskoglyphe', hauteur=78),
    'merkator': dict(gfx=9155, rig='merkator', hauteur=60),
    'cyclophandre': dict(gfx=9156, rig='cyclophandre', hauteur=46),
    'eskoglyphe3': dict(gfx=9157, rig='eskoglyphe3', hauteur=43),
    'harpo': dict(gfx=9158, rig='harpo', hauteur=45),
    'krabouilleur': dict(gfx=9159, rig='krabouilleur', hauteur=39),
    'pikoleur': dict(gfx=9160, rig='pikoleur', hauteur=36),
}


def lire_pieds(d):
    P = {}
    for l in open(os.path.join(d, 'pieds.txt')):
        v = l.split(); P[int(v[0][1:4])] = tuple(int(x) for x in v[1:])
    return P


class Video:
    def __init__(self, cfg, swf):
        self.c = cfg; self.swf = swf; self.d = os.path.join(PUNK, cfg['src']); self.P = lire_pieds(self.d)
        h = np.median([self.P[k][5] - self.P[k][3] for k in cfg['static']])
        self.f = cfg['hauteur'] * RES / h; self.cache = {}

    def origine(self, ks):
        return (float(np.median([self.P[k][0] for k in ks])), float(np.median([self.P[k][1] for k in ks])))

    def forme(self, k, o):
        cle = (k, o)
        if cle in self.cache: return self.cache[cle]
        im = Image.open(os.path.join(self.d, 'f%03d.png' % k)).convert('RGBA')
        x0, y0, x1, y1 = im.getbbox(); x0, y0 = max(0, x0 - 2), max(0, y0 - 2); x1, y1 = min(im.width, x1 + 2), min(im.height, y1 + 2)
        c = im.crop((x0, y0, x1, y1)); w, h = max(1, round(c.width * self.f)), max(1, round(c.height * self.f))
        c = c.resize((w, h), Image.LANCZOS); ox, oy = (o[0] - x0) * self.f, (o[1] - y0) * self.f
        if self.c['miroir']:
            c = c.transpose(Image.FLIP_LEFT_RIGHT); ox = w - ox
        sid = self.swf.bitmap_shape(c, ox, oy, 1 / RES); self.cache[cle] = sid; return sid

    def suite(self, ks, hold):
        o = self.origine(ks); out = []
        for k in ks: out += [(self.forme(k, o), None, None)] * hold
        return out

    def anims(self):
        c = self.c; A = {}
        A['static'] = (self.suite(c['static'], c['static_hold']), {})
        A['walk'] = (self.suite(c['walk'], c['walk_hold']), {})
        A['run'] = (self.suite(c['walk'], max(2, c['walk_hold'] - 1)), {})
        fr = self.suite(c['anim0'], c['anim0_hold'])
        fin = c['anim0'].index(c['anim0_end']) * c['anim0_hold']
        A['anim0'] = (fr, {fin: act_gac('applyEnd'), len(fr) - 1: act_gac('applyAnim', 'Static')})
        base = self.forme(c['static'][0], self.origine(c['static']))
        A.update(generees(base))
        return A


def rot(deg, sx=1.0, sy=1.0, tx=0.0, ty=0.0):
    r = math.radians(deg); co, si = math.cos(r), math.sin(r)
    return (co * sx, si * sx, -si * sy, co * sy, tx, ty)


def generees(base):
    """touche / bonus / mort fabriques par transformations de l'image de repos"""
    A = {}
    n = 24; fr = []
    for i in range(n):
        a = (1 - i / (n - 1)) ** 1.5; sh = math.sin(i * 1.9) * 2 * a
        fr.append((base, rot(-7 * a, tx=-6 * a + sh), ((1, 1 - .55 * a, 1 - .55 * a, 1), (90 * a, 0, 0, 0))))
    A['hit'] = (fr, {0: act_sound('hit_defaut'), n - 1: act_gac('applyAnim', 'Static')})
    n = 36; fr = []
    for i in range(n):
        t = i / (n - 1); s = math.sin(math.pi * t); q = math.sin(2 * math.pi * t)
        fr.append((base, rot(0, 1 + .05 * q, 1 - .05 * q, 0, -18 * s), ((1, 1, 1, 1), (60 * s, 45 * s, 0, 0))))
    A['bonus'] = (fr, {n - 1: act_gac('applyAnim', 'Static')})
    n = 54; fr = []
    for i in range(n):
        t = i / (n - 1); u = min(1, max(0, (t - .1) / .5)); e = u * u * (3 - 2 * u)
        al = 1 if t < .65 else max(0, 1 - (t - .65) / .35); g = 1 - .25 * e
        fr.append((base, rot(-82 * e, tx=-10 * e, ty=2 * e), ((g, g, g, al), (0, 0, 0, 0))))
    A['die'] = (fr, {0: act_sound('death'), n - 1: ACT_STOP})
    return A


class Rig:
    def __init__(self, cfg, swf):
        from moteur import decouper, rendre
        self.rendre = rendre; self.R = importlib.import_module(cfg['rig']); self.swf = swf
        self.img = Image.open(os.path.join(PUNK, self.R.FICHIER)).convert('RGBA')
        self.mor = decouper(self.img, self.R.PARTS); self.ech = cfg['hauteur'] * RES / self.img.height

    def image(self, anim, t, n):
        P, te, al, _ = self.R.pose(anim, t, n)
        W, H = int(self.img.width * self.ech * 2.2), int(self.img.height * self.ech * 1.5)
        im = self.rendre(self.mor, self.R.PARTS, P, (W, H), self.ech, self.R.PIEDS, te, al)
        bb = im.getbbox()
        if bb is None: im = Image.new('RGBA', (2, 2)); bb = (0, 0, 2, 2)
        c = im.crop(bb); return self.swf.bitmap_shape(c, W / 2 - bb[0], H - 12 - bb[1], 1 / RES)

    def anims(self):
        A = {}; HOLD = {'static': 4, 'walk': 4, 'run': 3, 'anim0': 4, 'hit': 3, 'bonus': 3, 'die': 3}
        for anim, n in self.R.ANIMS:
            h = HOLD.get(anim, 4); fr = []
            for t in range(n): fr += [(self.image(anim, t, n), None, None)] * h
            act = {}
            if anim.startswith('anim'):
                act = {self.R.FIN_ACTION.get(anim, n // 2) * h: act_gac('applyEnd'), len(fr) - 1: act_gac('applyAnim', 'Static')}
            elif anim == 'hit': act = {0: act_sound('hit_defaut'), len(fr) - 1: act_gac('applyAnim', 'Static')}
            elif anim == 'bonus': act = {len(fr) - 1: act_gac('applyAnim', 'Static')}
            elif anim == 'die': act = {0: act_sound('death'), len(fr) - 1: ACT_STOP}
            A[anim] = (fr, act)
        return A


def fabriquer(nom):
    cfg = MONSTRES[nom]; swf = Swf()
    src = Rig(cfg, swf) if 'rig' in cfg else Video(cfg, swf)
    A = src.anims(); clips = {}
    A['static'] = (A['static'][0][:1], {})          # repos immobile, comme les monstres Dofus Retro
    for anim, (fr, act) in A.items(): clips[anim] = swf.anim_clip(fr, act)
    for alias in ('anim1', 'anim2'): clips.setdefault(alias, clips['anim0'])
    for anim, cid in clips.items():
        swf.export_wrapper(anim + 'R', cid); swf.export_wrapper(anim + 'L', cid, flip=True)
    out = os.path.join(ICI, '%d.swf' % cfg['gfx']); swf.save(out)
    print(nom, out, '%.1f Mo' % (os.path.getsize(out) / 1e6), {a: len(f) for a, (f, _) in A.items()})


if __name__ == '__main__':
    for nom in (sys.argv[1:] or MONSTRES):
        fabriquer(nom)
