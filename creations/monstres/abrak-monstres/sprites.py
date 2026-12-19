"""Convertit les sprites Abrak listes dans sortie/gfx.json -> sprites/<gfx>.swf (meme numero). python -I sprites.py [n_processus]"""
import json, os, sys, time
from multiprocessing import Pool
sys.path.insert(0, 'C:/DofusLocal/creations/extraction/sprites-abrak')
OUT = 'C:/DofusLocal/creations/monstres/abrak-monstres/sprites'
def _alias():
    """animations absentes chez Abrak -> une autre du meme cote (bonus -> repos, attaque -> autre attaque ou repos, hit/die -> repos)"""
    import rendu
    if getattr(rendu.Sprite, '_alias', False): return
    init = rendu.Sprite.__init__
    def nouveau(self, gfx):
        init(self, gfx); A = self.P['anims']; meta = self.P['anim_meta']
        for c in 'RL':
            for a, repli in (('static', ['walk', 'run']), ('walk', ['run', 'static']), ('run', ['walk', 'static']), ('anim0', ['anim1', 'anim2', 'static']),
                             ('hit', ['static']), ('die', ['static']), ('bonus', ['static'])):
                if a + c not in A:
                    for r in repli:
                        if r + c in A: A[a + c] = A[r + c]; meta[a + c] = meta.get(r + c, {}); break
    rendu.Sprite.__init__ = nouveau; rendu.Sprite._alias = True
def un(g):
    _alias()
    if os.path.exists('%s/%d.swf' % (OUT, g)): return g, 'deja'
    try:
        import faire_sprites; faire_sprites.fabriquer(g, g, OUT); return g, 'ok'
    except Exception as e: return g, 'ERREUR %r' % e
if __name__ == '__main__':
    G = json.load(open('C:/DofusLocal/creations/monstres/abrak-monstres/sortie/gfx.json'))['gfx_a_convertir']; t = time.time()
    with Pool(int(sys.argv[1]) if len(sys.argv) > 1 else 4) as p:
        for n, (g, r) in enumerate(p.imap_unordered(un, G), 1): print(n, len(G), g, r, int(time.time() - t), 's', flush=True)
