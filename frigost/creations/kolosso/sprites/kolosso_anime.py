# Sprites animes des monstres des Cavernes du Kolosso depuis les vraies animations de Dofus 3.
# Copie de glours\sprites\glours_anime.py (seule la table MONSTRES change).
#   python kolosso_anime.py [nom]    -> <gfx>.swf ici + <nom>-anim.gif dans kolosso\ (n installe rien)
#   noms : kolosso (defaut), blerauve, blerom, wolvero, croleur, fleuro, blerice, xa
# Images Dofus 3 a 25 i/s rejouees a 60 i/s (vitesse du client Retro). R = 3/4 face droite ; L = miroir.
import os, sys, math
import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageFilter
ICI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, 'C:/DofusLocal/creations/donjons/punk/swf'); sys.path.insert(0, ICI)
from swfgen import Swf, act_sound, act_gac, ACT_STOP
from anim_d3 import Os

# nom : (os Dofus 3, gfx Retro, hauteur en jeu en pixels Retro de l'animation immobile)
MONSTRES = {'blerauve': (1305, 9173, 52), 'blerom': (1300, 9174, 52), 'wolvero': (1306, 9175, 50),
            'croleur': (1302, 9176, 50), 'fleuro': (1303, 9177, 50), 'blerice': (1304, 9178, 52),
            'kolosso': (1301, 9179, 84), 'xa': (1434, 9180, 46)}
# Professeur Xa n'a que la direction 3 (3/4 face gauche) dans Dofus 3 : rendue en miroir pour faire la direction 1.
MIROIR = {'xa'}
NOM = sys.argv[1] if len(sys.argv) > 1 else 'kolosso'
OS_ID, GFX, HAUTEUR = MONSTRES[NOM]
SUF = '_3' if NOM in MIROIR else '_1'
RES = 2.0             # pixels d'image par pixel du jeu
SUR = 3               # sur-echantillonnage du rendu
OS = Os(os.path.join(ICI, 'd3_%d' % OS_ID), OS_ID)

# animation Retro -> (animation Dofus 3, image ou se declenche l'effet du sort)
ANIMS = {
    'walk': ('AnimMarche' + SUF, None), 'run': ('AnimCourse' + SUF, None),
    'anim0': ('AnimAttaque0' + SUF, 'SHOT'), 'anim1': ('AnimAttaque1' + SUF, 'SHOT'), 'anim2': ('AnimAttaque2' + SUF, 'SHOT'),
    'hit': ('AnimHit' + SUF, None), 'die': ('AnimMort' + SUF, None),
}

def _hauteur_repos():
    im, _ = OS.lire('AnimStatique' + SUF)
    r = OS.rendre(im[0], (800, 800), (400, 600), 1.0, ombre=False); b = r.getbbox(); return b[3] - b[1]
ECH = HAUTEUR * RES / _hauteur_repos()       # pixels d'image par unite Dofus 3

