# aperçu de controle : cases marchables (blanc), sorties (bleu), quai du capitaine (jaune), gardien (rouge), retour (vert)
import sys, re, glob, json
sys.path.insert(0, 'C:/DofusLocal/creations/donjons/frigost'); sys.path.insert(0, 'C:/DofusLocal/outils/cartes')
from mapio import lire_lua, dechiffrer
from cellio import dec, xy
from PIL import Image, ImageDraw
E = sys.argv[1].rstrip('/') + '/'
ICI = 'C:/DofusLocal/creations/donjons/frigost/'
acc = open(E + 'FrigostAcces.lua').read()
quai = {int(m): int(c) for m, c in re.findall(r'map = (\d+), pnj = (\d+)', acc)}
L = json.load(open(ICI + 'lieux_frigost.json'))
ims = []
for mid in (16000, 16001, 16002, 16016, 16017, 16018, 16026, 16027, 16028, 16019):
    f = glob.glob(E + 'maps/frigost/%d_*.lua' % mid)[0]
    s, date, key, data = lire_lua(f); txt = open(f).read()
    clair = dechiffrer(data, key); C = [dec(clair[i:i + 10]) for i in range(0, 4790, 10)]
    img = Image.open(ICI + 'visuels_d3/fond_%d.png' % mid).convert('RGB'); dr = ImageDraw.Draw(img)
    def dia(k, col, w=2):
        x, y = xy(k); X, Y = x * 26.5, y * 13.5
        dr.polygon([(X - 26.5, Y), (X, Y - 13.5), (X + 26.5, Y), (X, Y + 13.5)], outline=col, width=w)
    for k, c in enumerate(C):
        if c['active'] and c['mov'] >= 2: dia(k, (255, 255, 255), 1)
    for k in map(int, re.findall(r'\[(\d+)\] = moveEndTeleport', txt)): dia(k, (0, 80, 255), 3)
    if mid in quai: dia(quai[mid], (255, 200, 0), 4)
    if str(mid) in L: dia(L[str(mid)]['gardien'], (255, 0, 0), 4); dia(L[str(mid)]['retour'], (0, 255, 0), 3)
    dr.text((5, 5), str(mid), fill=(255, 0, 0))
    ims.append(img)
for part in (0, 1):
    sub = ims[part * 6:part * 6 + 6]; W, H = 742, 460
    sh = Image.new('RGB', (W * 2, H * ((len(sub) + 1) // 2)))
    for i, im in enumerate(sub): sh.paste(im, ((i % 2) * W, (i // 2) * H))
    sh.save(ICI + 'visuels_d3/verif_places_%d.png' % (part + 1))
print('ok')
