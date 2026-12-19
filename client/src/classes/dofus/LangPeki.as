// Textes du client pour Dikaprio (donjon des Firefoux, entree du Peki Peki). Serveur : scripts/data/npcs/dungeons/1166_Dikaprio.lua
class dofus.LangPeki
{
   function LangPeki()
   {
   }
   static function appliquer(sKey, o)
   {
      if(sKey != "D" || o == undefined || o == null || o.q == undefined || o.a == undefined)
      {
         return undefined;
      }
      if(o.q[91420] != undefined)
      {
         return undefined;
      }
      o.q[91420] = "Tu as tes quatre Firefact ! Donne-les-moi et je te laisse entrer chez le Péki Péki. Chacun de tes compagnons doit me donner les siens.";
      o.q[91421] = "Personne n\'entre chez le Péki Péki sans ses quatre premiers Firefact. Ce sont les Zilla qui les gardent, un dans chacune des premières salles, et chacun doit avoir les siens.\n\nIl te manque : #1";
      o.a[191420] = "Donner les quatre Firefact et entrer.";
   }
}
