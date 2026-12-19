"""Construit les icones d'inventaire des cosmetiques Kosme Tik : clips/items/<type>/<g>.swf.
Source = accessories_card (vue avant), vectorise par icone_hd.icone_swf (geometrie vanilla 54x54).
  python -I build_icones.py [--un 43748]   -> ecrit dans ce dossier (staging) sortie_icones/clips/items/<t>/<g>.swf
N'installe rien. L'install se fait via installer_kosme (copie overlay + dist).
"""
import os, sys, json, tempfile
sys.path.insert(0, 'C:/DofusLocal/outils/icones')
from icone_hd import icone_swf
from PIL import Image

ICI = os.path.dirname(os.path.abspath(__file__)).replace('\\', '/')
CARD = 'C:/extraction/recup/assets/accessories_card'
OUT = ICI + '/sortie_icones/clips/items'
SEL = ICI + '/selection_test.json'
UN = sys.argv[sys.argv.index('--un') + 1] if '--un' in sys.argv else None


def image_icone(key):
    """vue representative (F, sinon S/R, sinon 1re) depuis l'atlas card, detouree, fond transparent."""
    j = json.load(open('%s/%s.json' % (CARD, key), encoding='utf-8'))
    atlas = Image.open('%s/%s' % (CARD, j.get('atlas') or key + '.png')).convert('RGBA')
    sides = j.get('sides') or {}
    frames = j['frames']
    idx = None
    for s in ('F', 'S', 'R', 'L', 'B'):
        if sides.get(s):
            idx = sides[s][0]; break
    if idx is None:
        idx = 0
    u, v, w, h = (int(round(x)) for x in frames[idx][:4])
    crop = atlas.crop((u, v, u + w, v + h))
    bb = crop.getbbox()
    if bb:
        crop = crop.crop(bb)
    # downscale : le rendu card (zoom 8) est trop detaille -> trop d'aplats. ~90px = icone propre et legere.
    m = max(crop.size)
    if m > 90:
        k = 90.0 / m
        crop = crop.resize((max(1, round(crop.width * k)), max(1, round(crop.height * k))), Image.LANCZOS)
    return crop


def main():
    choix = json.loads(open(SEL, 'rb').read().decode('latin-1'))
    choix = [c for c in choix if c['t'] != 18 and not str(c['key']).startswith('18_')]
    if UN:
        choix = [c for c in choix if str(c['id']) == UN or str(c['g']) == UN]
    n = 0
    for c in choix:
        t, g, key = c['t'], c['g'], c['key']
        dst_dir = '%s/%d' % (OUT, t); os.makedirs(dst_dir, exist_ok=True)
        dst = '%s/%d.swf' % (dst_dir, g)
        try:
            img = image_icone(key)
            tmp = tempfile.mktemp(suffix='.png'); img.save(tmp)
            formes = icone_swf(tmp, dst, 16)
            os.remove(tmp)
            n += 1
            print('  items/%d/%d.swf  <- %s  (%dx%d, %s formes, %d o)' % (t, g, key, img.width, img.height, formes, os.path.getsize(dst)))
        except Exception as e:
            print('  ECHEC', key, repr(e)[:120])
    print('%d icones ecrites dans %s' % (n, OUT))


if __name__ == '__main__':
    main()
