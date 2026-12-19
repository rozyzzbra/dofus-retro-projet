"""Musiques Abrak -> client 1.50.

python -I musiques_abrak.py [--essai]

- Prend la table des musiques d'Abrak (AUM / AUMC recuperes dans travail/abrak-recuperation)
  et garde celles que le client 1.50 n'a pas (meme numero qu'Abrak : les cartes Abrak deja
  installees, Vulkania et Sakai, pointent dessus).
- Copie les mp3 recuperes (C:/extraction/recup/assets/audio/musics) dans audio/musics/ de dist et overlay-local.
- Ecrit src/classes/dofus/LangMusiques.as : ajoute ces musiques (x:true = mp3 externe, pas dans musics.swf),
  et choisit une musique pour des sous-zones creees localement (Frigost, Merkator, mine de Sakai).
Ne touche pas aux fichiers des autres sessions. Recompiler le client ensuite (node tools/package.mjs).
"""
import json, os, re, shutil, sys

REC = 'C:/DofusLocal/travail/abrak-recuperation/textes/retro'
MP3 = 'C:/extraction/recup/assets/audio/musics'
CLIENT = 'C:/RetroClient'
DESTS = [CLIENT + '/dist/windows/resources/app/retroclient/audio/musics',
         CLIENT + '/overlay-local/resources/app/retroclient/audio/musics']
SORTIE = CLIENT + '/src/classes/dofus/LangMusiques.as'
LANG_OFFICIEL = CLIENT + '/lang-officiel/swf/audio_fr_1389.swf'

# Sous-zones creees localement : (musique en exploration, musiques de combat).
# Seulement si la carte n'a pas deja sa propre musique (0) ou garde celle de Nowel (128).
SOUS_ZONES = {
    600: (229, [236, 237]),  # Port de givre -> frigost_port
    602: (232, [236, 237]),  # Champs de glace
    608: (231, [236, 237]),  # Crocs de verre -> crevasse
    611: (228, [236, 237]),  # Mont Torrideau -> theme de Frigost
    617: (230, [238]),       # Serre du Royalmouth -> jardins d'hiver
    624: (231, [238]),       # Cavernes du Kolosso -> crevasse
    752: (233, [238]),       # Antichambre des Gloursons -> larmes du berceau
    807: (242, [243]),       # Aquadome de Merkator
    653: (219, [220]),       # Mine abandonnee de Sakai
}


def ids_client():
    """Numeros AUM deja presents dans la langue audio du client 1.50."""
    import subprocess, tempfile, glob
    t = tempfile.mkdtemp()
    subprocess.run(['C:/DofusLocal/outils/jdk/bin/java.exe', '-jar', 'C:/DofusLocal/outils/ffdec/ffdec.jar',
                    '-export', 'script', t, LANG_OFFICIEL], capture_output=True)
    s = ''.join(open(f, encoding='utf-8').read() for f in glob.glob(t + '/**/*.as', recursive=True))
    return set(re.findall(r'AUM\[(\d+)\]', s))


def chaine(s):
    return '"' + str(s).replace('\\', '\\\\').replace('"', '\\"') + '"'


def main():
    essai = '--essai' in sys.argv
    aum = json.load(open(REC + '/ANKXTRASO_0_AUM.json', encoding='utf-8'))['_Data']['AUM']
    aumc = json.load(open(REC + '/ANKXTRASO_0_AUMC.json', encoding='utf-8'))['_Data']['AUMC']
    deja = ids_client()
    if len(deja) < 30:
        sys.exit('langue audio du client illisible')
    nouv = {int(k): v for k, v in aum.items() if k not in deja}
    manque = [v['f'] for v in nouv.values() if not os.path.exists(MP3 + '/' + v['f'])]
    if manque:
        print('ecartees (pas de mp3 recupere) :', ', '.join(manque))
        nouv = {k: v for k, v in nouv.items() if v['f'] not in manque}
    print('%d musiques a ajouter (%d deja dans le client)' % (len(nouv), len(deja)))
    for k in SOUS_ZONES.values():
        for i in [k[0]] + k[1]:
            assert i in nouv, i
    if essai:
        for k in sorted(nouv):
            print(k, nouv[k]['f'])
        return
    taille = 0
    for d in DESTS:
        os.makedirs(d, exist_ok=True)
        for v in nouv.values():
            dst = d + '/' + v['f']
            if not os.path.exists(dst):
                shutil.copyfile(MP3 + '/' + v['f'], dst)
                taille += os.path.getsize(dst)
    print('mp3 copies : %.1f Mo' % (taille / 1e6))
    l = ['// Musiques d\'Abrak absentes du client 1.50 (numeros d\'Abrak), mp3 externes dans audio/musics/.',
         '// Genere par C:\\DofusLocal\\outils\\abrak\\musiques_abrak.py : ne pas modifier a la main.',
         '// Appele par DofusTranslator.getValueFromSOXtra et MapsServersManager (musique de la carte).',
         'class dofus.LangMusiques', '{',
         '   static var CARTES = {%s};' % ','.join('s%d:%d' % (sa, v[0]) for sa, v in sorted(SOUS_ZONES.items())),
         '   function LangMusiques()', '   {', '   }',
         '   static function musiqueCarte(nSousZone, nMusique)', '   {',
         '      var _loc3_ = dofus.LangMusiques.CARTES["s" + nSousZone];',
         '      if(_loc3_ != undefined && (nMusique == undefined || nMusique == 0 || nMusique == 128))',
         '      {', '         return _loc3_;', '      }',
         '      return nMusique;', '   }',
         '   static function appliquer(sKey, o)', '   {',
         '      if(o == undefined || o == null)', '      {', '         return undefined;', '      }',
         '      if(sKey == "AUM" && o[%d] == undefined)' % min(nouv), '      {']
    for k in sorted(nouv):
        v = nouv[k]
        l.append('         o[%d] = {f:%s,v:%d,l:%s,s:false,o:%d,x:true};' % (
            k, chaine(v['f']), int(v.get('v', 100)), 'true' if v.get('l', True) else 'false', int(v.get('o', 0))))
    l += ['      }', '      if(sKey == "AUMC" && o.ABK_MERKATOR == undefined)', '      {']
    for n, k in sorted(aumc.items(), key=lambda x: x[1]):
        if k in nouv:
            l.append('         o.%s = %d;' % (n, k))
    l += ['      }', '      if(sKey == "MA" && o.sa != undefined)', '      {']
    for sa, (_, combat) in sorted(SOUS_ZONES.items()):
        l.append('         if(o.sa[%d] != undefined && o.sa[%d].m.join() == "128")' % (sa, sa))
        l.append('         {')
        l.append('            o.sa[%d].m = [%s];' % (sa, ','.join(map(str, combat))))
        l.append('         }')
    l += ['      }', '   }', '}', '']
    open(SORTIE, 'w', encoding='utf-8', newline='\n').write('\n'.join(l))
    print('ecrit', SORTIE)


if __name__ == '__main__':
    main()
