# abrak.py : lecture des cartes du jeu Abrak (paquets Godot non chiffres) + metadonnees du cache MA recupere,
# et geometrie des cartes Retro (toutes tailles). Lecture seule.
import os, re, json, glob, struct, collections, sys
sys.path.insert(0, 'C:/DofusLocal/outils/cartes'); import mapio

ABRAK = os.path.join(os.environ['APPDATA'], 'Abrak Launcher', 'Abrak', 'Game', 'resources', 'app', 'retroclient')
MA_JSON = 'C:/DofusLocal/travail/abrak-recuperation/textes/retro/ANKXTRASO_0_MA.json'
SERVEUR_MAPS = 'C:/DofusLocal/serveur/game/scripts/data/maps'


def _entrees(pck):
    f = open(pck, 'rb'); f.read(24)
    base, diro = struct.unpack('<QQ', f.read(16)); f.seek(diro); n = struct.unpack('<I', f.read(4))[0]; r = {}
    for _ in range(n):
        l = struct.unpack('<I', f.read(4))[0]; p = f.read(l).rstrip(b'\0').decode('utf8', 'replace')
        off, size = struct.unpack('<QQ', f.read(16)); f.read(16); fl = struct.unpack('<I', f.read(4))[0]
        r[p] = (base + off, size, fl)
    return r


EXTRACTION = 'C:/extraction/abrak_brut'   # extraction deja faite (cartes en JSON + manifeste des paquets)

_INDEX = None
def index():
    """{id: [(version, paquet, chemin_json, None)]} des cartes Abrak.
    Source : C:/extraction/abrak_brut/assets/maps (extraction faite) ; sinon lecture directe des paquets du jeu."""
    global _INDEX
    if _INDEX is None:
        _INDEX = collections.defaultdict(list)
        dossier = EXTRACTION + '/assets/maps'
        if os.path.isdir(dossier):
            paquet = {}
            for l in open(EXTRACTION + '/manifeste.csv', encoding='utf-8-sig'):
                c = l.rstrip('\n').split(';')
                if c[0].startswith('assets/maps/'): paquet[c[0][12:]] = c[1]
            for f in os.listdir(dossier):
                m = re.match(r'(\d+)_(\w+)\.json$', f)
                if m: _INDEX[int(m.group(1))].append((m.group(2), paquet.get(f, ''), dossier + '/' + f, None))
        else:
            for pck in sorted(glob.glob(ABRAK + '/*.pck')):
                for p, (o, s, fl) in _entrees(pck).items():
                    m = re.match(r'assets/maps/(\d+)_(\w+)\.json$', p)
                    if m and not fl & 1: _INDEX[int(m.group(1))].append((m.group(2), pck, o, s))
    return _INDEX


def _lire(e):
    if e[3] is None: return json.load(open(e[2], encoding='utf-8'))
    f = open(e[1], 'rb'); f.seek(e[2]); return json.loads(f.read(e[3]))


DATE_ABRAK = '2612130000'   # date donnee aux versions Abrak sans date (nommees 'AME', 'DELLTUS'...)


def carte(mid):
    """Version lisible (mapData en clair) la plus recente de la carte Abrak, ou None.
    Ordre : paquet le plus recent (patch_* apres data_*), puis date la plus grande, puis nom le plus long (AMEE > AME)."""
    def cle(e):
        d = e[0].rstrip('X')
        return (os.path.basename(e[1]), d.isdigit(), d if d.isdigit() else '', len(d), d)
    for e in sorted(index().get(mid, []), key=cle, reverse=True):
        d = _lire(e)
        if not d.get('encrypted'):
            v = e[0].rstrip('X')
            d['date'] = v if v.isdigit() else DATE_ABRAK; d['version_abrak'] = e[0]; d['paquet'] = os.path.basename(e[1])
            return d
    return None


_MA = None
def ma():
    global _MA
    if _MA is None: _MA = json.load(open(MA_JSON, encoding='utf8'))['_Data']['MA']
    return _MA


def cartes_locales():
    """{id: (chemin, w, h, x, y, sa)} des cartes du serveur local."""
    r = {}
    for p in glob.glob(SERVEUR_MAPS + '/**/*.lua', recursive=True):
        t = open(p, encoding='utf8', errors='replace').read(6000)
        m = re.search(r'MapDef\(\s*(\d+)\s*,\s*"\w+"\s*,\s*"\w*"\s*,\s*"\w*"\s*,\s*(\d+)\s*,\s*(\d+)\s*,\s*(-?\d+)\s*,\s*(-?\d+)\s*,\s*(\d+)', t)
        if m: r[int(m.group(1))] = (p,) + tuple(int(g) for g in m.groups()[1:])
    return r


def cases_locales(chemin):
    _, date, key, data = mapio.lire_lua(chemin)
    return mapio.dechiffrer(data, key) if all(c in '0123456789abcdefABCDEF' for c in data[:20]) else data


# ---------------------------------------------------------------- geometrie (largeur W quelconque)
def nb_cases(w, h): return w * h + (w - 1) * (h - 1)

def xy(n, w):
    r, k = divmod(n, 2 * w - 1)
    return (2 * k, 2 * r) if k < w else (2 * (k - w) + 1, 2 * r + 1)

def table(w, h): return {xy(n, w): n for n in range(nb_cases(w, h))}

def infos(data):
    return [mapio.info(data[i:i + 10]) for i in range(0, len(data) - 9, 10)]

def libre(i): return i['active'] and i['mov'] > 1
