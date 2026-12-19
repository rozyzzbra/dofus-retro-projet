"""Lecteur du format vectoriel Abrak (blobs zstd des .tvd map_tiles)."""
import struct

NB_PTS = {0: 0, 1: 1, 2: 1, 3: 3, 4: 2}


class Erreur(Exception):
    pass


class Lecteur:
    def __init__(self, b, trace=False):
        self.b, self.p, self.trace = b, 0, trace

    def u8(self):
        v = self.b[self.p]; self.p += 1; return v

    def u32(self):
        v = struct.unpack_from('<I', self.b, self.p)[0]; self.p += 4; return v

    def f32(self, n=1):
        v = struct.unpack_from('<%df' % n, self.b, self.p); self.p += 4 * n; return v

    def rgba(self):
        v = tuple(self.b[self.p:self.p + 4]); self.p += 4; return v

    def couleur(self):
        """5 octets : b, g, r, 0, alpha."""
        c = self.b[self.p:self.p + 5]; self.p += 5
        return (c[2], c[1], c[0], c[4])

    def remplissage(self):
        debut = self.p
        a, typ, z = self.u8(), self.u8(), self.u8()
        if typ == 1:
            return dict(type='plein', a=a, rgba=self.couleur())
        if typ in (2, 3):
            m = self.f32(6)
            geo = self.f32(4 if typ == 2 else 6)
            n = self.u32()
            arrets = []
            for _ in range(n):
                pos = self.f32()[0]; self.p += 1; arrets.append((pos, self.couleur()))
            return dict(type='lineaire' if typ == 2 else 'radial', a=a, m=m, geo=geo, arrets=arrets)
        raise Erreur('remplissage %d a %d : %s' % (typ, debut, self.b[debut:debut + 32].hex(' ')))

    def noeud(self, prof=0):
        debut = self.p
        t = self.u8()
        if t == 2:
            fl = self.u8()
            g = dict(type='groupe', flags=fl)
            if fl & ~0x49:
                raise Erreur('groupe flags %d a %d : %s' % (fl, debut, self.b[debut:debut + 32].hex(' ')))
            if fl & 1:
                g['matrice'] = self.f32(6)
            if fl & 0x40:
                g['cache'] = struct.unpack_from('<H', self.b, self.p)[0]; self.p += 2
            if fl & 8:
                g['clip'] = [self.noeud(prof + 1) for _ in range(self.u8())]
            n = self.u32()
            if self.trace: print('  ' * prof, 'groupe', fl, n, 'a', debut)
            g['enfants'] = [self.noeud(prof + 1) for _ in range(n)]
            return g
        if t == 1:
            fl = self.u8()
            nc = self.u32(); cmds = list(self.b[self.p:self.p + nc]); self.p += nc
            npt = self.u32(); pts = self.f32(2 * npt)
            pts = [(pts[2 * i], pts[2 * i + 1]) for i in range(npt)]
            if sum(NB_PTS.get(c, 99) for c in cmds) != npt:
                raise Erreur('cmds %s / %d pts a %d' % (cmds, npt, debut))
            rem = self.remplissage()
            trait = self.u8(); fin = None
            if trait == 2:
                self.p += 1
                rt = self.remplissage()
                cap, join = self.u8(), self.u8(); larg, x1, x2 = self.f32(3)
                fin = dict(rem=rt, cap=cap, join=join, larg=larg, x=(x1, x2))
            elif trait:
                raise Erreur('trait %d a %d : %s' % (trait, self.p, self.b[self.p - 2:self.p + 40].hex(' ')))
            if self.trace: print('  ' * prof, 'chemin', fl, len(cmds), rem['type'], fin, 'a', debut)
            return dict(type='chemin', flags=fl, cmds=cmds, pts=pts, rem=rem, fin=fin)
        if t == 3:
            x1 = self.u8(); x2 = 0
            m = self.f32(6); page = self.u32(); w, h = self.f32(2)
            if self.trace: print('  ' * prof, 'image', page, w, h, 'a', debut)
            return dict(type='image', x=(x1, x2), m=m, page=page, w=w, h=h)
        raise Erreur('type inconnu %d a %d : %s' % (t, debut, self.b[debut:debut + 32].hex(' ')))
