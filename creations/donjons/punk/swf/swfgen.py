# Petit ecrivain de SWF (AS2) pour les sprites de monstres Dofus Retro.
# Structure copiee des sprites officiels : un clip "enveloppe" exporte (staticR, walkL...)
# d'une image qui pose a la profondeur 1 le clip d'animation (images + scripts).
import struct, zlib
import numpy as np


class Bits:
    def __init__(self):
        self.b = bytearray(); self.acc = 0; self.n = 0

    def u(self, v, n):
        for i in range(n - 1, -1, -1):
            self.acc = (self.acc << 1) | ((v >> i) & 1); self.n += 1
            if self.n == 8:
                self.b.append(self.acc); self.acc = 0; self.n = 0

    def s(self, v, n):
        self.u(v & ((1 << n) - 1), n)

    def align(self):
        if self.n:
            self.b.append(self.acc << (8 - self.n)); self.acc = 0; self.n = 0

    def bytes(self):
        self.align(); return bytes(self.b)


def nbs(*vals):
    """bits signes necessaires"""
    n = 1
    for v in vals:
        while not (-(1 << (n - 1)) <= v < (1 << (n - 1))):
            n += 1
    return n


def rect(x0, x1, y0, y1):
    b = Bits(); n = nbs(x0, x1, y0, y1); b.u(n, 5)
    for v in (x0, x1, y0, y1): b.s(v, n)
    return b.bytes()


def matrix(a=1.0, b=0.0, c=0.0, d=1.0, tx=0, ty=0, bits=None):
    """x' = a x + c y + tx ; y' = b x + d y + ty (tx, ty en twips)"""
    own = bits is None
    if own: bits = Bits()
    if (a, d) != (1.0, 1.0):
        A, D = int(round(a * 65536)), int(round(d * 65536)); n = nbs(A, D)
        bits.u(1, 1); bits.u(n, 5); bits.s(A, n); bits.s(D, n)
    else:
        bits.u(0, 1)
    if (b, c) != (0.0, 0.0):
        B, C = int(round(b * 65536)), int(round(c * 65536)); n = nbs(B, C)
        bits.u(1, 1); bits.u(n, 5); bits.s(B, n); bits.s(C, n)
    else:
        bits.u(0, 1)
    tx, ty = int(round(tx)), int(round(ty))
    if tx or ty:
        n = nbs(tx, ty); bits.u(n, 5); bits.s(tx, n); bits.s(ty, n)
    else:
        bits.u(0, 5)
    return bits.bytes() if own else None


def cxform(mult=(1, 1, 1, 1), add=(0, 0, 0, 0)):
    M = [int(round(v * 256)) for v in mult]; A = [int(round(v)) for v in add]
    b = Bits(); b.u(1, 1); b.u(1, 1); n = nbs(*(M + A)); b.u(n, 4)
    for v in M + A: b.s(v, n)
    return b.bytes()


def tag(code, data, long=False):
    if len(data) >= 63 or long:
        return struct.pack('<HI', (code << 6) | 63, len(data)) + data
    return struct.pack('<H', (code << 6) | len(data)) + data


def s0(t):
    return t.encode('latin-1') + b'\0'


# --- bytecode AS2 (identique aux sprites officiels) ---
def act_sound(name):  # SOMA.playSound(name)
    p1 = b'\0' + s0(name) + b'\x07' + struct.pack('<i', 1) + b'\0' + s0('SOMA')
    p2 = b'\0' + s0('playSound')
    return (b'\x96' + struct.pack('<H', len(p1)) + p1 + b'\x1c' +
            b'\x96' + struct.pack('<H', len(p2)) + p2 + b'\x52\x17')


def act_gac(method, *strargs):  # GAC.method(this, *strargs)
    p1 = b''.join(b'\0' + s0(a) for a in reversed(strargs)) + b'\0' + s0('this')
    p2 = b'\x07' + struct.pack('<i', 1 + len(strargs)) + b'\0' + s0('GAC')
    p3 = b'\0' + s0(method)
    return (b'\x96' + struct.pack('<H', len(p1)) + p1 + b'\x1c' +
            b'\x96' + struct.pack('<H', len(p2)) + p2 + b'\x1c' +
            b'\x96' + struct.pack('<H', len(p3)) + p3 + b'\x52\x17')


ACT_STOP = b'\x07'


