"""Construit a14.swf : bibliotheque d'accessoires portes (symboles type_g, faces R/L/F/B/S)
pour le lot de test Kosme Tik, a partir des apparences Abrak (accessories_hd : atlas + json).
Lecture seule des sources. Ecrit dans ce dossier (staging). python build_accessoires.py
"""
import os, sys, json, struct
sys.path.insert(0, 'C:/DofusLocal/creations/donjons/punk/swf')
import swfgen
from swfgen import tag, s0
from PIL import Image

ICI = os.path.dirname(os.path.abspath(__file__)).replace('\\', '/')
HD = 'C:/extraction/recup/assets/accessories_hd'
SEL = ICI + '/selection_test.json'
SIDES = ('R', 'L', 'F', 'B', 'S')
# le client fait gotoAndStop(side) pour les 5 orientations : chaque face doit exister.
# repli quand Abrak ne fournit pas la face (capes = L/R/RR/RL ; boucliers = R/L).
FALLBACK = {
    'R': ['R', 'RR', 'L', 'RL', 'F', 'S'],
    'L': ['L', 'RL', 'R', 'RR', 'F', 'S'],
    'F': ['F', 'R', 'L', 'S'],
    'B': ['B', 'RR', 'RL', 'R', 'L'],
    'S': ['S', 'R', 'L', 'F'],
}


def sprite_accessoire(swf, key):
    """DefineSprite type_g : 5 images etiquetees R/L/F/B/S (repli si face Abrak absente). Retourne (cid, nb_faces_exactes)."""
    j = json.load(open('%s/%s.json' % (HD, key), encoding='utf-8'))
    atlas = Image.open('%s/%s' % (HD, j.get('atlas') or key + '.png')).convert('RGBA')
    frames = j['frames']
    sides = j.get('sides') or {}
    zoom = float(j.get('zoom') or 2.0)
    scale = 1.0 / zoom

    def idx_pour(retro):
        for ab in FALLBACK[retro]:
            if sides.get(ab):
                return sides[ab][0], (ab == retro)
        for v in sides.values():            # dernier recours : 1re face dispo
            if v:
                return v[0], False
        return None, False

    shape = {}
    def shape_de(idx):
        if idx in shape:
            return shape[idx]
        u, v, w, h, ox, oy = frames[idx][:6]
        u, v, w, h = int(round(u)), int(round(v)), int(round(w)), int(round(h))
        if w < 1 or h < 1:
            return None
        crop = atlas.crop((u, v, u + w, v + h))
        shape[idx] = swf.bitmap_shape(crop, -ox, -oy, scale)   # ancrage (-ox,-oy), echelle 1/zoom
        return shape[idx]

    ctl = bytearray(); first = True; exactes = 0
    for s in SIDES:
        idx, exact = idx_pour(s)
        sh = shape_de(idx) if idx is not None else None
        if sh is None:
            raise ValueError('aucune face utilisable')
        exactes += 1 if exact else 0
        ctl += tag(43, s0(s))                                   # FrameLabel
        fl = 0x02 if first else 0x03                            # place / move+replace, depth 1
        ctl += tag(26, struct.pack('<BHH', fl, 1, sh))
        ctl += tag(1, b'')                                      # ShowFrame
        first = False
    ctl += tag(0, b'')
    cid = swf.nid()
    swf.tags.append(tag(39, struct.pack('<HH', cid, 5) + bytes(ctl)))
    swf.exports.append((cid, key))                              # ExportAssets "type_g"
    return cid, exactes


def main():
    choix = json.loads(open(SEL, 'rb').read().decode('latin-1'))
    # familiers (type 18 / cle "18_") exclus : creature suiveuse avec cycle de marche, pas un accessoire porte.
    choix = [c for c in choix if not str(c['key']).startswith('18_')]
    swf = swfgen.Swf()
    faits = []
    for c in choix:
        try:
            cid, nf = sprite_accessoire(swf, c['key'])
            faits.append((c['key'], nf, c['type']))
        except Exception as e:
            print('ECHEC', c['key'], repr(e)[:120])
    # symbole-leurre vide [Link a14] (force le chargement de la lib via ImportAssets)
    did = swf.nid()
    swf.tags.append(tag(39, struct.pack('<HH', did, 1) + tag(1, b'') + tag(0, b'')))
    swf.exports.append((did, '[Link a14]'))
    out = ICI + '/a14.swf'
    swf.save(out, version=8)
    print('a14.swf ecrit : %d symboles type_g + [Link a14]  (%.0f Ko)' % (len(faits), os.path.getsize(out) / 1024))
    for k, nf, t in faits:
        print('  %-10s 5 faces (%d exactes, reste en repli)  (%s)' % (k, nf, t))
    json.dump([k for k, _, _ in faits], open(ICI + '/_cles_a14.json', 'w'))


if __name__ == '__main__':
    main()
