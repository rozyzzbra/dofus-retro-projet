import sys, struct, json, collections
sys.path.insert(0, 'C:/DofusLocal/creations/monde/sakai-ile')
import tvd, vec
from compression import zstd


def charger(doc):
    d = open(tvd.DOSSIER + doc + '.tvd', 'rb').read(); h = struct.unpack('<8I', d[:32])
    x = zstd.decompress(d[h[4]:h[4] + h[6]]); n = struct.unpack('<I', x[:4])[0]
    j = json.loads(x[4:4 + n]); r = x[4 + n:]
    nb = struct.unpack('<I', r[:4])[0]
    pages, q = [], 4
    for i in range(nb):
        l = r[q]; fmt = r[q + 1:q + 1 + l]; q += 1 + l
        pages.append((fmt,) + struct.unpack('<QIII', r[q:q + 20])); q += 20
    m = struct.unpack('<I', r[q:q + 4])[0]
    ents = [struct.unpack('<QII', r[q + 4 + 16 * i:q + 20 + 16 * i]) for i in range(m)]
    q2 = q + 4 + 16 * m; cnt = struct.unpack('<I', r[q2:q2 + 4])[0]
    return d, j, pages, ents, r[q2 + 4:], cnt


if __name__ == '__main__':
    doc = sys.argv[1]
    d, j, pages, ents, recs, cnt = charger(doc)
    blobs = {}
    first = {}
    for f in j['frames']: first.setdefault(f[0], f)
    pos = 0; ok = 0; err = collections.Counter()
    for k in range(cnt):
        f = first.get(k)
        if not f: continue
        p = recs.find(struct.pack('<2d', f[3], f[4]), pos)
        bi, off, sz, sept = struct.unpack('<4I', recs[p - 37:p - 21]); pos = p + 16
        if bi not in blobs:
            e = ents[bi]; blobs[bi] = zstd.decompress(d[e[0]:e[0] + e[1]])
        L = vec.Lecteur(blobs[bi][off:off + sz])
        try:
            L.noeud()
            if L.p != sz: raise vec.Erreur('reste %d/%d' % (L.p, sz))
            ok += 1
        except Exception as e:
            err[str(e)[:60]] += 1
            if len(err) < 6 and err[str(e)[:60]] == 1: print(k, e)
    print(doc, 'ok', ok, 'sur', cnt, dict(err.most_common(5)))
