"""faire_carte.py : refait une carte Dofus Retro a partir d'une capture en MODE TACTIQUE.

Usage :
  python -I faire_carte.py <capture> <id_carte> [options]

Options :
  --essai               ne rien installer (apercu + rapport seulement)
  --grille px,py,ox,oy  forcer la grille (sinon calee automatiquement)
  --corr "B@3,27 R@13,37 o@11,39 .@2,5"
                        corrections en coordonnees de la CAPTURE (I,J du tableau "capture.txt") :
                        R/B = case de depart rouge/bleue, o = sol, # = bloc, . = rien
  --fenetre dI,dJ       forcer le decalage capture -> carte Retro

Capture : sol beige = marchable, blocs marron = obstacles (pas de ligne de vue), noir = hors carte,
cases rouges = equipe 0 (joueurs), bleues = equipe 1 (monstres).

Ce que fait l'outil :
  1. cale la grille isometrique sur les lignes du sol ; 2. lit chaque case ; 3. garde la fenetre 15x17
  qui contient TOUTES les cases de depart ; 4. bouche le bas coupe (barre video) ; 5. encode
  (pente=1, sans decor) et chiffre avec la cle de la carte ; 6. verifie ; 7. sauvegarde puis installe
  dans le serveur (Lua) et le client (overlay + dist). Rapport et apercus dans
  C:\\DofusLocal\\creations\\monde\\cartes\\<id>\\.
Le client doit afficher la carte en mode tactique : ajouter l'id a CARTES_TACTIQUES dans
C:\\RetroClient\\src\\classes\\ank\\battlefield\\Battlefield.as puis recompiler (node tools/package.mjs).
"""
import sys, os, re, glob, shutil, argparse, datetime
from collections import deque
import numpy as np
from PIL import Image, ImageDraw
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mapio import *

SERVEUR_CARTES = 'C:/DofusLocal/serveur/game/scripts/data/maps'
CLIENT_DIST = 'C:/RetroClient/dist/windows/resources/app/retroclient/data/maps'
CLIENT_OVERLAY = 'C:/RetroClient/overlay-local/resources/app/retroclient/data/maps'
SORTIE = 'C:/DofusLocal/creations/monde/cartes'
SAUVEGARDES = 'C:/DofusLocal/sauvegardes/cartes'

ap = argparse.ArgumentParser()
ap.add_argument('capture'); ap.add_argument('id', type=int)
ap.add_argument('--essai', action='store_true'); ap.add_argument('--grille'); ap.add_argument('--corr', default='')
ap.add_argument('--fenetre')
a = ap.parse_args()

dossier = os.path.join(SORTIE, str(a.id)); os.makedirs(dossier, exist_ok=True)
rapport = []
def dire(*t):
    s = ' '.join(str(x) for x in t); print(s); rapport.append(s)

# ---------------------------------------------------------------- fichiers de la carte
luas = glob.glob(SERVEUR_CARTES + '/**/%d_*.lua' % a.id, recursive=True) + glob.glob(SERVEUR_CARTES + '/%d_*.lua' % a.id)
luas = sorted(set(os.path.normpath(p) for p in luas))
if len(luas) != 1: sys.exit('Lua de la carte %d : %d trouve(s) %s' % (a.id, len(luas), luas))
LUA = luas[0]
swfs = glob.glob(CLIENT_DIST + '/%d_*.swf' % a.id)
if len(swfs) != 1: sys.exit('swf client de la carte %d : %d trouve(s)' % (a.id, len(swfs)))
SWF = swfs[0]; NOM_SWF = os.path.basename(SWF)
texte, date, key, data = lire_lua(LUA)

# ---------------------------------------------------------------- image
img = Image.open(a.capture).convert('RGB'); im = np.array(img).astype(int); H, W = im.shape[:2]
R, G, B = im[..., 0], im[..., 1], im[..., 2]
gris = im.mean(2)
masque_ui = np.zeros((H, W), bool)
masque_ui[:75, :] = True                                  # barre du haut
masque_ui[:420, :130] = True                              # icones a gauche
masque_ui[H - 170:, W - 360:] = True                      # bouton Pret / icones bas droite

