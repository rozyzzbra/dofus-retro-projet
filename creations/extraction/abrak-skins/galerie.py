"""Construit des galeries HTML hors-ligne pour parcourir les skins extraits.
  python galerie.py
Genere :
  persos-familiers-montures/_galerie.html
  equipements/_galerie.html
  index.html  (sommaire)
"""
import os, glob, html, json

ROOT = 'C:/DofusLocal/creations/extraction/abrak-skins'

CSS = """<style>
body{background:#2b2b33;color:#ddd;font-family:Segoe UI,Arial,sans-serif;margin:16px}
h1{font-size:20px} h2{font-size:16px;margin-top:26px;border-bottom:1px solid #555;padding-bottom:4px}
.g{display:flex;flex-wrap:wrap;gap:10px}
.c{background:
  repeating-conic-gradient(#3a3a44 0% 25%,#33333c 0% 50%) 50%/16px 16px;
  border:1px solid #444;border-radius:6px;padding:6px;text-align:center;width:96px}
.c img{max-width:84px;max-height:84px;image-rendering:auto;display:block;margin:0 auto}
.c span{font-size:11px;color:#aaa;display:block;margin-top:4px;word-break:break-all}
a{color:#7fc7ff}
.n{color:#9f9}
</style>"""


def vignette(chemin, rel):
    nom = html.escape(os.path.splitext(os.path.basename(chemin))[0])
    return '<div class="c"><img loading="lazy" src="%s"><span>%s</span></div>' % (html.escape(rel), nom)


def galerie_simple(dossier, titre, sortie):
    pngs = sorted(glob.glob(dossier + '/*.png'), key=lambda p: (len(os.path.basename(p)), os.path.basename(p)))
    cartes = ''.join(vignette(p, os.path.basename(p)) for p in pngs)
    doc = '<!doctype html><meta charset="utf-8"><title>%s</title>%s<h1>%s <span class="n">(%d)</span></h1><div class="g">%s</div>' % (
        html.escape(titre), CSS, html.escape(titre), len(pngs), cartes)
    open(sortie, 'w', encoding='utf-8').write(doc)
    return len(pngs)


def galerie_equip(base, sortie):
    sous = sorted(d for d in glob.glob(base + '/*') if os.path.isdir(d))
    total = 0
    corps = []
    for d in sous:
        pngs = sorted(glob.glob(d + '/*.png'), key=lambda p: os.path.basename(p))
        if not pngs:
            continue
        total += len(pngs)
        nom = os.path.basename(d)
        rel = lambda p: nom + '/' + os.path.basename(p)
        cartes = ''.join(vignette(p, rel(p)) for p in pngs)
        corps.append('<h2>%s <span class="n">(%d)</span></h2><div class="g">%s</div>' % (html.escape(nom), len(pngs), cartes))
    doc = '<!doctype html><meta charset="utf-8"><title>Equipements Abrak</title>%s<h1>Equipements / apparences <span class="n">(%d)</span></h1>%s' % (
        CSS, total, ''.join(corps))
    open(sortie, 'w', encoding='utf-8').write(doc)
    return total


def main():
    n_spr = galerie_simple(ROOT + '/persos-familiers-montures', 'Persos / familiers / montures / PNJ',
                           ROOT + '/persos-familiers-montures/_galerie.html')
    n_eq = galerie_equip(ROOT + '/equipements', ROOT + '/equipements/_galerie.html')
    index = """<!doctype html><meta charset="utf-8"><title>Skins Abrak</title>%s
<h1>Skins recuperes depuis Abrak</h1>
<p>Extraction en lecture seule des packs Godot du client Abrak (non chiffres).</p>
<ul>
<li><a href="persos-familiers-montures/_galerie.html">Persos / familiers / montures / PNJ</a> <span class="n">(%d skins assembles)</span></li>
<li><a href="equipements/_galerie.html">Equipements / apparences</a> <span class="n">(%d apparences)</span></li>
</ul>
<p style="color:#888;font-size:12px">Les monstres sont exclus (deja traites ailleurs). Chaque image est un PNG transparent, pose de face.</p>
""" % (CSS, n_spr, n_eq)
    open(ROOT + '/index.html', 'w', encoding='utf-8').write(index)
    print('galerie persos/familiers/montures :', n_spr)
    print('galerie equipements :', n_eq)
    print('index :', ROOT + '/index.html')


if __name__ == '__main__':
    main()
