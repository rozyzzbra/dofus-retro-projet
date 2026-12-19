# mapio.py : lecture / ecriture des cartes Dofus Retro (Lua serveur StarLoco + swf client)
import re, urllib.parse, zlib

HASH = "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789-_"
NB_CASES = 479          # carte 15x17 : rangees de 15 et 14 cases
LARGEUR = 15


def lire_lua(path):
    """Renvoie (texte, date, cle_hex, data_hex) d'un fichier MapDef."""
    s = open(path, encoding='utf-8').read()
    args = re.findall(r'"([^"]*)"', s.split(')')[0])
    return s, args[0], args[1], args[2]


def cle(key):
    return urllib.parse.unquote(''.join(chr(int(key[i:i + 2], 16)) for i in range(0, len(key), 2)), encoding='latin-1')


def decal(k):
    return int("0123456789ABCDEF"[sum(ord(ch) % 16 for ch in k) % 16], 16) * 2


def dechiffrer(data, key):
    k = cle(key); c = decal(k)
    return urllib.parse.unquote(''.join(chr(int(data[i:i + 2], 16) ^ ord(k[(j + c) % len(k)]))
                                        for j, i in enumerate(range(0, len(data), 2))), encoding='latin-1')


def chiffrer(clair, key):
    k = cle(key); c = decal(k)
    out = []
    for j, ch in enumerate(clair):
        assert ch in HASH, 'caractere hors base64 : %r' % ch
        v = ord(ch) ^ ord(k[(j + c) % len(k)])
        out.append('%02x' % v)
    return ''.join(out)


def info(cell):
    h = [HASH.index(ch) for ch in cell]
    return dict(active=bool(h[0] & 0x20), los=bool(h[0] & 1), mov=(h[2] & 0x38) >> 3,
                ground=((h[0] & 0x18) << 6) + ((h[2] & 7) << 6) + h[3],
                obj1=((h[0] & 4) << 11) + ((h[4] & 1) << 12) + (h[5] << 6) + h[6],
                obj2=((h[0] & 2) << 12) + ((h[7] & 1) << 12) + (h[8] << 6) + h[9],
                level=h[1] & 15, slope=h[4] >> 2)


def coder(active, mov, los, ground=0, obj1=0, obj2=0, level=7, slope=1):
    """Case encodee (10 car.). slope DOIT valoir 1 : a 0 le sol (et la dalle tactique) est invisible."""
    h = [0] * 10
    h[0] = (32 if active else 0) | (1 if los else 0) | (ground & 0x600) >> 6 | (obj1 & 0x2000) >> 11 | (obj2 & 0x2000) >> 12
    h[1] = level & 15
    h[2] = (mov & 7) << 3 | (ground >> 6 & 7)
    h[3] = ground & 0x3F
    h[4] = (slope & 15) << 2 | (obj1 >> 12 & 1)
    h[5] = obj1 >> 6 & 0x3F; h[6] = obj1 & 0x3F
    h[7] = obj2 >> 12 & 1; h[8] = obj2 >> 6 & 0x3F; h[9] = obj2 & 0x3F
    return ''.join(HASH[v] for v in h)


def num(I, J):
    """(I, J) demi-colonne / demi-rangee (I+J pair) -> numero de case."""
    return (J // 2) * 29 + (I // 2 if J % 2 == 0 else 15 + (I - 1) // 2)


def xy(n):
    r, k = divmod(n, 29)
    return (2 * k, 2 * r) if k < 15 else (2 * (k - 15) + 1, 2 * r + 1)


def coder_pos(cases):
    return ''.join(HASH[n // 64] + HASH[n % 64] for n in cases)


def decoder_pos(s):
    return [HASH.index(s[i]) * 64 + HASH.index(s[i + 1]) for i in range(0, len(s), 2)]


def voisins(n):
    x, y = xy(n)
    for d in (-15, -14, 14, 15):
        m = n + d
        if 0 <= m < NB_CASES and abs(xy(m)[0] - x) == 1:
            yield m


def remplacer_swf(swf_in, ancien_hex, nouveau_hex, swf_out):
    b = open(swf_in, 'rb').read()
    assert b[:3] == b'CWS', 'swf non compresse inattendu'
    u = b[:8] + zlib.decompress(b[8:])
    n = u.count(ancien_hex.encode())
    assert n == 1, 'data de la carte trouvee %d fois dans le swf (attendu 1) : Lua et swf ne correspondent pas' % n
    u2 = u.replace(ancien_hex.encode(), nouveau_hex.encode())
    open(swf_out, 'wb').write(b'CWS' + u2[3:8] + zlib.compress(u2[8:], 9))
