# Monstres immobiles au repos, comme dans Dofus Retro : l'animation "static" (R et L) des sprites ajoutes est reduite a sa
# premiere image. Marche, course, attaques, coup recu, bonus et mort ne changent pas. Enleve aussi les images devenues inutiles.
#   python -I repos_fixe.py --essai        dit ce qui serait change
#   python -I repos_fixe.py                sauvegarde puis corrige overlay-local, dist et les sources dans creations\
#   options : --sauf 9155,9156 (garder ceux-la animes)
import os, sys, glob, struct, zlib, shutil, time
CLIPS = 'resources/app/retroclient/clips/sprites/'
OVERLAY, DIST = 'C:/RetroClient/overlay-local/' + CLIPS, 'C:/RetroClient/dist/windows/' + CLIPS
SOURCES = ['C:/DofusLocal/creations/donjons/punk/swf/', 'C:/DofusLocal/creations/donjons/merkator/sprites/', 'C:/DofusLocal/creations/donjons/frigost/glours/sprites/',
           'C:/DofusLocal/creations/donjons/frigost/kolosso/sprites/']

def tag(c, d, long=False):
    return (struct.pack('<HI', c << 6 | 63, len(d)) if long or len(d) >= 63 else struct.pack('<H', c << 6 | len(d))) + d
def tags(b, o=0):
    L = []
    while o < len(b):
        h, = struct.unpack_from('<H', b, o); o += 2; l = h & 63
        if l == 63: l, = struct.unpack_from('<I', b, o); o += 4
        L.append((h >> 6, b[o:o + l])); o += l
        if h >> 6 == 0: break
    return L
def u16(b, o=0): return struct.unpack_from('<H', b, o)[0]
def poses(clip):                                         # ids poses dans un clip
    return {u16(x, 3) for t, x in tags(clip, 4) if t == 26 and x[0] & 2}

def figer(donnees):
    """-> (nouveau swf ou None si deja fixe, images avant)"""
    v = donnees[3]; b = zlib.decompress(donnees[8:]) if donnees[:1] == b'C' else donnees[8:]
    deb = (5 + 4 * (b[0] >> 3) + 7) // 8 + 4; L = tags(b, deb); clips = {u16(x): x for t, x in L if t == 39}; noms = {}
    for t, x in L:
        if t == 56:
            i = 2
            for _ in range(u16(x)): j = x.index(b'\0', i + 2); noms[x[i + 2:j].decode('latin1')] = u16(x, i); i = j + 1
    cible = set(); autres = set()
    def descendre(c, s):
        if c in clips and c not in s:
            s.add(c)
            for k in poses(clips[c]): descendre(k, s)
    for n, c in noms.items(): descendre(c, cible if n.lower().startswith('static') else autres)
    if not cible: raise ValueError('pas d\'animation static')
    longs = [c for c in cible if u16(clips[c], 2) > 1]
    if not longs: return None, 1
    if set(longs) & autres: raise ValueError('clip static partage avec une autre animation')
    avant = max(u16(clips[c], 2) for c in longs)
    for c in longs:
        corps = b''
        for t, x in tags(clips[c], 4):
            corps += tag(t, x)
            if t == 1: break
        clips[c] = struct.pack('<HH', c, 1) + corps + tag(0, b'')
    utiles = set(noms.values()); pile = list(utiles); formes = {u16(x): x for t, x in L if t == 32}; complet = True
    while pile:
        c = pile.pop(); k = set()
        if c in clips: k = poses(clips[c])
        elif c in formes:
            x = formes[c]; o = 2 + (5 + 4 * (x[2] >> 3) + 7) // 8
            if x[o] == 1 and x[o + 1] in (0x40, 0x41, 0x42, 0x43): k = {u16(x, o + 2)}
            else: complet = False                        # forme inconnue : on garde tout
        pile += k - utiles; utiles |= k
    corps = b''
    for t, x in L:
        if t == 39: x = clips[u16(x)]
        if complet and t in (32, 36, 39) and u16(x) not in utiles: continue
        corps += tag(t, x, t == 36)
    b = b[:deb] + corps
    return b'CWS' + bytes([v]) + struct.pack('<I', 8 + len(b)) + zlib.compress(b, 9), avant

def main():
    a = sys.argv[1:]; essai = '--essai' in a; sauf = a[a.index('--sauf') + 1].split(',') if '--sauf' in a else []
    sauv = 'C:/DofusLocal/sauvegardes/sprites-avant-repos-fixe/' + time.strftime('%Y%m%d-%H%M%S') + '/'; nb = 0
    noms = [os.path.basename(p) for p in sorted(glob.glob(OVERLAY + '*.swf'))]
    for n in noms:
        if n[:-4] in sauf: continue
        for d in [OVERLAY, DIST] + SOURCES:
            if not os.path.exists(d + n): continue
            vieux = open(d + n, 'rb').read()
            try: neuf, av = figer(vieux)
            except ValueError as e: print(n, 'NON MODIFIE :', e); continue
            if neuf is None: continue
            if d == OVERLAY: print('%s  repos : %d images -> 1   %d Ko -> %d Ko' % (n, av, len(vieux) // 1024, len(neuf) // 1024))
            nb += 1
            if essai: continue
            s = sauv + d.replace(':', '') + n; os.makedirs(os.path.dirname(s), exist_ok=True); shutil.copy2(d + n, s)
            open(d + n, 'wb').write(neuf)
    print(('ESSAI : %d fichiers a corriger' % nb) if essai else 'CORRIGE : %d fichiers ; sauvegarde : %s ; relancer le client' % (nb, sauv) if nb else 'rien a corriger')

if __name__ == '__main__': main()