def rendre(noeuds):
    """image RGBA (a RES) et position des pieds dans l'image"""
    W, H = int(260 * ECH * SUR), int(260 * ECH * SUR); ox, oy = W // 2, int(H * 0.72)
    r = OS.rendre(noeuds, (W, H), (ox, oy), ECH * SUR, ombre=False)
    r = r.resize((W // SUR, H // SUR), Image.LANCZOS); ox, oy = ox / SUR, oy / SUR
    if NOM in MIROIR: r = r.transpose(Image.FLIP_LEFT_RIGHT); ox = r.width - ox
    bb = r.getbbox() or (int(ox), int(oy) - 1, int(ox) + 1, int(oy))
    return r.crop(bb), (ox - bb[0], oy - bb[1])

def images_retro(nom_d3):
    """images Dofus 3 (25 i/s) -> suite d'images a 60 i/s (indices)"""
    im, ev = OS.lire(nom_d3)
    n60 = round(len(im) * 60 / 25)
    return im, [min(len(im) - 1, int(i * 25 / 60)) for i in range(n60)], ev

def toutes_les_images():
    """{anim: (liste d'images PIL+pieds par image 60 i/s, actions)}"""
    A = {}
    repos, _ = OS.lire('AnimStatique' + SUF)
    # immobile : une seule image, sans respiration, comme les monstres Dofus Retro
    REPOS = rendre(repos[0])
    A['static'] = ([REPOS], {})
    for anim, (d3, evt) in ANIMS.items():
        try:
            im, idx, ev = images_retro(d3)
        except (ValueError, OSError, KeyError) as e:     # animation illisible ou absente -> premiere attaque
            print('  %s illisible (%s) : remplacee par AnimAttaque0%s' % (d3, e, SUF)); im, idx, ev = images_retro('AnimAttaque0' + SUF)
        cache = {}; fr = []
        for i in idx:
            if i not in cache: cache[i] = rendre(im[i])
            fr.append(cache[i])
        act = {}
        if anim.startswith('anim'):
            f_shot = next((f for f, e in ev if e == evt), len(im) // 2)
            act = {round(f_shot * 60 / 25): act_gac('applyEnd'), len(fr) - 1: act_gac('applyAnim', 'Static')}
        elif anim == 'hit': act = {0: act_sound('hit_defaut'), len(fr) - 1: act_gac('applyAnim', 'Static')}
        elif anim == 'die': act = {0: act_sound('death'), len(fr) - 1: ACT_STOP}
        A[anim] = (fr, act)
    # bonus : petit bond lumineux de l'image de repos
    img, p = rendre(repos[0]); n = 36; fr = []
    for t in range(n):
        s = math.sin(math.pi * t / (n - 1)); fr.append((img, (p[0], p[1] + 18 * RES * s), s))
    A['bonus'] = (fr, {n - 1: act_gac('applyAnim', 'Static')})
    return A

def fabriquer(A, sortie):
    swf = Swf(); clips = {}; formes = {}
    for anim, (fr, act) in A.items():
        L = []
        for f in fr:
            img, (px, py) = f[0], f[1]
            cle = (id(img), round(px, 2), round(py, 2))
            if cle not in formes: formes[cle] = swf.bitmap_shape(img, px, py, 1 / RES)
            couleur = None
            if len(f) > 2: s = f[2]; couleur = ((1, 1, 1, 1), (60 * s, 45 * s, 0, 0))
            L.append((formes[cle], None, couleur))
        clips[anim] = swf.anim_clip(L, act)
    for anim, cid in clips.items():
        swf.export_wrapper(anim + 'R', cid); swf.export_wrapper(anim + 'L', cid, flip=True)
    swf.save(sortie); return os.path.getsize(sortie)

NOMS = {'static': 'Immobile', 'walk': 'Marche', 'run': 'Course', 'anim0': 'Attaque', 'anim1': 'Attaque 2',
        'anim2': 'Attaque 3', 'hit': 'Touché', 'bonus': 'Bonus', 'die': 'Mort'}

def apercu(A, sortie, zoom=2.5):
    def f(s):
        try: return ImageFont.truetype('arialbd.ttf', s)
        except OSError: return ImageFont.load_default()
    W, H = 420, 330; sol = (W // 2, H - 60); frames = []
    for anim in ('static', 'walk', 'run', 'anim0', 'anim1', 'anim2', 'hit', 'bonus', 'die'):
        fr = A[anim][0]; rep = 2 if anim in ('walk', 'run') else 1
        for _ in range(rep):
            for i in range(0, len(fr), 3):      # 20 i/s dans le GIF
                g = fr[i]; img, (px, py) = g[0], g[1]
                bg = Image.new('RGBA', (W, H), (226, 238, 244, 255)); d = ImageDraw.Draw(bg)
                d.ellipse((sol[0] - 70, sol[1] - 14, sol[0] + 70, sol[1] + 14), fill=(196, 214, 224, 255))
                z = zoom / RES; im2 = img.resize((max(1, round(img.width * z)), max(1, round(img.height * z))), Image.LANCZOS)
                if len(g) > 2:
                    s = g[2]; a = np.asarray(im2).astype(np.float32); a[..., 0] += 60 * s; a[..., 1] += 45 * s
                    im2 = Image.fromarray(np.clip(a, 0, 255).astype(np.uint8), 'RGBA')
                bg.alpha_composite(im2, (round(sol[0] - px * z), round(sol[1] - py * z)))
                d.text((12, 10), NOMS[anim], font=f(20), fill=(60, 80, 96, 255))
                frames.append(bg.convert('RGB').quantize(255, method=Image.MEDIANCUT))
    frames[0].save(sortie, save_all=True, append_images=frames[1:], duration=50, loop=0)
    return len(frames)

if __name__ == '__main__':
    A = toutes_les_images()
    print('images :', {a: len(f) for a, (f, _) in A.items()})
    t = fabriquer(A, os.path.join(ICI, '%d.swf' % GFX)); print('%d.swf %.1f Mo' % (GFX, t / 1e6))
    print('gif', apercu(A, os.path.join(os.path.dirname(ICI), NOM + '-anim.gif')))
