import sys, os
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
sys.argv = [sys.argv[0]]
import rendu_d3 as R
from PIL import Image, ImageDraw, ImageFont
CARTES = {16000: 54176047, 16001: 54176048, 16002: 54176049, 16016: 54165834, 16017: 54165322, 16018: 54165323,
          16026: 54164291, 16027: 54164292, 16028: 54164293, 16019: 54175012}
for mid, d3 in CARTES.items():
    t = R.D.charger_d3(d3)
    img, _ = R.rendre(t)
    conv = R.D.convertir(0, t, theme='tactique')
    r = R.vers_retro(img, conv['off']).convert('RGB'); r.save('fond_%d.png' % mid)
    dr = ImageDraw.Draw(r)
    for k in conv['walk']:
        X, Y = R.D.P[k][0] * 26.5, R.D.P[k][1] * 13.5
        dr.polygon([(X - 26.5, Y), (X, Y - 13.5), (X + 26.5, Y), (X, Y + 13.5)], outline=(255, 0, 0))
        if k % 5 == 0: dr.text((X - 8, Y - 6), str(k), fill=(255, 255, 0))
    r.save('cases_%d.png' % mid); print(mid, d3, 'off', conv['off'], 'walk', len(conv['walk']))
