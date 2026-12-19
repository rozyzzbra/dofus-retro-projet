# inventaire.py : cartes du jeu Abrak (client Godot) absentes du serveur local,
# regroupees par zone (series d'ids), avec leur compatibilite graphique avec le client 1.50.
# Ne lit que les paquets non chiffres (cartes). Ne modifie rien hors du dossier de sortie.
#   python -I inventaire.py [--sortie DOSSIER]
import os, sys, re, glob, json, struct, csv, collections, argparse
sys.path.insert(0, 'C:/DofusLocal/outils/cartes')
import mapio

ABRAK = os.path.join(os.environ['APPDATA'], 'Abrak Launcher', 'Abrak', 'Game', 'resources', 'app', 'retroclient')
SERVEUR = 'C:/DofusLocal/serveur/game/scripts/data/maps'
CACHE_GFX = 'C:/DofusLocal/outils/cartes/gfx_ids.json'
LANG_AS = None  # rempli si le Lang officiel des cartes a ete extrait


def entrees(pck):
    f = open(pck, 'rb')
    magic, fmt, ma, mi, pa, flags = struct.unpack('<4s5I', f.read(24))
    base, diro = struct.unpack('<QQ', f.read(16))
    f.seek(diro); n = struct.unpack('<I', f.read(4))[0]; r = {}
    for _ in range(n):
        l = struct.unpack('<I', f.read(4))[0]; p = f.read(l).rstrip(b'\0').decode('utf8', 'replace')
        off, size = struct.unpack('<QQ', f.read(16)); f.read(16); fl = struct.unpack('<I', f.read(4))[0]
        r[p] = (base + off, size, fl)
    return r


def cartes_abrak():
    """{id: [(date, pck, offset, taille)]} pour les cartes non chiffrees."""
    res = collections.defaultdict(list)
    for pck in sorted(glob.glob(ABRAK + '/*.pck')):
        for p, (o, s, fl) in entrees(pck).items():
            m = re.match(r'assets/maps/(\d+)_(\w+)\.json$', p)
            if m and not fl & 1: res[int(m.group(1))].append((m.group(2), pck, o, s))
    return res


def cartes_serveur():
    sv = {}
    for p in glob.glob(SERVEUR + '/**/*.lua', recursive=True):
        m = re.search(r'MapDef\(\s*(\d+)\s*,\s*"(\w+)"', open(p, encoding='utf8', errors='replace').read(400))
        if m: sv[int(m.group(1))] = m.group(2)
    return sv


def cle_date(d):
    # les dates 'aammjjhhmm' ; 'Nowel' (evenement de Noel) passe en dernier
    c = d.rstrip('X')
    return (1, c) if c.isdigit() else (0, c)


def lire(entree):
    d, pck, o, s = entree
    f = open(pck, 'rb'); f.seek(o); return json.loads(f.read(s))


def analyser(carte, sols, objets):
    data = carte.get('mapData', '')
    if carte.get('encrypted'): return None
    cases = [data[i:i + 10] for i in range(0, len(data) - 9, 10)]
    ms, mo, act, marche = set(), set(), 0, 0
    for c in cases:
        try: i = mapio.info(c)
        except ValueError: continue
        if not i['active']: continue
        act += 1; marche += i['mov'] > 0
        if i['ground'] and i['ground'] not in sols: ms.add(i['ground'])
        for o in (i['obj1'], i['obj2']):
            if o and o not in objets: mo.add(o)
    fond = carte.get('backgroundNum', 0)
    fond_ok = fond == 0 or fond in sols
    return dict(cases=len(cases), actives=act, marchables=marche, sols_manq=ms, obj_manq=mo,
                fond=fond, fond_ok=fond_ok, musique=carte.get('musicId', 0),
                dehors=carte.get('bOutdoor'), l=carte.get('width'), h=carte.get('height'))


