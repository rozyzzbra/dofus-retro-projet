# generer.py : reprend des cartes du jeu Abrak (client Godot, fichiers non chiffres) pour le serveur local + client 1.50.
#   python -I generer.py [zone]          (defaut : vulkania ; voir ZONES)
# Ecrit dans sortie/<zone>/ :
#   cartes/<id>_<x>_<y>.lua   serveur (MapDef en clair + cle, placements de combat, sorties onMovementEnd)
#   cartes/<id>_<date>X.swf   client (meme donnees, chiffrees avec la cle)
#   Lang<Zone>.as             client : aire, sous-zones, cartes (coordonnees, placements)
#   RAPPORT.md                cartes reprises / ecartees, sorties posees, cartes non reliees
# Sorties : une case "changement de carte" par cote ouvert (comme les cartes officielles : mouvement 2,
# la plus proche du milieu du bord), reliee a la carte voisine par les coordonnees ; arrivee a 2 pas
# a l'interieur, en face. Les cartes empilees sur les memes coordonnees (interieurs, grottes...) ne sont pas reliees.
# Ne modifie rien hors de sortie/.
import os, sys, json, struct, zlib, collections
ICI = os.path.dirname(os.path.abspath(__file__)).replace('\\', '/')
sys.path.insert(0, ICI); import abrak as A
sys.path.insert(0, 'C:/DofusLocal/outils/cartes'); import mapio

ZONES = {
    'vulkania': dict(aires=[90, 61], classe='LangVulkania', dossier='vulkania',
                     # passeur (bateau) : PNJ au quai de la Baie de Cania (carte 9866, comme le bateau de Frigost) et au Port de Vulkania
                     passeur=dict(pnj=1640, gfx=9045, couleurs=(9124393, 16753920, 3355443), nom='Capitaine Brasier',
                                  fichier='VulkaniaAcces', prix=500, questions=(10340, 10341), reponses=(103400, 103401),
                                  continent=dict(map=9866, pnj=226, arrivee=241, nom='la Baie de Cania'),
                                  ile=dict(map=32000, nom='Port de Vulkania'),
                                  texte_aller="Ohé ! Je suis le %s. Mon navire file vers Vulkania, une île brûlante où grondent les volcans et où rôdent de drôles de reptiles.",
                                  texte_retour="Tu as eu ton compte de lave et de cendres ? Je peux te ramener à %s.")),
    # Ile de Sakai : le donjon d'Abrak (sous-zone 867) n'est pas repris, on garde la Mine de Sakai deja installee
    # (son Contremaitre est aussi pose devant l'entree de la mine, carte 32384).
    'sakai': dict(aires=[72], classe='LangSakaiIle', dossier='sakai', soleils=True,
                  # portes : (carte, case declencheur, carte d'arrivee, case declencheur d'en face) dans les deux sens
                  portes=[(32366, 160, 32367, 434),        # ponton -> plaine
                          (32367, 192, 32395, 343),        # taverne
                          (32380, 139, 32392, 338),        # Mine Uskule
                          (32392, 194, 32393, 386), (32392, 142, 32394, 308),
                          (32382, 136, 32391, 313)],       # Grotte Arcie
                  # monstres sur toute l'ile (Plaine + Foret enneigee), pas dans les mines de mineur (864 Mine Uskule, 865 Grotte Arcie)
                  monstres={sa: [4100, 4101, 4102, 4103, 4104, 4105, 4106] for sa in (862, 863)},
                  pnj_en_plus=[(32384, 1630, 149)],
                  # Obsidienne comme Abrak : objet interactif 150 (dessin 9278 de o16), competence 201 (mineur)
                  lang_en_plus=['      if(sKey == "IO" && o.g != undefined && o.d != undefined)', '      {',
                                '         o.g[9278] = 150;', '         o.d[150] = {sk:[201],t:1,n:"Obsidienne"};', '      }',
                                '      if(sKey == "SK" && (o[201] == undefined || o[201].io != 150))', '      {',
                                '         o[201] = {d:"Collecter",j:24,io:150,c:"J?V:-",i:20519};', '      }'],          # Contremaitre de la Mine de Sakai (donjon existant)
                    # comme Abrak : marin de Madrestam (port d'Amakna), traversee gratuite, dialogues 32290-32297 d'Abrak
                    passeur=dict(pnj=1641, gfx=9045, couleurs=(3368601, 15658734, 3355443), nom='John Loque',
                                 fichier='SakaiAcces', aller=[(32290, 32291), (32292, 32293), (32294, 32295)], retour=(32296, 32297),
                                 continent=dict(map=9467, pnj=240, arrivee=254, nom='Madrestam'),
                                 ile=dict(map=32366, nom='ponton de Sakaï', pnj=265, arrivee=249))),
}
GFX = 'C:/DofusLocal/outils/cartes/gfx_ids.json'
CLE_SOURCE = 'C:/DofusLocal/serveur/game/scripts/data/maps/dungeons/DragonPig/9395_DragonPig_Maze_Exit.lua'
SWF_MODELE = 'C:/RetroClient/dist/windows/resources/app/retroclient/data/maps/10000_0706131721X.swf'


