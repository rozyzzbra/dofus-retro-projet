# Carte du monde principale (celle d'origine + les iles d'Abrak presentes sur le serveur : Sakai, Vulkania) + icones des nouveaux donjons.
#   python -I generer.py             -> sortie\0.swf, sortie\LangCarte.as, sortie\apercu.png ; n'installe rien
#   python -I generer.py --vraiment  -> sauvegarde puis installe (client seulement) et recompile
import sys, os, io, re, glob, struct, zlib, shutil, subprocess, datetime, tempfile
sys.path[:0] = ['C:/DofusLocal/outils/d3/pylib', 'C:/DofusLocal/creations/donjons/punk/swf']
from swfgen import tag, rect, matrix, nbs, Bits
from PIL import Image, ImageChops

R = 'C:/DofusLocal'; ICI = R + '/creations/monde/carte_monde'; S = ICI + '/sortie'; C = 'C:/RetroClient'
TUILES = 'C:/extraction/recup/assets/worldmap/0'
CLIPS = [C + '/overlay-local/resources/app/retroclient/clips/maps', C + '/dist/windows/resources/app/retroclient/clips/maps']
TR = C + '/src/classes/dofus/utils/DofusTranslator.as'

# id DU, nom, niveau, sous-zone, cartes d'entree (icone), salles
DONJONS = [
    (201, 'Serre du Royalmouth', 120, 617, [16002]),
    (202, 'Antichambre des Gloursons', 190, 752, [16018]),
    (203, 'Cavernes du Kolosso', 190, 624, [16028]),
    (204, 'Aquadôme de Merkator', 200, 807, [29705]),
    (205, 'Mine abandonnée de Sakaï', 190, 653, [32384]),
]


def forme(sid, bid, w, h):
    X, Y = w * 20, h * 20
    out = bytearray(struct.pack('<H', sid)) + rect(0, X, 0, Y)
    out += bytes([1, 0x41]) + struct.pack('<H', bid) + matrix(20, 0, 0, 20, 0, 0) + bytes([0])
    b = Bits(); b.u(1, 4); b.u(0, 4)
    b.u(0, 1); b.u(0, 1); b.u(0, 1); b.u(1, 1); b.u(0, 1); b.u(1, 1)
    b.u(1, 5); b.s(0, 1); b.s(0, 1); b.u(1, 1)
    for dx, dy in ((X, 0), (0, Y), (-X, 0), (0, -Y)):
        n = max(nbs(dx if dx else dy), 2)
        b.u(1, 1); b.u(1, 1); b.u(n - 2, 4); b.u(0, 1)
        if dx: b.u(0, 1); b.s(dx, n)
        else: b.u(1, 1); b.s(dy, n)
    b.u(0, 6)
    return tag(32, bytes(out + b.bytes()))


# iles d'Abrak qui existent sur le serveur : (X min, X max, Y min, Y max) en coordonnees du jeu
ILES = {'Sakai': (-61, -40, -49, -20), 'Vulkania': (-80, -42, 19, 60)}


def origine():
    """Tuiles de la carte d'origine du client (origine\\0.swf), rendues par ffdec."""
    d = tempfile.mkdtemp()
    subprocess.run([R + '/outils/jdk/bin/java.exe', '-jar', R + '/outils/ffdec/ffdec.jar', '-export', 'sprite', d, ICI + '/origine/0.swf'],
                   check=True, capture_output=True)
    o = {}
    for x in glob.glob(d + '/DefineSprite*'):
        m = re.search(r'_(-?\d+)_(-?\d+)$', x)
        o[int(m[1]), int(m[2])] = Image.open(glob.glob(x + '/*.png')[0]).convert('RGBA').crop((0, 0, 600, 345))
    shutil.rmtree(d)
    return o


def carte():
    tags = [tag(9, bytes([0x9d, 0xc7, 0xc8]))]; nid = 1; tuiles = origine()
    for f in glob.glob(TUILES + '/*.png'):                  # tuiles que l'origine n'a pas, autour des iles
        m = re.match(r'(-?\d+)_(-?\d+)\.png$', os.path.basename(f))
        if not m or (int(m[1]), int(m[2])) in tuiles: continue
        c, r = int(m[1]), int(m[2])
        if any(x0 * 40 < c * 600 + 600 and x1 * 40 > c * 600 and y0 * 23 < r * 345 + 345 and y1 * 23 > r * 345 for x0, x1, y0, y1 in ILES.values()):
            tuiles[c, r] = Image.new('RGBA', (600, 345))
    for (c, r), t in sorted(tuiles.items()):
        px, py = c * 600, r * 345
        for x0, x1, y0, y1 in ILES.values():                # 40 x 23 pixels par carte
            boite = (max(x0 * 40 - px, 0), max(y0 * 23 - py, 0), min(x1 * 40 - px, 600), min(y1 * 23 - py, 345))
            if boite[0] >= boite[2] or boite[1] >= boite[3]: continue
            ab = Image.open('%s/%d_%d.png' % (TUILES, c, r)).convert('RGBA').resize((600, 345), Image.LANCZOS)
            t.alpha_composite(ab.crop(boite), boite[:2])
        a = t.getchannel('A')
        rvb = Image.merge('RGB', [ImageChops.multiply(x, a) for x in t.split()[:3]])     # JPEG3 : couleurs premultipliees
        buf = io.BytesIO(); rvb.save(buf, 'JPEG', quality=92)
        bid, sid, spr = nid, nid + 1, nid + 2; nid += 3
        tags.append(tag(35, struct.pack('<HI', bid, len(buf.getvalue())) + buf.getvalue() + zlib.compress(a.tobytes(), 9), long=True))
        tags.append(forme(sid, bid, 600, 345))
        tags.append(tag(39, struct.pack('<HH', spr, 1) + tag(26, struct.pack('<BHH', 0x06, 1, sid) + bytes([0])) + tag(1, b'') + tag(0, b'')))
        tags.append(tag(56, struct.pack('<HH', 1, spr) + ('%d_%d' % (c, r)).encode() + b'\0'))
    body = rect(0, 600 * 20, 0, 345 * 20) + struct.pack('<HH', 24 << 8, 1) + b''.join(tags) + tag(1, b'') + tag(0, b'')
    open(S + '/0.swf', 'wb').write(b'CWS' + bytes([8]) + struct.pack('<I', 8 + len(body)) + zlib.compress(body, 9))
    xs = [k[0] for k in tuiles]; ys = [k[1] for k in tuiles]
    ap = Image.new('RGB', ((max(xs) - min(xs) + 1) * 200, (max(ys) - min(ys) + 1) * 115), (20, 30, 40))
    for (c, r), t in tuiles.items():
        v = t.resize((200, 115)); ap.paste(v, ((c - min(xs)) * 200, (r - min(ys)) * 115), v)
    ap.save(S + '/apercu.png')
    return len(tuiles)


