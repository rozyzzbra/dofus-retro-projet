# Connexion auto du launcher : mots de passe chiffres par Windows (DPAPI, lisibles seulement par ta session),
# puis saisie du compte et du mot de passe dans la fenetre Dofus qui vient de s'ouvrir.
import base64, ctypes, json, os, subprocess, sys, threading, time
from ctypes import wintypes as W

if getattr(sys, 'frozen', False):          # Jouer.exe (version ami) : le dossier de l'exe
    ROOT = os.path.dirname(sys.executable)
else:
    ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
API = 'http://127.0.0.1:8082'   # API du serveur de jeu (la version ami met l'adresse du serveur)
TOUR_URL = None                 # version ami : http://<serveur>/tour.txt au lieu du fichier local
FICHIER = os.path.join(ROOT, 'donnees', 'launcher-mdp.json')
EXE = os.path.join(ROOT, 'client', 'Dofus Retro.exe')
ATTENTE = 9  # secondes entre l'apparition de la fenetre et la saisie (ecran de connexion charge)

class BLOB(ctypes.Structure):
    _fields_ = [('n', W.DWORD), ('p', ctypes.POINTER(ctypes.c_char))]

def _blob(b):
    buf = ctypes.create_string_buffer(b, len(b))
    return BLOB(len(b), ctypes.cast(buf, ctypes.POINTER(ctypes.c_char))), buf

def _dpapi(data, chiffrer):
    entree, _buf = _blob(data)
    sortie = BLOB()
    f = ctypes.windll.crypt32.CryptProtectData if chiffrer else ctypes.windll.crypt32.CryptUnprotectData
    if not f(ctypes.byref(entree), None, None, None, None, 0, ctypes.byref(sortie)):
        raise OSError('DPAPI a echoue')
    res = ctypes.string_at(sortie.p, sortie.n)
    ctypes.windll.kernel32.LocalFree(sortie.p)
    return res

def _lire():
    try:
        with open(FICHIER, encoding='utf-8') as f: return json.load(f)
    except (OSError, ValueError):
        return {}

def enregistrer(compte, mdp):
    d = _lire()
    if mdp:
        d[compte] = base64.b64encode(_dpapi(mdp.encode('utf-8'), True)).decode()
    else:
        d.pop(compte, None)
    os.makedirs(os.path.dirname(FICHIER), exist_ok=True)
    with open(FICHIER, 'w', encoding='utf-8') as f: json.dump(d, f)

def comptes_memorises():
    return set(_lire())

def _mdp(compte):
    v = _lire().get(compte)
    return _dpapi(base64.b64decode(v), False).decode('utf-8') if v else None

# ---------- fenetres et clavier ----------
u32 = ctypes.windll.user32
k32 = ctypes.windll.kernel32
try:
    u32.SetProcessDpiAwarenessContext(ctypes.c_void_p(-4))  # PER_MONITOR_AWARE_V2 : vrais pixels sur chaque ecran
except Exception:
    u32.SetProcessDPIAware()

def _fenetres_dofus():
    res = set()
    out = subprocess.run(['tasklist', '/FI', 'IMAGENAME eq Dofus Retro.exe', '/FO', 'CSV', '/NH'],
                         capture_output=True, text=True, encoding='utf-8', errors='replace').stdout
    pids = {int(l.split('","')[1]) for l in out.splitlines() if l.startswith('"Dofus')}
    def cb(h, _):
        pid = W.DWORD()
        u32.GetWindowThreadProcessId(h, ctypes.byref(pid))
        if pid.value in pids and u32.IsWindowVisible(h) and u32.GetWindowTextLengthW(h) > 0:
            res.add(h)
        return True
    u32.EnumWindows(ctypes.WINFUNCTYPE(W.BOOL, W.HWND, W.LPARAM)(cb), 0)
    return res

class KI(ctypes.Structure):
    _fields_ = [('wVk', W.WORD), ('wScan', W.WORD), ('dwFlags', W.DWORD), ('time', W.DWORD), ('extra', ctypes.c_size_t)]
