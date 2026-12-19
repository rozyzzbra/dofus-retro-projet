"""Corrige la base la ou l'OFFICIEL (cache officiel lu par Abrak) et ABRAK sont d'accord et ou mon serveur differe.

Ecrit sortie/corrections.sql, sortie/annuler.sql et sortie/RAPPORT.md ; n'applique rien.
Usage : python -I generer.py <dossier_tsv>   (export TSV : voir travail/abrak-recuperation/comparer_base.py)

Regles :
- meme id ET meme nom (accents perdus cote Abrak) ; jamais les creations (ids touches par creations/**/sortie/*.sql) ;
- on ne defait pas l'alignement 1.50 du 12/12 (creations/systemes/officiel-150) : un id qu'il a regle et qui differe encore
  est liste comme conflit, pas modifie ;
- objets : seulement les bonus de combat ; les dommages restent ranges sous 121 (choix du serveur, forgemagie) ;
- recettes non touchees (alignees sur le 1.50 le 12/12, voulu) ; Frigost non touche (creations).
"""
import glob, json, re, sys, unicodedata
from collections import Counter
from pathlib import Path

ICI = Path(__file__).resolve().parent
TX = Path('C:/DofusLocal/travail/abrak-recuperation/textes/retro')
TSV = Path(sys.argv[1])
OUT = ICI / 'sortie'
OUT.mkdir(exist_ok=True)
R = json.load(open(ICI / 'ref150.json', encoding='utf-8'))  # client officiel 1.50 decompile (reference du 12/12)


def charge(nom):
    d = json.load(open(TX / f'{nom}.json', encoding='utf-8'))['_Data']
    return d[next(iter(d))]


def tsv(nom):
    l = (TSV / f'{nom}.tsv').read_bytes().decode('utf-8').split('\n')
    t = l[0].rstrip('\r').split('\t')
    return [dict(zip(t, x.rstrip('\r').split('\t'))) for x in l[1:] if x.strip()]


def sans(s):
    s = unicodedata.normalize('NFD', (s or '').replace('\u0153', 'oe').replace('\u00e6', 'ae'))
    return ''.join(c for c in s if unicodedata.category(c) != 'Mn').lower()


def meme_nom(abrak, moi):
    """nom Abrak (accents -> \\ufffd) contre nom local."""
    a = re.sub(r'\s+', ' ', (abrak or '').lower()).strip()
    m = re.sub(r'\s+', ' ', sans(moi)).strip()
    rx = re.escape(a).replace('\ufffd', '.{1,2}').replace(re.escape('\ufffd'), '.{1,2}')
    return re.fullmatch(rx, m) is not None or re.fullmatch(rx, re.sub(r'\s+', ' ', (moi or '').lower()).strip()) is not None


q = lambda s: "'" + str(s).replace('\\', '\\\\').replace("'", "''") + "'"
do, un, rap, n = [], [], [], Counter()


def maj(table, idcol, i, ch):
    do.append(f'UPDATE {table} SET ' + ', '.join(f'{k}={q(b)}' for k, (a, b) in ch.items()) + f' WHERE {idcol}={i};')
    un.append(f'UPDATE {table} SET ' + ', '.join(f'{k}={q(a)}' for k, (a, b) in ch.items()) + f' WHERE {idcol}={i};')


# ids des creations et de l'alignement 1.50
crea = {t: set() for t in ('monsters', 'item_template', 'itemsets', 'sorts')}
for f in glob.glob('C:/DofusLocal/creations/**/sortie/*.sql', recursive=True) + \
        glob.glob('C:/DofusLocal/creations/donjons/punk/donjon/*.sql'):
    if 'corrections-abrak' in f.replace('\\', '/'):
        continue  # pas notre propre sortie
    t = open(f, encoding='utf-8', errors='replace').read()
    for tb in crea:
        for m in re.finditer(r'(?:INSERT INTO|REPLACE INTO|UPDATE)\s+`?' + tb + r'`?\b(.*?);', t, re.S | re.I):
            s = m.group(1)
            w = re.search(r'WHERE\s+id\s*(?:=|IN)\s*\(?([\d,\s]+)', s, re.I)
            if w:
                crea[tb] |= {int(x) for x in re.findall(r'\d+', w.group(1))}
            for v in re.finditer(r'(?:VALUES|\),)\s*\(\s*(\d+)', s, re.I):
                crea[tb].add(int(v.group(1)))