class Swf:
    def __init__(self):
        self.tags = []; self.next_id = 1; self.exports = []

    def nid(self):
        i = self.next_id; self.next_id += 1; return i

    def bitmap_shape(self, img, ox, oy, scale):
        """img : PIL RGBA ; (ox, oy) = point d'origine (pieds) en pixels de l'image ;
        scale = unites SWF (pixels) par pixel d'image. Retourne l'id de la forme."""
        a = np.asarray(img.convert('RGBA')).astype(np.uint16)
        al = a[..., 3:4]
        pm = (a[..., :3] * al + 127) // 255
        argb = np.concatenate([al, pm], axis=2).astype(np.uint8)
        w, h = img.size
        bid = self.nid()
        data = struct.pack('<HBHH', bid, 5, w, h) + zlib.compress(argb.tobytes(), 9)
        self.tags.append(tag(36, data, long=True))
        sid = self.nid()
        x0, y0 = -ox * scale * 20, -oy * scale * 20
        x1, y1 = x0 + w * scale * 20, y0 + h * scale * 20
        X0, Y0, X1, Y1 = (int(round(v)) for v in (x0, y0, x1, y1))
        out = bytearray(struct.pack('<H', sid)) + rect(X0, X1, Y0, Y1)
        out += bytes([1, 0x41]) + struct.pack('<H', bid) + matrix(scale * 20, 0, 0, scale * 20, X0, Y0)
        out += bytes([0])  # pas de styles de ligne
        b = Bits(); b.u(1, 4); b.u(0, 4)
        # deplacement au coin haut-gauche, style de remplissage 1
        b.u(0, 1); b.u(0, 1); b.u(0, 1); b.u(1, 1); b.u(0, 1); b.u(1, 1)
        n = nbs(X0, Y0); b.u(n, 5); b.s(X0, n); b.s(Y0, n); b.u(1, 1)
        for dx, dy in ((X1 - X0, 0), (0, Y1 - Y0), (X0 - X1, 0), (0, Y0 - Y1)):
            n = max(nbs(dx if dx else dy), 2)
            b.u(1, 1); b.u(1, 1); b.u(n - 2, 4); b.u(0, 1)
            if dx:
                b.u(0, 1); b.s(dx, n)
            else:
                b.u(1, 1); b.s(dy, n)
        b.u(0, 6)
        out += b.bytes()
        self.tags.append(tag(32, bytes(out)))
        return sid

    def anim_clip(self, frames, actions=None):
        """frames : liste de (shape_id, (a,b,c,d,tx,ty) ou None, (mult,add) ou None) une par image a 60 i/s.
        actions : {index_image: bytes d'actions}. Retourne l'id du clip."""
        actions = actions or {}
        if any(f[1] is not None for f in frames):
            frames = [(sh, m if m is not None else (1.0, 0.0, 0.0, 1.0, 0, 0), cx) for sh, m, cx in frames]
        if any(f[2] is not None for f in frames):
            frames = [(sh, m, cx if cx is not None else ((1, 1, 1, 1), (0, 0, 0, 0))) for sh, m, cx in frames]
        cid = self.nid(); ctl = bytearray(); prev = None
        for i, (sh, m, cx) in enumerate(frames):
            cur = (sh, m, cx)
            if cur != prev:
                fl = 0x02 | (0x01 if prev is not None else 0)
                body = bytearray()
                if m is not None:
                    fl |= 0x04
                if cx is not None:
                    fl |= 0x08
                body += struct.pack('<BHH', fl, 1, sh)
                if m is not None:
                    a, b_, c, d, tx, ty = m; body += matrix(a, b_, c, d, tx * 20, ty * 20)
                if cx is not None:
                    body += cxform(*cx)
                ctl += tag(26, bytes(body)); prev = cur
            if i in actions:
                ctl += tag(12, actions[i] + b'\0')
            ctl += tag(1, b'')
        ctl += tag(0, b'')
        self.tags.append(tag(39, struct.pack('<HH', cid, len(frames)) + bytes(ctl)))
        return cid

    def export_wrapper(self, name, child, flip=False):
        wid = self.nid()
        m = matrix(-1.0, 0, 0, 1.0, 0, 0) if flip else matrix()
        ctl = tag(26, struct.pack('<BHH', 0x06, 1, child) + m) + tag(1, b'') + tag(0, b'')
        self.tags.append(tag(39, struct.pack('<HH', wid, 1) + ctl))
        self.exports.append((wid, name))
        return wid

    def save(self, path, version=7):
        body = rect(0, 11000, 0, 8000) + struct.pack('<HH', 60 << 8, 1)
        if version >= 8: body += tag(69, bytes(4))          # FileAttributes (obligatoire en SWF 8)
        body += tag(9, bytes([255, 255, 255]))
        body += b''.join(self.tags)
        ex = struct.pack('<H', len(self.exports)) + b''.join(struct.pack('<H', i) + s0(n) for i, n in self.exports)
        body += tag(56, ex) + tag(1, b'') + tag(0, b'')
        total = 8 + len(body)
        open(path, 'wb').write(b'CWS' + bytes([version]) + struct.pack('<I', total) + zlib.compress(body, 9))
