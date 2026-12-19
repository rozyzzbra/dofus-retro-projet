"""d3_carte.py : convertit une carte de COMBAT Dofus 3 en carte Dofus Retro (cases, obstacles, placements).
Repris de C:\\DofusLocal\\creations\\donjons\\frigost\\royalmouth\\generer.py (convertir / ecrire_carte), en outil general.

Usage :
  python -I d3_carte.py <id_d3> <id_retro> --x -84 --y -49 [--sa 320] [--theme neige|tactique] [--nom "Salle 1"]
                        [--sortie DOSSIER] [--json map_<id>.json] [--installer DOSSIER_SERVEUR]
  --json      : carte Dofus 3 deja extraite (sinon lue via le cache d3 : outils\\d3\\cache\\cartes_index.json)
  --theme     : neige = sapins / cristaux / glace de Nowel (comme le Royalmouth) ; tactique = sans decor
                (ajouter alors l'id a CARTES_TACTIQUES dans Battlefield.as)
  --installer : sous-dossier de scripts\\data\\maps\\ (ex. frigost) -> sauvegarde puis installe Lua + swf (overlay + dist)
Sans --installer : n'installe rien, ecrit dans --sortie (defaut C:\\DofusLocal\\creations\\monde\\cartes\\<id_retro>\\).
Affiche : decalage, cases marchables, placements, arrivee conseillee (1er placement joueurs), case du groupe
(1er placement monstres) et la ligne a mettre dans le Lang client (o.m[...] : coordonnees, sous-zone, placements).
Lancer ensuite verifier_carte.py <id_retro>.
"""
import sys, os, json, random, struct, zlib, argparse, shutil, datetime
from collections import deque
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI)
from mapio import lire_lua, dechiffrer, chiffrer, HASH

SRC_LUA = 'C:/DofusLocal/serveur/game/scripts/data/maps/nowel/9950_-63_-96.lua'
SRC_SWF = 'C:/RetroClient/dist/windows/resources/app/retroclient/data/maps/9950_0706131721X.swf'
SERVEUR_CARTES = 'C:/DofusLocal/serveur/game/scripts/data/maps'
CLIENT_DIST = 'C:/RetroClient/dist/windows/resources/app/retroclient/data/maps'
CLIENT_OVERLAY = 'C:/RetroClient/overlay-local/resources/app/retroclient/data/maps'
D3_JEU = 'C:/Users/utilisateur/AppData/Local/Ankama/Games/dofus/Dofus_Data/StreamingAssets/Content/Map/Data/'
D3_INDEX = 'C:/DofusLocal/outils/d3/cache/cartes_index.json'

SAPINS = [3399, 3400, 3401, 3402, 3403, 3404, 3405, 3406, 3407, 3408, 3409, 3410, 3411, 3412, 3413, 3414]
BLOCS = [3340, 3341, 3342, 3343, 3344, 3346]
CRISTAUX = [3366, 3368, 3365, 3394, 3395, 3396, 3397]
NEIGE_SOL = [3335, 3336]
GLACE = 349
N = 479


def enc(c):
    g, o1, o2 = c['ground'], c['o1'], c['o2']
    h = [0] * 10
    h[0] = (c['active'] << 5) | ((g >> 6) & 0x18) | ((o1 >> 11) & 4) | ((o2 >> 12) & 2) | c['los']
    h[1] = (c['grot'] << 4) | c['level']
    h[2] = (c['mov'] << 3) | ((g >> 6) & 7)
    h[3] = g & 63
    h[4] = (c['slope'] << 2) | (c['gflip'] << 1) | ((o1 >> 12) & 1)
    h[5] = (o1 >> 6) & 63; h[6] = o1 & 63
    h[7] = (c['o1rot'] << 4) | (c['o1flip'] << 3) | (c['o2flip'] << 2) | (c['o2int'] << 1) | ((o2 >> 12) & 1)
    h[8] = (o2 >> 6) & 63; h[9] = o2 & 63
    return ''.join(HASH[x] for x in h)


