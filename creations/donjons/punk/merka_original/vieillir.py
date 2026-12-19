from PIL import Image, ImageDraw
src = 'C:/DofusLocal/creations/donjons/punk/merka_original/gen/bossfinal0.png'
im = Image.open(src).convert('RGB'); W, H = im.size; S = 4
big = im.resize((W*S, H*S), Image.LANCZOS); d = ImageDraw.Draw(big)
def L(pts, c, w): d.line([(x*S, y*S) for x, y in pts], fill=c, width=int(w*S), joint='curve')
INK = (60, 36, 26); GRIS = (196, 196, 200); GRISF = (150, 150, 156)
# meches grises dans la crete (bandes effilees qui suivent les pointes)
def P(pts, c): d.polygon([(x*S, y*S) for x, y in pts], fill=c)
for base, tip, w in [((524,186),(503,124),7), ((552,180),(540,96),8), ((580,192),(598,146),6)]:
    (bx, by), (tx, ty) = base, tip; nx, ny = (ty-by), -(tx-bx); n = (nx*nx+ny*ny) ** .5; nx, ny = nx/n*w, ny/n*w
    P([(bx-nx, by-ny), (bx+nx, by+ny), (tx, ty)], GRIS)
    L([(bx+nx*.3, by+ny*.3), (tx+(bx-tx)*.15, ty+(by-ty)*.15)], GRISF, 1.5)
# rides du front
for y, x0, x1 in [(222, 512, 552), (230, 508, 556), (238, 514, 548)]:
    L([(x0, y + 2), ((x0 + x1) / 2, y - 1.5), (x1, y + 2)], INK, 1.6)
# sourcils gris epais
L([(528,258),(548,264),(566,276)], INK, 5); L([(529,258),(548,264),(565,275)], GRIS, 2.6)
L([(586,268),(597,260),(608,254)], INK, 5); L([(587,267),(597,260),(607,255)], GRIS, 2.6)
# cernes + pattes d'oie
L([(540,294),(549,297),(558,294)], INK, 1.3); L([(584,290),(592,293),(600,290)], INK, 1.3)
for dy in (-4, 0, 4): L([(606,281+dy),(613,279+dy*1.6)], INK, 1.2)
# pli de joue
L([(568,292),(571,302),(575,310)], INK, 1.4)
# cicatrice sur l'oeil gauche
L([(536,252),(548,278),(560,306)], INK, 6); L([(536,252),(548,278),(560,306)], (220,130,118), 3.6)
for t in (0.25, 0.55, 0.8):
    x = 538 + 20*t; y = 256 + 46*t; L([(x-4,y+1),(x+4,y-1)], INK, 1.2)
out = big.resize((W, H), Image.LANCZOS)
out.save('C:/DofusLocal/creations/donjons/punk/merka_original/gen/bossvieux0.png')
out.crop((440,80,660,330)).resize((660,750), Image.LANCZOS).save('C:/DofusLocal/creations/donjons/punk/merka_original/gen/visage_vieux.png')