class INPUT(ctypes.Structure):
    class _U(ctypes.Union):
        _fields_ = [('ki', KI), ('pad', ctypes.c_byte * 32)]
    _anonymous_ = ('u',)
    _fields_ = [('type', W.DWORD), ('u', _U)]

def _touche(vk=0, scan=0, flags=0):
    for f in (flags, flags | 2):  # appui puis relache
        i = INPUT(type=1); i.ki = KI(vk, scan, f, 0, 0)
        u32.SendInput(1, ctypes.byref(i), ctypes.sizeof(INPUT))
        time.sleep(0.005)

def _vider():
    """Ctrl+A puis Retour arriere : vide le champ actif."""
    def k(vk, up=False):
        i = INPUT(type=1); i.ki = KI(vk, 0, 2 if up else 0, 0, 0)
        u32.SendInput(1, ctypes.byref(i), ctypes.sizeof(INPUT)); time.sleep(0.01)
    k(0x11); k(0x41); k(0x41, True); k(0x11, True); k(0x08); k(0x08, True)

def _taper(texte, h=None):
    """Tape le texte ; s'arrete si la fenetre Dofus n'est plus devant (le mot de passe ne part jamais ailleurs)."""
    for c in texte:
        if h is not None and u32.GetForegroundWindow() != h:
            return False
        _touche(scan=ord(c), flags=4)  # KEYEVENTF_UNICODE
    return True

CLIENT_W, CLIENT_H = 742, 556   # taille de jeu sur laquelle les positions de clic ont ete mesurees

def _placer(h):
    """Pendant l'automatisation : fenetre normale, taille fixe, sur l'ecran principal (meme si elle a ete deplacee)."""
    if u32.IsIconic(h) or u32.IsZoomed(h):
        u32.ShowWindow(h, 1)  # SW_SHOWNORMAL
    w, c = W.RECT(), W.RECT()
    u32.GetWindowRect(h, ctypes.byref(w)); u32.GetClientRect(h, ctypes.byref(c))
    bx = (w.right - w.left) - c.right; by = (w.bottom - w.top) - c.bottom
    if (c.right, c.bottom) != (CLIENT_W, CLIENT_H) or (w.left, w.top) != (60, 60):
        u32.SetWindowPos(h, 0, 60, 60, CLIENT_W + bx, CLIENT_H + by, 0x0004 | 0x0010)  # NOZORDER | NOACTIVATE
        time.sleep(0.25)

def _devant(h, placer=True):
    if placer: _placer(h)
    if u32.GetForegroundWindow() == h and not u32.IsIconic(h):
        return True
    if u32.IsIconic(h): u32.ShowWindow(h, 9)  # restaure seulement si reduite (garde le plein ecran)
    fg = u32.GetForegroundWindow()
    t_fg = u32.GetWindowThreadProcessId(fg, None)
    t_moi = k32.GetCurrentThreadId()
    t_h = u32.GetWindowThreadProcessId(h, None)
    u32.AttachThreadInput(t_moi, t_fg, True); u32.AttachThreadInput(t_moi, t_h, True)
    try:
        _touche(vk=0x12)  # Alt : autorise le changement de premier plan
        u32.SetWindowPos(h, -1, 0, 0, 0, 0, 0x0003)   # HWND_TOPMOST (sans bouger ni redimensionner)
        u32.SetWindowPos(h, -2, 0, 0, 0, 0, 0x0003)   # HWND_NOTOPMOST
        u32.BringWindowToTop(h)
        u32.SetForegroundWindow(h)
        u32.SetActiveWindow(h)
    finally:
        u32.AttachThreadInput(t_moi, t_fg, False); u32.AttachThreadInput(t_moi, t_h, False)
    time.sleep(0.3)
    return u32.GetForegroundWindow() == h

def _cliquer_ok(h):
    _clic(h, 0.916, 0.290)  # bouton OK de l'ecran Configuration / Serveur

def _clic(h, fx, fy):
    # clic a une position proportionnelle de la zone de jeu
    r = W.RECT(); u32.GetClientRect(h, ctypes.byref(r))
    pt = W.POINT(int(r.right * fx), int(r.bottom * fy))
    u32.ClientToScreen(h, ctypes.byref(pt))
    u32.SetCursorPos(pt.x, pt.y)
    u32.mouse_event(2, 0, 0, 0, 0); time.sleep(0.05); u32.mouse_event(4, 0, 0, 0, 0)

