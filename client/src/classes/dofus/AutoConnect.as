// Connexion automatique lancee par le launcher local (C:\DofusLocal\scripts\launcher150.py, port 8084).
// Au demarrage, le client demande une seule fois au launcher s'il a un compte a connecter
// (GET /connexion, reserve a 127.0.0.1). Sans launcher ou sans compte en attente : rien ne se passe.
class dofus.AutoConnect
{
   static var URL = "http://127.0.0.1:8084/connexion";
   static var POLL_MS = 500;
   static var _oConfig;
   static var _bAsked = false;
   static var _oDone = {};
   static var _bCree = false;
   static var _nVu;
   static var _nTimer = _global.setInterval(function()
   {
      dofus.AutoConnect.poll();
   },dofus.AutoConnect.POLL_MS);
   static function poll()
   {
      var api = _global.API;
      if(api == undefined || api.ui == undefined)
      {
         return undefined;
      }
      if(dofus.AutoConnect._oConfig == undefined)
      {
         if(!dofus.AutoConnect._bAsked && api.ui.getUIComponent("Login") != undefined)
         {
            dofus.AutoConnect._bAsked = true;
            dofus.AutoConnect.ask();
         }
         return undefined;
      }
      var cfg = dofus.AutoConnect._oConfig;
      if(cfg.login == undefined || cfg.login == "")
      {
         _global.clearInterval(dofus.AutoConnect._nTimer);
         return undefined;
      }
      var ui = api.ui.getUIComponent("Login");
      if(dofus.AutoConnect.firstTime("Login",ui) && ui.isLoaded())
      {
         dofus.AutoConnect.done("Login",ui);
         ui.autoLogin(cfg.login,cfg.password);
         cfg.password = undefined;
      }
      ui = api.ui.getUIComponent("ChooseServer");
      if(dofus.AutoConnect.firstTime("ChooseServer",ui) && api.datacenter.Basics.aks_servers.length > 0)
      {
         // serveur en ligne, de preference celui ou le compte a des persos ; sinon on attend la mise a jour des etats
         var srv = undefined;
         var aS = api.datacenter.Basics.aks_servers;
         var k = 0;
         while(k < aS.length)
         {
            if(aS[k].state == dofus.datacenter.Server.SERVER_ONLINE && (srv == undefined || aS[k].charactersCount > 0 && !(srv.charactersCount > 0)))
            {
               srv = aS[k];
            }
            k = k + 1;
         }
         if(srv != undefined)
         {
            dofus.AutoConnect.done("ChooseServer",ui);
            ui.selectServer(srv.id);
         }
      }
      ui = api.ui.getUIComponent("ChooseCharacter");
      // heros cree depuis la fenetre Mes heros (onglet Creation) : compte vide -> on cree le perso une seule fois
      if(cfg.creer != undefined && cfg.creer != "" && !dofus.AutoConnect._bCree)
      {
         var cc = api.ui.getUIComponent("CreateCharacter");
         if(cc != undefined || ui != undefined && ui._aSpriteList != undefined && ui._aSpriteList.length == 0)
         {
            if(dofus.AutoConnect._nVu == undefined)
            {
               dofus.AutoConnect._nVu = getTimer();
            }
            else if(getTimer() - dofus.AutoConnect._nVu > 1500)
            {
               dofus.AutoConnect._bCree = true;
               var c = String(cfg.creer).split("|");
               cfg.character = c[0];
               api.network.Account.addCharacter(c[0],Number(c[1]),-1,-1,-1,Number(c[2]));
            }
            return undefined;
         }
      }
      if(dofus.AutoConnect.firstTime("ChooseCharacter",ui) && ui._aSpriteList.length > 0)
      {
         dofus.AutoConnect.done("ChooseCharacter",ui);
         var list = ui._aSpriteList;
         var chosen = list[0];
         var i = 0;
         while(i < list.length)
         {
            if(cfg.character != undefined && cfg.character != "" && String(list[i].name).toLowerCase() == String(cfg.character).toLowerCase())
            {
               chosen = list[i];
            }
            i = i + 1;
         }
         api.network.Account.setCharacter(chosen.id);
         // personnage choisi : travail termine pour ce client
         _global.clearInterval(dofus.AutoConnect._nTimer);
      }
   }
   static function firstTime(sName, ui)
   {
      return ui != undefined && dofus.AutoConnect._oDone[sName] != ui;
   }
   static function done(sName, ui)
   {
      dofus.AutoConnect._oDone[sName] = ui;
   }
   static function ask()
   {
      var lv = new LoadVars();
      lv.onLoad = function(bSuccess)
      {
         dofus.AutoConnect._oConfig = !bSuccess ? {} : {login:this.login,password:this.password,character:this.character,creer:this.creer};
      };
      // securite : POST avec l'en-tete X-Launcher (le launcher refuse le GET : un lien ou une image ne peut plus vider la file)
      var _e = new LoadVars();
      _e.addRequestHeader("X-Launcher","1");
      _e.r = getTimer();
      _e.sendAndLoad(dofus.AutoConnect.URL,lv,"POST");
   }
}
