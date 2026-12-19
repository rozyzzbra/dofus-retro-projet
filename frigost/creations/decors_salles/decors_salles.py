# decors_salles.py : pose le VRAI decor de Dofus 3 (image peinte) sur les salles des donjons
#   Serre du Royalmouth (16010-16015), Antichambre des Gloursons (16020-16025), Cavernes du Kolosso (16030-16034).
# Ne touche ni aux generer.py (sessions Frigost) ni aux cases : reprend les cartes INSTALLEES (Lua serveur),
# garde cases marchables / ligne de vue / placements / sorties / soleils, retire seulement le decor generique
# de Nowel (sapins, cristaux, glace, neige au sol), puis :
#   - rend le decor Dofus 3 de la salle -> clips/fonds/<id>.swf (hook MapHandler.as : 16000 <= id < 17000)
#   - met backgroundNum = id dans le swf client de la carte
# A RELANCER si un generer.py de ces donjons est relance (il remet le decor de Nowel).
#   python -I decors_salles.py --essai   -> ecrit tout dans sortie\ + apercus\, n'installe rien
#   python -I decors_salles.py           -> sauvegarde puis installe (serveur + overlay-local + dist)
import sys, os, struct, zlib, shutil, datetime, glob
sys.argv_ = list(sys.argv); sys.argv = sys.argv[:1]
sys.path.insert(0, 'C:/DofusLocal/outils/cartes'); sys.path.insert(1, 'C:/DofusLocal/creations/donjons/frigost')
sys.path.insert(0, 'C:/DofusLocal/creations/donjons/frigost/visuels_d3'); sys.path.insert(0, 'C:/DofusLocal/creations/donjons/sakai/visuels')
import d3_carte as D
import rendu_d3 as RD            # version Sakai (lumieres + rotation corrigees), non modifiee
import frigost_d3 as F3          # seulement fond_swf
from mapio import lire_lua, dechiffrer, chiffrer
from cellio import dec, enc
from PIL import Image, ImageDraw
assert RD.__file__.replace('\\', '/').find('sakai/visuels') > 0
ESSAI = '--essai' in sys.argv_

ICI = os.path.dirname(os.path.abspath(__file__))
OUT = os.path.join(ICI, 'sortie'); AP = os.path.join(ICI, 'apercus')
DATA = 'C:/DofusLocal/serveur/game/scripts/data/maps/frigost/'
CLIENTS = ['C:/RetroClient/overlay-local/resources/app/retroclient/', 'C:/RetroClient/dist/windows/resources/app/retroclient/']
SOLEILS = {1030, 4088}

SALLES = {  # id Retro : id Dofus 3 (repris des generer.py)
    16010: 55050240, 16011: 55050242, 16012: 55052290, 16013: 55052288, 16014: 55053312, 16015: 55054336,       # Royalmouth
    16020: 62130696, 16021: 62131720, 16022: 62132744, 16023: 62133768, 16024: 62134792, 16025: 62135816,       # Gloursons
    16030: 61865984, 16031: 61867008, 16032: 61868032, 16033: 61868034, 16034: 61868036,                        # Kolosso
}
if len(sys.argv_) > 1 and sys.argv_[-1].isdigit(): SALLES = {int(sys.argv_[-1]): SALLES[int(sys.argv_[-1])]}

# calques plein ecran de Dofus 3 (brouillard / cache, 2080x1107) : opaques ici, ils cacheraient tout
_couches = RD.couches
def couches(t):
    out = []
    for nom, d in _couches(t):
        im, inf = RD.sprite(d['gfxId'])
        if inf and inf['w'] >= 2000: continue
        out.append((nom, d))
    return out
RD.couches = couches


def swf_carte(mid):
    l = [f for f in os.listdir(CLIENTS[0] + 'data/maps/') if f.startswith('%d_' % mid) and f.endswith('.swf')]
    assert len(l) == 1, (mid, l); return l[0]


