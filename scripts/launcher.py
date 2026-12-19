# Launcher local (http://127.0.0.1:8083/) : liste les comptes et ouvre un client Dofus par compte coche.
# Ecoute UNIQUEMENT en local. Aucun mot de passe n'est lu ni envoye : tu te connectes toi-meme dans chaque fenetre.
import json, os, socket, subprocess, sys
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import connexion_auto
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlparse, parse_qs

ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
MARIADB = os.path.join(ROOT, 'outils', 'mariadb', 'bin', 'mariadb.exe')
CNF = os.path.join(ROOT, 'secrets', 'client-starloco.cnf')
EXE = os.path.join(ROOT, 'client', 'Dofus Retro.exe')
PAGE = os.path.join(ROOT, 'web', 'launcher.html')
CLASSES = {1:'Feca',2:'Osamodas',3:'Enutrof',4:'Sram',5:'Xelor',6:'Ecaflip',7:'Eniripsa',8:'Iop',9:'Cra',10:'Sadida',11:'Sacrieur',12:'Pandawa'}

def sql(q):
    r = subprocess.run([MARIADB, f'--defaults-extra-file={CNF}', '-N', '-B', 'starloco_login'],
                       input=q, capture_output=True, text=True, encoding='utf-8', errors='replace')
    return [l.split('\t') for l in r.stdout.splitlines() if l]

def comptes():
    res = {}
    for g, acc, ps in sql('SELECT guid, account, pseudo FROM world_accounts ORDER BY guid;'):
        res[g] = {'id': int(g), 'compte': acc, 'pseudo': ps, 'persos': []}
    for acc, nom, cl, lvl in sql('SELECT account, name, class, level FROM world_players ORDER BY level DESC;'):
        if acc in res:
            res[acc]['persos'].append({'nom': nom, 'classe': CLASSES.get(int(cl), '?'), 'niveau': int(lvl)})
    memo = connexion_auto.comptes_memorises()
    for c in res.values(): c['auto'] = c['compte'] in memo
    return list(res.values())

class H(BaseHTTPRequestHandler):
    def log_message(self, *a): pass
    def envoyer(self, code, corps, type_='application/json; charset=utf-8'):
        b = corps if isinstance(corps, bytes) else corps.encode('utf-8')
        self.send_response(code)
        self.send_header('Content-Type', type_)
        self.send_header('Content-Length', str(len(b)))
        self.send_header('Cache-Control', 'no-store')
        self.send_header('Access-Control-Allow-Origin', 'http://127.0.0.1')
        self.end_headers()
        self.wfile.write(b)
    def do_GET(self):
        u = urlparse(self.path)
        if u.path in ('/', '/launcher.html'):
            with open(PAGE, 'rb') as f: self.envoyer(200, f.read(), 'text/html; charset=utf-8')
        elif u.path == '/fenetre':
            nom = parse_qs(u.query).get('nom', [''])[0]
            self.envoyer(200, json.dumps({'ok': connexion_auto.montrer(nom)}))
        elif u.path == '/switch':
            q = parse_qs(u.query).get('on', [None])[0]
            if q in ('0', '1'): connexion_auto.switch_actif = q == '1'
            self.envoyer(200, json.dumps({'on': connexion_auto.switch_actif}))
        elif u.path == '/comptes':
            self.envoyer(200, json.dumps(comptes()))
        elif u.path == '/serveur':
            try:
                socket.create_connection(('127.0.0.1', 5555), timeout=1).close(); ok = True
            except OSError:
                ok = False
            self.envoyer(200, json.dumps({'jeu': ok}))
        else:
            self.envoyer(404, '{}')
    def do_POST(self):
        u = urlparse(self.path)
        if self.headers.get('X-Launcher') != '1':
            return self.envoyer(404, '{}')
        n = min(int(self.headers.get('Content-Length', 0)), 8192)
        corps = json.loads(self.rfile.read(n) or b'{}')
        if u.path == '/lancer':
            liste = [str(c) for c in corps.get('comptes', [])][:8] or ['']
            try:
                sans = {c['compte'] for c in comptes() if not c['persos']}
            except Exception:
                sans = set()
            doublons = connexion_auto.lancer(liste, str(corps.get('principal') or '') or None, sans)
            return self.envoyer(200, json.dumps({'ok': True, 'lances': len(liste) - len(doublons), 'deja': doublons}))
        if u.path == '/mdp':
            connexion_auto.enregistrer(str(corps.get('compte', '')), str(corps.get('mdp', '')))
            return self.envoyer(200, '{"ok": true}')
        self.envoyer(404, '{}')

if __name__ == '__main__':
    print('Launcher : http://127.0.0.1:8083/')
    ThreadingHTTPServer(('127.0.0.1', 8083), H).serve_forever()
