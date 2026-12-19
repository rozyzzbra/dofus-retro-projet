# Salles de l'Aquadome avec la disposition d'Abrak (leurs cartes 29700-29704, 19 x 22 cases) : cases libres, blocs, vide, placements.
#   python -I cartes_abrak.py : relit leurs fichiers -> donnees\salles_abrak.json ('.' libre, '#' bloc, '-' vide, 796 cases)
# Modele de fichier client : carte officielle 7547 (19 x 22). Affichage normal, avec le decor d'Abrak.
import sys, os, json, struct, zlib, glob
ICI = os.path.dirname(os.path.abspath(__file__)).replace('\\', '/')
sys.path.insert(0, 'C:/DofusLocal/outils/cartes'); import mapio, d3_carte as D
W, H, N = 19, 22, 796
R = 'C:/RetroClient/dist/windows/resources/app/retroclient/data/maps/'
LUA7547 = 'C:/DofusLocal/serveur/game/scripts/data/maps/astrub/7547_4_-16.lua'
DATE = '2612131500'

def xy(n):
    r, k = divmod(n, 2 * W - 1); return (2 * k, 2 * r) if k < W else (2 * (k - W) + 1, 2 * r + 1)
P = {xy(n): n for n in range(N)}
def dist(a, b): (x, y), (u, v) = xy(a), xy(b); return (abs(x - u + y - v) + abs(x - u - y + v)) // 2

def extraire():
    A = 'C:/DofusLocal/travail/abrak-recuperation/'
    MA = json.load(open(A + 'textes/retro/ANKXTRASO_0_MA.json', encoding='utf-8'))['_Data']['MA']['m']; out = {}
    for i in range(5):
        d = json.load(open(A + 'cartes/patch_20261101211817__%d_AME.json' % (29700 + i)))
        assert (d['width'], d['height'], len(d['mapData'])) == (W, H, N * 10)
        c = [mapio.info(d['mapData'][k:k + 10]) for k in range(0, N * 10, 10)]; m = MA[str(29700 + i)]
        out[str(16200 + i)] = dict(cases=''.join('.' if q['mov'] > 1 else '-' if q['los'] else '#' for q in c), joueurs=mapio.decoder_pos(m['p1']), monstres=mapio.decoder_pos(m['p2']))
    json.dump(out, open(ICI + '/donnees/salles_abrak.json', 'w'), indent=1)

def salle(mid):
    s = json.load(open(ICI + '/donnees/salles_abrak.json'))[str(mid)]; t = s['cases']; walk = {k for k, q in enumerate(t) if q == '.'}
    centre = lambda l: sorted(l, key=lambda a: (sum(dist(a, b) for b in l), a))          # la case la plus centrale d'abord
    pj, pm = centre(s['joueurs']), centre(s['monstres']); assert set(pj + pm) <= walk and not set(pj) & set(pm)
    vu, f = {pj[0]}, [pj[0]]
    for c in f:
        x, y = xy(c)
        for q in ((x + 1, y + 1), (x - 1, y - 1), (x + 1, y - 1), (x - 1, y + 1)):
            if P.get(q) in walk and P[q] not in vu: vu.add(P[q]); f.append(P[q])
    f, = glob.glob('C:/extraction/recup/assets/maps/%d_AME.json' % (mid + 13500))      # cases d'Abrak telles quelles : sol et decor (objets 9500-9513 : clips\gfx\o14.swf)
    data = json.load(open(f))['mapData']
    cases = [data[k:k + 10] for k in range(0, len(data), 10)]
    for n, x in enumerate(cases):      # sans les roches noires 9508/9509 (cadre de premier plan d'Abrak : cache un tiers de la salle)
        if mapio.info(x)['obj2'] in (9508, 9509):
            h = [mapio.HASH.index(z) for z in x]; h[0] &= ~2; h[7] &= ~1; h[8] = h[9] = 0
            cases[n] = ''.join(mapio.HASH[v] for v in h)
    data = ''.join(cases); q = [mapio.info(x) for x in cases]
    assert ''.join('.' if c['mov'] > 1 else '-' if c['los'] else '#' for c in q) == t, mid
    return dict(walk=walk, p_j=pj, p_m=pm, off=0, relies=set(pj + pm) <= vu, data=data)

def swf_valeurs(u, i=None):      # pushes (index de constante, entier)
    return [(v[0][2], v[1][0], v[1][2]) for _, v in D.pushes(u) if len(v) == 2 and v[0][1] == 'c8' and v[1][1] == 'i']

def ecrire(mid, x, y, sa, cv, nom, dossier):
    _, date, key, vieux = mapio.lire_lua(LUA7547)
    data = mapio.chiffrer(cv['data'], key).lower(); assert len(data) == len(vieux) and mapio.dechiffrer(data, key) == cv['data']
    open('%s/%d_%d_%d.lua' % (dossier, mid, x, y), 'w', encoding='utf-8', newline='\n').write(
        '-- %s : disposition de la salle %d d\'Abrak, 19 x 22. Genere par creations\\donjons\\merkator\\generer.py\n'
        'local map = MapDef(\n        %d,\n        "%s",\n        "%s",\n        "%s",\n        %d,\n        %d,\n        %d,\n        %d,\n        %d\n)\n\n'
        'map.positions = "%s|%s"\nmap.capabilities = 98\nmap.mobGroupsCount = 0\nmap.mobGroupsMaxSize = 0\n'
        % (nom, mid + 13500, mid, DATE, key, data, W, H, x, y, sa, D.code(cv['p_j']), D.code(cv['p_m'])))
    b = open(R + '7547_%sX.swf' % date, 'rb').read(); u = bytearray(b[:8] + zlib.decompress(b[8:]))
    i = bytes(u).lower().index(vieux.lower().encode()); u[i:i + len(data)] = data.encode()
    b0 = open(R + '9950_0706131721X.swf', 'rb').read(); caps = {a: c for a, _, c in swf_valeurs(b0[:8] + zlib.decompress(b0[8:]))}
    v = swf_valeurs(bytes(u)); par = {a: (p, c) for a, p, c in v}
    assert par[5][1] == 7547 and par[6][1] == W and par[7][1] == H, v
    neuf = {5: mid, 8: 0, 9: 0, 10: 0}                  # id ; pas de fond, d'ambiance ni de musique
    for a, n in neuf.items(): u[par[a][0]:par[a][0] + 4] = struct.pack('<i', n)
    k = max(par); u[par[k][0]:par[k][0] + 4] = struct.pack('<i', caps[max(caps)])          # capabilities comme les autres salles
    open('%s/%d_%sX.swf' % (dossier, mid, DATE), 'wb').write(b'CWS' + u[3:4] + struct.pack('<I', len(u)) + zlib.compress(bytes(u[8:]), 9))

if __name__ == '__main__':
    extraire()
    for m in range(16200, 16205): s = salle(m); print(m, len(s['walk']), s['p_j'], s['p_m'], s['relies'], dist(s['p_j'][0], s['p_m'][0]))
    b0 = open(R + '9950_0706131721X.swf', 'rb').read(); print('9950', swf_valeurs(b0[:8] + zlib.decompress(b0[8:])))
    b0 = open(R + '7547_0905131019X.swf', 'rb').read(); print('7547', swf_valeurs(b0[:8] + zlib.decompress(b0[8:])))
