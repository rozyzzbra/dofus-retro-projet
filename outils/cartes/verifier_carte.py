"""verifier_carte.py : verifie des cartes et des donjons installes, SANS rien modifier.

Usage :
  python -I verifier_carte.py 16000 16001 16010-16015        cartes (ids ou plages)
  python -I verifier_carte.py --donjon C:/.../SerreRoyalmouth.lua   cartes + cases du script de donjon

Verifie pour chaque carte :
  - Lua serveur trouve, swf client present dans dist ET overlay, identiques ;
  - la data du Lua est bien celle du swf (sinon le client affiche une autre carte que le serveur) ;
  - dechiffrement : 479 cases valides ;
  - pente : aucune case active a 0 (sinon sol invisible) ;
  - graphismes : chaque sol / objet utilise existe dans les bibliotheques du client (sinon trou ou case vide) ;
  - cases de depart : 2 equipes, marchables, sans doublon, reliees a pied ;
  - sorties (onMovementEnd -> moveEndTeleport) : case de depart marchable, carte cible existante, case cible marchable.
Avec --donjon : cases des groupes, arrivees apres combat (winDest), entree du donjon, teleports et PNJ.
Code de sortie 1 s'il y a au moins une ERREUR.
"""
import sys, os, re, glob, json, zlib, struct
from collections import deque
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from mapio import *

SCRIPTS = 'C:/DofusLocal/serveur/game/scripts'
SERVEUR_CARTES = SCRIPTS + '/data/maps'
CLIENT = 'C:/RetroClient/dist/windows/resources/app/retroclient'
OVERLAY = 'C:/RetroClient/overlay-local/resources/app/retroclient'
CACHE_GFX = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'gfx_ids.json')

erreurs, alertes = [], []
def err(c, t): erreurs.append('%s : %s' % (c, t))
def alerte(c, t): alertes.append('%s : %s' % (c, t))


def exports(path):
    d = open(path, 'rb').read()
    if d[:3] == b'CWS': d = d[:8] + zlib.decompress(d[8:])
    nb = d[8] >> 3; p = 8 + (5 + nb * 4 + 7) // 8 + 4; ex = set()
    while p < len(d):
        h = struct.unpack('<H', d[p:p + 2])[0]; p += 2; t, l = h >> 6, h & 63
        if l == 63: l = struct.unpack('<I', d[p:p + 4])[0]; p += 4
        if t == 56:
            q = p; n = struct.unpack('<H', d[q:q + 2])[0]; q += 2
            for _ in range(n):
                q += 2; e = d.index(b'\0', q); ex.add(d[q:e].decode('latin-1')); q = e + 1
        if t == 0: break
        p += l
    return ex


def gfx_connus():
    """ids des sols (g*.swf) et objets (o*.swf) du client, mis en cache."""
    fichiers = sorted(glob.glob(CLIENT + '/clips/gfx/[go]*.swf'))
    cle = {os.path.basename(f): os.path.getmtime(f) for f in fichiers}
    if os.path.exists(CACHE_GFX):
        c = json.load(open(CACHE_GFX))
        if c.get('cle') == cle: return set(c['sols']), set(c['objets'])
    sols, objets = set(), set()
    for f in fichiers:
        ids = {int(x) for x in exports(f) if x.isdigit()}
        (sols if os.path.basename(f).startswith('g') else objets).update(ids)
    json.dump({'cle': cle, 'sols': sorted(sols), 'objets': sorted(objets)}, open(CACHE_GFX, 'w'))
    return sols, objets


_cartes = {}
def charger(mid):
    if mid in _cartes: return _cartes[mid]
    luas = sorted({os.path.normpath(p) for p in glob.glob(SERVEUR_CARTES + '/**/%d_*.lua' % mid, recursive=True)})
    if len(luas) != 1:
        _cartes[mid] = None; return None
    texte, date, key, data = lire_lua(luas[0])
    clair = dechiffrer(data, key) if key and re.fullmatch(r'[0-9a-fA-F]+', data) else data   # cartes non chiffrees
    cells = [clair[i:i + 10] for i in range(0, len(clair), 10)]
    _cartes[mid] = dict(lua=luas[0], texte=texte, date=date, key=key, data=data, cells=cells)
    return _cartes[mid]


