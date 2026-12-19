"""Pose le soleil Retro (objet 1030, calque 2) sur les sorties des cartes.

Pour chaque carte Lua : regroupe les cases moveEndTeleport par destination et
pose un soleil sur la case du milieu de chaque groupe (sans ecraser un objet).
Met a jour le Lua serveur et les swf client (overlay-local + dist), avec
sauvegarde dans sauvegardes/cartes/soleils-<date>/.

  python -I poser_soleils.py [--essai] fichier.lua|dossier ...
A relancer apres une regeneration des cartes (generer_cartes.py).
"""
import sys, os, re, glob, shutil, time
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import mapio

SOLEIL = 1030
CLIENTS = [r'C:/RetroClient/overlay-local/resources/app/retroclient/data/maps',
           r'C:/RetroClient/dist/windows/resources/app/retroclient/data/maps']
SAUV = r'C:/DofusLocal/sauvegardes/cartes/soleils-' + time.strftime('%Y%m%d-%H%M%S')


ARRIVEES = {}  # carte -> cases ou l'on arrive (a eviter, sinon on repart aussitot)


def lire_arrivees(fichiers):
    for f in fichiers:
        s = open(f, encoding='utf-8', errors='ignore').read()
        for m, c in re.findall(r'moveEndTeleport\(\s*(\d+)\s*,\s*(\d+)\s*\)', s):
            ARRIVEES.setdefault(m, set()).add(int(c))


def traiter(path, essai):
    txt, date, key, data = mapio.lire_lua(path)
    groupes = {}
    for cell, dest in re.findall(r'\[(\d+)\]\s*=\s*moveEndTeleport\(([^)]*)\)', txt):
        groupes.setdefault(dest.replace(' ', ''), []).append(int(cell))
    if not groupes:
        return 0
    clair = mapio.dechiffrer(data, key)
    cases = [clair[i * 10:i * 10 + 10] for i in range(len(clair) // 10)]
    poses = []
    pris = {int(c) for c in re.findall(r'\[(\d+)\]\s*=', txt)}
    arr = [mapio.xy(c) for c in ARRIVEES.get(os.path.basename(path).split('_')[0], ())]
    for dest, cells in groupes.items():
        cells = sorted(c for c in cells if c < len(cases))
        if any(mapio.info(cases[c])['obj2'] == SOLEIL for c in cells):
            continue
        mi, mj = mapio.xy(cells[len(cells) // 2])
        # case visible et cliquable : 2 rangees a l'interieur du bord
        cand = []
        for c in range(len(cases)):
            I, J = mapio.xy(c)
            if not (3 <= J <= 29 and 2 <= I <= 26) or c in pris:
                continue
            if any(abs(I - a) + abs(J - b) <= 4 for a, b in arr):
                continue
            i = mapio.info(cases[c])
            if i['active'] and i['mov'] > 0 and i['obj2'] == 0:
                cand.append(((I - mi) ** 2 + (J - mj) ** 2, c))
        if not cand:
            print('  pas de case libre pour la sortie', dest)
            continue
        c = min(cand)[1]
        i = mapio.info(cases[c])
        cases[c] = mapio.coder(i['active'], i['mov'], i['los'], i['ground'], i['obj1'],
                               SOLEIL, i['level'], i['slope'])
        pris.add(c)
        poses.append((c, dest))
    if not poses:
        return 0
    nid = os.path.basename(path).split('_')[0]
    print('%s : soleils %s' % (os.path.basename(path), ', '.join('%d->%s' % p for p in poses)))
    if essai:
        return len(poses)
    neuf = mapio.chiffrer(''.join(cases), key)
    os.makedirs(SAUV, exist_ok=True)
    shutil.copy2(path, SAUV)
    swfs = [f for d in CLIENTS for f in glob.glob('%s/%s_%s*.swf' % (d, nid, date))]
    for i, f in enumerate(swfs):
        shutil.copy2(f, os.path.join(SAUV, '%d_%s' % (i, os.path.basename(f))))
        mapio.remplacer_swf(f, data, neuf, f)
    b = open(path, 'rb').read()
    assert b.count(data.encode()) == 1
    b = b.replace(data.encode(), neuf.encode())
    ajout = ''.join('    [%d] = moveEndTeleport(%s),\n' % (c, d.replace(',', ', ')) for c, d in poses)
    nl = b'\r\n' if b'\r\n' in b else b'\n'
    tete = b'map.onMovementEnd = {' + nl
    assert b.count(tete) == 1
    b = b.replace(tete, tete + ajout.replace('\n', nl.decode()).encode())
    open(path, 'wb').write(b)
    if len(swfs) < 2:
        print('  ATTENTION : %d swf client trouve(s) pour %s' % (len(swfs), nid))
    return len(poses)


def main():
    essai = '--essai' in sys.argv
    cibles = [a for a in sys.argv[1:] if a != '--essai']
    fichiers = []
    for c in cibles:
        fichiers += sorted(glob.glob(c + '/**/*.lua', recursive=True)) if os.path.isdir(c) else [c]
    lire_arrivees(glob.glob(r'C:/DofusLocal/serveur/game/scripts/data/**/*.lua', recursive=True))
    total = sum(traiter(f, essai) for f in fichiers)
    print('%d soleil(s) %s.' % (total, 'a poser (essai)' if essai else 'poses, sauvegarde : ' + SAUV))


if __name__ == '__main__':
    main()
