"""Monstres d'Abrak -> sprites SWF du client Retro.   python -I faire_sprites.py [gfx_retro...]   (n'installe rien)
1 unite Abrak = 1 pixel Retro (verifie sur les monstres 101, 1001, 1003). R et L = les vraies vues d'Abrak (pas de miroir)."""
import os, sys
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI); sys.path.insert(0, 'C:/DofusLocal/creations/donjons/punk/swf')
from rendu import Sprite
from swfgen import Swf, act_sound, act_gac, ACT_STOP

RES = 2.0                                    # pixels d'image par pixel du jeu
# gfx Retro -> (gfx Abrak, nom, dossier de sortie)
MONSTRES = {g: (a, n, 'C:/DofusLocal/creations/donjons/merkator/sprites') for g, a, n in (
    (9600, 20100, 'Merkator'), (9601, 50403, 'Pikoleur'), (9602, 20105, 'Harpo'),
    (9606, 20102, 'Krabouilleur'), (9607, 20101, 'Eskoglyphe'), (9608, 20104, 'Cyclophandre'))}
ANIMS = ('static', 'walk', 'run', 'anim0', 'anim1', 'anim2', 'hit', 'die', 'bonus')

def fabriquer(gfx, gfx_abrak, sortie):
    s = Sprite(gfx_abrak); fps = s.P['fps']; swf = Swf(); formes = {}
    def forme(image):
        cle = tuple(image)
        if cle not in formes:
            im, (ox, oy) = s.dessiner(image, RES); formes[cle] = swf.bitmap_shape(im, ox, oy, 1 / RES)
        return formes[cle]
    durees = {}
    for cote in 'RL':
        clips = {}
        for anim in ANIMS:
            src = anim + cote
            if src not in s.P['anims']:                  # attaque absente -> la premiere
                assert anim.startswith('anim'), (gfx_abrak, src)
                clips[anim] = clips['anim0']; continue
            etats = s.etats(src); meta = s.P['anim_meta'][src]
            if anim == 'static': etats = etats[:1]       # repos immobile, comme les monstres Dofus Retro
            suivant = meta.get('next')
            fin = min(int(suivant[0]), len(etats) - 1) if suivant and anim != 'static' else len(etats) - 1
            n = max(1, int(fin * 60 / fps) + 1) if anim != 'static' else 1
            fr = [(forme(etats[min(fin, int(i * fps / 60))]), None, None) for i in range(n)]
            act = {}; dernier = n - 1
            if anim.startswith('anim'):
                touche = round(meta['end'] * 60 / fps) if meta.get('end') else n // 2
                act = {min(touche, dernier - 1): act_gac('applyEnd'), dernier: act_gac('applyAnim', 'Static')}
            elif anim == 'hit': act = {0: act_sound('hit_defaut'), dernier: act_gac('applyAnim', 'Static')}
            elif anim == 'bonus': act = {dernier: act_gac('applyAnim', 'Static')}
            elif anim == 'die': act = {0: act_sound('death'), dernier: ACT_STOP}
            clips[anim] = swf.anim_clip(fr, act); durees[anim] = n
        for anim, cid in clips.items():
            swf.export_wrapper(anim + cote, cid)
            if anim in ('static', 'walk', 'run'):          # directions droites (S, F, B) : sans elles le monstre disparait
                for d in {'R': 'SF', 'L': 'B'}[cote]: swf.export_wrapper(anim + d, cid)
    out = '%s/%d.swf' % (sortie, gfx); swf.save(out, version=8)          # SWF 8 : les images sont lissees par le client
    print(gfx, '<-', gfx_abrak, '%.1f Mo' % (os.path.getsize(out) / 1e6), len(formes), 'images', durees)

if __name__ == '__main__':
    for g in [int(a) for a in sys.argv[1:]] or MONSTRES:
        fabriquer(g, MONSTRES[g][0], MONSTRES[g][2])
