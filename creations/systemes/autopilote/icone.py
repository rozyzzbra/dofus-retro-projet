# Icone de la potion d'autopilotage : vecteur Abrak items/142 n°12772 -> sortie/clips/items/12/12772.swf (type 12 = potion chez nous)
import sys, os, shutil
sys.path.insert(0, 'C:/DofusLocal/creations/donjons/hell-mina'); sys.path.insert(0, 'C:/DofusLocal/creations/monde/sakai-ile')
import icones
ICI = os.path.dirname(os.path.abspath(__file__)).replace('\\', '/')
icones.icone(142, 12772)
src = 'C:/DofusLocal/creations/donjons/hell-mina/sortie/clips/items/142/12772.swf'
os.makedirs(ICI + '/sortie/clips/items/12', exist_ok=True); shutil.move(src, ICI + '/sortie/clips/items/12/12772.swf')
os.rmdir(os.path.dirname(src)); print('ok')
