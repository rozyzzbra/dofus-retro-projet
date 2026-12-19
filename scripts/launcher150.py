# Launcher du client 1.50 (http://127.0.0.1:8084/). Ecoute UNIQUEMENT en local.
# Ouvre un client par compte coche. La connexion se fait DANS le client (classe dofus.AutoConnect) :
# chaque client demande une fois /connexion et recoit le compte suivant de la file. Pas de souris ni de clavier simules.
# Les mots de passe restent chiffres par Windows (DPAPI, via connexion_auto) et ne sont jamais renvoyes a la page.
import json, os, socket, subprocess, sys, threading, time, urllib.parse, urllib.request
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import connexion_auto
import inscription   # creation de compte (meme code que la page d'inscription)
import re, secrets
import launcher as ancien   # liste des comptes (base de donnees), partagee avec l'ancien launcher
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
EXE = r'C:\RetroClient\dist\windows\Dofus Retro.exe'
PAGE = os.path.join(ROOT, 'web', 'launcher150.html')
API = 'http://127.0.0.1:8082'
PORT = 8084
EXPIRE = 180          # secondes : une demande de connexion non recuperee est oubliee
ECART = 2.5           # secondes entre deux ouvertures de client (cache partage du client)

_file = []            # [{login, password, character, t}]
_verrou = threading.Lock()
_etat = {'msg': ''}

def _persos_par_compte():
    return {c['compte']: c for c in ancien.comptes()}

def _api(params):
    url = API + '/heros' + ('/action' if 'a' in params else '') + '?' + urllib.parse.urlencode(params)
    return json.loads(urllib.request.urlopen(url, timeout=5).read())

def _apres(principal_perso, persos, sans_fenetre=()):
    """Attend que tous les persos soient en jeu, connecte les heros sans fenetre, puis groupe autour du principal et le rend maitre."""
    if not principal_perso:
        _etat['msg'] = 'Comptes lances (pas de principal : pas de groupe).'
        return
    fin = time.time() + 180
    while time.time() < fin:
        time.sleep(3)
        try:
            e = _api({'perso': principal_perso})
        except Exception:
            continue
        if not e.get('ok'):
            continue
        en_ligne = {p['nom'].lower() for p in e.get('persos', []) if not p.get('horsLigne')}
        if all(p.lower() in en_ligne for p in persos):
            break
    refus = []
    for h in sans_fenetre:
        try:
            r = _api({'perso': principal_perso, 'a': 'connecter', 'cible': h})
            if 'connecte sans fenetre' not in r.get('msg', ''):
                refus.append(r.get('msg', h))
        except Exception as ex:
            refus.append(f'{h} : {ex}')
    try:
        _api({'perso': principal_perso, 'a': 'dissoudre'})
        _api({'perso': principal_perso, 'a': 'groupe'})
        e = _api({'perso': principal_perso})
        moi = next((p for p in e.get('persos', []) if p['nom'].lower() == principal_perso.lower()), None)
        if moi and not moi.get('maitre'):
            _api({'perso': principal_perso, 'a': 'maitre'})
        _reduire_secondaires(principal_perso)
        _etat['msg'] = f'Equipe prete : {principal_perso} est le maitre.' + (' Heros non connectes : ' + ' / '.join(refus) if refus else '')
    except Exception as ex:
        _etat['msg'] = f'Comptes connectes, groupe non forme ({ex}).'

def _reduire_secondaires(principal_perso):
    for h in connexion_auto._fenetres_dofus():
        nom = connexion_auto._titre(h).split(' - ')[0]
        if nom.lower() == principal_perso.lower():
            connexion_auto.u32.ShowWindow(h, 3)
            connexion_auto._priorite(h, False)
            connexion_auto.u32.SetForegroundWindow(h)
        elif nom and not nom.startswith('Dofus Retro'):
            connexion_auto.cacher(h)