def compatible(r):
    # graphismes et fond presents dans le client 1.50 (toutes les tailles existent deja en local : 8x12 ... 19x22)
    return not r['sols_manq'] and not r['obj_manq'] and r['fond_ok']


def series(ids, ecart=30):
    r = []
    for x in sorted(ids):
        if r and x - r[-1][-1] <= ecart: r[-1].append(x)
        else: r.append([x])
    return r


def lang_officiel():
    """{id_carte: 'Zone / Sous-zone [x,y]'} : textes Abrak recuperes (travail/abrak-recuperation,
    via lang_maps_abrak.json), sinon Lang officiel 1.39 (lang_maps_officiel.json)."""
    ici = os.path.dirname(os.path.abspath(__file__)); r = {}
    p = os.path.join(ici, 'lang_maps_officiel.json')
    if os.path.exists(p): r.update(json.load(open(p, encoding='utf8')))
    p = os.path.join(ici, 'lang_maps_abrak.json')
    if os.path.exists(p):
        for k, v in json.load(open(p, encoding='utf8')).items():
            r[k] = '%s / %s' % (v['zone'], v['sous_zone'])
    return r


def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('--sortie', default='C:/DofusLocal/creations/objets/abrak-inventaire')
    a = ap.parse_args(); os.makedirs(a.sortie, exist_ok=True)
    g = json.load(open(CACHE_GFX)); sols, objets = set(g['sols']), set(g['objets'])
    ab, sv = cartes_abrak(), cartes_serveur()
    noms = {int(k): v for k, v in lang_officiel().items()}

    manquantes = sorted(set(ab) - set(sv))
    plus_recentes = sorted(i for i in set(ab) & set(sv)
                           if any(d.rstrip('X').isdigit() and d.rstrip('X') > sv[i] for d, *_ in ab[i]))
    lignes, chiffrees, ancienne = {}, [], []
    for i in manquantes:
        r = e = None
        versions = sorted(ab[i], key=lambda x: cle_date(x[0]), reverse=True)
        for e in versions:
            r = analyser(lire(e), sols, objets)
            if r is not None: break
        if r is None: chiffrees.append(i); continue
        if e is not versions[0]: ancienne.append(i)
        r.update(id=i, date=e[0], versions=len(ab[i]), zone_officielle=noms.get(i, ''))
        lignes[i] = r

    # CSV detaille
    with open(os.path.join(a.sortie, 'cartes.csv'), 'w', newline='', encoding='utf-8-sig') as f:
        w = csv.writer(f, delimiter=';')
        w.writerow(['id', 'date', 'zone_officielle', 'actives', 'marchables', 'fond', 'fond_ok',
                    'musique', 'exterieur', 'sols_manquants', 'objets_manquants', 'compatible'])
        for i, r in lignes.items():
            ok = compatible(r)
            w.writerow([i, r['date'], r['zone_officielle'], r['actives'], r['marchables'], r['fond'],
                        'oui' if r['fond_ok'] else 'NON', r['musique'], 'oui' if r['dehors'] else 'non',
                        ' '.join(map(str, sorted(r['sols_manq']))), ' '.join(map(str, sorted(r['obj_manq']))),
                        'oui' if ok else 'non'])

    # Regroupement par series d'ids
    groupes = []
    for s in series(lignes):
        rs = [lignes[i] for i in s]
        ok = [r for r in rs if compatible(r)]
        manq = collections.Counter()
        for r in rs:
            manq.update(('sol %d' % x for x in r['sols_manq']))
            manq.update(('objet %d' % x for x in r['obj_manq']))
            if not r['fond_ok']: manq['fond %d' % r['fond']] += 1
        zo = collections.Counter(r['zone_officielle'] for r in rs if r['zone_officielle'])
        mus = collections.Counter(r['musique'] for r in rs).most_common(2)
        groupes.append(dict(debut=s[0], fin=s[-1], n=len(s), ok=len(ok), manq=manq, zones=zo,
                            vides=sum(1 for r in rs if r['actives'] == 0), musiques=mus,
                            dehors=sum(1 for r in rs if r['dehors'])))
    json.dump([dict(g, manq=dict(g['manq']), zones=dict(g['zones'])) for g in groupes],
              open(os.path.join(a.sortie, 'zones.json'), 'w', encoding='utf8'), ensure_ascii=False, indent=1)

    # Rapport
    tot_ok = sum(g['ok'] for g in groupes)
    gfx_manq = collections.Counter()
    for g in groupes: gfx_manq.update({k: 1 for k in g['manq']})
    with open(os.path.join(a.sortie, 'RAPPORT.md'), 'w', encoding='utf8') as f:
        f.write('# Inventaire des cartes Abrak absentes du serveur local\n\n')
        f.write('- Cartes Abrak : %d ; serveur local : %d\n' % (len(ab), len(sv)))
        f.write('- Absentes du serveur local : **%d**, dont **%d compatibles** avec le client 1.50 '
                '(tous les sols, objets et fonds existent)\n' % (len(lignes), tot_ok))
        f.write('- Chiffrees dans toutes leurs versions (cle detenue par le serveur Abrak, illisibles) : **%d**\n' % len(chiffrees))
        f.write('- Lues dans une version plus ancienne que la derniere (derniere chiffree) : %d\n' % len(ancienne))
        f.write('- Cartes communes ou Abrak a une version plus recente : %d\n\n' % len(plus_recentes))
        f.write('## Series (zones probables)\n\n| ids | cartes | compatibles | ext. | zone officielle | graphismes manquants (nb de cartes) |\n|---|---|---|---|---|---|\n')
        for g in sorted(groupes, key=lambda g: -g['n']):
            zo = ', '.join('%s (%d)' % kv for kv in g['zones'].most_common(3))
            mq = ', '.join('%s (%d)' % kv for kv in g['manq'].most_common(5)) + (' ...' if len(g['manq']) > 5 else '')
            f.write('| %d-%d | %d | %d | %d | %s | %s |\n' % (g['debut'], g['fin'], g['n'], g['ok'], g['dehors'], zo, mq))
        f.write('\n## Par sous-zone (cartes lisibles)\n\n| zone / sous-zone | cartes | compatibles | ids |\n|---|---|---|---|\n')
        pz = collections.defaultdict(list)
        for i, r in lignes.items(): pz[r['zone_officielle'] or '(inconnue)'].append(r)
        for z, rs in sorted(pz.items(), key=lambda kv: -len(kv[1])):
            ids = sorted(r['id'] for r in rs)
            f.write('| %s | %d | %d | %s |\n' % (z, len(rs), sum(1 for r in rs if compatible(r)),
                    ', '.join('%d-%d' % (s[0], s[-1]) if len(s) > 1 else str(s[0]) for s in series(ids))))
        f.write('\n## Cartes chiffrees par sous-zone\n\n')
        cz = collections.Counter(noms.get(i, '(inconnue)') for i in chiffrees)
        for z, n in cz.most_common(): f.write('- %s : %d\n' % (z, n))
        f.write('\n## Graphismes manquants les plus bloquants (nb de series touchees)\n\n')
        for k, n in gfx_manq.most_common(30): f.write('- %s : %d\n' % (k, n))
        f.write('\n## Cartes chiffrees (illisibles), par serie\n\n')
        for s in series(chiffrees):
            f.write('- %d-%d : %d\n' % (s[0], s[-1], len(s)))
        f.write('\n## Cartes communes plus recentes chez Abrak\n\n%s\n' % ' '.join(map(str, plus_recentes)))
    print('cartes manquantes lisibles', len(lignes), 'compatibles', tot_ok, 'chiffrees', len(chiffrees),
          'series', len(groupes),
          'plus recentes chez Abrak', len(plus_recentes))
    print('rapport :', os.path.join(a.sortie, 'RAPPORT.md'))


if __name__ == '__main__':
    main()
