"""faire_zone.py : fabrique une zone de neige ORIGINALE complete (cartes Retro reliees entre elles) depuis un tableau.

  1. python -I faire_zone.py plan <dossier> --nom "Ma zone" --cartes 20 --id 17000 --x 60 --y -60
         dessine un plan au hasard et ecrit <dossier>/plan.csv (a retoucher dans un tableur)
  2. python -I faire_zone.py generer <dossier>
         ecrit <dossier>/sortie/ : Lua serveur, swf client, lang.txt, apercu.png, puis controle tout
  3. python -I faire_zone.py installer <dossier> --vers <sous_dossier> [--essai]
         refuse s'il y a une erreur ou si une carte existe deja ; --essai n'ecrit rien

plan.csv (separateur ;) : id;x;y;nom;ambiance;graine;groupes
  ambiance : foret, clairiere, lac, rochers, place
  graine   : changer ce nombre redessine seulement cette carte
  groupes  : nombre de groupes de monstres (0 = aucun)
Deux cartes cote a cote dans le plan sont reliees automatiquement, aller et retour.
Aucune carte existante n'est lue comme modele de disposition : tout est dessine par le script, avec les decors du client.
"""
import sys, os, csv, glob, heapq, json, random, re, shutil, struct, zlib, argparse
from collections import deque
CARTES = 'C:/DofusLocal/outils/cartes'
sys.path.insert(0, CARTES)
import d3_carte as base
from mapio import lire_lua, chiffrer, dechiffrer, info, decoder_pos

P, CASE, N, v4, v8 = base.P, base.CASE, base.N, base.v4, base.v8
SOLEIL = 1030
COLS = ['id', 'x', 'y', 'nom', 'ambiance', 'graine', 'groupes']
# densite d'obstacles, taille des massifs, decors
AMBIANCES = {
    'foret':     (.30, 5, base.SAPINS),
    'clairiere': (.12, 3, base.SAPINS),
    'lac':       (.10, 3, base.SAPINS),
    'rochers':   (.24, 4, base.BLOCS + base.CRISTAUX),
    'place':     (.05, 2, base.CRISTAUX),
}
# direction : (dx, dy, cases de sortie, case d'arrivee quand on ENTRE par ce cote, direction opposee)
DIRS = {
    'N': (0, -1, [CASE[(i, 3)] for i in (11, 13, 15, 17)], CASE[(15, 9)], 'S'),
    'S': (0, 1, [CASE[(i, 29)] for i in (11, 13, 15, 17)], CASE[(15, 23)], 'N'),
    'O': (-1, 0, [CASE[(2, j)] for j in (12, 14, 16, 18, 20)], CASE[(8, 16)], 'E'),
    'E': (1, 0, [CASE[(26, j)] for j in (12, 14, 16, 18, 20)], CASE[(20, 16)], 'O'),
}
ZONE = {n for n, (i, j) in enumerate(P) if 2 <= i <= 26 and 3 <= j <= 29}   # cases cliquables


# ---------------------------------------------------------------- plan
def faire_plan(a):
    f = a.dossier + '/plan.csv'
    if os.path.exists(f) and not a.force: sys.exit('%s existe deja (--force pour le refaire)' % f)
    r = random.Random(a.graine)
    pris = [(a.x, a.y)]
    while len(pris) < a.cartes:
        libres = {(x + dx, y + dy) for x, y in pris for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))} - set(pris)
        # forme compacte mais irreguliere
        notes = [(sum((x + dx, y + dy) in pris for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))) + r.random() * 2, (x, y))
                 for x, y in sorted(libres)]
        pris.append(max(notes)[1])
    lignes = []
    for k, (x, y) in enumerate(pris):
        amb = 'place' if k == 0 else r.choices(['foret', 'clairiere', 'lac', 'rochers'], [4, 3, 2, 3])[0]
        lignes.append(dict(id=a.id + k, x=x, y=y, nom='%s %d' % (a.nom, k + 1), ambiance=amb,
                           graine=r.randrange(1, 10000), groupes=0))
    os.makedirs(a.dossier, exist_ok=True)
    with open(f, 'w', encoding='utf-8-sig', newline='') as h:
        w = csv.DictWriter(h, COLS, delimiter=';'); w.writeheader(); w.writerows(lignes)
    print('%d cartes ecrites dans %s' % (len(lignes), f))