def _couleur(h, fx, fy):
    r = W.RECT(); u32.GetClientRect(h, ctypes.byref(r))
    pt = W.POINT(int(r.right * fx), int(r.bottom * fy))
    u32.ClientToScreen(h, ctypes.byref(pt))
    dc = u32.GetDC(0)
    c = ctypes.windll.gdi32.GetPixel(dc, pt.x, pt.y)
    u32.ReleaseDC(0, dc)
    return c & 0xFF, (c >> 8) & 0xFF, (c >> 16) & 0xFF

def _attendre(h, test, delai):
    fin = time.time() + delai
    while time.time() < fin:
        if test(): return True
        time.sleep(0.2)
    return False

_verrou = threading.Lock()

# ---------- processus : priorite basse pour les fenetres secondaires ----------
class PE(ctypes.Structure):
    _fields_ = [('dwSize', W.DWORD), ('cntUsage', W.DWORD), ('th32ProcessID', W.DWORD), ('th32DefaultHeapID', ctypes.c_size_t),
                ('th32ModuleID', W.DWORD), ('cntThreads', W.DWORD), ('th32ParentProcessID', W.DWORD),
                ('pcPriClassBase', ctypes.c_long), ('dwFlags', W.DWORD), ('szExeFile', ctypes.c_char * 260)]
k32 = ctypes.windll.kernel32

def _arbre(pid):
    snap = k32.CreateToolhelp32Snapshot(2, 0)
    e = PE(); e.dwSize = ctypes.sizeof(PE); enfants = {}
    ok = k32.Process32First(snap, ctypes.byref(e))
    while ok:
        enfants.setdefault(e.th32ParentProcessID, []).append(e.th32ProcessID)
        ok = k32.Process32Next(snap, ctypes.byref(e))
    k32.CloseHandle(snap)
    res, pile = [], [pid]
    while pile:
        x = pile.pop(); res.append(x); pile += enfants.get(x, [])
    return res

def _priorite(h, basse):
    pid = W.DWORD(); u32.GetWindowThreadProcessId(h, ctypes.byref(pid))
    racine = pid.value
    # remonte au processus principal Dofus Retro (le parent de la fenetre peut etre un sous-processus)
    for x in _arbre(racine):
        hp = k32.OpenProcess(0x0200, False, x)  # PROCESS_SET_INFORMATION
        if hp:
            k32.SetPriorityClass(hp, 0x4000 if basse else 0x20)  # BELOW_NORMAL / NORMAL
            k32.CloseHandle(hp)

def _titre(h):
    n = ctypes.create_unicode_buffer(200); u32.GetWindowTextW(h, n, 200); return n.value

def _en_jeu(h):
    return ' - Dofus' in _titre(h)

principal = None   # fenetre du compte principal (reste visible)

def cacher(h):
    """Fenetre secondaire : reduite, priorite basse."""
    u32.ShowWindow(h, 7)  # SW_SHOWMINNOACTIVE
    _priorite(h, True)

def _orange(h, fx, fy):
    r, g, b = _couleur(h, fx, fy)
    return r > 200 and 100 < g < 175 and b < 60

def _entrer_en_jeu(h):
    """Double-clic sur le serveur, puis premier personnage + Jouer, jusqu'a ce que la fenetre porte le nom du perso."""
    fin = time.time() + 40
    while time.time() < fin and not _en_jeu(h):
        if not _devant(h):
            time.sleep(0.3); continue
        if _orange(h, 0.502, 0.544):                   # fenetre d'erreur : OK
            _clic(h, 0.502, 0.544); time.sleep(0.5)
            continue
        if _orange(h, 0.46, 0.795):                    # ecran des personnages (bouton Jouer)
            time.sleep(0.6)
            _clic(h, 0.148, 0.563); time.sleep(0.4)    # 1er personnage
            _clic(h, 0.46, 0.795); time.sleep(2)       # Jouer
            continue
        _clic(h, 0.160, 0.501); time.sleep(0.08); _clic(h, 0.160, 0.501)  # double-clic sur le serveur
        time.sleep(1.5)
    return _en_jeu(h)

