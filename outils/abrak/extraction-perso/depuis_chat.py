# -*- coding: utf-8 -*-
"""Objets qu'un joueur a lui-meme mis en lien dans le chat ou en MP, avec leurs jets exacts.

Usage : python -I depuis_chat.py <pseudo> [--logs dossier] [--sortie fichier.json]

Lit uniquement les lignes recues (<<) du journal du client Abrak, et seulement les messages de ce pseudo.
Les lignes envoyees (>>, jeton de connexion) ne sont jamais lues.
  cMK<canal>|id|pseudo|texte|template!jets!template!jets...     ('.' = objet sans jets propres)
  GM|+case;dir;..;id;pseudo;classe,..;gfx^taille;sexe;..;c1;c2;c3;..   (s'il est passe sur la meme carte)
"""
import argparse, glob, json, os, re, sys

def noms_objets():
    n = {}
    for f in ('noms.tsv', 'noms-serveur.tsv'):
        p = os.path.join(os.path.dirname(os.path.abspath(__file__)), f)
        if os.path.exists(p):
            for l in open(p, encoding='utf-8', errors='replace'):
                a = l.rstrip('\n').split('\t')
                if len(a) > 1 and a[0].isdigit(): n[int(a[0])] = a[1]
    return n

def lire(dossier, pseudo):
    cible = pseudo.lower(); objets = {}; fiche = {}; messages = 0
    for f in sorted(glob.glob(os.path.join(dossier, '*.log')), key=os.path.getmtime):
        for l in open(f, encoding='utf-8', errors='replace'):
            if '<< ' not in l: continue
            m = l.split('<< ', 1)[1].rstrip('\r\n')
            if m.startswith('cMK'):
                p = m[3:].split('|')
                if len(p) < 5 or p[2].lower() != cible: continue
                messages += 1
                x = p[4].split('!')
                for t, j in zip(x[::2], x[1::2]):
                    if not t.isdigit(): continue
                    j = '' if j == '.' else j.rstrip(',')
                    objets[(int(t), j)] = {'template': int(t), 'quantite': 1, 'position': -1, 'jets': j}
            elif m.startswith('GM|+'):
                for s in m[3:].split('|'):
                    a = s[1:].split(';')
                    if len(a) > 11 and a[4].lower() == cible:
                        fiche = {'nom': a[4], 'classe': int(a[5].split(',')[0]), 'gfx': a[6].split('^')[0], 'sexe': int(a[7]), 'couleurs': a[9:12]}
    return fiche, list(objets.values()), messages

def main():
    ap = argparse.ArgumentParser()
    ap.add_argument('pseudo'); ap.add_argument('--sortie')
    ap.add_argument('--logs', default=os.path.join(os.environ.get('APPDATA', ''), 'Godot', 'app_userdata', 'Abrak Retro', 'logs'))
    a = ap.parse_args()
    if not re.fullmatch(r"[\w'\-\[\]]+", a.pseudo): sys.exit('Pseudo invalide.')
    fiche, objets, n = lire(a.logs, a.pseudo); noms = noms_objets()
    print('Messages de ce joueur : %d ; objets differents mis en lien : %d' % (n, len(objets)))
    print('Apparence : ' + ('classe %(classe)s, sexe %(sexe)s, couleurs %(couleurs)s' % fiche if fiche else "pas vue (il n'est pas passe sur ta carte)"))
    for o in objets:
        print('  - %s%s' % (noms.get(o['template'], 'objet %d (nom inconnu)' % o['template']), '' if o['jets'] else '   [SANS jets]'))
    if objets and a.sortie:
        json.dump({'pseudo': a.pseudo, 'apparence': fiche, 'objets': objets}, open(a.sortie, 'w', encoding='utf-8'), ensure_ascii=False, indent=1)
        print('Enregistre : ' + os.path.abspath(a.sortie))

if __name__ == '__main__': main()