# ---------------------------------------------------------------- swf client
def _swf_entete():
    b = open(SWF_MODELE, 'rb').read(); d = b[:8] + zlib.decompress(b[8:])
    nb = d[8] >> 3; pos = 8 + (5 + nb * 4 + 7) // 8 + 4
    entete = d[8:pos]; tags = []
    while pos < len(d):
        h = struct.unpack('<H', d[pos:pos + 2])[0]; p0 = pos; pos += 2; t, l = h >> 6, h & 63
        if l == 63: l = struct.unpack('<I', d[pos:pos + 4])[0]; pos += 4
        tags.append((t, d[p0:pos + l], d[pos:pos + l])); pos += l
        if t == 0: break
    fond = [x for t, x, _ in tags if t == 9][0]
    act = [c for t, _, c in tags if t == 12][0]
    # appel System.security.allowDomain(_parent._url) : actions entre le pool et le 1er setVariable, recopiees telles quelles
    q = 3 + struct.unpack('<H', act[1:3])[0]; debut = q
    while True:
        c = act[q]
        if c == 0x96 and act[q + 3] == 0x08 and act[q + 4] == 5: break     # push constante 5 ('id')
        q += 1 + (2 + struct.unpack('<H', act[q + 1:q + 3])[0] if c >= 0x80 else 0)
    return d[3], entete, fond, act[debut:q]

_ENT = None
def swf(mid, w, h, fond, ambiance, musique, dehors, capacites, donnees_chiffrees, aggro=True):
    global _ENT
    if _ENT is None: _ENT = _swf_entete()
    version, entete, tag_fond, appel = _ENT
    noms = ['System', 'security', '_parent', '_url', 'allowDomain', 'id', 'width', 'height', 'backgroundNum',
            'ambianceId', 'musicId', 'bOutdoor', 'capabilities', 'mapData', donnees_chiffrees,
            'canAggro', 'canUseInventory', 'canUseObject', 'canChangeCharac']
    pool = struct.pack('<H', len(noms)) + b''.join(s.encode('latin-1') + b'\0' for s in noms)
    a = b'\x88' + struct.pack('<H', len(pool)) + pool + appel
    def push(*vals):
        corps = b''
        for v in vals:
            if isinstance(v, bool): corps += b'\x05' + bytes([1 if v else 0])
            elif isinstance(v, int): corps += b'\x07' + struct.pack('<i', v)
            else: corps += b'\x08' + bytes([v[1]])       # ('c', index) : constante
        return b'\x96' + struct.pack('<H', len(corps)) + corps
    for i, v in ((5, mid), (6, w), (7, h), (8, fond), (9, ambiance), (10, musique), (11, bool(dehors)), (12, capacites)):
        a += push(('c', i), v) + b'\x1d'
    a += push(('c', 13), ('c', 14)) + b'\x1d'
    for i, v in ((15, bool(aggro)), (16, True), (17, True), (18, True)):
        a += push(('c', i), v) + b'\x1d'
    a += b'\x00'
    tag = struct.pack('<HI', (12 << 6) | 63, len(a)) + a
    corps = entete + tag_fond + tag + b'\x40\x00' + b'\x00\x00'
    brut = b'FWS' + bytes([version]) + struct.pack('<I', 8 + len(corps)) + corps
    return b'CWS' + bytes([version]) + struct.pack('<I', len(brut)) + zlib.compress(brut[8:], 9)


# ---------------------------------------------------------------- cases
def mov(cellule, m):
    h = [mapio.HASH.index(c) for c in cellule]; h[2] = (h[2] & ~0x38) | ((m & 7) << 3)
    return ''.join(mapio.HASH[v] for v in h)

MAX_SOLS_REMPLACES = 10     # au-dela, la carte serait trouee : ecartee