off150 = {t: {} for t in ('monsters', 'item_template')}
for l in open('C:/DofusLocal/creations/systemes/officiel-150/officiel.sql', encoding='utf-8'):
    m = re.match(r'UPDATE (monsters|item_template) SET (.*) WHERE id=(\d+);', l)
    if m:
        off150[m.group(1)][int(m.group(3))] = m.group(2)

# ---------------- monstres ----------------
EXCLUS = {1196}  # Demi Pere Fwetar : PA 100 au grade 2 dans la reference, valeur farfelue
A, O = {int(k): v for k, v in charge('ANKXTRASO_0_M').items()}, {int(k): v for k, v in charge('TEMPANKXTRASO_ofc_M').items()}
for r in tsv('monsters'):
    i = int(r['id'])
    if i in EXCLUS or i not in A or i not in O or i in crea['monsters'] or not meme_nom(A[i].get('n'), r['name']):
        continue
    G, P, T = r['grades'].split('|'), r['pdvs'].split('|'), r['points'].split('|')
    G2, P2, T2, quoi = list(G), list(P), list(T), Counter()
    cib = {'l': [], 'lp': [], 'ap': [], 'mp': []}
    for k in range(len(G)):
        a, o = A[i].get(f'g{k + 1}') or {}, O[i].get(f'g{k + 1}') or {}
        r150 = R['M'].get(str(i), {}).get(f'g{k + 1}') or {}
        niv = r150.get('l') if r150.get('l') is not None else (a.get('l') if a.get('l') == o.get('l') else None)

        def cible(champ):  # 1.50 si connu ; sinon Abrak = officiel, et seulement si c'est le meme niveau
            if r150.get(champ) is not None and (champ != 'lp' or r150[champ] > 0):
                return r150[champ]
            if a.get(champ) is not None and a.get(champ) == o.get(champ) and (champ != 'lp' or a[champ] > 0) \
                    and a.get('l') == niv:
                return a[champ]
            return None
        for c in cib:
            cib[c].append(cible(c) if '@' in G[k] and k < len(P) and k < len(T) and ';' in T[k] else None)
    n_g = min(len(G), len(P), len([x for x in T if ';' in x]))
    for c in cib:  # un champ n'est change que si la cible est connue pour TOUS les grades
        if any(v is None for v in cib[c][:n_g]) or len(cib[c]) < n_g:
            cib[c] = [None] * len(cib[c])
    for k in range(n_g):
        if '@' not in G[k] or ';' not in T[k]:
            continue
        lv, res = G[k].split('@', 1)
        pt = T[k].split(';')
        if cib['l'][k] is not None and str(cib['l'][k]) != lv:
            G2[k] = f"{cib['l'][k]}@{res}"; quoi['niveau'] += 1
        if cib['lp'][k] is not None and str(cib['lp'][k]) != P[k]:
            P2[k] = str(cib['lp'][k]); quoi['PV'] += 1
        pa = str(cib['ap'][k]) if cib['ap'][k] is not None else pt[0]
        pm = str(cib['mp'][k]) if cib['mp'][k] is not None else pt[1]
        if [pa, pm] != pt[:2]:
            if pa != pt[0]: quoi['PA'] += 1
            if pm != pt[1]: quoi['PM'] += 1
            T2[k] = ';'.join([pa, pm] + pt[2:])
    ch = {c: (old, '|'.join(new)) for c, old, new in (('grades', r['grades'], G2), ('pdvs', r['pdvs'], P2),
                                                      ('points', r['points'], T2)) if old != '|'.join(new)}
    if not ch:
        continue
    if i in off150['monsters']:
        n['monstres en conflit avec le 1.50'] += 1
        rap.append(f'- conflit monstre {i} {r["name"]} (regle le 12/12 sur le 1.50) : non modifie')
        continue
    maj('monsters', 'id', i, ch)
    n['monstres'] += 1
    rap.append(f'- monstre {i} {r["name"]} : ' + ', '.join(f'{k} x{v}' for k, v in quoi.items())
               + (f' ; PA/PM {r["points"]} -> {ch["points"][1]}' if 'points' in ch else '')
               + (f' ; niveaux {r["grades"].split("|")[0].split("@")[0]}.. -> {ch["grades"][1].split("|")[0].split("@")[0]}..' if 'grades' in ch else '')
               + (f' ; PV {r["pdvs"]} -> {ch["pdvs"][1]}' if 'pdvs' in ch else ''))