def caler():
    beige = (R > 140) & (G >= 0.8 * R) & (R > B) & ~masque_ui
    ys, xs = np.where(beige)
    if len(xs) < 5000: sys.exit('pas assez de sol beige : est-ce bien une capture en mode tactique ?')
    # zone dense de sol : percentiles pour eviter les bords
    x0, x1 = np.percentile(xs, [20, 80]).astype(int); y0, y1 = np.percentile(ys, [20, 80]).astype(int)
    sel = beige[y0:y1, x0:x1]; yy, xx = np.where(sel); yy = yy + y0; xx = xx + x0
    rng = np.random.default_rng(0); k = rng.choice(len(xx), min(6000, len(xx)), replace=False)
    xs_, ys_ = xx[k].astype(float), yy[k].astype(float); val = gris[yy[k], xx[k]]
    def score(px, py, ox, oy):
        u = (xs_ - ox) / px + (ys_ - oy) / py; v = (xs_ - ox) / px - (ys_ - oy) / py
        du = np.abs(((u - 1) % 2) - 1); dv = np.abs(((v - 1) % 2) - 1)
        on = (du > 0.92) | (dv > 0.92); off = (du < 0.6) & (dv < 0.6)
        if on.sum() < 30 or off.sum() < 30: return -1e9
        return val[on].mean() - val[off].mean()
    best = None
    for px in np.arange(40, 66, 0.5):
        for r in (0.49, 0.5, 0.51, 0.52, 0.53):
            py = px * r
            for ox in np.arange(0, 2 * px, 2.0):
                for oy in np.arange(0, 2 * py, 2.0):
                    s = score(px, py, ox, oy)
                    if best is None or s > best[0]: best = (s, px, py, ox, oy)
    s, px, py, ox, oy = best; r = py / px; b2 = best
    for px2 in np.arange(px - 0.5, px + 0.51, 0.1):
        for r2 in np.arange(r - 0.01, r + 0.011, 0.0025):
            for ox2 in np.arange(ox - 2, ox + 2.1, 0.5):
                for oy2 in np.arange(oy - 2, oy + 2.1, 0.5):
                    s = score(px2, px2 * r2, ox2, oy2)
                    if s > b2[0]: b2 = (s, px2, px2 * r2, ox2, oy2)
    if b2[0] < 5: dire('ATTENTION : grille peu nette (score %.1f), verifier capture_grille.png' % b2[0])
    return b2[1:]

if a.grille: px, py, ox, oy = map(float, a.grille.split(','))
else: px, py, ox, oy = caler()
dire('grille px=%.2f py=%.3f ox=%.1f oy=%.1f  (--grille %.2f,%.3f,%.1f,%.1f)' % (px, py, ox, oy, px, py, ox, oy))

# ---------------------------------------------------------------- lecture des cases
rouge = (R > 80) & (R > 2 * G) & (R > 2 * B)
bleu = (B > 50) & (B > 2 * R) & (B > 2 * G)
def couleur(x, y, r=5):
    x, y = int(round(x)), int(round(y))
    if not (r <= x < W - r and r <= y < H - r) or masque_ui[y, x]: return None
    return np.median(im[y - r:y + r, x - r:x + r].reshape(-1, 3), 0)
def sorte(c):
    if c is None: return None
    r, g, b = c
    if max(r, g, b) < 30: return '.'
    if r > 80 and r > 2 * g and r > 2 * b: return 'R'
    if b > 50 and b > 2 * r and b > 2 * g: return 'B'
    if g / max(r, 1) < 0.75 and r > b: return '#'
    if g / max(r, 1) >= 0.8 and r > b: return 'o'
    return '?'
yy, xx = np.mgrid[0:H, 0:W]
grille, places = {}, {}
apercu = img.copy(); d = ImageDraw.Draw(apercu)
lignes = []
for J in range(-2, int(H / py) + 2):
    ligne = ''
    for I in range(-2, int(W / px) + 2):
        if (I + J) % 2: ligne += ' '; continue
        x, y = ox + I * px, oy + J * py
        k0 = sorte(couleur(x, y))
        c = k0
        if k0 in ('o', '?', '#') and (sorte(couleur(x, y - 12)) == '#' or k0 == '#'): c = '#'
        if c and c not in '.':
            grille[(I, J)] = 'o' if c in 'RB?' else c
            x0, x1, y0, y1 = max(int(x - px), 0), int(x + px), max(int(y - py), 0), int(y + py)
            m = (np.abs(xx[y0:y1, x0:x1] - x) / px + np.abs(yy[y0:y1, x0:x1] - y) / py) <= 0.8
            if m.sum():
                fr, fb = rouge[y0:y1, x0:x1][m].mean(), bleu[y0:y1, x0:x1][m].mean()
                if fr > 0.2: places[(I, J)] = 'R'
                elif fb > 0.2: places[(I, J)] = 'B'
        ligne += (places.get((I, J)) or grille.get((I, J)) or (c or ' ')) if c != '.' else '.'
        d.polygon([(x, y - py), (x + px, y), (x, y + py), (x - px, y)], outline=(255, 0, 255))
        if c and c != '.' and J % 2 == 0 and I % 4 == 0: d.text((x - 8, y - 6), '%d,%d' % (I, J), fill=(255, 255, 255))
    lignes.append('%3d %s' % (J, ligne))
