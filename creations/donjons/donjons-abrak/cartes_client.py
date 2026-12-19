# Trois salles n'avaient pas de fichier client a la date donnee par le serveur : on les refait avec les donnees du serveur.
import sys, re, glob, os, zlib, shutil
sys.path.insert(0, 'C:/DofusLocal/creations/donjons/donjons-abrak'); from cartes import F
import mapio
R = 'C:/RetroClient/%s/resources/app/retroclient/data/maps/'
for i in (9588, 9593, 9752):
    s, date, key, data = mapio.lire_lua(F[str(i)])
    if len(data) == 4790: data = mapio.chiffrer(data, key)      # en clair cote serveur, mais le client dechiffre avec la cle
    src = glob.glob(R % 'dist/windows' + '%d_2308*X.swf' % i)[0]
    b = open(src, 'rb').read(); u = zlib.decompress(b[8:]) if b[:3] == b'CWS' else b
    vieux = max(re.findall(rb'[0-9a-fA-F]{2000,}', u), key=len).decode(); nom = '%d_%sX.swf' % (i, date); out = R % 'overlay-local' + nom
    mapio.remplacer_swf(src, vieux, data, out); shutil.copyfile(out, R % 'dist/windows' + nom); print(nom, len(vieux), len(data), os.path.getsize(out))
