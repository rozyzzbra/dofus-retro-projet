"""Lecture des bibliotheques de decors d'Abrak (.tvd : PNG + index zstd JSON). Lecture seule."""
import json, struct
from compression import zstd

DOSSIER = 'C:/extraction/abrak_brut/assets/map_tiles/'


def index(doc):
    d = open(DOSSIER + doc + '.tvd', 'rb').read()
    h = struct.unpack('<8I', d[:32])
    x = zstd.decompress(d[h[4]:h[4] + h[6]])
    n = struct.unpack('<I', x[:4])[0]
    j = json.loads(x[4:4 + n])
    reste = x[4 + n:]
    nb = struct.unpack('<I', reste[:4])[0]
    pages, p = [], 4
    for _ in range(nb):
        typ = reste[p:p + 4]; off, taille, w, hh = struct.unpack('<QIII', reste[p + 4:p + 24]); p += 24
        pages.append((typ, 32 + off, taille, w, hh))
    return d, j, pages


def png(d, pages, k):
    _, off, taille, _, _ = pages[k]
    return d[off:off + taille]