# securite : l'API 8082 exige un jeton. Le launcher, sur le PC du serveur, lit le jeton local ecrit par le serveur
# de jeu au demarrage (serveur/game/abrak-api-jeton.txt) et l'envoie dans l'en-tete X-Jeton-Local.
JETON_LOCAL = os.path.join(ROOT, 'serveur', 'game', 'abrak-api-jeton.txt')

def api_heros(params, timeout=5):
    """Appel de l'API /heros du serveur de jeu : etat en GET, actions en POST (avec le jeton local)."""
    import urllib.request, urllib.parse, json as _j
    entetes = {}
    try:
        with open(JETON_LOCAL, encoding='ascii') as f:
            entetes['X-Jeton-Local'] = f.read().strip()
    except OSError:
        pass
    if 'a' in params:
        req = urllib.request.Request(API + '/heros/action', data=urllib.parse.urlencode(params).encode(), headers=entetes, method='POST')
    else:
        req = urllib.request.Request(API + '/heros?' + urllib.parse.urlencode(params), headers=entetes)
    return _j.loads(urllib.request.urlopen(req, timeout=timeout).read())

def grouper(chef, autres=()):
    """Groupe les persos connectes de ce PC autour du chef, qui devient maitre (API du serveur de jeu).
    autres : persos connectes par ce launcher (il connait leur mot de passe) : ils sont d'abord lies au chef."""
    if not chef or chef.startswith('Dofus Retro'): return None
    msg = None
    for h in autres:
        if h and not h.startswith('Dofus Retro') and h.lower() != chef.lower():
            try:
                api_heros({'perso': chef, 'a': 'lier', 'cible': h})
            except Exception:
                pass
    for a in ('dissoudre', 'groupe'):
        for _ in range(5):
            try:
                msg = api_heros({'perso': chef, 'a': a}).get('msg'); break
            except Exception:
                time.sleep(1)
    return msg

_ouverts = {}      # compte -> fenetre ouverte par le launcher
_en_cours = set()  # comptes en train d'etre lances

def deja_ouverts(comptes):
    return [c for c in comptes if c and (c in _en_cours or (c in _ouverts and u32.IsWindow(_ouverts[c])))]