def lancer(liste, principal, choix=None, sans=()):
    """choix : {compte: perso a connecter} ; sans : comptes joues sans fenetre (heros connectes par le principal)."""
    choix = choix or {}
    if not os.path.exists(EXE):
        return {'ok': False, 'msg': 'Client 1.50 introuvable : ' + EXE}
    infos = _persos_par_compte()
    a_lancer, sans_mdp, persos, heros = [], [], [], []
    def _perso(c):
        noms = [x['nom'] for x in (infos.get(c, {}).get('persos') or [])]
        return choix.get(c) if choix.get(c) in noms else (noms[0] if noms else '')
    principal_ok = principal in liste and principal in infos and bool(_perso(principal))
    for c in liste:
        if principal_ok and c != principal and c in sans:
            if _perso(c): heros.append(_perso(c))
            continue
        mdp = connexion_auto._mdp(c)
        if not mdp:
            sans_mdp.append(c); continue
        perso = _perso(c)
        a_lancer.append({'login': c, 'password': mdp, 'character': perso})
        if perso: persos.append(perso)
    principal_perso = ''
    if principal in infos and infos[principal]['persos'] and principal not in sans_mdp:
        principal_perso = _perso(principal)
    # le principal se connecte en premier
    a_lancer.sort(key=lambda x: x['login'] != principal)
    def travail():
        for i, x in enumerate(a_lancer):
            with _verrou:
                _file.append(dict(x, t=time.time()))
            subprocess.Popen([EXE], cwd=os.path.dirname(EXE))
            _etat['msg'] = f'Ouverture {i + 1}/{len(a_lancer)}…'
            time.sleep(ECART if i else ECART * 2)
        _etat['msg'] = 'Connexion des comptes…'
        _apres(principal_perso, persos, heros)
    if a_lancer:
        threading.Thread(target=travail, daemon=True).start()
    return {'ok': True, 'lances': len(a_lancer), 'sansMdp': sans_mdp, 'sansFenetre': heros}

NOM_PERSO = re.compile(r'^[A-Z][a-z]{2,19}$')

def comptes_libres():
    """Comptes sans personnage dont le mot de passe est enregistre ici (bouton Creer un heros)."""
    return [c['compte'] for c in ancien.comptes() if not c['persos'] and c['auto']]

def creer_heros(nom, classe, sexe, principal, choisi=''):
    """Onglet Creation de la fenetre Mes heros : nouveau compte + perso, ouvert dans un client qui le cree tout seul."""
    if not os.path.exists(EXE):
        return {'ok': False, 'msg': 'Client 1.50 introuvable.'}
    nom = (nom or '').strip()
    nom = nom[:1].upper() + nom[1:].lower()
    if not NOM_PERSO.match(nom):
        return {'ok': False, 'msg': 'Nom invalide : 3 a 20 lettres, sans accent ni chiffre.'}
    if classe not in range(1, 13) or sexe not in (0, 1):
        return {'ok': False, 'msg': 'Classe ou sexe invalide.'}
    code, out = inscription.sql(f"SELECT COUNT(*) FROM world_players WHERE LOWER(name)='{nom.lower()}';")
    if code != 0:
        return {'ok': False, 'msg': 'Base de donnees indisponible.'}
    if out != '0':
        return {'ok': False, 'msg': f'Le nom {nom} est deja pris.'}
    if choisi:
        # compte existant choisi dans la fenetre : il doit etre vide et avoir son mot de passe enregistre
        compte = choisi
        if compte not in comptes_libres():
            return {'ok': False, 'msg': f'Le compte {compte} a deja un personnage ou pas de mot de passe enregistre.'}
        mdp = connexion_auto._mdp(compte)
    else:
        compte = 'heros' + nom.lower()
        mdp = secrets.token_urlsafe(12)   # jamais affiche : garde chiffre par Windows (DPAPI) pour les prochaines connexions
        msg, ok = inscription.creer(compte, compte, mdp)
        if not ok:
            return {'ok': False, 'msg': msg}
        connexion_auto.enregistrer(compte, mdp)
    with _verrou:
        _file.append({'login': compte, 'password': mdp, 'character': nom, 'creer': f'{nom}|{classe}|{sexe}', 't': time.time()})
    subprocess.Popen([EXE], cwd=os.path.dirname(EXE))
    _etat['msg'] = f'Creation du heros {nom}...'
    if principal:
        threading.Thread(target=_apres, args=(principal, [principal, nom]), daemon=True).start()
    return {'ok': True, 'msg': f'Heros {nom} en creation (compte {compte}) : une nouvelle fenetre s’ouvre.'}