for t in a.corr.split():
    v, pos = t.split('@'); I, J = map(int, pos.split(','))
    places.pop((I, J), None); grille.pop((I, J), None)
    if v in 'RB': places[(I, J)] = v; grille[(I, J)] = 'o'
    elif v in 'o#': grille[(I, J)] = v
for k, v in places.items(): grille[k] = 'o'
apercu.save(os.path.join(dossier, 'capture_grille.png'))
entete = '    ' + ''.join(str(abs(I) % 10) for I in range(-2, int(W / px) + 2))
open(os.path.join(dossier, 'capture.txt'), 'w').write('colonnes I (unites), lignes J\n' + entete + '\n' + '\n'.join(lignes) + '\n')
nr = sum(1 for v in places.values() if v == 'R'); nb = sum(1 for v in places.values() if v == 'B')
dire('capture : %d cases lues, %d rouges, %d bleues' % (len(grille), nr, nb))
if not nr or not nb: sys.exit('il manque des cases de depart (rouges ou bleues) : voir capture.txt et --corr')

# ---------------------------------------------------------------- fenetre 15x17
if a.fenetre: dI, dJ = map(int, a.fenetre.split(','))
else:
    best = None
    for dI in range(-40, 30):
        for dJ in range(-40, 30):
            if (dI + dJ) % 2: continue
            if not all(0 <= I + dI <= 28 and 0 <= J + dJ <= 32 for (I, J) in places): continue
            n = sum(1 for (I, J) in grille if 0 <= I + dI <= 28 and 0 <= J + dJ <= 32)
            if best is None or n > best[0] or (n == best[0] and abs(dJ) < abs(best[2])): best = (n, dI, dJ)
    if best is None: sys.exit('les cases de depart ne tiennent pas dans une carte 15x17')
    _, dI, dJ = best
carte = {(I + dI, J + dJ): c for (I, J), c in grille.items() if 0 <= I + dI <= 28 and 0 <= J + dJ <= 32}
pl = {(I + dI, J + dJ): c for (I, J), c in places.items()}
dire('fenetre --fenetre %d,%d : %d cases gardees sur %d' % (dI, dJ, len(carte), len(grille)))
# bas coupe par la barre video : prolonger le sol
bas = max(J for (I, J) in carte)
for J in (bas + 1, bas + 2):
    for I in range(29):
        if (I + J) % 2 == 0 and J <= 32 and (I, J) not in carte and (I, J - 2) in carte: carte[(I, J)] = 'o'
for J in range(24, 33):            # trous laisses par la barre video / l'interface
    for I in range(29):
        if (I + J) % 2 == 0 and (I, J) not in carte and (I, J - 2) in carte: carte[(I, J)] = 'o'

# ---------------------------------------------------------------- encodage
cells = [coder(False, 0, False, slope=1)] * NB_CASES
for (I, J), c in carte.items():
    cells[num(I, J)] = coder(True, 0, False) if c == '#' else coder(True, 4, True)
rouges = sorted(num(*k) for k, v in pl.items() if v == 'R')
bleues = sorted(num(*k) for k, v in pl.items() if v == 'B')

# ---------------------------------------------------------------- verifications
ok = lambda n: info(cells[n])['mov'] > 0
erreurs = []
if any(info(c)['active'] and info(c)['slope'] != 1 for c in cells): erreurs.append('pente != 1')
for n in rouges + bleues:
    if not ok(n): erreurs.append('case de depart %d non marchable' % n)
dist = {rouges[0]: 0}; f = deque([rouges[0]])
while f:
    n = f.popleft()
    for m in voisins(n):
        if m not in dist and ok(m): dist[m] = dist[n] + 1; f.append(m)