def marchable(c, n):
    return 0 <= n < len(c['cells']) and info(c['cells'][n])['mov'] > 0


def relies(c, depart):
    dist = {depart}; f = deque([depart])
    while f:
        n = f.popleft()
        for m in voisins(n):
            if m not in dist and marchable(c, m): dist.add(m); f.append(m)
    return dist


def verifier(mid, sols, objets):
    nom = 'carte %d' % mid
    luas = sorted({os.path.normpath(p) for p in glob.glob(SERVEUR_CARTES + '/**/%d_*.lua' % mid, recursive=True)})
    if len(luas) != 1: err(nom, '%d fichier(s) Lua serveur' % len(luas)); return
    try:
        c = charger(mid)
    except Exception as e:
        err(nom, 'Lua illisible / dechiffrement impossible (%s)' % e); return
    nom = '%s (%s)' % (nom, os.path.basename(c['lua']))
    swf = CLIENT + '/data/maps/%d_%sX.swf' % (mid, c['date'])
    ov = OVERLAY + '/data/maps/%d_%sX.swf' % (mid, c['date'])
    if not os.path.exists(swf): err(nom, 'swf client absent de dist : %s' % os.path.basename(swf))
    if not os.path.exists(ov): alerte(nom, 'swf absent de overlay-local (perdu au prochain build si dist est recree)')
    if os.path.exists(swf) and os.path.exists(ov) and open(swf, 'rb').read() != open(ov, 'rb').read():
        err(nom, 'swf de dist different de celui de overlay-local (le prochain build ecrasera dist)')
    if os.path.exists(swf):
        b = open(swf, 'rb').read(); u = b[:8] + zlib.decompress(b[8:]) if b[:3] == b'CWS' else b
        meme = u.count(c['data'].encode()) == 1 or u.lower().count(c['data'].lower().encode()) == 1
        if not meme and c.get('key'):                  # Lua en clair, swf chiffre : dechiffrer le swf avec la cle du Lua
            for hx in re.findall(rb'[0-9A-Fa-f]{%d}' % (len(c['data']) * 2), u):
                try: meme = meme or dechiffrer(hx.decode(), c['key']) == c['data']
                except Exception: pass
        if not meme:
            err(nom, 'la data du Lua serveur ne correspond pas au swf client (serveur et client voient 2 cartes differentes)')
    cells = c['cells']
    if len(cells) != NB_CASES or any(len(x) != 10 or any(ch not in HASH for ch in x) for x in cells):
        err(nom, 'cases invalides (%d cases)' % len(cells)); return
    actives = [n for n in range(NB_CASES) if info(cells[n])['active']]
    pente0 = [n for n in actives if info(cells[n])['slope'] == 0]
    if pente0: err(nom, '%d case(s) active(s) avec pente 0 -> sol invisible (ex. %s)' % (len(pente0), pente0[:5]))
    manq_s, manq_o = set(), set()
    for n in actives:
        i = info(cells[n])
        if i['ground'] and i['ground'] not in sols: manq_s.add(i['ground'])
        for o in (i['obj1'], i['obj2']):
            if o and o not in objets and o < 100000: manq_o.add(o)
    if manq_s: err(nom, 'sols inexistants dans le client : %s' % sorted(manq_s)[:10])
    if manq_o: err(nom, 'objets inexistants dans le client : %s' % sorted(manq_o)[:10])
    nb_m = sum(marchable(c, n) for n in range(NB_CASES))
    m = re.search(r'map\.positions\s*=\s*"([^"]*)"', c['texte'])
    if not m: alerte(nom, 'pas de map.positions (pas de combat possible ici ?)')
    else:
        eq = m.group(1).split('|')
        if len(eq) != 2 or not eq[0] or not eq[1]: err(nom, 'map.positions doit avoir 2 equipes non vides')
        else:
            e0, e1 = decoder_pos(eq[0]), decoder_pos(eq[1])
            if len(set(e0 + e1)) != len(e0 + e1): err(nom, 'case de depart en double')
            mauvaises = [n for n in e0 + e1 if not marchable(c, n)]
            if mauvaises: err(nom, 'cases de depart non marchables : %s' % mauvaises)
            else:
                r = relies(c, e0[0]); coupe = [n for n in e0 + e1 if n not in r]
                if coupe: alerte(nom, 'cases de depart non reliees a pied (plateformes, combat a distance ?) : %s' % coupe)
    sorties = re.findall(r'\[(\d+)\]\s*=\s*moveEndTeleport\((\d+),\s*(\d+)\)', c['texte'])
    for cell, cm, cc in sorties:
        cell, cm, cc = int(cell), int(cm), int(cc)
        if not (0 <= cell < NB_CASES and info(cells[cell])['active']): err(nom, 'sortie case %d inactive' % cell)
        cible = charger(cm)
        if cible is None: err(nom, 'sortie case %d -> carte %d introuvable' % (cell, cm))
        elif not marchable(cible, cc): err(nom, 'sortie case %d -> carte %d case %d non marchable' % (cell, cm, cc))
    print('  %-40s %3d marchables, %d sorties, depart %s' % (nom, nb_m, len(sorties), 'ok' if m else '-'))