def lang():
    q = lambda t: t.replace('\\', '\\\\').replace('"', '\\"')
    du = ['         o[%d] = {n:"%s",lvl:%d,sba:%d,m:{}};' % (i, q(n), l, s) for i, n, l, s, _ in DONJONS]
    hi = ['         dofus.LangCarte.indice(o,%d,%d);' % (i, m) for i, _, _, _, ms in DONJONS for m in ms]
    hi += ['         dofus.LangCarte.bateau(o,"Bateau vers Sakaï",9467);']
    ma = ['      if(sKey == "MA" && o.m != undefined && o.m[29705] == undefined)', '      {',
          '         o.m[29705] = {x:20,y:22,sa:32,p1:"",p2:"",ep:1};', '      }']
    open(S + '/LangCarte.as', 'w', encoding='utf-8', newline='\n').write('\n'.join(
        ['// Icones des nouveaux donjons sur la carte du monde. Genere par C:\\DofusLocal\\creations\\monde\\carte_monde\\generer.py',
         'class dofus.LangCarte', '{', '   function LangCarte()', '   {', '   }', '   static function appliquer(sKey, o)', '   {',
         '      if(o == undefined || o == null)', '      {', '         return undefined;', '      }',
         '      if(sKey == "DU" && o[201] == undefined)', '      {'] + du + ['      }',
         '      if(sKey == "HI")', '      {'] + hi + ['      }'] + ma + ['      return undefined;', '   }',
         '   static function bateau(a, sNom, nCarte)', '   {', '      var i = 0;', '      while(i < a.length)', '      {',
         '         if(a[i].n == sNom && a[i].m == nCarte)', '         {', '            return undefined;', '         }',
         '         i = i + 1;', '      }', '      a.push({n:sNom,c:4,g:413,m:nCarte});', '      return undefined;', '   }',
         '   static function indice(a, nDonjon, nCarte)', '   {', '      var i = 0;', '      while(i < a.length)', '      {',
         '         if(a[i].n == nDonjon && a[i].m == nCarte)', '         {', '            return undefined;', '         }',
         '         i = i + 1;', '      }', '      a.push({n:nDonjon,c:6,g:422,m:nCarte});', '      return undefined;', '   }', '}']) + '\n')


def installer():
    sv = R + '/sauvegardes/installs/%s-carte-monde' % datetime.datetime.now().strftime('%Y%m%d-%H%M%S'); os.makedirs(sv)
    for k, d in zip(('overlay', 'dist'), CLIPS):
        if os.path.exists(d + '/0.swf'): shutil.copy2(d + '/0.swf', sv + '/0-%s.swf' % k)
    shutil.copy2(TR, sv + '/DofusTranslator.as')
    print('sauvegarde :', sv)
    for d in CLIPS: shutil.copy2(S + '/0.swf', d + '/0.swf')
    shutil.copy2(S + '/LangCarte.as', C + '/src/classes/dofus/LangCarte.as')
    t = open(TR, 'rb').read(); a = b'dofus.LangVulkania.appliquer(sKey,_loc7_);'; n = b'dofus.LangCarte.appliquer(sKey,_loc7_);'
    if n not in t:
        assert t.count(a) == 1
        nl = b'\r\n' if b'\r\n' in t else b'\n'
        ind = t[t.rfind(b'\n', 0, t.index(a)) + 1:t.index(a)]
        open(TR, 'wb').write(t.replace(a, a + nl + ind + n))
    r = subprocess.run('node tools/package.mjs', cwd=C, shell=True, capture_output=True, text=True, errors='replace')
    print(r.stdout[-800:] + r.stderr[-800:]); assert r.returncode == 0


os.makedirs(S, exist_ok=True)
print('tuiles :', carte()); lang(); print('sortie :', S)
if '--vraiment' in sys.argv: installer()