def recoder(cellule, ground, obj1, obj2):
    """Meme case avec un autre sol / objets (garde activite, ligne de vue, mouvement, niveau, pente, rotations...)."""
    h = [mapio.HASH.index(c) for c in cellule]
    h[0] = (h[0] & ~(0x18 | 0x04 | 0x02)) | ((ground >> 6) & 0x18) | ((obj1 >> 11) & 0x04) | ((obj2 >> 12) & 0x02)
    h[2] = (h[2] & ~7) | ((ground >> 6) & 7); h[3] = ground & 0x3F
    h[4] = (h[4] & ~1) | ((obj1 >> 12) & 1); h[5] = (obj1 >> 6) & 0x3F; h[6] = obj1 & 0x3F
    h[7] = (h[7] & ~1) | ((obj2 >> 12) & 1); h[8] = (obj2 >> 6) & 0x3F; h[9] = obj2 & 0x3F
    out = ''.join(mapio.HASH[v] for v in h)
    i = mapio.info(out); assert (i['ground'], i['obj1'], i['obj2']) == (ground, obj1, obj2)
    return out


COTES = {'haut': (0, -1), 'bas': (0, 1), 'gauche': (-1, 0), 'droite': (1, 0)}
OPPOSE = {'haut': 'bas', 'bas': 'haut', 'gauche': 'droite', 'droite': 'gauche'}

def bord(cs, w, h, cote):
    """Case de sortie d'un cote : libre, dans la rangee du bord (comme les sorties officielles), la plus proche du milieu."""
    X, Y = 2 * w - 2, 2 * h - 2
    test = {'haut': lambda x, y: y <= 1, 'bas': lambda x, y: y >= Y - 1,
            'gauche': lambda x, y: x <= 1, 'droite': lambda x, y: x >= X - 1}[cote]
    c = [n for n, i in enumerate(cs) if A.libre(i) and test(*A.xy(n, w))]
    if not c:   # bord un peu en retrait (rangee 2)
        test2 = {'haut': lambda x, y: y <= 2, 'bas': lambda x, y: y >= Y - 2,
                 'gauche': lambda x, y: x <= 2, 'droite': lambda x, y: x >= X - 2}[cote]
        c = [n for n, i in enumerate(cs) if A.libre(i) and test2(*A.xy(n, w))]
    if not c: return None
    mil = (X / 2, Y / 2)
    return min(c, key=lambda n: (abs(A.xy(n, w)[0] - mil[0]) if cote in ('haut', 'bas') else abs(A.xy(n, w)[1] - mil[1]), n))

SOLEILS = (1030, 4088)

def soleils(c):
    """Sorties d'Abrak : cases portant un soleil (objet 1030 / 4088) au bord -> {cote: case}."""
    w, h = c['w'], c['h']; X, Y = 2 * w - 2, 2 * h - 2; out = {}
    for n, i in enumerate(c['cs']):
        if not (A.libre(i) and (i['obj1'] in SOLEILS or i['obj2'] in SOLEILS)): continue
        x, y = A.xy(n, w)
        d = {'haut': y, 'bas': Y - y, 'gauche': x, 'droite': X - x}
        cote = min(d, key=d.get)
        if d[cote] <= 3: out.setdefault(cote, n)
    return out

def pres(c, depart):
    """Case libre a 2 pas du declencheur 'depart' (pas une sortie), la plus proche du centre."""
    w, h = c['w'], c['h']; T = A.table(w, h); X, Y = 2 * w - 2, 2 * h - 2
    x0, y0 = A.xy(depart, w)
    pris = set(c['sorties'])
    r = [n for n, i in enumerate(c['cs']) if A.libre(i) and n != depart and n not in pris
         and 2 <= abs(A.xy(n, w)[0] - x0) + abs(A.xy(n, w)[1] - y0) <= 4]
    r.sort(key=lambda n: (abs(abs(A.xy(n, w)[0] - x0) + abs(A.xy(n, w)[1] - y0) - 2),
                          abs(A.xy(n, w)[0] - X / 2) + abs(A.xy(n, w)[1] - Y / 2), n))
    return r[0] if r else None