def verifier_donjon(path):
    t = open(path, encoding='utf-8').read(); nom = os.path.basename(path)
    print('donjon', nom)
    data_lua = open(SCRIPTS + '/Data.lua', encoding='utf-8').read()
    mod = 'data/' + os.path.splitext(nom)[0]
    if not re.search(r'^\s*requireReload\("%s"\)' % re.escape(mod), data_lua, re.M): err(nom, 'pas charge dans Data.lua (%s)' % mod)
    ids = set()
    for mid, cell, dm, dc in re.findall(r'\[(\d+)\]\s*=\s*\{cell\s*=\s*(\d+).*?winDest\s*=\s*\{(\d+),\s*(\d+)\}', t):
        mid, cell, dm, dc = map(int, (mid, cell, dm, dc)); ids.add(mid)
        c = charger(mid)
        if c is None: err(nom, 'salle %d introuvable' % mid); continue
        if not marchable(c, cell): err(nom, 'salle %d : case du groupe %d non marchable' % (mid, cell))
        d = charger(dm)
        if d is None: err(nom, 'salle %d : winDest carte %d introuvable' % (mid, dm))
        elif not marchable(d, dc): err(nom, 'salle %d : winDest %d case %d non marchable' % (mid, dm, dc))
        else: ids.add(dm)
    for dm, dc in re.findall(r'(?:teleport\(|Dungeon\([^{]*\{|ENTREE\s*=\s*\{)(\d+),\s*(\d+)', t):
        dm, dc = int(dm), int(dc); d = charger(dm)
        if d is None: err(nom, 'teleport vers carte %d introuvable' % dm)
        elif not marchable(d, dc): err(nom, 'teleport vers carte %d case %d non marchable' % (dm, dc))
        else: ids.add(dm)
    for var, mid in re.findall(r'local\s+(\w+)\s*=\s*MAPS\[(\d+)\]', t):
        for cell in re.findall(r'%s\.npcs\[\d+\]\s*=\s*\{(\d+)' % var, t):
            c = charger(int(mid))
            if c is None: err(nom, 'carte du PNJ %s introuvable' % mid)
            elif not info(c['cells'][int(cell)])['active']: err(nom, 'PNJ sur case inactive %s/%s' % (mid, cell))
            ids.add(int(mid))
    return sorted(ids)


args = sys.argv[1:]; ids = []
while args:
    x = args.pop(0)
    if x == '--donjon': ids += verifier_donjon(args.pop(0))
    elif '-' in x: a, b = map(int, x.split('-')); ids += list(range(a, b + 1))
    else: ids.append(int(x))
sols, objets = gfx_connus()
print('cartes :')
for mid in sorted(set(ids)): verifier(mid, sols, objets)
print()
for a in alertes: print('ALERTE', a)
for e in erreurs: print('ERREUR', e)
print('=> %d erreur(s), %d alerte(s)' % (len(erreurs), len(alertes)))
sys.exit(1 if erreurs else 0)
