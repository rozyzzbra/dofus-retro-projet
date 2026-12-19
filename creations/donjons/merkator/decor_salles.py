# Reinstalle les 5 salles avec le sol et le decor d'Abrak (bibliotheque clips\gfx\o14.swf).   python -I decor_salles.py
import os, re, sys, glob, shutil, subprocess, zlib
ICI = os.path.dirname(os.path.abspath(__file__)).replace('\\', '/')
sys.path[:0] = [ICI, 'C:/DofusLocal/outils/cartes']; import mapio, cartes_abrak as A
S = 'C:/DofusLocal/creations/monde/sakai-ile/'; OUT = ICI + '/sortie/decor'; os.makedirs(OUT, exist_ok=True)
CL = ['C:/RetroClient/%s/resources/app/retroclient/' % o for o in ('overlay-local', 'dist/windows')]
# decor
sys.path.append(S); import conv
conv.style_trait = lambda *a: None          # les contours convertis font des paves : on garde les aplats seuls
_, n, erreurs, _ = conv.convertir('o17', 'o14', {str(i) for i in range(9500, 9514)}); assert n == 15 - 1 and not erreurs, (n, erreurs)
for c in CL:
    shutil.copy2(S + 'sortie/o14.swf', c + 'clips/gfx/o14.swf')
    o = c + 'clips/objects.swf'; b = open(o, 'rb').read()          # toujours partir du fichier installe : d'autres sessions y ajoutent leurs decors
    if b'[Link_o14-objects]' in (zlib.decompress(b[8:]) if b[:3] == b'CWS' else b): continue
    subprocess.run([sys.executable, '-I', S + 'patch_objects.py', o, OUT + '/objects.swf', 'o14'], check=True); shutil.copy2(OUT + '/objects.swf', o)
# salles
for m in range(16200, 16205):
    f, = glob.glob('C:/DofusLocal/serveur/game/scripts/data/maps/**/%d_*.lua' % m, recursive=True)
    t = open(f, encoding='utf-8').read()
    nom = t.split(' : ')[0].lstrip('- ')
    v = re.findall(r'^\s+(-?\d+),?$', t.split('MapDef(')[1].split(')')[0], re.M)       # id, largeur, hauteur, x, y, sousZone
    x, y, sa = map(int, v[-3:])
    A.ecrire(m, x, y, sa, A.salle(m), nom, OUT)
    g, = glob.glob(OUT + '/%d_*.lua' % m); shutil.copy2(g, f)
    for c in CL: shutil.copy2(OUT + '/%d_%sX.swf' % (m, A.DATE), c + 'data/maps/')
    print(m, nom, x, y, sa, 'installee')
