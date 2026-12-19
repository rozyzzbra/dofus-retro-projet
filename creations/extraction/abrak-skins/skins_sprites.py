"""Rend en PNG (pose de repos assemblee) les skins d'Abrak de data_sprites :
persos / familiers / montures / PNJ / decor = TOUT sauf les monstres.
Lecture seule. Sortie : C:/DofusLocal/creations/extraction/abrak-skins/persos-familiers-montures/<gfx>.png
  python skins_sprites.py [n_procs] [--test N]
"""
import os, sys, json, time, traceback
from multiprocessing import Pool

sys.path.insert(0, 'C:/DofusLocal/creations/extraction/sprites-abrak')

COMPACT = 'C:/extraction/recup/_formats_abrak/assets/sprites/compact'
LANG = 'C:/DofusLocal/travail/abrak-recuperation/textes/retro/ANKXTRASO_0_M.json'
OUT = 'C:/DofusLocal/creations/extraction/abrak-skins/persos-familiers-montures'
RES = 2.0
POSES = ('staticR', 'staticL', 'walkR', 'walkL', 'runR', 'runL',
         'anim0R', 'anim0L', 'anim1R', 'anim2R')


def monstres_gfx():
    try:
        M = json.load(open(LANG, encoding='utf-8'))['_Data']['M']
        return {int(m['g']) for m in M.values() if isinstance(m, dict) and 'g' in m}
    except Exception as e:
        print('ATTENTION lang monstres illisible (%r) : rien exclu' % e)
        return set()


def tous_gfx():
    return sorted(int(d) for d in os.listdir(COMPACT) if d.isdigit())


def rendre(gfx):
    dest = '%s/%d.png' % (OUT, gfx)
    if os.path.exists(dest):
        return gfx, 'deja'
    try:
        import rendu
        s = rendu.Sprite(gfx)
        A = s.P['anims']
        image = None
        for k in POSES:
            if k in A:
                et = s.etats(k)
                if et and et[0]:
                    image = et[0]; break
        if image is None:                       # n'importe quelle anim non vide
            for k in A:
                et = s.etats(k)
                if et and et[0]:
                    image = et[0]; break
        if image is None:
            return gfx, 'vide'
        im, _ = s.dessiner(image, RES)
        im.save(dest)
        return gfx, 'ok'
    except Exception as e:
        return gfx, 'ERREUR %s' % (repr(e)[:160])


if __name__ == '__main__':
    os.makedirs(OUT, exist_ok=True)
    args = [a for a in sys.argv[1:]]
    nproc = 4
    limite = None
    for i, a in enumerate(args):
        if a == '--test':
            limite = int(args[i + 1])
        elif a.isdigit() and i == 0:
            nproc = int(a)

    mg = monstres_gfx()
    G = [g for g in tous_gfx() if g not in mg]
    print('gfx totaux=%d  monstres exclus=%d  a rendre=%d' % (len(tous_gfx()), len(mg), len(G)), flush=True)
    if limite:
        G = G[:limite]
        print('MODE TEST : %d gfx' % len(G), flush=True)

    t = time.time()
    res = {'ok': 0, 'deja': 0, 'vide': 0, 'err': 0}
    erreurs = []
    with Pool(nproc) as p:
        for n, (g, r) in enumerate(p.imap_unordered(rendre, G), 1):
            if r == 'ok': res['ok'] += 1
            elif r == 'deja': res['deja'] += 1
            elif r == 'vide': res['vide'] += 1
            else:
                res['err'] += 1; erreurs.append((g, r))
            if n % 100 == 0 or n == len(G):
                print('%d/%d  %s  %ds' % (n, len(G), res, int(time.time() - t)), flush=True)
    for g, r in erreurs[:40]:
        print('  echec', g, r, flush=True)
    json.dump({'resume': res, 'erreurs': erreurs, 'monstres_exclus': sorted(mg)},
              open('C:/DofusLocal/creations/extraction/abrak-skins/_rapport_sprites.json', 'w'), ensure_ascii=False)
    print('FINI', res, flush=True)