# ---------------- objets (bonus de combat, meme regle que l'alignement 1.50) ----------------
BON = {110, 111, 112, 115, 116, 117, 118, 119, 121, 122, 123, 124, 125, 126, 127, 128, 138, 145, 152, 153, 154, 155,
       156, 157, 160, 161, 168, 169, 171, 174, 175, 176, 177, 178, 179, 182, 186, 220, 225} | set(range(91, 102)) | \
      set(range(210, 220)) | set(range(230, 250))
hx = lambda z: int(z, 16) if re.fullmatch('[0-9a-fA-F]+', z or '') else 0
dec = lambda s: [e.split('#') for e in (s or '').split(',') if re.match('[0-9a-fA-F]+#', e)]


def cle(L):
    return Counter((112 if hx(e[0]) == 121 else hx(e[0]), hx(e[1]), max(hx(e[1]), hx(e[2]) if len(e) > 2 else 0))
                   for e in L if hx(e[0]) in BON)


def conv(e):
    e = [z or '0' for z in e]
    de = e[-1] if re.fullmatch(r'\d+d\d+\+-?\d+', e[-1]) else None
    v = (e[1:-1] if de else e[1:]) + ['0'] * 3
    if hx(e[0]) == 112:
        e[0] = '79'  # le serveur range les dommages sous 121
    return '#'.join([e[0], v[0], v[1], v[2]] + [de or f'0d0+{hx(v[0])}'])


EQ = {1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 11, 16, 17, 19, 20, 21, 22, 82}
AU = {int(k): v for k, v in charge('ANKXTRASO_0_I')['u'].items()}
AI, OI = {int(k): v for k, v in charge('ANKXTRASO_0_ISTA').items()}, {int(k): v for k, v in charge('TEMPANKXTRASO_ofc_ISTA').items()}
for r in tsv('item_template'):
    i = int(r['id'])
    if (i not in AI or i not in OI) and str(i) not in R['ISTA'] or i in crea['item_template']:
        continue
    if int(r['type'] or 0) not in EQ:  # equipement seulement (meme regle que le 12/12)
        continue
    nom_ref = R['noms_objets'].get(str(i)) or AU.get(i, {}).get('n')
    if not (meme_nom(nom_ref, r['name']) or sans(nom_ref) == sans(r['name'])):
        continue
    a, b, o = dec(r['statsTemplate']), dec(AI.get(i, '')), dec(OI.get(i, ''))
    if str(i) in R['ISTA']:
        b = dec(str(R['ISTA'][str(i)]))  # le 1.50 fait foi
    elif cle(b) != cle(o):
        continue
    if cle(a) == cle(b):
        continue
    if not cle(b):
        n['objets laisses (officiel sans bonus)'] += 1
        continue
    new = ','.join([conv(e) for e in b if hx(e[0]) in BON] + ['#'.join(e) for e in a if hx(e[0]) not in BON])
    if len(new) > 300:
        n['objets trop longs'] += 1
        continue
    assert cle(dec(new)) == cle(b), (i, new)
    if i in off150['item_template']:
        n['objets en conflit avec le 1.50'] += 1
        rap.append(f'- conflit objet {i} {r["name"]} (regle le 12/12 sur le 1.50) : non modifie')
        continue
    maj('item_template', 'id', i, {'statsTemplate': (r['statsTemplate'], new)})
    n['objets'] += 1
    rap.append(f'- objet {i} {r["name"]} : {r["statsTemplate"]} -> {new}')

# ---------------- panoplies ----------------
AS, OS = {int(k): v for k, v in charge('ANKXTRASO_0_IS').items()}, {int(k): v for k, v in charge('TEMPANKXTRASO_ofc_IS').items()}


def bonus_abrak(v):
    out = []
    for nb in range(2, 10):
        d = {}
        for p in (v.get('b', {}).get(f'e{nb}', '') or '').split(','):
            f = p.split('#')
            if len(f) >= 2 and f[0]:
                e = int(f[0], 16)
                if e < 100:
                    continue  # pas un bonus de caracteristique
                e = 125 if e == 110 else e
                d[e] = d.get(e, 0) + int(f[1] or '0', 16)
        out.append(d)
    return out


def bonus_moi(s):
    out = []
    for part in (s.split(';') + [''] * 8)[:8]:
        d = {}
        for p in part.split(','):
            if ':' in p:
                x, y = p.split(':')[:2]
                d[int(x)] = d.get(int(x), 0) + int(y)
        out.append(d)
    return out


