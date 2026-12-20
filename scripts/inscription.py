# Page d'inscription pour les amis (http://<ip>:8080/). Cree UNIQUEMENT de nouveaux comptes :
# un nom deja pris est refuse, aucun compte existant ne peut etre modifie.
import base64, hashlib, html, os, re, secrets, subprocess, sys, threading, time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MARIADB = os.path.join(ROOT, 'outils', 'mariadb', 'bin', 'mariadb.exe')
CNF = os.path.join(ROOT, 'secrets', 'client-starloco.cnf')
NOM = re.compile(r'^[A-Za-z0-9_-]{3,30}$')
MDP_MIN = 8   # securite : 8 caracteres minimum (4 avant)
# securite : noms reserves (compte, compte2, compte3 ont le duty free, Player.java)
RESERVES = {'compte', 'compte2', 'compte3', 'admin', 'administrateur', 'modo', 'moderateur', 'root', 'test', 'test2', 'test3'}
LIMITE_PAR_HEURE = 3   # securite : comptes crees par IP et par heure via la page d'inscription
_creations = {}        # ip -> [dates]
_verrou = threading.Lock()

def hacher(mdp):
    """Meme format que le serveur de login (Password.hacher) : pbkdf2_sha256$iterations$sel$hachage (base64)."""
    it = 310000
    sel = secrets.token_bytes(16)
    h = hashlib.pbkdf2_hmac('sha256', mdp.encode('utf-8'), sel, it, 32)
    return f'pbkdf2_sha256${it}${base64.b64encode(sel).decode()}${base64.b64encode(h).decode()}'

def quota(ip):
    """Vrai si cette IP peut encore creer un compte cette heure-ci (et compte la creation)."""
    with _verrou:
        now = time.time()
        l = [t for t in _creations.get(ip, []) if now - t < 3600]
        if len(l) >= LIMITE_PAR_HEURE:
            _creations[ip] = l
            return False
        l.append(now)
        _creations[ip] = l
        return True

def page(msg='', ok=False):
    couleur = '#2a7' if ok else '#c33'
    info = f'<p style="color:{couleur}">{html.escape(msg)}</p>' if msg else ''
    return f'''<!DOCTYPE html><html lang="fr"><meta charset="utf-8"><title>Inscription</title>
<body style="font-family:sans-serif;max-width:360px;margin:40px auto">
<h2>Creer un compte</h2>{info}
<form method="post">
<p>Nom de compte<br><input name="account" required pattern="[A-Za-z0-9_-]{{3,30}}"></p>
<p>Pseudo<br><input name="pseudo" required pattern="[A-Za-z0-9_-]{{3,30}}"></p>
<p>Mot de passe (8 caracteres minimum)<br><input name="p1" type="password" required minlength="8"></p>
<p>Confirmer<br><input name="p2" type="password" required minlength="8"></p>
<button>Creer</button></form>
<p style="font-size:12px;color:#777">3 a 30 caracteres : lettres, chiffres, - ou _</p></body></html>'''

def sql(q):
    r = subprocess.run([MARIADB, f'--defaults-extra-file={CNF}', '-N', 'starloco_login'],
                       input=q, capture_output=True, text=True)
    return r.returncode, r.stdout.strip()

def creer(account, pseudo, mdp):
    if not NOM.match(account) or not NOM.match(pseudo):
        return 'Nom ou pseudo invalide.', False
    if account.lower() in RESERVES or pseudo.lower() in RESERVES:
        return 'Ce nom est reserve.', False
    if len(mdp) < MDP_MIN:
        return f'Mot de passe : {MDP_MIN} caracteres minimum.', False
    code, out = sql(f"SELECT COUNT(*) FROM world_accounts WHERE account='{account}' OR pseudo='{pseudo}';")
    if code != 0:
        return 'Base de donnees indisponible.', False
    if out != '0':
        return 'Ce nom de compte ou ce pseudo est deja pris.', False
    h = hacher(mdp)   # securite : PBKDF2 sale (le serveur accepte encore l'ancien format et le convertit a la connexion)
    code, _ = sql(f"INSERT INTO world_accounts (account, pass, pseudo, logged) VALUES ('{account}', '{h}', '{pseudo}', 0);")
    if code != 0:
        return 'Echec de la creation.', False
    return f'Compte {account} cree. Connecte-toi en jeu !', True

class H(BaseHTTPRequestHandler):
    def envoyer(self, corps):
        b = corps.encode('utf-8')
        self.send_response(200)
        self.send_header('Content-Type', 'text/html; charset=utf-8')
        self.send_header('Content-Length', str(len(b)))
        self.end_headers()
        self.wfile.write(b)
    def do_GET(self):
        self.envoyer(page())
    def do_POST(self):
        n = min(int(self.headers.get('Content-Length', 0)), 4096)
        f = {k: v[0] for k, v in parse_qs(self.rfile.read(n).decode('utf-8', 'replace')).items()}
        if f.get('p1') != f.get('p2'):
            self.envoyer(page('Les deux mots de passe ne correspondent pas.'))
            return
        if not quota(self.client_address[0]):
            self.envoyer(page('Trop de comptes crees depuis cette adresse : reessaie dans une heure.'))
            return
        msg, ok = creer(f.get('account', '').strip(), f.get('pseudo', '').strip(), f.get('p1', ''))
        print(('OK ' if ok else 'refus ') + f.get('account', ''), flush=True)
        self.envoyer(page(msg, ok))
    def log_message(self, *a):
        pass

if __name__ == '__main__':
    print('Inscription sur le port 8080', flush=True)
    ThreadingHTTPServer(('0.0.0.0', 8080), H).serve_forever()