def xy(n):
    line, r = divmod(n, 29)
    return (r * 2, line * 2) if r < 15 else ((r - 15) * 2 + 1, line * 2 + 1)


P = [xy(n) for n in range(N)]
CASE = {p: n for n, p in enumerate(P)}
code = lambda l: ''.join(HASH[n >> 6] + HASH[n & 63] for n in l)


def v4(n):
    x, y = P[n]
    return [CASE[q] for q in ((x + 1, y + 1), (x - 1, y - 1), (x + 1, y - 1), (x - 1, y + 1)) if q in CASE]


def v8(n):
    x, y = P[n]
    return [CASE[q] for q in ((x + 1, y + 1), (x - 1, y - 1), (x + 1, y - 1), (x - 1, y + 1), (x + 2, y), (x - 2, y), (x, y + 2), (x, y - 2)) if q in CASE]


def d3_vers_retro(d3, off):
    """case Dofus 3 (14 x 40) -> case Retro (15 x 17) ; None si hors fenetre"""
    r, c = divmod(d3, 14); I, J = 2 * c + (r % 2), r - off
    return CASE.get((I, J))


def charger_d3(d3id, chemin_json=None):
    if chemin_json: return json.load(open(chemin_json, encoding='utf-8'))
    idx = json.load(open(D3_INDEX))
    if str(d3id) not in idx: sys.exit('carte Dofus 3 %d absente de l index (lancer outils\\d3\\d3cache.py --cartes)' % d3id)
    bundle, pid = idx[str(d3id)]
    sys.path.append('C:/DofusLocal/outils/d3/pylib')
    import warnings; warnings.filterwarnings('ignore')
    import UnityPy
    UnityPy.config.FALLBACK_UNITY_VERSION = '2022.3.10f1'
    with warnings.catch_warnings():
        warnings.simplefilter('ignore')
        env = UnityPy.load(D3_JEU + bundle)
        for o in env.objects:
            if o.path_id == pid: return o.read_typetree()
    sys.exit('carte %d introuvable dans %s' % (d3id, bundle))


def convertir(mid_retro, t, theme='neige'):
    cells = {c['cellNumber']: c for c in t['cellsData']}
    marche = {n for n, c in cells.items() if c.get('mov', 0) > 0}
    rouges = [n for n, c in cells.items() if c.get('red')]; bleus = [n for n, c in cells.items() if c.get('blue')]
    def score(off):
        ok = lambda l: sum(1 for n in l if d3_vers_retro(n, off) is not None)
        return ok(marche) + 10 * (ok(rouges) + ok(bleus))
    off = max(range(0, 8, 2), key=score)
    R_ = random.Random(mid_retro)
    deco = theme == 'neige'
    C = [dict(active=0, los=1, grot=0, level=7, mov=0, ground=0, slope=1, gflip=0,
              o1=0, o1rot=0, o1flip=0, o2flip=0, o2int=0, o2=0) for _ in range(N)]
    src = {}
    for n, c in cells.items():
        k = d3_vers_retro(n, off)
        if k is not None: src[k] = c
    walk = {k for k, c in src.items() if c.get('mov', 0) > 0}
    for k in walk:
        C[k].update(active=1, mov=4, los=1)
        if R_.random() < .12 and deco: C[k]['o1'] = R_.choice(NEIGE_SOL); C[k]['o1flip'] = R_.randint(0, 1)
    anneau1 = {v for k in walk for v in v8(k)} - walk
    for k in anneau1:
        c = src.get(k, {})
        C[k]['active'] = 1
        if c and c.get('los'):
            C[k].update(ground=GLACE if deco else 0, los=1, mov=0)
        elif deco:
            C[k].update(los=0, mov=0, o2=R_.choice(CRISTAUX if R_.random() < .5 else SAPINS), o2flip=R_.randint(0, 1))
        else:
            C[k].update(los=0, mov=0)
    if deco:
        anneau2 = {v for k in anneau1 for v in v8(k)} - walk - anneau1
        for k in anneau2:
            x = R_.random()
            if x < .06:
                C[k].update(active=1, los=0, mov=0, o2=R_.choice(BLOCS), o2flip=R_.randint(0, 1))
            elif x < .5:
                C[k].update(active=1, los=0, mov=0, o2=R_.choice(SAPINS), o2flip=R_.randint(0, 1))
    def places(liste, autres):
        out = sorted({d3_vers_retro(n, off) for n in liste} - {None})
        out = [k for k in out if k in walk]
        if len(out) < 8 and out:
            cx = sum(P[k][0] for k in out) / len(out); cy = sum(P[k][1] for k in out) / len(out)
            for k in sorted(walk - set(out) - set(autres), key=lambda k: (P[k][0] - cx) ** 2 + (P[k][1] - cy) ** 2):
                if len(out) >= 8: break
                out.append(k)
        return sorted(out)
    p_j = places(rouges, []); p_m = places(bleus, p_j)
    p_m = [k for k in p_m if k not in p_j]
    vu = {p_j[0]} if p_j else set(); f = deque(vu)
    while f:
        for v in v4(f.popleft()):
            if v in walk and v not in vu: vu.add(v); f.append(v)
    relies = all(k in vu for k in p_m)
    return dict(C=C, walk=walk, p_j=p_j, p_m=p_m, off=off, relies=relies)