def prochaine_connexion():
    with _verrou:
        while _file and time.time() - _file[0]['t'] > EXPIRE:
            _file.pop(0)
        return _file.pop(0) if _file else None

class H(BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def envoyer(self, code, corps, type_='application/json; charset=utf-8'):
        b = corps if isinstance(corps, bytes) else corps.encode('utf-8')
        self.send_response(code)
        self.send_header('Content-Type', type_)
        self.send_header('Content-Length', str(len(b)))
        self.send_header('Cache-Control', 'no-store')
        self.end_headers()
        self.wfile.write(b)
    def do_GET(self):
        u = urlparse(self.path)
        if u.path in ('/', '/launcher.html'):
            with open(PAGE, 'rb') as f: self.envoyer(200, f.read(), 'text/html; charset=utf-8')
        elif re.fullmatch(r'/img/[a-z0-9]+\.jpg', u.path):   # decors de la page (web\launcher)
            try:
                with open(os.path.join(ROOT, 'web', 'launcher', u.path[5:]), 'rb') as f: self.envoyer(200, f.read(), 'image/jpeg')
            except OSError:
                self.envoyer(404, '{}')
        elif u.path == '/connexion':
            # demande faite par le client Flash (pas d'en-tete Origin) ; un site web ne peut pas lire la reponse
            if (self.headers.get('Origin') or '').startswith('http'):
                return self.envoyer(403, '')
            x = prochaine_connexion()
            corps = '' if not x else urllib.parse.urlencode({'login': x['login'], 'password': x['password'], 'character': x['character'], 'creer': x.get('creer', '')})
            self.envoyer(200, corps, 'text/plain; charset=utf-8')
        elif u.path == '/creer':
            # demande du client Flash (onglet Creation) : pas d'en-tete Origin, comme /connexion
            if (self.headers.get('Origin') or '').startswith('http'):
                return self.envoyer(403, '{}')
            q = {k: v[0] for k, v in urllib.parse.parse_qs(u.query).items()}
            try:
                r = creer_heros(q.get('nom', ''), int(q.get('classe', '0')), int(q.get('sexe', '0')), q.get('principal', ''), q.get('compte', ''))
            except Exception as ex:
                r = {'ok': False, 'msg': f'Erreur : {ex}'}
            self.envoyer(200, json.dumps(r))
        elif u.path == '/comptesLibres':
            # demande du client Flash (bouton Creer un heros) : noms de comptes seulement, jamais de mot de passe
            if (self.headers.get('Origin') or '').startswith('http'):
                return self.envoyer(403, '{}')
            try:
                r = {'ok': True, 'comptes': comptes_libres()}
            except Exception as ex:
                r = {'ok': False, 'msg': f'Erreur : {ex}'}
            self.envoyer(200, json.dumps(r))
        elif u.path == '/comptes':
            self.envoyer(200, json.dumps(ancien.comptes()))
        elif u.path == '/serveur':
            try:
                socket.create_connection(('127.0.0.1', 5555), timeout=1).close(); ok = True
            except OSError:
                ok = False
            self.envoyer(200, json.dumps({'jeu': ok, 'msg': _etat['msg'], 'client': os.path.exists(EXE)}))
        else:
            self.envoyer(404, '{}')
    def do_POST(self):
        u = urlparse(self.path)
        if self.headers.get('X-Launcher') != '1':
            return self.envoyer(404, '{}')
        n = min(int(self.headers.get('Content-Length', 0)), 8192)
        corps = json.loads(self.rfile.read(n) or b'{}')
        if u.path == '/lancer':
            liste = [str(c) for c in corps.get('comptes', [])][:8]
            choix = {str(k): str(v) for k, v in (corps.get('persos') or {}).items()}
            sans = [str(c) for c in corps.get('sansFenetre', [])]
            return self.envoyer(200, json.dumps(lancer(liste, str(corps.get('principal') or ''), choix, sans)))
        if u.path == '/mdp':
            connexion_auto.enregistrer(str(corps.get('compte', '')), str(corps.get('mdp', '')))
            return self.envoyer(200, '{"ok": true}')
        self.envoyer(404, '{}')

if __name__ == '__main__':
    print(f'Launcher 1.50 : http://127.0.0.1:{PORT}/')
    ThreadingHTTPServer(('127.0.0.1', PORT), H).serve_forever()
