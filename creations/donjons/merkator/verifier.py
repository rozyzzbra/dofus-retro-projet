# Controle des salles 19x22 installees : Lua serveur = swf overlay = swf dist = disposition d'Abrak ; cases d'arrivee et de groupe
import sys, re, zlib, glob, json
sys.path[:0] = ['C:/DofusLocal/outils/cartes', 'C:/DofusLocal/creations/donjons/merkator']; import mapio, d3_carte as D, cartes_abrak as A
G = 'C:/DofusLocal/serveur/game/scripts/data/'; C = 'C:/RetroClient/'
lua = open(G + 'AquadomeMerkator.lua', encoding='utf-8').read(); ab = json.load(open(A.ICI + '/donnees/salles_abrak.json'))
for m in range(16200, 16205):
    f, = glob.glob(G + 'maps/**/%d_*.lua' % m, recursive=True); t = open(f, encoding='utf-8').read(); _, date, key, data = mapio.lire_lua(f)
    d = mapio.dechiffrer(data, key); c = [mapio.info(d[k:k + 10]) for k in range(0, len(d), 10)]
    s = ''.join('.' if q['mov'] > 1 else '-' if q['los'] else '#' for q in c); ok = [s == ab[str(m)]['cases'], bool(re.search(r',\s*19,\s*22,', t))]
    for o in ('overlay-local/', 'dist/windows/'):
        b = open(C + o + 'resources/app/retroclient/data/maps/%d_%sX.swf' % (m, date), 'rb').read(); u = b[:8] + zlib.decompress(b[8:])
        ok += [u.lower().count(data.lower().encode()) == 1, len(u) == int.from_bytes(b[4:8], 'little'), [x[2] for x in A.swf_valeurs(u)][:4] == [m, 19, 22, 0]]
    p = [mapio.decoder_pos(x) for x in re.search(r'positions = "([^"]*)"', t).group(1).split('|')]
    g = int(re.search(r'\[%d\] = \{cell = (\d+)' % m, lua).group(1)); ok += [g in p[1], all(s[x] == '.' for x in p[0] + p[1])]
    print(m, ok, 'arrivee', p[0][0], 'groupe', g, 'places', len(p[0]), len(p[1]))