def arrivee(cs, w, h, depart, cote_sortie, interdits):
    """Case a 2 pas vers l'interieur depuis la case de sortie 'depart' (cote 'cote_sortie' de cette carte)."""
    T = A.table(w, h); X, Y = 2 * w - 2, 2 * h - 2
    dx, dy = COTES[cote_sortie]
    def interieur(n):
        x, y = A.xy(n, w); r = []
        for ax, ay in ((1, 1), (-1, -1), (1, -1), (-1, 1)):
            if (ax * dx + ay * dy) < 0:              # s'eloigne du bord
                m = T.get((x + ax, y + ay))
                if m is not None and A.libre(cs[m]) and m not in interdits: r.append(m)
        return sorted(r, key=lambda m: (abs(A.xy(m, w)[0] - X / 2) + abs(A.xy(m, w)[1] - Y / 2), m))
    n = depart
    for _ in range(2):
        r = interieur(n)
        if not r: break
        n = r[0]
    return n if n != depart else None


def placements(p1, p2, cs, mid, rap):
    """Cases de depart des 2 equipes : seulement des cases valides, marchables, sans doublon ; sinon aucune."""
    def nettoie(s):
        s = ''.join(ch for ch in s if ch in mapio.HASH); s = s[:len(s) // 2 * 2]
        return [n for n in mapio.decoder_pos(s) if n < len(cs) and A.libre(cs[n])]
    a, b = nettoie(p1), nettoie(p2)
    b = [n for n in b if n not in a]
    if not a or not b:
        if p1 or p2: rap['placements de combat invalides (retires)'].append(mid)
        return '', ''
    if (mapio.coder_pos(a), mapio.coder_pos(b)) != (p1, p2): rap['placements de combat corriges'].append(mid)
    return mapio.coder_pos(a), mapio.coder_pos(b)


# ---------------------------------------------------------------- passeur (bateau aller / retour)
def passeur(Z, zone, S, cartes, rap, esc):
    """Ecrit sortie/<zone>/<fichier>.lua (PNJ serveur) ; renvoie les lignes du Lang client (nom du PNJ, dialogues)."""
    P = Z.get('passeur')
    if not P: return []
    ile = P['ile']; c = cartes.get(ile['map'])
    if c is None: rap['passeur : carte de l\'ile absente'].append(ile['map']); return []
    w, h = c['w'], c['h']; T = A.table(w, h); X, Y = 2 * w - 2, 2 * h - 2
    pris = set(c['sorties']) | {a for cc in cartes.values() for (v, a, _) in cc['sorties'].values() if v == ile['map']}
    pris |= set(mapio.decoder_pos(c['p1'])) | set(mapio.decoder_pos(c['p2'])) if c['p1'] and c['p2'] else set()
    def voisins(n):
        x, y = A.xy(n, w); return [T[q] for q in ((x + 1, y + 1), (x - 1, y - 1), (x + 1, y - 1), (x - 1, y + 1)) if q in T]
    libres = [n for n, i in enumerate(c['cs']) if A.libre(i) and n not in pris]
    libres.sort(key=lambda n: (abs(A.xy(n, w)[0] - X / 2) + abs(A.xy(n, w)[1] - Y / 2), n))
    pnj_ile, arr_ile = ile.get('pnj'), ile.get('arrivee')
    for n in ([] if pnj_ile is not None else libres):
        v = [m for m in voisins(n) if m in libres]
        if len(v) >= 2: pnj_ile, arr_ile = n, v[0]; break
    if pnj_ile is None: rap['passeur : pas de case libre sur l\'ile'].append(ile['map']); return []
    if 'aller' in P: return passeur_abrak(Z, zone, S, P, pnj_ile, arr_ile, esc)
    ct = P['continent']; qa, qr = P['questions']; ra, rr = P['reponses']
    lua = ['-- %s : passeur %s, bateau entre %s et %s.' % (zone, P['nom'], ct['nom'], ile['nom']),
           '-- Genere par C:\\DofusLocal\\creations\\monde\\cartes-abrak\\generer.py : ne pas modifier a la main.',
           'local CONTINENT = {map = %d, pnj = %d, arrivee = %d}' % (ct['map'], ct['pnj'], ct['arrivee']),
           'local ILE = {map = %d, pnj = %d, arrivee = %d}' % (ile['map'], pnj_ile, arr_ile),
           'local PRIX = %d' % P['prix'],
           'local Q_ALLER, Q_RETOUR = %d, %d' % (qa, qr),
           'local R_ALLER, R_RETOUR = %d, %d' % (ra, rr),
           '', 'local npc = Npc(%d, %d)' % (P['pnj'], P['gfx']), 'npc.colors = {%d, %d, %d}' % P['couleurs'], '',
           '---@param p Player', '---@param answer number', 'function npc:onTalk(p, answer)',
           '    local surIle = p:mapID() == ILE.map',
           '    if answer == 0 then',
           '        local reponses = {}',
           '        if p:kamas() >= PRIX then table.insert(reponses, surIle and R_RETOUR or R_ALLER) end',
           '        p:ask(surIle and Q_RETOUR or Q_ALLER, reponses)',
           '    elseif answer == R_ALLER or answer == R_RETOUR then',
           '        local dest = (answer == R_ALLER) and ILE or CONTINENT',
           '        if p:modKamas(-PRIX) then p:teleport(dest.map, dest.arrivee) end',
           '        p:endDialog()', '    end', 'end', '', 'RegisterNPCDef(npc)', '',
           'for _, lieu in ipairs({CONTINENT, ILE}) do',
           '    local m = MAPS[lieu.map]',
           '    if m then m.npcs[%d] = {lieu.pnj, 1} end' % P['pnj'], 'end']
    for carte, pnj, case in Z.get('pnj_en_plus', []):
        lua += ['', 'local m%d = MAPS[%d]' % (carte, carte), 'if m%d then m%d.npcs[%d] = {%d, 1} end' % (carte, carte, pnj, case)]
    open(S + '/%s.lua' % P['fichier'], 'w', encoding='utf-8', newline='\n').write('\n'.join(lua) + '\n')
    nom_ile = esc(ile['nom']); nom_ct = esc(ct['nom'])
    return ['      if(sKey == "N" && o.d != undefined && o.d[%d] == undefined)' % P['pnj'], '      {',
            '         o.d[%d] = {n:"%s",a:[3]};' % (P['pnj'], esc(P['nom'])), '      }',
            '      if(sKey == "D" && o.q != undefined && o.q[%d] == undefined)' % qa, '      {',
            '         o.q[%d] = "%s \\n \\nLa traversée coûte %d kamas.";' % (qa, esc(P['texte_aller'] % P['nom']), P['prix']),
            '         o.q[%d] = "%s \\n \\nLa traversée coûte %d kamas.";' % (qr, esc(P['texte_retour'] % ct['nom']), P['prix']),
            '         o.a[%d] = "Embarquer pour le %s (%d kamas).";' % (ra, nom_ile, P['prix']),
            '         o.a[%d] = "Retourner à %s (%d kamas).";' % (rr, nom_ct, P['prix']),
            '      }']


def passeur_abrak(Z, zone, S, P, pnj_ile, arr_ile, esc):
    """Passeur avec la suite de dialogues d'Abrak (textes repris de leur ancien Lang), gratuit."""
    D = json.load(open('C:/DofusLocal/travail/abrak-recuperation/textes/retro/ANKXTRASO_0_D.json', encoding='utf-8'))['_Data']['D']
    ct, ile = P['continent'], P['ile']; aller = P['aller']; qr, rr = P['retour']
    lua = ['-- %s : passeur %s, bateau entre %s et %s (dialogues d\'Abrak).' % (zone, P['nom'], ct['nom'], ile['nom']),
           '-- Genere par C:\\DofusLocal\\creations\\monde\\cartes-abrak\\generer.py : ne pas modifier a la main.',
           'local CONTINENT = {map = %d, pnj = %d, arrivee = %d}' % (ct['map'], ct['pnj'], ct['arrivee']),
           'local ILE = {map = %d, pnj = %d, arrivee = %d}' % (ile['map'], pnj_ile, arr_ile),
           '', 'local npc = Npc(%d, %d)' % (P['pnj'], P['gfx']), 'npc.colors = {%d, %d, %d}' % P['couleurs'], '',
           '---@param p Player', '---@param answer number', 'function npc:onTalk(p, answer)',
           '    local surIle = p:mapID() == ILE.map',
           '    if answer == 0 then',
           '        if surIle then p:ask(%d, {%d}) else p:ask(%d, {%d}) end' % ((qr, rr) + aller[0])]
    for (q0, r0), (q1, r1) in zip(aller, aller[1:]):
        lua += ['    elseif answer == %d then' % r0, '        p:ask(%d, {%d})' % (q1, r1)]
    for rep, dest in ((aller[-1][1], 'ILE'), (rr, 'CONTINENT')):
        lua += ['    elseif answer == %d then' % rep, '        p:teleport(%s.map, %s.arrivee)' % (dest, dest), '        p:endDialog()']
    lua += ['    end', 'end', '', 'RegisterNPCDef(npc)', '',
            'for _, lieu in ipairs({CONTINENT, ILE}) do', '    local m = MAPS[lieu.map]',
            '    if m then m.npcs[%d] = {lieu.pnj, 1} end' % P['pnj'], 'end']
    for carte, pnj, case in Z.get('pnj_en_plus', []):
        lua += ['', 'local m%d = MAPS[%d]' % (carte, carte), 'if m%d then m%d.npcs[%d] = {%d, 1} end' % (carte, carte, pnj, case)]
    open(S + '/%s.lua' % P['fichier'], 'w', encoding='utf-8', newline='\n').write('\n'.join(lua) + '\n')
    txt = lambda k, i: esc(D[k][str(i)].replace('\u2019', "'")).replace('\n', '\\n')
    paires = aller + [(qr, rr)]
    return (['      if(sKey == "N" && o.d != undefined && o.d[%d] == undefined)' % P['pnj'], '      {',
             '         o.d[%d] = {n:"%s",a:[3]};' % (P['pnj'], esc(P['nom'])), '      }',
             '      if(sKey == "D" && o.q != undefined && o.q[%d] == undefined)' % aller[0][0], '      {'] +
            ['         o.q[%d] = "%s";' % (q, txt('q', q)) for q, _ in paires] +
            ['         o.a[%d] = "%s";' % (r, txt('a', r)) for _, r in paires] + ['      }'])


# ---------------------------------------------------------------- generation
def main():
    zone = sys.argv[1] if len(sys.argv) > 1 else 'vulkania'
    Z = ZONES[zone]; S = ICI + '/sortie/' + zone; os.makedirs(S + '/cartes', exist_ok=True)
    for f in os.listdir(S + '/cartes'): os.remove(S + '/cartes/' + f)
    MA = A.ma(); g = json.load(open(GFX)); sols, objets = set(g['sols']), set(g['objets'])
    sas = {int(k): v for k, v in MA['sa'].items() if v.get('a') in Z['aires']}
    loc = {k: v for k, v in A.cartes_locales().items()          # sans nos propres cartes deja installees
           if '/maps/abrak-%s/' % Z['dossier'] not in v[0].replace('\\', '/')}
    _, _, CLE, _ = mapio.lire_lua(CLE_SOURCE)
    rap = collections.defaultdict(list); cartes = {}
    for k, m in MA['m'].items():
        mid = int(k)
        if m['sa'] not in sas or m['sa'] in Z.get('exclure_sa', []): continue
        if mid in loc: rap['deja sur le serveur'].append(mid); continue
        d = A.carte(mid)
        if d is None: rap['chiffree (illisible)'].append(mid); continue
        w, h = d['width'], d['height']; cs = A.infos(d['mapData'])
        if len(cs) != A.nb_cases(w, h): rap['donnees incoherentes'].append(mid); continue
        fond = d.get('backgroundNum', 0)
        if fond and fond not in sols: rap['fond absent du client'].append((mid, fond)); continue
        data = [d['mapData'][i:i + 10] for i in range(0, len(d['mapData']), 10)]
        # graphismes absents du client 1.50 : decor retire, sol remplace par le sol le plus courant de la carte
        ms = collections.Counter(i['ground'] for i in cs if i['active'] and i['ground'] and i['ground'] not in sols)
        mo = collections.Counter(o for i in cs if i['active'] for o in (i['obj1'], i['obj2']) if o and o not in objets)
        if sum(ms.values()) > MAX_SOLS_REMPLACES:
            rap['trop de sols absents du client'].append((mid, dict(ms))); continue
        if ms or mo:
            sol_ok = collections.Counter(i['ground'] for i in cs if i['active'] and i['ground'] in sols).most_common(1)
            for n, i in enumerate(cs):
                if not i['active']: continue
                g = i['ground'] if i['ground'] in sols or not i['ground'] else (sol_ok[0][0] if sol_ok else 0)
                o1 = i['obj1'] if i['obj1'] in objets or not i['obj1'] else 0
                o2 = i['obj2'] if i['obj2'] in objets or not i['obj2'] else 0
                if (g, o1, o2) != (i['ground'], i['obj1'], i['obj2']):
                    data[n] = recoder(data[n], g, o1, o2)
            rap['decor absent du client retire'].append((mid, 'sols %s' % dict(ms) if ms else '', 'objets %s' % dict(mo) if mo else ''))
            cs = A.infos(''.join(data))
        p1, p2 = placements(m.get('p1', ''), m.get('p2', ''), cs, mid, rap)
        cartes[mid] = dict(d=d, w=w, h=h, cs=cs, x=m['x'], y=m['y'], sa=m['sa'], p1=p1, p2=p2,
                           data=data, sorties={})

    # carte "de surface" par coordonnees : la plus petite id (les autres : interieurs / variantes, non reliees)
    par_pos = collections.defaultdict(list)
    for mid, c in cartes.items(): par_pos[(c['x'], c['y'])].append(mid)
    surface = {p: min(v) for p, v in par_pos.items()}
    for p, v in par_pos.items():
        for mid in v:
            if mid != surface[p]: rap['empilee (non reliee)'].append((mid, p, surface[p]))

    # sorties
    cases_sortie = {}
    for p, mid in surface.items():
        c = cartes[mid]
        sol = soleils(c) if Z.get('soleils') else {}
        for cote in COTES:
            n = sol.get(cote, bord(c['cs'], c['w'], c['h'], cote))
            if n is not None: cases_sortie[(mid, cote)] = n
    liens = 0
    for p, mid in sorted(surface.items(), key=lambda kv: kv[1]):
        c = cartes[mid]
        for cote, (dx, dy) in COTES.items():
            v = surface.get((p[0] + dx, p[1] + dy))
            if v is None or (mid, cote) not in cases_sortie: continue
            o = OPPOSE[cote]
            if (v, o) not in cases_sortie: continue          # pas de passage cote voisin
            cv = cartes[v]
            interdits = set(cases_sortie.get((v, k)) for k in COTES)
            arr = arrivee(cv['cs'], cv['w'], cv['h'], cases_sortie[(v, o)], o, interdits)
            if arr is None: rap['arrivee impossible'].append((mid, cote, v)); continue
            c['sorties'][cases_sortie[(mid, cote)]] = (v, arr, cote); liens += 1
    # portes (interieurs, ponton...) : declencheur -> arrivee a cote du declencheur d'en face
    for a, ca, b, cb in Z.get('portes', []):
        if a not in cartes or b not in cartes: rap['porte impossible (carte absente)'].append((a, b)); continue
        for (m1, c1, m2, c2) in ((a, ca, b, cb), (b, cb, a, ca)):
            arr = pres(cartes[m2], c2)
            if arr is None: rap['porte sans arrivee'].append((m1, c1, m2)); continue
            cartes[m1]['sorties'][c1] = (m2, arr, 'porte'); liens += 1
    for p, v in par_pos.items():
        for mid in v:
            if not cartes[mid]['sorties']: rap['carte sans sortie'].append((mid, p))

    # ecriture
    lang_m = []
    for mid, c in sorted(cartes.items()):
        data = list(c['data'])
        for n in c['sorties']: data[n] = mov(data[n], 2)            # case de changement de carte (comme l'officiel)
        clair = ''.join(data); assert all(ch in mapio.HASH for ch in clair)
        hexa = mapio.chiffrer(clair, CLE).lower(); assert mapio.dechiffrer(hexa, CLE) == clair
        d = c['d']; date = d['date']
        pos = (c['p1'] + '|' + c['p2']) if c['p1'] and c['p2'] else ''
        if not pos: rap['sans placements de combat'].append(mid)
        lua = ['-- %s, zone %s : carte reprise du jeu Abrak, version %s, paquet %s' % (sas[c['sa']]['n'].strip().replace('(', '').replace(')', ''), zone, d['version_abrak'], d['paquet']),
               '-- generee par C:\\DofusLocal\\creations\\monde\\cartes-abrak\\generer.py : ne pas modifier a la main',
               'local map = MapDef(', '        %d,' % mid, '        "%s",' % date, '        "%s",' % CLE, '        "%s",' % hexa,
               '        %d,' % c['w'], '        %d,' % c['h'], '        %d,' % c['x'], '        %d,' % c['y'], '        %d' % c['sa'], ')', '']
        if pos: lua.append('map.positions = "%s"' % pos)
        mobs = Z.get('monstres', {}).get(c['sa'])
        if mobs and pos:
            lua += ['map.capabilities = 98', 'map.mobGroupsCount = 2', 'map.mobGroupsMinSize = 2', 'map.mobGroupsMaxSize = 5',
                    'map.allowedMobGrades = {'] + ['\t{%d, %d},' % (m, g) for m in mobs for g in range(1, 6)] + ['}']
        else:
            lua += ['map.capabilities = 98', 'map.mobGroupsCount = 0', 'map.mobGroupsMaxSize = 0']
        if c['sorties']:
            lua += ['', 'map.onMovementEnd = {'] + ['    [%d] = moveEndTeleport(%d, %d), -- %s' % (n, v, a, cote)
                                                  for n, (v, a, cote) in sorted(c['sorties'].items())] + ['}']
        open(S + '/cartes/%d_%d_%d.lua' % (mid, c['x'], c['y']), 'w', encoding='utf-8', newline='\n').write('\n'.join(lua) + '\n')
        open(S + '/cartes/%d_%sX.swf' % (mid, date), 'wb').write(
            swf(mid, c['w'], c['h'], d.get('backgroundNum', 0), d.get('ambianceId', 0), d.get('musicId', 0),
                d.get('bOutdoor', True), 98, hexa, d.get('canAggro', True)))
        lang_m.append('               o.m[%d] = {x:%d,y:%d,sa:%d,p1:"%s",p2:"%s",o:true,ep:2};' % (mid, c['x'], c['y'], c['sa'], c['p1'], c['p2']))

    # Lang client
    esc = lambda s: s.strip().replace('\\', '\\\\').replace('"', '\\"')
    lignes = []
    for a in Z['aires']:
        av = MA['a'][str(a)]
        lignes.append('               o.a[%d] = {n:"%s",sua:%d};' % (a, esc(av['n']), av.get('sua', 0)))
    utilises = sorted({c['sa'] for c in cartes.values()})
    for s in utilises:
        v = sas[s]; tab = lambda dd: '[' + ','.join(json.dumps(dd[k], ensure_ascii=False) for k in sorted(dd, key=int)) + ']' if isinstance(dd, dict) else json.dumps(dd or [], ensure_ascii=False)
        lignes.append('               o.sa[%d] = {n:"%s",a:%d,m:%s,v:%s,tc:%s,tt:"%s"};' % (
            s, esc(v['n']), v['a'], tab(v.get('m', {})), tab(v.get('v', {})), tab(v.get('tc', {})), v.get('tt', '')))
    premier = min(cartes) if cartes else 0
    K = Z['classe']
    textes_pnj = passeur(Z, zone, S, cartes, rap, esc)
    asf = ['// Textes du client pour les cartes reprises d\'Abrak (%s) : aire, sous-zones, cartes%s.' % (zone, ', passeur' if textes_pnj else ''),
           '// Genere par C:\\DofusLocal\\creations\\monde\\cartes-abrak\\generer.py : ne pas modifier a la main.',
           'class dofus.%s' % K, '{', '   function %s()' % K, '   {', '   }', '   static function appliquer(sKey, o)', '   {',
           '      if(o == undefined || o == null)', '      {', '         return undefined;', '      }',
           '      if(sKey == "MA" && o.m != undefined && o.m[%d] == undefined)' % premier, '      {'] + lignes + lang_m + \
          ['      }'] + textes_pnj + Z.get('lang_en_plus', []) + ['      return undefined;', '   }', '}']
    open(S + '/%s.as' % K, 'w', encoding='utf-8', newline='\n').write('\n'.join(asf) + '\n')

    # ids pour l'installeur
    json.dump(dict(cartes=sorted(cartes), aires=Z['aires'], sous_zones=utilises, classe=K, dossier=Z['dossier'],
                   acces=Z['passeur']['fichier'] if textes_pnj else None,
                   dates={str(m): cartes[m]['d']['date'] for m in cartes}),
              open(S + '/ids.json', 'w'), indent=1)

    # rapport
    with open(S + '/RAPPORT.md', 'w', encoding='utf-8') as f:
        f.write('# Cartes Abrak reprises : %s\n\n' % zone)
        f.write('- cartes reprises : **%d** (%d coordonnees), sorties posees : **%d**\n' % (len(cartes), len(surface), liens))
        f.write('- sous-zones : %s\n\n' % ', '.join('%d %s' % (s, sas[s]['n'].strip()) for s in utilises))
        for k, v in rap.items():
            f.write('## %s (%d)\n\n%s\n\n' % (k, len(v), '\n'.join('- %s' % (x,) for x in v)))
    print('%s : %d cartes, %d sorties, ecartees : %s' % (zone, len(cartes), liens, {k: len(v) for k, v in rap.items()}))
    print('sortie :', S)


if __name__ == '__main__':
    main()
