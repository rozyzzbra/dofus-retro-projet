# IA et "case voisine" : tailles de carte en dur (15 x 17) remplacees par celles de la carte. Meme resultat en 15 x 17.
#   python -I ia_taille_carte.py <dossier locos>   (idempotent ; compiler ensuite avec outils\java.sh)
import sys, re
L = sys.argv[1]
def ed(f, fait, fn):
    b = open(L + f, 'rb').read(); t = b.decode('utf-8'); assert b'\r\n' not in b, f
    if fait in t: print(f, 'deja fait'); return
    open(L + f, 'wb').write(fn(t).encode('utf-8')); print(f, 'modifie')
def un(t, a, b, n=1): assert t.count(a) == n, (a, t.count(a)); return t.replace(a, b)

def voisin(t):
    i = t.index('    public static boolean isNextTo(GameMap map'); j = t.index('    public static String ValidSinglePath', i)
    return t[:i] + ('    public static boolean isNextTo(GameMap map, int cell1, int cell2) {\n        int d = Math.abs(cell1 - cell2), w = map.getW(); // 15 sur une carte normale\n'
                    '        return d == w || d == w - 1;\n    }\n\n') + t[j:]
ed('/common/PathFinding.java', 'w = map.getW(); // 15 sur', voisin)

def fuite(t):
    i = t.index('    public int moveFarIfPossible('); j = t.index('    public boolean testCotes('); k = t.index('    public boolean invocIfPossible(', j); m = t[i:j]
    m = un(m, '        int nbrcase = 0;\n', '        int nbrcase = 0;\n        final int w = fight.getMap().getW(), h = fight.getMap().getH(); // 15 x 17 sur une carte normale\n'
              '        final int derniere = w * h + (w - 1) * (h - 1) - w - 1; // 463 en 15 x 17\n')
    m = un(m, 'curCase += 15;', 'curCase += w;'); m = un(m, 'caseDepart + 14;', 'caseDepart + w - 1;')
    m = un(m, 'caseDepart - 15;', 'caseDepart - w;'); m = un(m, 'caseDepart - 14;', 'caseDepart - w + 1;')
    m = un(m, 'curCase >= 15', 'curCase >= w', 4); m = un(m, 'curCase <= 463', 'curCase <= derniere', 4)
    m = un(m, 'testCotes(destCase, curCase)', 'testCotes(destCase, curCase, w, derniere)', 4)
    m = un(m, 'destCase < 15', 'destCase < w'); m = un(m, 'destCase > 463', 'destCase > derniere')
    c = '''    /** interdit le deplacement du bord vers des cellules hors map (w = largeur, derniere = derniere case utilisable : 15 et 463 sur une carte normale) */
    public boolean testCotes(int de, int vers, int w, int derniere) {
        final int rang = 2 * w - 1;
        if (de >= w && de <= derniere) {
            if ((de - w) % rang == 0 && (vers == de + w - 1 || vers == de - w)) return false;         // bord gauche
            if ((de - (rang - 1)) % rang == 0 && (vers == de + w || vers == de - w + 1)) return false; // bord droit
        }
        if (de > derniere - w + 2 && de < derniere && (vers == de + w || vers == de + w - 1)) return false; // bas
        return !(de > w && de < rang - 1 && (vers == de - w || vers == de - w + 1));                        // haut
    }

'''
    return t[:i] + m + c + t[k:]
ed('/fight/ia/util/Function.java', 'testCotes(int de, int vers', fuite)