def lire_plan(dossier):
    with open(dossier + '/plan.csv', encoding='utf-8-sig', newline='') as h:
        L = list(csv.DictReader(h, delimiter=';'))
    pb = []
    for i, l in enumerate(L, 2):
        try:
            for c in ('id', 'x', 'y', 'graine', 'groupes'): l[c] = int(l[c])
        except (KeyError, TypeError, ValueError): pb.append('ligne %d : nombre manquant ou invalide' % i); continue
        if l.get('ambiance') not in AMBIANCES: pb.append('ligne %d : ambiance inconnue "%s"' % (i, l.get('ambiance')))
        l['nom'] = re.sub(r'[\r\n"()]', ' ', l.get('nom') or '')
    if not pb:
        if len({l['id'] for l in L}) != len(L): pb.append('id en double')
        if len({(l['x'], l['y']) for l in L}) != len(L): pb.append('deux cartes a la meme position')
    if not L: pb.append('plan vide')
    if pb: sys.exit('plan.csv a corriger :\n  ' + '\n  '.join(pb))
    return L


# ---------------------------------------------------------------- dessin d'une carte
def chemin(a, b, interdit, r):
    """plus court chemin avec poids au hasard : donne des sentiers sinueux"""
    poids = {n: 1 + r.random() * 3 for n in ZONE}
    vu = {}; tas = [(0, a, None)]
    while tas:
        d, n, pere = heapq.heappop(tas)
        if n in vu: continue
        vu[n] = pere
        if n == b: break
        for v in v4(n):
            if v in ZONE and v not in vu and v not in interdit: heapq.heappush(tas, (d + poids[v], v, n))
    if b not in vu: return None
    out = []
    while b is not None: out.append(b); b = vu[b]
    return out


def parcours(depart, walk):
    dist = {depart: 0}; f = deque([depart])
    while f:
        n = f.popleft()
        for v in v4(n):
            if v in walk and v not in dist: dist[v] = dist[n] + 1; f.append(v)
    return dist