for r in tsv('itemsets'):
    i = int(r['ID'])
    if (i not in AS or i not in OS) and str(i) not in R['IS'] or i in crea['itemsets'] or i in (216, 323) or not meme_nom((R['IS'].get(str(i)) or AS.get(i, {})).get('n'), r['name']):
        continue
    a, o, m = bonus_abrak(AS.get(i, {})), bonus_abrak(OS.get(i, {})), bonus_moi(r['bonus'])
    if str(i) in R['IS']:
        a = bonus_abrak(R['IS'][str(i)])  # le 1.50 fait foi
    elif a != o:
        continue
    if a == m or not any(a):
        continue
    new = ';'.join(','.join(f'{k}:{v}' for k, v in d.items()) for d in a)
    if any(v == 0 for d in a for v in d.values()):
        n['panoplies laissees (bonus a 0 dans la reference)'] += 1
        continue
    maj('itemsets', 'ID', i, {'bonus': (r['bonus'], new)})
    n['panoplies'] += 1
    rap.append(f'- panoplie {i} {r["name"]} : {r["bonus"]} -> {new}')

# ---------------- sorts de classe ----------------
SA, SO = {int(k): v for k, v in charge('ANKXTRASO_0_S').items()}, {int(k): v for k, v in charge('TEMPANKXTRASO_ofc_S').items()}
classe = {int(s) for v in charge('ANKXTRASO_0_G').values() for s in v.get('s', {}).values()}


def effs(d):
    return [(e.get('0'), e.get('1'), e.get('2'), e.get('3'), e.get('4', 0), e.get('5'), e.get('6')) for e in (d or {}).values()] if isinstance(d, dict) else []


for r in tsv('sorts'):
    i = int(r['id'])
    if i not in classe or i not in SA or i not in SO or i in crea['sorts']:
        continue
    ch = {}
    for lv in range(1, 7):
        a, o, txt = SA[i].get(f'l{lv}'), SO[i].get(f'l{lv}'), r.get(f'lvl{lv}', '')
        if not a or a != o or not txt or txt == '-1':
            continue
        f = txt.split(',')
        nouveau = list(f)
        for idx in (0, 1):  # effets normaux / critiques : on ne change que les valeurs, effet par effet
            mine = [x.split(';') for x in f[idx].strip().split('|')] if f[idx].strip() not in ('', '-1') else []
            ab = effs(a.get(str(idx)))
            if len(mine) != len(ab) or any(int(x[0]) != e[0] for x, e in zip(mine, ab)):
                continue
            out = []
            for x, e in zip(mine, ab):
                y = list(x)
                y[1] = str(e[1] if e[1] is not None else -1)
                y[2] = str(e[2] if e[2] is not None else -1)
                y[4] = str(e[4])
                if len(y) > 6 and e[6]:
                    y[6] = e[6]
                out.append(';'.join(y))
            lead = f[idx][:len(f[idx]) - len(f[idx].lstrip())]
            nouveau[idx] = lead + '|'.join(out)
        for k in (2, 3, 4, 5, 6, 12, 13, 14):
            if k < len(f) and str(a.get(str(k))).lstrip('-').isdigit() and f[k].strip().lstrip('-').isdigit() \
                    and int(f[k]) != int(a[str(k)]):
                lead = f[k][:len(f[k]) - len(f[k].lstrip())]
                nouveau[k] = lead + str(a[str(k)])
        s = ','.join(nouveau)
        if s != txt:
            ch[f'lvl{lv}'] = (txt, s)
    if ch:
        maj('sorts', 'id', i, ch)
        n['sorts'] += 1
        rap.append(f'- sort {i} {r["nom"]} : niveaux ' + ', '.join(k[3:] for k in ch))

(OUT / 'corrections.sql').write_text('SET NAMES utf8;\n' + '\n'.join(do) + '\n', encoding='utf-8', newline='\n')
(OUT / 'annuler.sql').write_text('SET NAMES utf8;\n' + '\n'.join(un) + '\n', encoding='utf-8', newline='\n')
(OUT / 'RAPPORT.md').write_text('# Corrections officiel + Abrak (13/12/2026)\n\n' + '\n'.join(f'- {k} : {v}' for k, v in n.items())
                                + '\n\n## Detail\n' + '\n'.join(rap) + '\n', encoding='utf-8')
print(dict(n), 'requetes', len(do))