def pushes(u):
    out = []; i = 0
    while True:
        i = u.find(b'\x96', i)
        if i < 0 or i + 3 > len(u): break
        L = struct.unpack('<H', u[i + 1:i + 3])[0]; j = i + 3; end = j + L; vals = []; ok = end <= len(u)
        while ok and j < end:
            t = u[j]; j += 1
            if t == 0: e = u.find(b'\0', j); vals.append((j, 's', u[j:e])); j = e + 1
            elif t == 7: vals.append((j, 'i', struct.unpack('<i', u[j:j + 4])[0])); j += 4
            elif t == 6: vals.append((j, 'd', u[j:j + 8])); j += 8
            elif t == 1: vals.append((j, 'f', struct.unpack('<f', u[j:j + 4])[0])); j += 4
            elif t == 5: vals.append((j, 'b', u[j])); j += 1
            elif t == 8: vals.append((j, 'c8', u[j])); j += 1
            elif t == 9: vals.append((j, 'c16', struct.unpack('<H', u[j:j + 2])[0])); j += 2
            elif t in (2, 3): vals.append((j, 'nil', None))
            elif t == 4: vals.append((j, 'reg', u[j])); j += 1
            else: ok = False
        if ok and j == end: out.append((i, vals)); i = end
        else: i += 1
    return out


def ecrire(mid, x, y, sa, conv, d3id, nom, dossier, trig=''):
    _, date, key, data_src = lire_lua(SRC_LUA)
    b = open(SRC_SWF, 'rb').read(); swf_src = b[:8] + zlib.decompress(b[8:])
    assert swf_src.count(data_src.encode()) == 1
    clair = ''.join(enc(c) for c in conv['C']); assert len(clair) == 4790
    data = chiffrer(clair, key).lower(); assert dechiffrer(data, key) == clair and len(data) == len(data_src)
    lua = ('-- %s : generee par C:\\DofusLocal\\outils\\cartes\\d3_carte.py\n'
           '-- convertie de la carte Dofus 3 %d\n'
           'local map = MapDef(\n        %d,\n        "%s",\n        "%s",\n        "%s",\n        15,\n        17,\n        %d,\n        %d,\n        %d\n'
           ')\n\nmap.positions = "%s|%s"\nmap.capabilities = 98\nmap.mobGroupsCount = 0\nmap.mobGroupsMaxSize = 0\n'
           % (nom, d3id, mid, date, key, data, x, y, sa, code(conv['p_j']), code(conv['p_m'])))
    if trig: lua += '\nmap.onMovementEnd = {\n%s\n}\n' % trig
    f_lua = os.path.join(dossier, '%d_%d_%d.lua' % (mid, x, y))
    open(f_lua, 'w', encoding='utf-8', newline='\n').write(lua)
    u = bytearray(swf_src); i = bytes(u).index(data_src.encode()); u[i:i + len(data)] = data.encode()
    for _, vals in pushes(bytes(u)):
        if len(vals) == 2 and vals[0][1] == 'c8' and vals[0][2] == 5 and vals[1][1] == 'i':
            assert vals[1][2] == 9950; u[vals[1][0]:vals[1][0] + 4] = struct.pack('<i', mid)
    b = bytes(u); swf = b'CWS' + b[3:4] + struct.pack('<I', len(b)) + zlib.compress(b[8:], 9)
    f_swf = os.path.join(dossier, '%d_%sX.swf' % (mid, date))
    open(f_swf, 'wb').write(swf)
    return f_lua, f_swf