coupees = [n for n in rouges + bleues if n not in dist]
if coupees: erreurs.append('cases de depart non reliees a pied : %s' % coupees)
marchables = sum(ok(n) for n in range(NB_CASES))
bx = np.mean([xy(n)[0] for n in bleues]); by = np.mean([xy(n)[1] for n in bleues])
groupe = min((n for n in dist if n not in rouges + bleues), key=lambda n: (xy(n)[0] - bx) ** 2 + (xy(n)[1] - by) ** 2)
arrivee = rouges[0]

aff = []
for J in range(33):
    aff.append('%2d ' % J + ''.join((('R' if num(I, J) in rouges else 'B' if num(I, J) in bleues else carte.get((I, J), '.'))
                                     if (I + J) % 2 == 0 else ' ') for I in range(29)))
open(os.path.join(dossier, 'carte.txt'), 'w').write('\n'.join(aff) + '\n')
print('\n'.join(aff))
dire('marchables %d (dont %d relies), blocs %d' % (marchables, len(dist), sum(1 for v in carte.values() if v == '#')))
dire('rouges (equipe 0)', rouges, '| bleues (equipe 1)', bleues)
dire('suggestion : arrivee %d, groupe de monstres %d' % (arrivee, groupe))
# apercu de la carte Retro
ap_img = Image.new('RGB', (29 * 26 + 30, 33 * 13 + 30), (0, 0, 0)); d2 = ImageDraw.Draw(ap_img)
for n in range(NB_CASES):
    x, y = xy(n); i = info(cells[n])
    if not i['active']: continue
    col = (200, 40, 40) if n in rouges else (40, 60, 220) if n in bleues else (190, 170, 120) if i['mov'] else (110, 70, 40)
    cx, cy = 15 + x * 26 + 13, 15 + y * 13 + 7
    d2.polygon([(cx, cy - 7), (cx + 13, cy), (cx, cy + 7), (cx - 13, cy)], fill=col, outline=(60, 60, 60))
ap_img.save(os.path.join(dossier, 'carte.png'))
if erreurs:
    dire('ERREURS :', '; '.join(erreurs)); open(os.path.join(dossier, 'rapport.txt'), 'w').write('\n'.join(rapport) + '\n'); sys.exit(1)

# ---------------------------------------------------------------- ecriture
neuf = chiffrer(''.join(cells), key)
neuf = neuf.lower() if data == data.lower() else neuf.upper()
pos = coder_pos(rouges) + '|' + coder_pos(bleues)
texte2 = texte.replace(data, neuf)
if 'map.positions' in texte2: texte2 = re.sub(r'map\.positions = "[^"]*"', 'map.positions = "%s"' % pos, texte2)
else: texte2 = texte2.rstrip('\n') + '\n\nmap.positions = "%s"\n' % pos
open(os.path.join(dossier, os.path.basename(LUA)), 'w', encoding='utf-8', newline='').write(texte2)
remplacer_swf(SWF, data, neuf, os.path.join(dossier, NOM_SWF))
# relecture
t3, _, k3, d3 = lire_lua(os.path.join(dossier, os.path.basename(LUA)))
assert dechiffrer(d3, k3) == ''.join(cells), 'relecture du Lua differente'
dire('fichiers prets dans', dossier)

if a.essai:
    dire('--essai : rien installe')
else:
    sauv = os.path.join(SAUVEGARDES, str(a.id), datetime.datetime.now().strftime('%Y%m%d-%H%M%S')); os.makedirs(sauv)
    shutil.copy(LUA, sauv); shutil.copy(SWF, sauv)
    ov = os.path.join(CLIENT_OVERLAY, NOM_SWF)
    if os.path.exists(ov): shutil.copy(ov, os.path.join(sauv, 'overlay_' + NOM_SWF))
    shutil.copy(os.path.join(dossier, os.path.basename(LUA)), LUA)
    os.makedirs(CLIENT_OVERLAY, exist_ok=True)
    shutil.copy(os.path.join(dossier, NOM_SWF), ov); shutil.copy(os.path.join(dossier, NOM_SWF), SWF)
    dire('INSTALLE (sauvegarde : %s). Serveur : redemarrer. Client : relancer (+ id dans CARTES_TACTIQUES).' % sauv)
open(os.path.join(dossier, 'rapport.txt'), 'w').write('\n'.join(rapport) + '\n')