def lancer(comptes, princ=None, sans_perso=()):
    """Ouvre toutes les fenetres d'un coup, les connecte jusqu'au personnage,
    laisse le compte principal devant en plein ecran et cache les autres (priorite basse)."""
    global principal
    doublons = deja_ouverts(comptes)
    comptes = [c for c in comptes if c not in doublons]
    if not comptes:
        return doublons
    _en_cours.update(c for c in comptes if c)
    def travail():
        global principal
        try:
            with _verrou:
                avant = _fenetres_dofus()
                # la 1re fenetre charge seule (elle remplit le cache partage du client),
                # sinon plusieurs fenetres ecrivent le cache en meme temps : "Impossible de sauvegarder le fichier en local"
                subprocess.Popen([EXE], cwd=os.path.dirname(EXE))
                fin1 = time.time() + 40
                while time.time() < fin1:
                    time.sleep(0.3)
                    nouv = _fenetres_dofus() - avant
                    if nouv:
                        h1 = next(iter(nouv))
                        if min(_couleur(h1, 0.254, 0.342)) > 225 or _orange(h1, 0.916, 0.290):
                            break
                for _ in comptes[1:]:
                    subprocess.Popen([EXE], cwd=os.path.dirname(EXE))
                    time.sleep(0.3)
                fen = []
                fin = time.time() + 40
                while len(fen) < len(comptes) and time.time() < fin:
                    time.sleep(0.3)
                    for h in _fenetres_dofus() - avant - set(fen):
                        fen.append(h)
                paires = list(zip(comptes, fen))
                for c, h in paires:
                    if c: _ouverts[c] = h
                orange = lambda h: (lambda c: c[0] > 200 and 60 < c[1] < 160 and c[2] < 80)(_couleur(h, 0.916, 0.290))
                blanc = lambda h: min(_couleur(h, 0.254, 0.342)) > 225
                # 1) filet de securite : ancien ecran Configuration / Serveur
                for _, h in paires:
                    _devant(h)
                    if _attendre(h, lambda: blanc(h) or orange(h), 30) and not blanc(h) and orange(h):
                        _devant(h); _cliquer_ok(h)
                # 2) identifiants de chaque compte
                connectes = []
                for compte, h in paires:
                    mdp = _mdp(compte) if compte else None
                    if mdp and _devant(h) and _attendre(h, lambda: blanc(h), 30) and _devant(h):
                        ok = False
                        for _essai in range(3):
                            _devant(h)
                            _clic(h, 0.254, 0.342); time.sleep(0.15)
                            _vider()   # efface ce qui a deja ete tape (nouvel essai)
                            if not _taper(compte, h): continue
                            _clic(h, 0.254, 0.456); time.sleep(0.15)
                            _vider()
                            if not _taper(mdp, h): continue
                            if u32.GetForegroundWindow() != h: continue
                            _touche(vk=0x0D); ok = True; break
                        if ok:
                            connectes.append((compte, h))
                        time.sleep(0.3)
                # 3) serveur + personnage, puis rangement des fenetres
                for compte, h in connectes:
                    if compte not in sans_perso:   # compte sans perso : on le laisse juste connecte
                        _entrer_en_jeu(h)
                for compte, h in paires:
                    if compte in sans_perso:
                        continue
                    u32.ShowWindow(h, 3)  # plein ecran (restaure en plein ecran quand on la remontre)
                    if princ and compte == princ:
                        principal = h; _priorite(h, False)
                    elif princ:
                        cacher(h)
                if principal and u32.IsWindow(principal):
                    _devant(principal, placer=False)
                    grouper(_titre(principal).split(' - ')[0], [_titre(h).split(' - ')[0] for _c, h in connectes if h != principal])
        finally:
            _en_cours.difference_update(comptes)
    threading.Thread(target=travail, daemon=True).start()
    return doublons


# ---------- changement de fenetre (mode heros) ----------
TOUR = os.path.join(ROOT, 'logs', 'tour.txt')
switch_actif = True
_montree = None   # derniere fenetre secondaire montree pour son tour

def fenetre_de(nom):
    trouve = []
    def cb(h, _):
        n = ctypes.create_unicode_buffer(200)
        u32.GetWindowTextW(h, n, 200)
        if n.value.lower().startswith(nom.lower() + ' - ') and u32.IsWindowVisible(h):
            trouve.append(h)
        return True
    u32.EnumWindows(ctypes.WINFUNCTYPE(W.BOOL, W.HWND, W.LPARAM)(cb), 0)
    return trouve[0] if trouve else None

def montrer(nom):
    global _montree
    h = fenetre_de(nom)
    if not h: return False
    # la fenetre secondaire montree au tour precedent retourne se cacher
    if _montree and _montree != h and _montree != principal and u32.IsWindow(_montree):
        cacher(_montree)
    if principal and h != principal:
        _priorite(h, False)
        _montree = h
    else:
        _montree = None
    return _devant(h, placer=False)

def _suivre_tours():
    date = 0
    dernier = ''
    while True:
        time.sleep(0.15)
        if TOUR_URL:
            import urllib.request
            try:
                nom = urllib.request.urlopen(TOUR_URL + '?t=' + str(time.time()), timeout=2).read().decode('utf-8', 'replace').strip()
            except Exception:
                time.sleep(1); continue
            if nom and nom != dernier:
                dernier = nom
                if switch_actif and not _verrou.locked(): montrer(nom)
            time.sleep(0.25)
            continue
        try:
            m = os.path.getmtime(TOUR)
        except OSError:
            continue
        if m == date:
            continue
        date = m
        if not switch_actif or _verrou.locked():
            continue
        try:
            with open(TOUR, encoding='utf-8') as f: nom = f.read().strip()
        except OSError:
            continue
        if nom: montrer(nom)

threading.Thread(target=_suivre_tours, daemon=True).start()
