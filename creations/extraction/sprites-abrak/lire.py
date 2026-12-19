"""Lecture des sprites d'Abrak : .pieces (Godot compresse + Variant binaire) et .tris (zstd)."""
import struct, compression.zstd as z
SRC = 'C:/extraction/recup/_formats_abrak/assets/'

def gcpf(b):
    _, bs, total = struct.unpack('<3I', b[4:16]); n = total // bs + 1
    tailles = struct.unpack('<%dI' % n, b[16:16 + 4 * n]); p = 16 + 4 * n; out = b''
    for s in tailles: out += z.decompress(b[p:p + s]); p += s
    return out[:total]

def variant(d, p=0):
    h, = struct.unpack_from('<I', d, p); p += 4; t = h & 0xff; l = bool(h & 0x10000)
    u = lambda f, n: (struct.unpack_from('<' + f, d, p)[0], p + n)
    if t == 0: return None, p
    if t == 1: v, p = u('I', 4); return bool(v), p
    if t == 2: return u('q', 8) if l else u('i', 4)
    if t == 3: return u('d', 8) if l else u('f', 4)
    if t in (4, 21): n, p = u('I', 4); v = d[p:p + n].decode('utf-8', 'replace'); return v, p + (n + 3 & ~3)
    if t in (5, 6): v = struct.unpack_from('<2f' if t == 5 else '<2i', d, p); return v, p + 8
    if t in (7, 8): return struct.unpack_from('<4f' if t == 7 else '<4i', d, p), p + 16
    if t == 11: return struct.unpack_from('<6f', d, p), p + 24
    if t == 20: return struct.unpack_from('<4f', d, p), p + 16
    if t == 27:
        n, p = u('I', 4); r = {}
        for _ in range(n & 0x7fffffff): k, p = variant(d, p); r[k], p = variant(d, p)
        return r, p
    if t == 28:
        n, p = u('I', 4); r = []
        for _ in range(n & 0x7fffffff): v, p = variant(d, p); r.append(v)
        return r, p
    if t == 29: n, p = u('I', 4); return d[p:p + n], p + (n + 3 & ~3)
    if t in (30, 32): n, p = u('I', 4); return list(struct.unpack_from('<%d%s' % (n, 'i' if t == 30 else 'f'), d, p)), p + 4 * n
    if t in (31, 33): n, p = u('I', 4); return list(struct.unpack_from('<%d%s' % (n, 'q' if t == 31 else 'd'), d, p)), p + 8 * n
    if t == 35: n, p = u('I', 4); return [struct.unpack_from('<2f', d, p + 8 * i) for i in range(n)], p + 8 * n
    if t == 37: n, p = u('I', 4); return [struct.unpack_from('<4f', d, p + 16 * i) for i in range(n)], p + 16 * n
    raise ValueError('type %d a %d' % (t, p - 4))

def pieces(gfx):
    d = gcpf(open(SRC + 'sprites/compact/%d/%d.pieces' % (gfx, gfx), 'rb').read())
    return variant(d, 4)[0]

def tris(gfx):
    return z.decompress(open(SRC + 'sprites_mesh/%d.tris' % gfx, 'rb').read()[4:])
