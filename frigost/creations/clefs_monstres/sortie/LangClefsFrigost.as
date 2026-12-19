// Recettes Bricoleur des clefs de Frigost (Royalmouth, Kolosso, Gloursons).
// Genere par C:\DofusLocal\creations\donjons\frigost\clefs_monstres\clefs_monstres.py : ne pas modifier a la main.
class dofus.LangClefsFrigost
{
   function LangClefsFrigost()
   {
   }
   static function appliquer(sKey, o)
   {
      if(o == undefined || o == null)
      {
         return undefined;
      }
      switch(sKey)
      {
         case "CR":
            if(o[11174] == undefined)
            {
               o[11174] = [[20416,2],[20414,2],[20412,2],[20410,2],[8498,2],[1801,2],[7059,2],[405,2]];
            }
            if(o[11180] == undefined)
            {
               o[11180] = [[11924,2],[11927,2],[11925,2],[11919,2],[11922,2],[8498,2],[602,2],[594,3]];
            }
            if(o[11181] == undefined)
            {
               o[11181] = [[20421,2],[20423,2],[20429,2],[20425,2],[20430,2],[8498,2],[602,2],[594,3]];
            }
            break;
         case "SK":
            if(o[171] != undefined && o[171].cl != undefined && !dofus.LangClefsFrigost.contient(o[171].cl,11174))
            {
               o[171].cl.push(11174);
            }
            if(o[171] != undefined && o[171].cl != undefined && !dofus.LangClefsFrigost.contient(o[171].cl,11180))
            {
               o[171].cl.push(11180);
            }
            if(o[171] != undefined && o[171].cl != undefined && !dofus.LangClefsFrigost.contient(o[171].cl,11181))
            {
               o[171].cl.push(11181);
            }
            break;
      }
   }
   static function contient(a, v)
   {
      var _loc3_ = 0;
      while(_loc3_ < a.length)
      {
         if(a[_loc3_] == v)
         {
            return true;
         }
         _loc3_ = _loc3_ + 1;
      }
      return false;
   }
}
