"""Patche accessories.swf (copie staging) : ajoute l'import de a14.swf comme les libs vanilla.
  python patch_accessories.py
Produit accessories.swf (patche) dans ce dossier. N'installe rien.
"""
import os, struct, zlib, sys

ICI = os.path.dirname(os.path.abspath(__file__)).replace('\\', '/')
SRC = 'C:/RetroClient/dist/windows/resources/app/retroclient/clips/sprites/accessories/accessories.swf'
CHID = 13                       # id local libre (1-12 pris)
URL = b'clips/sprites/accessories/a14.swf\x00'
NAME = b'[Link a14]\x00'


def lire_tags(body, start):
    tags = []
    p = start
    while p < len(body):
        code = struct.unpack_from('<H', body, p)[0]; tc = code >> 6; ln = code & 0x3f; hs = 2; p += 2
        if ln == 0x3f:
            ln = struct.unpack_from('<I', body, p)[0]; hs = 6; p += 4
        tags.append((tc, p, ln, hs)); p += ln
        if tc == 0:
            break
    return tags, p


def tag_bytes(code, data):
    if len(data) >= 0x3f:
        return struct.pack('<HI', (code << 6) | 0x3f, len(data)) + data
    return struct.pack('<H', (code << 6) | len(data)) + data


def main():
    raw = open(SRC, 'rb').read()
    assert raw[:3] == b'CWS', 'format inattendu'
    ver = raw[3]
    body = zlib.decompress(raw[8:])
    # entete : rect + frameRate(2) + frameCount(2)
    nb = body[0] >> 3
    hdr = (5 + nb * 4 + 7) // 8 + 4
    tags, _ = lire_tags(body, hdr)

    # 1) nouvel ImportAssets (tag 57)
    import_tag = tag_bytes(57, URL + struct.pack('<H', 1) + struct.pack('<H', CHID) + NAME)
    # position : juste apres le dernier ImportAssets existant
    last_imp_end = None
    for tc, p, ln, hs in tags:
        if tc == 57:
            last_imp_end = p - hs + hs + ln  # fin du tag
            last_imp_end = (p - hs) + hs + ln
    assert last_imp_end is not None, 'aucun ImportAssets trouve'

    # 2) placer CHID dans le DefineSprite agrege (celui qui contient des PlaceObject des masters importes)
    #    on l'identifie : DefineSprite (39) ayant >5 PlaceObject2 d'enfants = les masters
    sprite = None
    for tc, p, ln, hs in tags:
        if tc == 39:
            cid, nfr = struct.unpack_from('<HH', body, p)
            sub, _ = lire_tags(body, p + 4)
            nplace = sum(1 for t in sub if t[0] == 26)
            if nplace >= 6 and sub[-1][0] == 0:
                sprite = (tc, p, ln, hs, cid, nfr, sub)
                break
    assert sprite, 'sprite agrege introuvable'
    tc, p, ln, hs, cid, nfr, sub = sprite
    # construire le nouveau corps du sprite : inserer PlaceObject(CHID) avant le 1er ShowFrame terminal
    place = tag_bytes(26, struct.pack('<BHH', 0x06, 12, CHID) + b'\x00')   # flags HasChar+HasMatrix, depth 12, char CHID, matrice vide
    # reconstruire la liste de sous-tags en octets, en inserant avant le dernier ShowFrame (juste avant End)
    sub_bytes = bytearray()
    inserted = False
    for i, (stc, sp, sln, shs) in enumerate(sub):
        if not inserted and stc == 1:   # premier ShowFrame -> inserer juste avant
            sub_bytes += place; inserted = True
        sub_bytes += body[sp - shs: sp + sln]
    assert inserted, 'pas de ShowFrame dans le sprite'
    new_sprite_body = struct.pack('<HH', cid, nfr) + bytes(sub_bytes)
    new_sprite_tag = tag_bytes(39, new_sprite_body)
    old_sprite_tag = body[p - hs: p + ln]

    # reconstruire le body : inserer import_tag apres les imports, remplacer le sprite
    new_body = bytearray(body)
    # remplacer le sprite d'abord (positions apres last_imp_end, pas d'impact sur l'insertion import si on gere les offsets)
    # pour simplicite : operer par remplacement de sous-chaines uniques
    b = bytes(body)
    assert b.count(old_sprite_tag) == 1, 'sprite non unique'
    b = b.replace(old_sprite_tag, new_sprite_tag, 1)
    # inserer l'import a la fin du dernier ImportAssets : position inchangee car en amont du sprite remplace
    b = b[:last_imp_end] + import_tag + b[last_imp_end:]

    out = ICI + '/accessories.swf'
    open(out, 'wb').write(b'CWS' + bytes([ver]) + struct.pack('<I', 8 + len(b)) + zlib.compress(b, 9))
    print('accessories.swf patche ecrit (%d o decompresse). Import a14 + place CHID %d.' % (len(b), CHID))


if __name__ == '__main__':
    main()