rapport = []
os.makedirs(AP, exist_ok=True)
for d in ('lua', 'maps', 'fonds'): os.makedirs(os.path.join(OUT, d), exist_ok=True)
for mid, d3id in sorted(SALLES.items()):
    f_lua = glob.glob(DATA + '%d_*.lua' % mid); assert len(f_lua) == 1, f_lua; f_lua = f_lua[0]
    txt = open(f_lua, encoding='utf-8').read()
    _, date, key, data = lire_lua(f_lua)
    clair = dechiffrer(data, key)
    cells = [dec(clair[i:i + 10]) for i in range(0, len(clair), 10)]
    t = D.charger_d3(d3id); cv = D.convertir(mid, t, 'tactique')
    walk = {k for k, c in enumerate(cells) if c['active'] and c['mov'] > 0}
    assert walk == set(cv['walk']), '%d : cases marchables differentes de la conversion D3 (%d / %d)' % (mid, len(walk), len(cv['walk']))
    garde = 0
    for c in cells:
        if c['o2'] in SOLEILS: garde += 1
        else: c.update(o2=0, o2flip=0, o2int=0)
        c.update(o1=0, o1rot=0, o1flip=0, ground=0, gflip=0, grot=0)
    clair2 = ''.join(enc(c) for c in cells); assert len(clair2) == len(clair)
    for k, c in enumerate(cells):   # controle : le codage ne change que le decor
        a, b = dec(clair[k * 10:k * 10 + 10]), dec(clair2[k * 10:k * 10 + 10])
        assert (a['active'], a['mov'], a['los'], a['slope'], a['level']) == (b['active'], b['mov'], b['los'], b['slope'], b['level']), k
    data2 = chiffrer(clair2, key).lower(); assert len(data2) == len(data) and dechiffrer(data2, key) == clair2
    assert txt.count(data) == 1
    open(os.path.join(OUT, 'lua', os.path.basename(f_lua)), 'w', encoding='utf-8', newline='\n').write(txt.replace(data, data2))
    # swf client : meme data + backgroundNum = mid
    nswf = swf_carte(mid); b = open(CLIENTS[0] + 'data/maps/' + nswf, 'rb').read()
    u = bytearray(b[:8] + zlib.decompress(b[8:])); assert bytes(u).count(data.encode()) == 1
    i = bytes(u).index(data.encode()); u[i:i + len(data2)] = data2.encode(); n = 0
    for _, vals in D.pushes(bytes(u)):
        if len(vals) == 2 and vals[0][1] == 'c8' and vals[0][2] == 8 and vals[1][1] == 'i':
            u[vals[1][0]:vals[1][0] + 4] = struct.pack('<i', mid); n += 1
    assert n == 1, 'backgroundNum introuvable (%d)' % mid
    open(os.path.join(OUT, 'maps', nswf), 'wb').write(b'CWS' + u[3:4] + struct.pack('<I', len(u)) + zlib.compress(bytes(u[8:]), 9))
    # fond peint
    img, manque = RD.rendre(t)
    fond = RD.vers_retro(img, cv['off']).convert('RGB')
    F3.fond_swf(fond, os.path.join(OUT, 'fonds', '%d.swf' % mid))
    ap = fond.copy(); dr = ImageDraw.Draw(ap)
    for k in walk:
        X, Y = D.P[k][0] * 26.5, D.P[k][1] * 13.5
        dr.polygon([(X - 26.5, Y), (X, Y - 13.5), (X + 26.5, Y), (X, Y + 13.5)], outline=(255, 0, 0))
    fond.save(os.path.join(AP, 'fond_%d.png' % mid)); ap.save(os.path.join(AP, 'cases_%d.png' % mid))
    rapport.append('%d <- D3 %d : %d cases marchables, decor Nowel retire, %d soleil(s) garde(s), elements D3 manquants %d'
                   % (mid, d3id, len(walk), garde, manque))
    print(rapport[-1], flush=True)

open(os.path.join(ICI, 'rapport.txt'), 'w', encoding='utf-8').write('\n'.join(rapport) + '\n')
if ESSAI:
    print('ESSAI : rien installe ; voir', OUT, 'et', AP); sys.exit()

# ------------------------------------------------------------------ installation (sauvegarde d'abord)
SV = 'C:/DofusLocal/sauvegardes/cartes/decors_salles_' + datetime.datetime.now().strftime('%Y%m%d-%H%M%S') + '/'
os.makedirs(SV + 'lua'); os.makedirs(SV + 'maps')
for f in os.listdir(OUT + '/lua'):
    shutil.copy2(DATA + f, SV + 'lua/' + f); shutil.copy2(OUT + '/lua/' + f, DATA + f)
for f in os.listdir(OUT + '/maps'):
    for k, c in enumerate(CLIENTS):
        if os.path.exists(c + 'data/maps/' + f): shutil.copy2(c + 'data/maps/' + f, SV + 'maps/%d_%s' % (k, f))
        shutil.copy2(OUT + '/maps/' + f, c + 'data/maps/' + f)
for f in os.listdir(OUT + '/fonds'):
    for c in CLIENTS:
        os.makedirs(c + 'clips/fonds', exist_ok=True); shutil.copy2(OUT + '/fonds/' + f, c + 'clips/fonds/' + f)
print('installe ; sauvegarde :', SV)
