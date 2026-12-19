# Masque et cape du Glourseleste portes par le personnage (accessoires Retro), faits avec les images Dofus 3 des objets.
#   python -I accessoires.py  -> ..\sortie\clips\sprites\accessories\a11.swf (symboles 16_900 et 17_900)
#                                ..\sortie\clips\sprites\accessories\accessories.swf (charge aussi a11)
#                                ..\apercu_panoplie.png
# N'installe rien. Les tailles et positions sont les medianes des chapeaux/capes de a1..a9 (mesurees par swfio.py).
# Dofus 3 ne contient pas le lien objet -> skin porte (donnee serveur) : on se sert de l'image de l'objet.
import os, sys, struct, zlib
from PIL import Image, ImageEnhance, ImageDraw, ImageFont
ICI = os.path.dirname(os.path.abspath(__file__)); GL = os.path.dirname(ICI)
sys.path.insert(0, 'C:/DofusLocal/creations/donjons/punk/swf'); sys.path.insert(0, ICI)
from swfgen import Swf, tag, rect, matrix
import swfio

ACC = 'C:/RetroClient/dist/windows/resources/app/retroclient/clips/sprites/accessories/'
OUT = os.path.join(GL, 'sortie', 'clips', 'sprites', 'accessories'); os.makedirs(OUT, exist_ok=True)
ICO = os.path.join(GL, 'donnees', 'icones')
GFX = 900
# cadres medians (x0, x1, y0, y1) en pixels Retro, mesures sur 360 chapeaux et 237 capes
CHAPEAU = {'R': (-11.6, 9.1, -10.7, 7.7), 'L': (-10.0, 10.2, -11.3, 7.6), 'F': (-10.2, 9.8, -11.2, 7.4),
           'B': (-10.4, 10.2, -11.2, 6.0), 'S': (-10.5, 8.5, -10.9, 7.7)}
CAPE = {'L': (-6.0, 10.7, -2.4, 31.8), 'R': (-12.4, 6.3, -1.6, 33.3), 'RR': (-22.8, 6.1, -15.6, 2.0), 'RL': (-6.5, 21.7, -3.0, 19.9)}

def charger(icone):
    im = Image.open(os.path.join(ICO, '%d_Sprite.png' % icone)).convert('RGBA'); return im.crop(im.getbbox())

def placer(sw, img, box, retourne=False, sombre=False, haut=False):
    """forme bitmap tenant dans le cadre (centree, posee en bas ; ou collee en haut pour la cape)"""
    x0, x1, y0, y1 = box
    if retourne: img = img.transpose(Image.FLIP_LEFT_RIGHT)
    if sombre: img = ImageEnhance.Brightness(img).enhance(0.7)
    w, h = img.size; k = min((x1 - x0) / w, (y1 - y0) / h)
    # image a 4 pixels par pixel Retro pour rester nette
    big = img.resize((max(1, round(w * k * 4)), max(1, round(h * k * 4))), Image.LANCZOS)
    cx = (x0 + x1) / 2; top = y0 if haut else y1 - h * k
    ox = -(cx - w * k / 2) * 4; oy = -top * 4
    return sw.bitmap_shape(big, ox, oy, 0.25), big, (cx - w * k / 2, top)

def sprite_etiquete(sw, frames):
    """frames : [(etiquette, id forme)] -> DefineSprite (une image par etiquette)"""
    cid = sw.nid(); ctl = bytearray()
    for i, (lab, sh) in enumerate(frames):
        ctl += tag(43, lab.encode() + b'\0')
        fl = 0x02 | (0x01 if i else 0) | 0x04
        ctl += tag(26, struct.pack('<BHH', fl, 1, sh) + matrix())
        ctl += tag(1, b'')
    ctl += tag(0, b'')
    sw.tags.append(tag(39, struct.pack('<HH', cid, len(frames)) + bytes(ctl)))
    return cid

