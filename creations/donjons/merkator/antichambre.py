"""Entree de l'Aquadome comme Abrak : antichambre 29705 [20,22] et passage depuis leur version de la carte 1161 de Sufokia.
   python -I antichambre.py            -> ecrit sortie\\antichambre\\ (n'installe rien)
   python -I antichambre.py --vraiment -> installe serveur + client (sauvegarde faite avant par l'appelant)"""
import sys, os, json, glob, zlib, struct, re, shutil
ICI = os.path.dirname(os.path.abspath(__file__)); sys.path.insert(0, ICI); sys.path.insert(0, 'C:/DofusLocal/outils/cartes')
import mapio, cartes_abrak
OUT = ICI + '/sortie/antichambre'; os.makedirs(OUT, exist_ok=True)
MAPS = 'C:/DofusLocal/serveur/game/scripts/data/maps/unsorted/'
C = 'C:/RetroClient'; CLIENT = [C + '/overlay-local/resources/app/retroclient/data/maps/', C + '/dist/windows/resources/app/retroclient/data/maps/']
DATE = '2612131730'

def abrak(i):
    l = [json.load(open(f)) for f in sorted(glob.glob('C:/extraction/recup/assets/maps/%d_*.json' % i))]
    return [d['mapData'] for d in l if len(d['mapData']) == 4790][-1]            # sans les variantes chiffrees

def libres(data): return {n for n in range(479) if (lambda c: c['active'] and c['mov'] > 0)(mapio.info(data[n * 10:n * 10 + 10]))}

# gabarit : la 1161 d'origine (meme decor, meme cle)
src = OUT + '/1161_origine.lua'
if not os.path.exists(src): shutil.copy2(MAPS + '1161_20_22.lua', src)
if not os.path.exists(OUT + '/1161_origine.swf'): shutil.copy2(CLIENT[1] + '1161_0706131721X.swf', OUT + '/1161_origine.swf')
lua, date, key, clair = mapio.lire_lua(src)

def swf(mid, data, sortie):
    b = open(OUT + '/1161_origine.swf', 'rb').read(); u = bytearray(b[:8] + zlib.decompress(b[8:]))
    vieux = mapio.chiffrer(clair, key).lower().encode(); neuf = mapio.chiffrer(data, key).lower().encode()
    i = bytes(u).lower().index(vieux); assert len(neuf) == len(vieux); u[i:i + len(neuf)] = neuf
    if mid != 1161:
        par = {a: (p, c) for a, p, c in cartes_abrak.swf_valeurs(bytes(u))}; assert par[5][1] == 1161, par
        u[par[5][0]:par[5][0] + 4] = struct.pack('<i', mid)
    open(sortie, 'wb').write(b'CWS' + u[3:4] + struct.pack('<I', len(u)) + zlib.compress(bytes(u[8:]), 9))

def pos(cases): return mapio.coder_pos(cases)

# ---------------- 1161 : version Abrak (un passage de plus vers l'antichambre)
# L'ilot de la porte (392, 407, 421) n'est relie au quai par aucune case : soleils QUAI <-> ILOT en plus du soleil 392.
QUAI, ILOT, RETOUR, SORTIE = 353, 407, 421, 312          # soleil du quai ; arrivee sur l'ilot ; soleil de retour ; arrivee sur le quai
def objet2(data, n, o=None, libre=True):
    h = [mapio.HASH.index(z) for z in data[n * 10:n * 10 + 10]]
    if o is not None:
        assert mapio.info(data[n * 10:n * 10 + 10])['obj2'] == 0, n
        h[0] = h[0] & ~2 | (o & 0x2000) >> 12; h[7] = h[7] & ~1 | (o >> 12 & 1); h[8] = o >> 6 & 63; h[9] = o & 63
    if not libre: h[2] &= ~0x38
    return data[:n * 10] + ''.join(mapio.HASH[v] for v in h) + data[n * 10 + 10:]
