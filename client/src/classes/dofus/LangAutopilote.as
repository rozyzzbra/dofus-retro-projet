// Potions d'autopilotage comme Abrak (serveur : AbrakAutopilote.java, creations\autopilote). Maj + clic sur la carte du monde.
class dofus.LangAutopilote
{
   static var _oFait = {};
   function LangAutopilote()
   {
   }
   static function appliquer(sKey, o)
   {
      if(o == undefined || o == null || sKey != "I" || o.u == undefined)
      {
         return undefined;
      }
      if(dofus.LangAutopilote._oFait[sKey] == o)
      {
         return undefined;
      }
      dofus.LangAutopilote._oFait[sKey] = o;
      var _loc3_ = " qui vous permet de vous rendre automatiquement à la destination indiquée : Maj + clic sur la carte du monde.";
      o.u[43605] = {n:"Petite Potion d\'autopilotage",nn:"PETITE POTION D\'AUTOPILOTAGE",t:12,d:"Cette potion vous confère la capacité d\'autopilotage durant 2 jours" + _loc3_,ep:1,g:12772,l:1,wd:true,fm:true,es:true,u:true,w:1,p:2500,ef:{}};
      o.u[19349] = {n:"Potion d\'autopilotage",nn:"POTION D\'AUTOPILOTAGE",t:12,d:"Cette potion vous confère la capacité d\'autopilotage durant 7 jours" + _loc3_,ep:1,g:12772,l:1,wd:true,fm:true,es:true,u:true,w:1,p:7500,ef:{}};
      o.u[43604] = {n:"Grande Potion d\'autopilotage",nn:"GRANDE POTION D\'AUTOPILOTAGE",t:12,d:"Cette potion vous confère la capacité d\'autopilotage durant 30 jours" + _loc3_,ep:1,g:12772,l:1,wd:true,fm:true,es:true,u:true,w:1,p:25000,ef:{}};
   }
   // Maj + clic sur la carte du monde : demande de confirmation puis BaP x,y,superzone
   static function demander(x, y, nSuperArea)
   {
      var _loc1_ = _global.API;
      if(_loc1_.datacenter.Game.isFight)
      {
         return undefined;
      }
      var _loc2_ = new Object();
      _loc2_.yes = function(oEvent)
      {
         _global.API.network.send("BaP" + x + "," + y + "," + nSuperArea,false);
      };
      _loc2_.no = function(oEvent)
      {
      };
      _loc1_.kernel.showMessage(undefined,"Lancer l\'autopilotage jusqu\'à cette position [" + x + "," + y + "] ?","CAUTION_YESNO",{name:"Autopilote",listener:_loc2_});
   }
}