if __name__ == '__main__':
    ap = argparse.ArgumentParser()
    ap.add_argument('d3', type=int); ap.add_argument('id', type=int)
    ap.add_argument('--x', type=int, required=True); ap.add_argument('--y', type=int, required=True)
    ap.add_argument('--sa', type=int, default=320, help='sous-zone serveur (defaut 320, celle de Nowel)')
    ap.add_argument('--theme', default='neige', choices=['neige', 'tactique'])
    ap.add_argument('--nom', default='carte'); ap.add_argument('--json'); ap.add_argument('--sortie')
    ap.add_argument('--installer', metavar='SOUS_DOSSIER')
    a = ap.parse_args()
    dossier = a.sortie or 'C:/DofusLocal/creations/monde/cartes/%d' % a.id; os.makedirs(dossier, exist_ok=True)
    conv = convertir(a.id, charger_d3(a.d3, a.json), a.theme)
    f_lua, f_swf = ecrire(a.id, a.x, a.y, a.sa, conv, a.d3, a.nom, dossier)
    print('%d <- D3 %d : decalage %d, %d marchables, placements %d/%d, equipes reliees : %s'
          % (a.id, a.d3, conv['off'], len(conv['walk']), len(conv['p_j']), len(conv['p_m']), 'oui' if conv['relies'] else 'NON'))
    print('arrivee conseillee %d, groupe %d' % (conv['p_j'][0], conv['p_m'][0]))
    print('Lang client : o.m[%d] = {x:%d,y:%d,sa:<sous-zone client>,p1:"%s",p2:"%s",o:true,ep:2};'
          % (a.id, a.x, a.y, code(conv['p_j']), code(conv['p_m'])))
    if a.theme == 'tactique': print('theme tactique : ajouter m%d a CARTES_TACTIQUES (Battlefield.as) puis recompiler' % a.id)
    print('fichiers :', f_lua, f_swf)
    if a.installer:
        sauv = 'C:/DofusLocal/sauvegardes/cartes/%d/%s' % (a.id, datetime.datetime.now().strftime('%Y%m%d-%H%M%S'))
        os.makedirs(sauv)
        dest_lua = os.path.join(SERVEUR_CARTES, a.installer, os.path.basename(f_lua))
        for f in [dest_lua, os.path.join(CLIENT_DIST, os.path.basename(f_swf)), os.path.join(CLIENT_OVERLAY, os.path.basename(f_swf))]:
            if os.path.exists(f): shutil.copy(f, os.path.join(sauv, os.path.basename(os.path.dirname(f)) + '_' + os.path.basename(f)))
        os.makedirs(os.path.dirname(dest_lua), exist_ok=True)
        shutil.copy(f_lua, dest_lua)
        for d in (CLIENT_DIST, CLIENT_OVERLAY): shutil.copy(f_swf, os.path.join(d, os.path.basename(f_swf)))
        print('INSTALLE (sauvegarde %s). Lancer : python -I verifier_carte.py %d' % (sauv, a.id))