# vrais skins portes de Dofus 3 (trouves par comparaison des atlas) : 1343 masque, 1340 cape.
# Vues Dofus 3 -> etiquettes Retro (memes sens et meme echelle, verifie sur les cadres medians) :
#   chapeau R<-1 (3/4 face) L<-5 (3/4 dos) F<-2 (face) B<-6 (dos) S<-0 (profil)
#   cape    R<-1, L<-5 ; RR / RL (cape qui vole) <- profil 0, cale dans le cadre Retro (RL en miroir)
import skin_d3
Z = 4
def assembler(sid, cles):
    t, tex = skin_d3.charger(sid); morceaux = [skin_d3.rendre(t, tex, k, Z) for k in cles]
    x0 = min(o[0] for _, o in morceaux); y0 = min(o[1] for _, o in morceaux)
    x1 = max(o[0] + im.width / Z for im, o in morceaux); y1 = max(o[1] + im.height / Z for im, o in morceaux)
    big = Image.new('RGBA', (int((x1 - x0) * Z) + 1, int((y1 - y0) * Z) + 1))
    for im, o in morceaux: big.alpha_composite(im, (int(round((o[0] - x0) * Z)), int(round((o[1] - y0) * Z))))
    return big, (x0, y0)
def placer_d3(sw, big, org):
    return sw.bitmap_shape(big, -org[0] * Z, -org[1] * Z, 1 / Z)
sw = Swf(); vues = {}
VUE_CHAPEAU = {'R': 1, 'L': 5, 'F': 2, 'B': 6, 'S': 0}
fr = []
for lab, box in CHAPEAU.items():
    big, org = assembler(1343, ['Chapeau_%d' % VUE_CHAPEAU[lab]])
    org = (org[0], box[3] - big.height / Z)   # pose sur la tete : bas du masque = bas du cadre Retro
    fr.append((lab, placer_d3(sw, big, org))); vues['16 ' + lab] = (big, org, box)
s16 = sprite_etiquete(sw, fr)
fr = []
for lab, box in CAPE.items():
    if lab in ('R', 'L'):
        v = 1 if lab == 'R' else 5
        big, org = assembler(1340, ['CapeBas_%d' % v, 'Cape_%d' % v])
        fr.append((lab, placer_d3(sw, big, org))); vues['17 ' + lab] = (big, org, box)
    else:
        img, _ = assembler(1340, ['CapeBas_0', 'Cape_0'])
        sh, big, pos = placer(sw, img, box, retourne=(lab == 'RL'), haut=True); fr.append((lab, sh)); vues['17 ' + lab] = (big, pos, box)
s17 = sprite_etiquete(sw, fr)
# autres chapeaux ajoutes (gfx Retro de l'objet -> skin porte Dofus 3), poses a leur place d'origine :
# DECAL_Y = ecart median entre chapeaux Dofus 3 et Retro (130 chapeaux compares)
AUTRES_CHAPEAUX = {983: 2974}   # 983 = Dorabysses (objet 14877)
DECAL_Y = 10
for gfx, skin in AUTRES_CHAPEAUX.items():
    fr = []
    for lab in CHAPEAU:
        big, org = assembler(skin, ['Chapeau_%d' % VUE_CHAPEAU[lab]])
        org = (org[0], org[1] + DECAL_Y); fr.append((lab, placer_d3(sw, big, org)))
        vues['16 %s %d' % (lab, gfx)] = (big, org, CHAPEAU[lab])
    sw.exports.append((sprite_etiquete(sw, fr), '16_%d' % gfx))
lien = sw.nid(); sw.tags.append(tag(39, struct.pack('<HH', lien, 1) + tag(1, b'') + tag(0, b'')))
sw.exports += [(s16, '16_%d' % GFX), (s17, '17_%d' % GFX), (lien, '[Link a11]')]
sw.save(os.path.join(OUT, 'a11.swf'))

# accessories.swf : on ajoute l'import de a11 et son placement dans le sprite 11 qui force le chargement (comme a1..a10)
def tags_bruts(d, p, fin):
    while p < fin:
        s0 = p; h = struct.unpack_from('<H', d, p)[0]; p += 2; code, L = h >> 6, h & 63
        if L == 63: L = struct.unpack_from('<I', d, p)[0]; p += 4
        yield code, p, L, d[s0:p + L]; p += L
        if code == 0: break
