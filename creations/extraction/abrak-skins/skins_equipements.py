"""Apparences d'equipement d'Abrak (data_accessories) -> PNG de face.
Lit les atlas HD deja decodes + leur JSON de placement. Lecture seule.
Sortie : C:/DofusLocal/creations/extraction/abrak-skins/equipements/<type>/<type>_<id>.png
  python skins_equipements.py
"""
import os, sys, json, time
from PIL import Image

SRC = 'C:/extraction/recup/assets/accessories_hd'
OUT = 'C:/DofusLocal/creations/extraction/abrak-skins/equipements'

# noms lisibles des prefixes de type d'apparence (slots Dofus)
TYPES = {
    '16': 'coiffes', '17': 'capes', '10': 'armes', '82': 'boucliers',
    '81': 'familiers-objet', '141': 'montures', '1': 'personnages',
}


def frame_de_face(j):
    sides = j.get('sides') or {}
    for cote in ('F', 'S', 'R', 'B', 'L'):
        if sides.get(cote):
            return sides[cote][0]
    return 0


def main():
    fichiers = [f for f in os.listdir(SRC) if f.endswith('.json')]
    print('apparences a traiter :', len(fichiers), flush=True)
    t = time.time()
    res = {'ok': 0, 'vide': 0, 'err': 0}
    erreurs = []
    par_type = {}
    index = {}
    for n, fj in enumerate(fichiers, 1):
        nom = fj[:-5]                     # <type>_<id>
        typ = nom.split('_', 1)[0]
        dossier = '%s/%s_%s' % (OUT, typ, TYPES.get(typ, 'type'))
        dest = '%s/%s.png' % (dossier, nom)
        par_type[typ] = par_type.get(typ, 0) + 1
        if os.path.exists(dest):
            res['ok'] += 1; continue
        try:
            j = json.load(open('%s/%s' % (SRC, fj), encoding='utf-8'))
            atlas = '%s/%s' % (SRC, j.get('atlas') or (nom + '.png'))
            frames = j.get('frames') or []
            if not frames or not os.path.exists(atlas):
                res['vide'] += 1; continue
            idx = min(frame_de_face(j), len(frames) - 1)
            u, v, w, h = (int(round(x)) for x in frames[idx][:4])
            if w < 1 or h < 1:
                res['vide'] += 1; continue
            im = Image.open(atlas).convert('RGBA').crop((u, v, u + w, v + h))
            os.makedirs(dossier, exist_ok=True)
            im.save(dest)
            index[nom] = {'type': typ, 'w': w, 'h': h}
            res['ok'] += 1
        except Exception as e:
            res['err'] += 1; erreurs.append((nom, repr(e)[:160]))
        if n % 1000 == 0 or n == len(fichiers):
            print('%d/%d  %s  %ds' % (n, len(fichiers), res, int(time.time() - t)), flush=True)
    for nom, r in erreurs[:30]:
        print('  echec', nom, r, flush=True)
    print('par type :', dict(sorted(par_type.items(), key=lambda x: -x[1])), flush=True)
    json.dump({'resume': res, 'par_type': par_type, 'erreurs': erreurs},
              open('C:/DofusLocal/creations/extraction/abrak-skins/_rapport_equipements.json', 'w'), ensure_ascii=False)
    print('FINI', res, flush=True)


if __name__ == '__main__':
    main()
