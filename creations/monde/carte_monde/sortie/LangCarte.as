// Icones des nouveaux donjons sur la carte du monde. Genere par C:\DofusLocal\creations\monde\carte_monde\generer.py
class dofus.LangCarte
{
   function LangCarte()
   {
   }
   static function appliquer(sKey, o)
   {
      if(o == undefined || o == null)
      {
         return undefined;
      }
      if(sKey == "DU" && o[201] == undefined)
      {
         o[201] = {n:"Serre du Royalmouth",lvl:120,sba:617,m:{}};
         o[202] = {n:"Antichambre des Gloursons",lvl:190,sba:752,m:{}};
         o[203] = {n:"Cavernes du Kolosso",lvl:190,sba:624,m:{}};
         o[204] = {n:"Aquadôme de Merkator",lvl:200,sba:807,m:{}};
         o[205] = {n:"Mine abandonnée de Sakaï",lvl:190,sba:653,m:{}};
      }
      if(sKey == "HI")
      {
         dofus.LangCarte.indice(o,201,16002);
         dofus.LangCarte.indice(o,202,16018);
         dofus.LangCarte.indice(o,203,16028);
         dofus.LangCarte.indice(o,204,29705);
         dofus.LangCarte.indice(o,205,32384);
         dofus.LangCarte.bateau(o,"Bateau vers Sakaï",9467);
      }
      if(sKey == "MA" && o.m != undefined && o.m[29705] == undefined)
      {
         o.m[29705] = {x:20,y:22,sa:32,p1:"",p2:"",ep:1};
      }
      return undefined;
   }
   static function bateau(a, sNom, nCarte)
   {
      var i = 0;
      while(i < a.length)
      {
         if(a[i].n == sNom && a[i].m == nCarte)
         {
            return undefined;
         }
         i = i + 1;
      }
      a.push({n:sNom,c:4,g:413,m:nCarte});
      return undefined;
   }
   static function indice(a, nDonjon, nCarte)
   {
      var i = 0;
      while(i < a.length)
      {
         if(a[i].n == nDonjon && a[i].m == nCarte)
         {
            return undefined;
         }
         i = i + 1;
      }
      a.push({n:nDonjon,c:6,g:422,m:nCarte});
      return undefined;
   }
}
