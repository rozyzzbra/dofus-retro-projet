import re, urllib.parse
HASH = "abcdefghijklmnopqrstuvwxyzABCDEFGHIJKLMNOPQRSTUVWXYZ0123456789-_"
def lire_lua(path):
    s = open(path, encoding='utf-8').read()
    args = re.findall(r'"([^"]*)"', s.split(')')[0])
    return s, args[0], args[1], args[2]
def cle(key):
    return urllib.parse.unquote(''.join(chr(int(key[i:i + 2], 16)) for i in range(0, len(key), 2)), encoding='latin-1')
def decal(k):
    return int("0123456789ABCDEF"[sum(ord(ch) % 16 for ch in k) % 16], 16) * 2
def dechiffrer(data, key):
    k = cle(key); c = decal(k)
    return urllib.parse.unquote(''.join(chr(int(data[i:i + 2], 16) ^ ord(k[(j + c) % len(k)])) for j, i in enumerate(range(0, len(data), 2))), encoding='latin-1')
def chiffrer(clair, key):
    k = cle(key); c = decal(k)
    out = []
    for j, ch in enumerate(clair):
        assert 32 <= ord(ch) < 127 and ch not in '%+'
        v = ord(ch) ^ ord(k[(j + c) % len(k)])
        out.append("0123456789ABCDEF"[min(v, 255) // 16] + "0123456789ABCDEF"[min(v, 255) % 16])
    return ''.join(out)
def info(cell):
    h = [HASH.index(ch) for ch in cell]
    return dict(active=bool(h[0] & 0x20), los=bool(h[0] & 1), mov=(h[2] & 0x38) >> 3,
                ground=((h[0] & 0x18) << 6) + ((h[2] & 7) << 6) + h[3],
                obj1=((h[0] & 4) << 11) + ((h[4] & 1) << 12) + (h[5] << 6) + h[6],
                obj2=((h[0] & 2) << 12) + ((h[7] & 1) << 12) + (h[8] << 6) + h[9], level=h[1] & 15)