def dessiner(l, sorties):
    r = random.Random('%d-%d' % (l['id'], l['graine']))
    densite, taille, decors = AMBIANCES[l['ambiance']]
    reserve = set()
    for d in sorties: reserve |= set(DIRS[d][2]) | {DIRS[d][3]} | set(v8(DIRS[d][3]))
    lac = set()
    if l['ambiance'] == 'lac':
        cx, cy, rx, ry = r.randint(11, 17), r.randint(13, 19), r.uniform(4, 6), r.uniform(4, 6)
        lac = {n for n in ZONE if ((P[n][0] - cx) / rx) ** 2 + ((P[n][1] - cy) / ry) ** 2 < 1} - reserve
    milieu = [n for n in ZONE - lac if 8 <= P[n][0] <= 20 and 9 <= P[n][1] <= 23]
    centre = r.choice(sorted(milieu))
    sentier = {centre}
    for d in sorties:
        for cible in [DIRS[d][3]]:
            c = chemin(cible, centre, lac, r)
            if c is None: raise RuntimeError('sentier bloque par le lac')
            sentier |= set(c)
        for s in DIRS[d][2]: sentier |= set(chemin(s, DIRS[d][3], lac, r) or [])
    sentier |= {v for n in sentier for v in v4(n)} & ZONE - lac      # sentier plus large
    libres = ZONE - sentier - lac - reserve
    blocs = {n for n in libres if P[n][0] in (2, 3, 25, 26) or P[n][1] in (3, 4, 28, 29)}
    vise = len(blocs) + int(densite * len(libres)); reste = sorted(libres - blocs)
    while reste and len(blocs) < vise:
        massif = {r.choice(reste)}
        while len(massif) < r.randint(1, taille):
            bord = sorted({v for n in massif for v in v8(n)} & set(reste) - massif)
            if not bord: break
            massif.add(r.choice(bord))
        blocs |= massif; reste = sorted(set(reste) - massif)
    walk = ZONE - blocs - lac
    ok = set(parcours(centre, walk)); blocs |= walk - ok; walk = ok

    C = [dict(active=1, los=1, grot=0, level=7, mov=0, ground=0, slope=1, gflip=0,
              o1=0, o1rot=0, o1flip=0, o2flip=0, o2int=0, o2=0) for _ in range(N)]
    for n in range(N):
        if n in walk:
            C[n]['mov'] = 4
            if r.random() < .12: C[n].update(o1=r.choice(base.NEIGE_SOL), o1flip=r.randint(0, 1))
        elif n in lac: C[n]['ground'] = base.GLACE
        else:
            C[n]['los'] = 0
            if n in blocs or r.random() < .55: C[n].update(o2=r.choice(decors), o2flip=r.randint(0, 1))
    trig = {}
    for d, cible in sorties.items():
        cases = DIRS[d][2]
        for n in cases: trig[n] = (cible, DIRS[DIRS[d][4]][3])
        m = cases[len(cases) // 2]; C[m].update(o1=0, o2=SOLEIL, o2flip=0)

    # departs de combat : deux zones a bonne distance, 8 cases chacune
    place = sorted(walk - set(trig))
    meilleur = None
    for _ in range(60):
        a = r.choice(place); da = parcours(a, walk)
        b = r.choice(place)
        note = -abs(da.get(b, 99) - 11)
        if meilleur is None or note > meilleur[0]: meilleur = (note, a, b)
    _, a, b = meilleur
    da, db = parcours(a, walk), parcours(b, walk)
    pj = sorted([n for n in place if da[n] < db[n]], key=lambda n: (da[n], n))[:8]
    pm = sorted([n for n in place if db[n] < da[n]], key=lambda n: (db[n], n))[:8]
    if len(pj) < 8 or len(pm) < 8 or len(walk) < 110: raise RuntimeError('carte trop serree')
    return dict(C=C, walk=walk, lac=lac, trig=trig, p_j=sorted(pj), p_m=sorted(pm))


# ---------------------------------------------------------------- ecriture
def ecrire(l, g, sa, dossier):
    _, date, key, data_src = lire_lua(base.SRC_LUA)     # enveloppe technique (cle + swf vide), cases toutes remplacees
    b = open(base.SRC_SWF, 'rb').read(); u = bytearray(b[:8] + zlib.decompress(b[8:]))
    clair = ''.join(base.enc(c) for c in g['C'])
    data = chiffrer(clair, key).lower()
    assert len(clair) == 10 * N and len(data) == len(data_src) and u.count(data_src.encode()) == 1
    trig = ',\n'.join('    [%d] = moveEndTeleport(%d, %d)' % (n, c, k) for n, (c, k) in sorted(g['trig'].items()))
    lua = ('-- %s : generee par C:\\DofusLocal\\outils\\zone\\faire_zone.py, carte originale\n'
           'local map = MapDef(\n        %d,\n        "%s",\n        "%s",\n        "%s",\n        15,\n        17,\n        %d,\n        %d,\n        %d\n)\n\n'
           'map.positions = "%s|%s"\nmap.capabilities = 98\nmap.mobGroupsCount = %d\nmap.mobGroupsMaxSize = %d\n'
           % (l['nom'], l['id'], date, key, data, l['x'], l['y'], sa, base.code(g['p_j']), base.code(g['p_m']),
              l['groupes'], 8 if l['groupes'] else 0))
    if trig: lua += '\nmap.onMovementEnd = {\n%s\n}\n' % trig
    open('%s/%d_%d_%d.lua' % (dossier, l['id'], l['x'], l['y']), 'w', encoding='utf-8', newline='\n').write(lua)
    i = u.index(data_src.encode()); u[i:i + len(data)] = data.encode()
    change = 0
    for _, v in base.pushes(bytes(u)):
        if len(v) == 2 and v[0][1] == 'c8' and v[0][2] == 5 and v[1][1] == 'i' and v[1][2] == 9950:
            u[v[1][0]:v[1][0] + 4] = struct.pack('<i', l['id']); change += 1
    assert change == 1, 'id de carte trouve %d fois dans le swf' % change
    open('%s/%d_%sX.swf' % (dossier, l['id'], date), 'wb').write(
        b'CWS' + bytes(u[3:8]) + zlib.compress(bytes(u[8:]), 9))


def apercu(L, G, chemin_png):
    from PIL import Image, ImageDraw
    e = 8; lg, ht = 30 * e, 18 * e
    x0, y0 = min(l['x'] for l in L), min(l['y'] for l in L)
    W, H = max(l['x'] for l in L) - x0 + 1, max(l['y'] for l in L) - y0 + 1
    im = Image.new('RGB', (W * (lg + 10) + 10, H * (ht + 24) + 10), (28, 34, 44)); d = ImageDraw.Draw(im)
    for l in L:
        g = G[l['id']]; ox = 10 + (l['x'] - x0) * (lg + 10); oy = 20 + (l['y'] - y0) * (ht + 24)
        d.text((ox, oy - 14), '%d  %s' % (l['id'], l['ambiance']), fill=(230, 235, 240))
        for n, (i, j) in enumerate(P):
            x, y = ox + (i + 1) * e, oy + (j + 1) * e // 2
            coul = ((250, 200, 60) if n in g['trig'] else (225, 90, 80) if n in g['p_j'] else (80, 120, 230) if n in g['p_m']
                    else (236, 242, 248) if n in g['walk'] else (130, 200, 230) if n in g['lac'] else (62, 92, 84))
            d.polygon([(x - e, y), (x, y - e // 2), (x + e, y), (x, y + e // 2)], fill=coul)
    im.save(chemin_png)


# ---------------------------------------------------------------- controle (relit les fichiers ecrits)
def controler(L, dossier):
    err = []; cartes = {}
    gfx = json.load(open(CARTES + '/gfx_ids.json')); sols, objets = set(gfx['sols']), set(gfx['objets'])
    for l in L:
        f = '%s/%d_%d_%d.lua' % (dossier, l['id'], l['x'], l['y'])
        if not os.path.exists(f): err.append('%d : Lua absent (relancer generer)' % l['id']); continue
        t, date, key, data = lire_lua(f); clair = dechiffrer(data, key)
        c = [info(clair[i:i + 10]) for i in range(0, len(clair), 10)]
        b = open('%s/%d_%sX.swf' % (dossier, l['id'], date), 'rb').read()
        if zlib.decompress(b[8:]).count(data.encode()) != 1: err.append('%d : swf different du Lua' % l['id'])
        cartes[l['id']] = (t, c, {n for n in range(N) if c[n]['mov'] > 0})
    for mid, (t, c, walk) in cartes.items():
        if len(c) != N or any(x['active'] and x['slope'] != 1 for x in c): err.append('%d : cases ou pente invalides' % mid)
        manque = ({x['ground'] for x in c} - sols | {x[o] for x in c for o in ('obj1', 'obj2')} - objets) - {0}
        if manque: err.append('%d : decors absents du client %s' % (mid, sorted(manque)))
        e0, e1 = map(decoder_pos, re.search(r'positions = "(.*?)\|(.*?)"', t).groups())
        lies = set(parcours(e0[0], walk))
        if len(set(e0 + e1)) != 16 or not set(e0 + e1) <= lies: err.append('%d : cases de depart invalides' % mid)
        sorties = [tuple(map(int, s)) for s in re.findall(r'\[(\d+)\] = moveEndTeleport\((\d+), (\d+)\)', t)]
        for n, cible, k in sorties:
            if n not in lies: err.append('%d : sortie %d inaccessible' % (mid, n))
            if cible not in cartes: err.append('%d : sortie vers carte absente %d' % (mid, cible)); continue
            t2, _, w2 = cartes[cible]
            if k not in w2: err.append('%d : arrivee %d bloquee sur %d' % (mid, k, cible))
            if re.search(r'\[%d\] = moveEndTeleport' % k, t2): err.append('%d : arrivee sur une sortie de %d' % (mid, cible))
            if 'moveEndTeleport(%d,' % mid not in t2: err.append('%d : pas de retour depuis %d' % (mid, cible))
    if cartes:     # toute la zone se parcourt depuis la premiere carte
        vu = {L[0]['id']}; f = deque(vu)
        while f:
            for s in re.findall(r'moveEndTeleport\((\d+),', cartes.get(f.popleft(), ('',))[0]):
                if int(s) not in vu: vu.add(int(s)); f.append(int(s))
        if set(cartes) - vu: err.append('cartes isolees : %s' % sorted(set(cartes) - vu))
    return err


def deja_pris(L):
    """ids ou fichiers deja utilises par le serveur ou le client"""
    ids = {l['id'] for l in L}; out = set()
    for m in [base.SERVEUR_CARTES + '/**/*.lua', base.CLIENT_DIST + '/*.swf', base.CLIENT_OVERLAY + '/*.swf']:
        for f in glob.glob(m, recursive=True):
            k = os.path.basename(f).split('_')[0]
            if k.isdigit() and int(k) in ids: out.add(int(k))
    return sorted(out)


def generer(a):
    L = lire_plan(a.dossier); sortie = a.dossier + '/sortie'
    os.makedirs(sortie, exist_ok=True)
    for f in glob.glob(sortie + '/*_*.lua') + glob.glob(sortie + '/*_*X.swf'): os.remove(f)   # anciens fichiers generes
    pos = {(l['x'], l['y']): l['id'] for l in L}; G = {}; lang = []
    for l in L:
        s = {d: pos[(l['x'] + v[0], l['y'] + v[1])] for d, v in DIRS.items() if (l['x'] + v[0], l['y'] + v[1]) in pos}
        g0 = l['graine']
        for essai in range(50):       # dessin rate : graine suivante
            try: l['graine'] = g0 + essai * 10007; g = dessiner(l, s); break
            except RuntimeError as e: raison = e
        else: sys.exit('carte %d impossible a dessiner : %s' % (l['id'], raison))
        G[l['id']] = g; ecrire(l, g, a.sa, sortie)
        lang.append('o.m[%d] = {x:%d,y:%d,sa:%d,p1:"%s",p2:"%s",o:true,ep:2};'
                    % (l['id'], l['x'], l['y'], a.sa_client, base.code(g['p_j']), base.code(g['p_m'])))
        print('%d (%d,%d) %-9s sorties %-4s %d cases marchables' % (l['id'], l['x'], l['y'], l['ambiance'], ''.join(s), len(g['walk'])))
    open(sortie + '/lang.txt', 'w', encoding='utf-8').write('\n'.join(lang) + '\n')
    apercu(L, G, sortie + '/apercu.png')
    err = controler(L, sortie); pris = deja_pris(L)
    for e in err: print('ERREUR', e)
    if pris: print('ATTENTION ids deja utilises :', pris)
    print('=> %d cartes, %d erreur(s). Apercu : %s/apercu.png' % (len(L), len(err), sortie))
    return 1 if err else 0


def installer(a):
    L = lire_plan(a.dossier); sortie = a.dossier + '/sortie'
    if not re.fullmatch(r'[\w-]+', a.vers): sys.exit('--vers : un simple nom de dossier')
    err = controler(L, sortie); pris = deja_pris(L)
    if pris: err.append('ids deja utilises : %s' % pris)
    if err: print('\n'.join('ERREUR ' + e for e in err)); return 1
    copies = [(f, '%s/%s/%s' % (base.SERVEUR_CARTES, a.vers, os.path.basename(f)))
              for l in L for f in glob.glob('%s/%d_*.lua' % (sortie, l['id']))]
    copies += [(f, d + '/' + os.path.basename(f)) for l in L for f in glob.glob('%s/%d_*X.swf' % (sortie, l['id']))
               for d in (base.CLIENT_DIST, base.CLIENT_OVERLAY)]
    print('%d fichiers %s' % (len(copies), 'seraient copies (essai, rien ecrit)' if a.essai else 'a copier'))
    if a.essai: return 0
    for s, d in copies: os.makedirs(os.path.dirname(d), exist_ok=True); shutil.copy2(s, d)
    ids = sorted(l['id'] for l in L)
    print('Cartes copiees. Reste : ajouter sortie/lang.txt aux textes client, recompiler, relancer serveur et client.')
    print('Controle : python -I %s/verifier_carte.py %s' % (CARTES, ' '.join(map(str, ids))))
    return 0


if __name__ == '__main__':
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = ap.add_subparsers(dest='cmd', required=True)
    p = sp.add_parser('plan'); p.add_argument('dossier'); p.add_argument('--nom', default='Zone')
    p.add_argument('--cartes', type=int, default=5); p.add_argument('--id', type=int, required=True)
    p.add_argument('--x', type=int, required=True); p.add_argument('--y', type=int, required=True)
    p.add_argument('--graine', type=int, default=1); p.add_argument('--force', action='store_true')
    p = sp.add_parser('generer'); p.add_argument('dossier')
    p.add_argument('--sa', type=int, default=320, help='sous-zone serveur')
    p.add_argument('--sa-client', type=int, default=320, help='sous-zone client (nom affiche)')
    p = sp.add_parser('installer'); p.add_argument('dossier'); p.add_argument('--vers', required=True)
    p.add_argument('--essai', action='store_true')
    a = ap.parse_args(); a.dossier = a.dossier.replace('\\', '/').rstrip('/')
    sys.exit({'plan': faire_plan, 'generer': generer, 'installer': installer}[a.cmd](a))
