import sys, zlib, struct
def tags(path):
    d = open(path, 'rb').read()
    if d[:3] == b'CWS': d = d[:8] + zlib.decompress(d[8:])
    nb = d[8] >> 3; p = 8 + (5 + nb * 4 + 7) // 8 + 4
    out = []
    while p < len(d):
        h = struct.unpack_from('<H', d, p)[0]; p += 2; code, ln = h >> 6, h & 63
        if ln == 63: ln = struct.unpack_from('<I', d, p)[0]; p += 4
        out.append((code, d[p:p + ln])); p += ln
        if code == 0: break
    return d, out
if __name__ == '__main__':
    d, t = tags(sys.argv[1]); print('version', d[3], 'tags', len(t))
    import collections; print(collections.Counter(c for c, _ in t))
    for c, b in t:
        if c in (56, 57, 71):
            print(c, b[:300])