d = swfio.ouvrir(ACC + 'accessories.swf'); p0 = swfio.debut(d)
if b'[Link a11]' in d:   # deja installe : on garde le fichier tel quel
    import shutil; shutil.copy2(ACC + 'accessories.swf', os.path.join(OUT, 'accessories.swf')); d = None
if d is not None:
    out = bytearray(); n_imp = 0; sprite_ok = False
    for code, q, L, brut in tags_bruts(d, p0, len(d)):
        if code == 39 and struct.unpack_from('<H', d, q)[0] == 11:
            cid, nf = struct.unpack_from('<HH', d, q); inner = bytearray(); ajoute = False
            for c2, q2, L2, raw in tags_bruts(d, q + 4, q + L):
                if c2 == 1 and not ajoute:
                    inner += tag(26, struct.pack('<BHH', 0x06, 11, 12) + matrix()); ajoute = True
                inner += raw
            out += tag(39, struct.pack('<HH', cid, nf) + bytes(inner)); sprite_ok = ajoute
            continue
        out += brut
        if code == 57:
            n_imp += 1
            if n_imp == 10:   # juste apres l'import de a10
                out += tag(57, b'clips/sprites/accessories/a11.swf\0' + struct.pack('<HH', 1, 12) + b'[Link a11]\0')
    assert n_imp == 10 and sprite_ok
    body = d[8:p0] + bytes(out)
    open(os.path.join(OUT, 'accessories.swf'), 'wb').write(b'CWS' + d[3:4] + struct.pack('<I', 8 + len(body)) + zlib.compress(body, 9))

# apercu : chaque vue dans son cadre (x4), avec le cadre median en pointilles
Z = 6
def f(s):
    try: return ImageFont.truetype('arialbd.ttf', s)
    except OSError: return ImageFont.load_default()
cases = list(vues.items()); W = 170; H = 250
im = Image.new('RGB', (W * len(cases), H + 150), (226, 238, 244)); dr = ImageDraw.Draw(im)
NOMS = {'16 R': 'Masque : profil', '16 L': 'Masque : profil G', '16 F': 'Masque : face', '16 B': 'Masque : dos', '16 S': 'Masque : assis',
        '17 L': 'Cape : gauche', '17 R': 'Cape : droite', '17 RR': 'Cape : dos D', '17 RL': 'Cape : dos G'}
for i, (k, (big, (px, py), box)) in enumerate(cases):
    ox, oy = i * W + W // 2, 150 if k.startswith('16') else 125
    x0, x1, y0, y1 = box
    dr.rectangle((ox + x0 * Z, oy + y0 * Z, ox + x1 * Z, oy + y1 * Z), outline=(150, 170, 185))
    dr.line((ox - 6, oy, ox + 6, oy), fill=(200, 60, 60)); dr.line((ox, oy - 6, ox, oy + 6), fill=(200, 60, 60))
    sm = big.resize((round(big.width * Z / 4), round(big.height * Z / 4)), Image.LANCZOS)
    im.paste(sm, (round(ox + px * Z), round(oy + py * Z)), sm)
    dr.text((i * W + 8, 8), NOMS.get(k, k), font=f(13), fill=(50, 70, 90))
# icones
for j, (nom, ico) in enumerate((('Masque', 16289), ('Cape', 17214), ('Amulette', 1181), ('Ceinture', 10191), ('Bottes', 11180), ('Clef', 84715))):
    ic = charger(ico); ic.thumbnail((90, 90)); x = 20 + j * 150
    im.paste(ic, (x, H + 30), ic); dr.text((x, H + 125), nom, font=f(14), fill=(50, 70, 90))
dr.text((W * len(cases) - 520, H + 125), 'croix rouge = point d\'attache Retro ; cadre = taille moyenne Retro', font=f(13), fill=(120, 60, 60))
im.save(os.path.join(GL, 'apercu_panoplie.png'))
print('ok', os.path.getsize(os.path.join(OUT, 'a11.swf')), os.path.getsize(os.path.join(OUT, 'accessories.swf')))