d = objet2(objet2(objet2(abrak(1161), QUAI, 1030), RETOUR, 1030), 379, libre=False); D1161 = d; L = libres(d)
equipes = ([212, 213, 214, 226, 227, 228, 241, 242], [310, 311, 324, 325, 326, 338, 339, 340])
assert set(equipes[0] + equipes[1] + [141, 155, 392, QUAI, ILOT, RETOUR, SORTIE]) <= L
t = lua.replace(clair, d).replace('"%s"' % date, '"%s"' % DATE)
t = re.sub(r'map.positions = "[^"]*"', 'map.positions = "%s|%s"' % (pos(equipes[0]), pos(equipes[1])), t)
t, n = re.subn(r'\[83\] = moveEndTeleport\(1948, 342\),', '[141] = moveEndTeleport(1948, 342),\n\t[392] = moveEndTeleport(29705, 202),\n\t[%d] = moveEndTeleport(1161, %d),\n\t[%d] = moveEndTeleport(1161, %d),' % (QUAI, ILOT, RETOUR, SORTIE), t)
assert n == 1 and date != DATE
open(OUT + '/1161_20_22.lua', 'w', encoding='utf-8', newline='\n').write(t)
swf(1161, d, OUT + '/1161_%sX.swf' % DATE)

# ---------------- 29705 : l'antichambre
d = abrak(29705); assert {173, 202, 240, 254} <= libres(d)
open(OUT + '/29705_20_22.lua', 'w', encoding='utf-8', newline='\n').write(
    '-- Antichambre Aquadome de Merkator, carte 29705 Abrak. Genere par creations\\donjons\\merkator\\antichambre.py\n'
    'local map = MapDef(\n        29705,\n        "%s",\n        "%s",\n        "%s",\n        15,\n        17,\n        20,\n        22,\n        32\n)\n\n'
    'map.positions = "%s|%s"\nmap.mobGroupsCount = 0\nmap.mobGroupsMaxSize = 0\n\nmap.onMovementEnd = {\n\t[173] = moveEndTeleport(1161, %d),\n\t[236] = moveEndTeleport(1161, %d),\n}\n' % (DATE, key, d, pos([209, 210, 211, 212, 224, 225, 226, 227]), pos([239, 241, 242, 243, 251, 252, 253, 257]), SORTIE, SORTIE))
assert {209, 210, 211, 212, 224, 225, 226, 227, 239, 241, 242, 243, 251, 252, 253, 257} <= libres(d)
swf(29705, d, OUT + '/29705_%sX.swf' % DATE)

# ---------------- 1948 : on arrive sur la 1161 a une case de la nouvelle carte
t = open(MAPS + '1948_20_22.lua', encoding='utf-8', newline='').read()
t = t.replace('moveEndTeleport(1161, 98)', 'moveEndTeleport(1161, 155)'); assert 'moveEndTeleport(1161, 155)' in t
open(OUT + '/1948_20_22.lua', 'w', encoding='utf-8', newline='').write(t)

# controle : le client dechiffre bien la carte voulue
for f, i in (('1161', 1161), ('29705', 29705)):
    b = open(OUT + '/%s_%sX.swf' % (f, DATE), 'rb').read(); u = b[:8] + zlib.decompress(b[8:])
    assert mapio.chiffrer(D1161 if i == 1161 else abrak(i), key).lower().encode() in u.lower()
    assert {a: c for a, _, c in cartes_abrak.swf_valeurs(u)}[5] == i
print('ok : 1161, 29705, 1948 dans', OUT)
if '--vraiment' in sys.argv:
    for f in ('1161_20_22.lua', '29705_20_22.lua', '1948_20_22.lua'): shutil.copy2(OUT + '/' + f, MAPS + f)
    for c in CLIENT:
        for f in glob.glob(OUT + '/*_%sX.swf' % DATE): shutil.copy2(f, c)
    print('installe')
