// Fenetre "Mes heros" : pilote le mode heros du serveur StarLoco (API http 8082, AbrakHeros.java).
// Ouverture : /heros dans le chat. Tout est dessine en code (pas de symbole SWF).
class dofus.HerosWindow
{
   static var HOST = "http://127.0.0.1:8082";
   // adresse du serveur de jeu (config.xml, connserver) : marche aussi chez un ami qui joue a distance
   static function host()
   {
      var ip = _global.CONFIG.connexionServer.ip;
      return ip == undefined || ip == "" ? dofus.HerosWindow.HOST : "http://" + ip + ":8082";
   }
   // securite : appel a l'API 8082 en POST avec le jeton de cette session de jeu
   // (le ticket de connexion, connu seulement de ce client et du serveur : une page web piegee ne peut pas le deviner)
   static function envoyer(lv, url)
   {
      var _e = new LoadVars();
      _e.jeton = _global.API.datacenter.Basics.aks_ticket;
      _e.sendAndLoad(url,lv,"POST");
   }
   // securite : appel au launcher local (8084) en POST avec l'en-tete X-Launcher
   static function lanceur(lv, url)
   {
      var _e = new LoadVars();
      _e.addRequestHeader("X-Launcher","1");
      _e.r = getTimer();
      _e.sendAndLoad(url,lv,"POST");
   }
   static var W = 700;
   static var H = 401;
   static var _mc;
   static var _msg;
   static var _timer;
   static var _busy = false; // une requete /heros en cours (pas d'empilement si le serveur est lent)
   static var _busyT = 0;
   static var _last; // derniere reponse : on ne redessine que si elle change (plus de clignotement)
   static var _persos;
   static var _horsLigne = []; // heros deconnectes (bouton Connecter, sans fenetre)
   static var _msgT = 0; // le message s'efface apres quelques secondes
   static var CLASSES = ["","Féca","Osamodas","Enutrof","Sram","Xélor","Ecaflip","Eniripsa","Iop","Crâ","Sadida","Sacrieur","Pandawa"];

   // One window : le serveur indique quel perso cette fenetre pilote (yH<id>), avant SL et As
   static function onPilote(sID)
   {
      var _loc2_ = _global.API;
      var _loc3_ = _loc2_.datacenter.Player;
      // perso propre a cette fenetre, retenu une fois pour toutes
      if(_loc3_.HW_ID == undefined)
      {
         _loc3_.HW_ID = _loc3_.ID;
         _loc3_.HW_NOM = _loc3_.Name;
         _loc3_.HW_NIV = _loc3_.Level;
      }
      var _tH = String(sID).split("|");
      if(_tH.length >= 3)
      {
         // hors combat (touche W) : la fenetre garde son sprite et ses deplacements ;
         // seuls nom, niveau, inventaire, sorts et stats (envoyes juste apres) sont ceux du perso joue
         _global.HW_JOUE = _tH[0] == String(_loc3_.HW_ID) ? undefined : _tH[0];
         // securite : sorti d'un combat alors que la fenetre jouait un heros -> elle reprend son propre sprite
         if(String(_loc3_.ID) != String(_loc3_.HW_ID))
         {
            _loc3_.ID = _loc3_.HW_ID;
            var _sH = _loc2_.datacenter.Sprites.getItemAt(_loc3_.HW_ID);
            if(_sH != undefined)
            {
               _loc3_.data = _sH;
            }
         }
         _loc3_.Name = _tH[2];
         _loc3_.Level = Number(_tH[1]);
         _loc3_.ShowedLevel = Number(_tH[1]);
         return undefined;
      }
      if(_loc3_.ID == sID)
      {
         return undefined;
      }
      // perso de la fenetre (maitre) retenu a la 1re bascule ; le prochain As est celui du perso pilote
      if(_global.HW_MAITRE == undefined)
      {
         _global.HW_MAITRE = _loc3_.HW_ID;
      }
      _global.HW_ATTEND_AS = true;
      // relances de sorts : un etat par perso
      var _loc9_ = _loc3_.SpellsManager;
      var _loc10_ = ["_aSpellsCountByTurn","_oSpellsCountByTurn_Counter","_aSpellsCountByPlayer","_oSpellsCountByPlayer_Counter","_aSpellsDelay","_oSpellsModificators"];
      if(_global.HW_SM == undefined)
      {
         _global.HW_SM = {};
      }
      var _loc11_ = {};
      var _loc12_ = 0;
      while(_loc12_ < _loc10_.length)
      {
         _loc11_[_loc10_[_loc12_]] = _loc9_[_loc10_[_loc12_]];
         _loc12_ = _loc12_ + 1;
      }
      _global.HW_SM[_loc3_.ID] = _loc11_;
      var _loc13_ = _global.HW_SM[sID];
      _loc12_ = 0;
      while(_loc12_ < _loc10_.length)
      {
         _loc9_[_loc10_[_loc12_]] = _loc13_ == undefined ? (_loc10_[_loc12_].charAt(1) == "a" ? [] : {}) : _loc13_[_loc10_[_loc12_]];
         _loc12_ = _loc12_ + 1;
      }
      // mort et invocations : un etat par perso (la mort d'un heros ne bloque plus les autres)
      dofus.HerosWindow.etat(_loc3_.ID).mort = _loc3_.isDead;
      dofus.HerosWindow.etat(_loc3_.ID).inv = _loc3_.SummonedCreatures;
      dofus.HerosWindow.etat(_loc3_.ID).invIDs = _loc3_.summonedCreaturesID;
      var _loc14_ = dofus.HerosWindow.etat(sID);
      _loc3_.isDead = _loc14_.mort == true;
      _loc3_.SummonedCreatures = _loc14_.inv == undefined ? 0 : _loc14_.inv;
      _loc3_.summonedCreaturesID = _loc14_.invIDs == undefined ? {} : _loc14_.invIDs;
      _loc3_.ID = sID;
      var _loc4_ = _loc2_.datacenter.Sprites.getItemAt(sID);
      var _loc5_ = _loc3_.data;
      if(_loc4_ != undefined)
      {
         _loc3_.data = _loc4_;
         var _loc6_ = _loc2_.ui.getUIComponent("Banner");
         if(_loc6_ != undefined && _loc2_.datacenter.Game.isFight)
         {
            var _loc7_ = ["lpChanged","apChanged","mpChanged"];
            var _loc8_ = 0;
            while(_loc8_ < _loc7_.length)
            {
               _loc5_.removeEventListener(_loc7_[_loc8_],_loc6_);
               _loc8_ = _loc8_ + 1;
            }
            _loc6_.showPoints(true);
            _loc6_.lpChanged({value:_loc4_.LP});
            _loc6_.lpMaxChanged({value:_loc4_.LPmax});
         }
         _loc9_.dispatchEvent({type:"nextTurn"});
      }
      _loc2_.ui.getUIComponent("Banner").shortcuts.setSpellStateOnAllContainers();
      if(_loc2_.datacenter.Game.isFight)
      {
         _loc2_.kernel.showMessage(undefined,"<b>Tour de " + (_loc4_ == undefined ? sID : _loc4_.name) + "</b>","INFO_CHAT");
      }
   }
   // touche W : personnage suivant du groupe (le serveur renvoie yH + inventaire, sorts, stats)
   static var _suivantT = 0;
   static function suivant()
   {
      if(getTimer() - dofus.HerosWindow._suivantT < 600)
      {
         return undefined;
      }
      dofus.HerosWindow._suivantT = getTimer();
      dofus.HerosWindow.requete("suivant",undefined,function(r)
      {
         _global.API.kernel.showMessage(undefined,r == undefined ? "Serveur injoignable (port 8082)." : "<b>" + r.msg + "</b>","INFO_CHAT");
         dofus.HerosWindow._last = undefined;
      });
   }
   // Maj + clic gauche sur un allie pendant le placement = echanger de place.
   // Pendant le placement les persos captent le survol mais pas le clic : on ecoute la souris directement.
   static var _ecoute;
   static function installerEchange()
   {
      if(dofus.HerosWindow._ecoute != undefined)
      {
         return undefined;
      }
      dofus.HerosWindow._ecoute = {};
      dofus.HerosWindow._ecoute.onMouseUp = function()
      {
         if(!Key.isDown(Key.SHIFT))
         {
            return undefined;
         }
         var _loc1_ = _global.API;
         if(!_loc1_.datacenter.Game.isFight || _loc1_.datacenter.Game.isRunning || _loc1_.datacenter.Game.interactionType != 4)
         {
            return undefined;
         }
         var _loc2_ = _loc1_.gfx.rollOverMcSprite.data;
         if(_loc2_ == undefined || _loc2_.id == _loc1_.datacenter.Player.ID || _loc2_.cellNum == undefined)
         {
            return undefined;
         }
         dofus.HerosWindow.echanger(_loc2_.cellNum);
      };
      Mouse.addListener(dofus.HerosWindow._ecoute);
   }
   static var _echangeT = 0;
   static function echanger(nCell)
   {
      // un seul envoi par clic (sinon double echange = retour a la case de depart)
      if(getTimer() - dofus.HerosWindow._echangeT < 400)
      {
         return undefined;
      }
      dofus.HerosWindow._echangeT = getTimer();
      _global.API.network.Game.setPlayerPosition(nCell);
   }
   // etat propre a chaque perso pilote par cette fenetre (remis a zero a chaque combat, Game.as)
   static function etat(id)
   {
      if(_global.HW_ETAT == undefined)
      {
         _global.HW_ETAT = {};
      }
      if(_global.HW_ETAT[id] == undefined)
      {
         _global.HW_ETAT[id] = {};
      }
      return _global.HW_ETAT[id];
   }
   // un combattant meurt (GA 103) alors que la fenetre pilote quelqu'un d'autre
   static function onMort(id)
   {
      if(_global.HW_ETAT == undefined)
      {
         return undefined;
      }
      dofus.HerosWindow.etat(id).mort = true;
      // invocation d'un perso non pilote : on decompte chez son invocateur
      for(var _loc2_ in _global.HW_ETAT)
      {
         var _loc3_ = _global.HW_ETAT[_loc2_];
         if(_loc3_.invIDs != undefined && _loc3_.invIDs[id])
         {
            delete _loc3_.invIDs[id];
            _loc3_.inv = Math.max(0,_loc3_.inv - 1);
         }
      }
   }
   // un combattant revient (GA 147, ex. laisse spirituelle) alors que la fenetre pilote quelqu'un d'autre
   static function onRevie(id)
   {
      if(_global.HW_ETAT != undefined && _global.HW_ETAT[id] != undefined)
      {
         _global.HW_ETAT[id].mort = false;
      }
   }
   // vrai pendant le tour d'un heros joue depuis la fenetre du maitre
   static function pilote()
   {
      var _loc1_ = _global.API.datacenter.Player;
      return _global.HW_MAITRE != undefined && _loc1_.ID != _global.HW_MAITRE && _global.API.datacenter.Game.isFight;
   }
   // stats (As) : le serveur n'envoie plus que celles du perso joue (GameClient.abrakFiltre), tout est a afficher
   static function garderStats()
   {
      return true;
   }
   // ---------- Fenetre facon Abrak : onglets Mes heros / Mes options / Equipes ----------
   static var _tab = 0; // onglet actif (garde entre deux rafraichissements) ; 3 = creation d'un heros (bouton du haut)
   static var _content;
   static var _defil = 0; // defilement des cartes, en pixels
   static var _molette;
   static var TABS = ["Mes héros","Mes options","Equipes"];
   static var C_FOND = 0xD5CFAA;
   static var C_BRUN = 0x514A3C;
   static var C_CARTE = 0xE8E2C4;
   static var C_OR = 0xF0A000;
   static var C_PANNEAU = 0xC9BE98;
   static var YC = 111; // haut du contenu
   static var HC = 274; // hauteur du contenu
   static function toggle()
   {
      // fenetre deja detruite par le jeu : /heros la rouvre du premier coup
      if(dofus.HerosWindow._mc != undefined && dofus.HerosWindow._mc._name != undefined)
      {
         dofus.HerosWindow.close();
      }
      else
      {
         dofus.HerosWindow.close();
         dofus.HerosWindow.open();
      }
   }
   static function close()
   {
      clearInterval(dofus.HerosWindow._timer);
      dofus.HerosWindow._timer = undefined;
      Mouse.removeListener(dofus.HerosWindow._molette);
      dofus.HerosWindow._mc.removeMovieClip();
      dofus.HerosWindow._mc = undefined;
      dofus.HerosWindow._last = undefined;
      dofus.HerosWindow._busy = false;
      dofus.HerosWindow._optVal = undefined;
      dofus.HerosWindow.libererPersos();
   }
   // garde la fenetre dans l'ecran (glisser, changement de taille)
   static function borner()
   {
      var _loc1_ = dofus.HerosWindow._mc;
      var _loc2_ = _global.API.gapi.screenWidth;
      var _loc3_ = _global.API.gapi.screenHeight;
      _loc2_ = _loc2_ == undefined ? 742 : _loc2_;
      _loc3_ = _loc3_ == undefined ? 432 : _loc3_;
      _loc1_._x = Math.max(0,Math.min(_loc1_._x,_loc2_ - dofus.HerosWindow.W));
      _loc1_._y = Math.max(0,Math.min(_loc1_._y,_loc3_ - 30));
   }
   static function open()
   {
      var W = dofus.HerosWindow.W;
      var H = dofus.HerosWindow.H;
      var _loc2_ = _root.createEmptyMovieClip("herosWindowMC",_root.getNextHighestDepth() + 50000);
      dofus.HerosWindow._mc = _loc2_;
      var _loc4_ = _global.API.gapi.screenWidth;
      _loc2_._x = Math.max(0,((_loc4_ == undefined ? 742 : _loc4_) - W) / 2);
      _loc2_._y = 10;
      // le fond capte les clics : rien ne passe a la carte derriere
      _loc2_.createEmptyMovieClip("fond",0);
      dofus.HerosWindow.rect(_loc2_.fond,0,0,W,H,dofus.HerosWindow.C_FOND,100,0xFFFFFF,10,3);
      dofus.HerosWindow.ombre(_loc2_.fond);
      _loc2_.fond.onRelease = function()
      {
         dofus.HerosWindow.fermerListe();
      };
      _loc2_.fond.useHandCursor = false;
      var _loc3_ = _loc2_.createEmptyMovieClip("titleBar",1);
      dofus.HerosWindow.barreTitre(_loc3_,W);
      dofus.HerosWindow.text(_loc2_,"t",2,10,3,W - 60,22,"Mes héros - " + dofus.HerosWindow.playerName(),0xFFFFFF,12,true);
      _loc3_.onPress = function()
      {
         this._parent.startDrag(false);
      };
      _loc3_.onRelease = _loc3_.onReleaseOutside = function()
      {
         this._parent.stopDrag();
         dofus.HerosWindow.borner();
      };
      dofus.HerosWindow.button(_loc2_,"bx",3,W - 22,5,15,15,"X",function()
      {
         dofus.HerosWindow.close();
      });
      // bandeau : Creer un heros, Rechercher les heros + nos raccourcis a droite
      var _loc8_ = _loc2_.createEmptyMovieClip("bandeau",4);
      dofus.HerosWindow.rect(_loc8_,2,29,W - 20,33,0xBDB795,100,undefined,16);
      dofus.HerosWindow.rect(_loc8_,2,29,30,33,0xBDB795,100);
      dofus.HerosWindow.button(_loc2_,"bCreer",5,20,36,154,19,"Créer un héros",function()
      {
         dofus.HerosWindow.popupCompte();
      });
      dofus.HerosWindow.button(_loc2_,"bRech",6,186,36,154,19,"Rechercher les héros",function()
      {
         dofus.HerosWindow.popupRecherche();
      });
      var _loc5_ = [["Rappeler","rappel"],["Combat","combat"],["Coffre","coffre"],["Maître","maitre"],["Dissoudre","dissoudre"]];
      var _loc6_ = 0;
      while(_loc6_ < _loc5_.length)
      {
         dofus.HerosWindow.petitBouton(_loc2_,7 + _loc6_,350 + _loc6_ * 66,37,64,_loc5_[_loc6_][0],_loc5_[_loc6_][1]);
         _loc6_ = _loc6_ + 1;
      }
      // onglets
      var _loc7_ = 0;
      while(_loc7_ < dofus.HerosWindow.TABS.length)
      {
         dofus.HerosWindow.onglet(_loc2_,_loc7_);
         _loc7_ = _loc7_ + 1;
      }
      // ligne d'infos (prospection / niveau / equipe) et panneau du contenu
      var _loc9_ = _loc2_.createEmptyMovieClip("bandeauInfo",18);
      dofus.HerosWindow.rect(_loc9_,10,90,W - 20,21,0x93866D,100);
      dofus.HerosWindow.rect(_loc9_,10,dofus.HerosWindow.YC,W - 20,dofus.HerosWindow.HC,dofus.HerosWindow.C_PANNEAU,100);
      dofus.HerosWindow.text(_loc2_,"info",20,26,91,W - 80,18,"",0xFFFFFF,11,false);
      dofus.HerosWindow.boutonActualiser(_loc2_,22,W - 37,92);
      dofus.HerosWindow._msg = dofus.HerosWindow.text(_loc2_,"msg",21,10,H - 15,W - 150,16,"",0x8A3B00,10,false);
      dofus.HerosWindow.borner();
      dofus.HerosWindow._tab = dofus.HerosWindow._tab == 3 ? 0 : dofus.HerosWindow._tab;
      dofus.HerosWindow._defil = 0;
      dofus.HerosWindow.majOnglets();
      dofus.HerosWindow.dessinerOnglet();
      dofus.HerosWindow.refresh();
      clearInterval(dofus.HerosWindow._timer);
      dofus.HerosWindow._timer = setInterval(dofus.HerosWindow.refresh,2000);
      if(dofus.HerosWindow._molette == undefined)
      {
         dofus.HerosWindow._molette = {};
         dofus.HerosWindow._molette.onMouseWheel = function(d)
         {
            dofus.HerosWindow.roulette(d);
         };
      }
      Mouse.removeListener(dofus.HerosWindow._molette);
      Mouse.addListener(dofus.HerosWindow._molette);
   }
   // barre de titre brune (fenetre et popups)
   static function barreTitre(mc, w)
   {
      dofus.HerosWindow.rect(mc,2,2,w - 4,22,dofus.HerosWindow.C_BRUN,100,undefined,8);
      dofus.HerosWindow.rect(mc,2,12,w - 4,13,dofus.HerosWindow.C_BRUN,100);
   }
   // petit bouton orange a deux fleches : rafraichit tout de suite
   static function boutonActualiser(mc, depth, x, y)
   {
      var _loc1_ = dofus.HerosWindow.button(mc,"bAct",depth,x,y,17,17,"",function()
      {
         dofus.HerosWindow._last = undefined;
         dofus.HerosWindow._busy = false;
         dofus.HerosWindow.refresh();
      });
      var _loc2_ = _loc1_.createEmptyMovieClip("fl",5);
      _loc2_.lineStyle(2,0xFFE9A8,100);
      _loc2_.moveTo(4,10);
      _loc2_.lineTo(10,4);
      _loc2_.moveTo(7,4);
      _loc2_.lineTo(10,4);
      _loc2_.lineTo(10,7);
      _loc2_.moveTo(13,7);
      _loc2_.lineTo(7,13);
      _loc2_.moveTo(10,13);
      _loc2_.lineTo(7,13);
      _loc2_.lineTo(7,10);
   }
   static function onglet(mc, i)
   {
      var _loc2_ = mc.createEmptyMovieClip("tab" + i,13 + i);
      _loc2_._x = 9 + i * 110;
      _loc2_._y = 68;
      _loc2_.idx = i;
      _loc2_.onRelease = function()
      {
         dofus.HerosWindow.allerOnglet(this.idx);
      };
   }
   static function allerOnglet(i)
   {
      dofus.HerosWindow._tab = i;
      dofus.HerosWindow._defil = 0;
      dofus.HerosWindow.fermerPopup();
      dofus.HerosWindow.majOnglets();
      dofus.HerosWindow.dessinerOnglet();
   }
   // redessine les onglets (l'actif est clair et gras, les autres fonces)
   static function majOnglets()
   {
      var _loc1_ = 0;
      while(_loc1_ < dofus.HerosWindow.TABS.length)
      {
         var _loc2_ = dofus.HerosWindow._mc["tab" + _loc1_];
         _loc2_.clear();
         var _loc3_ = _loc1_ == dofus.HerosWindow._tab;
         dofus.HerosWindow.rect(_loc2_,0,_loc3_ ? 0 : 1,109,_loc3_ ? 22 : 21,_loc3_ ? 0xBDB795 : dofus.HerosWindow.C_BRUN,100);
         _loc2_.t.removeTextField();
         var _loc4_ = dofus.HerosWindow.text(_loc2_,"t",1,0,2,109,18,dofus.HerosWindow.TABS[_loc1_],!_loc3_ ? 0xFFFFFF : dofus.HerosWindow.C_BRUN,11,_loc3_);
         dofus.HerosWindow.centrer(_loc4_);
         _loc1_ = _loc1_ + 1;
      }
   }
   static function centrer(tf)
   {
      var _loc2_ = new TextFormat();
      _loc2_.align = "center";
      tf.setTextFormat(_loc2_);
      return tf;
   }
   static function petitBouton(mc, depth, x, y, w, label, action)
   {
      dofus.HerosWindow.button(mc,"p" + depth,depth,x,y,w,17,label,function()
      {
         if(action == "coffre")
         {
            dofus.HerosWindow.coffre();
         }
         else
         {
            dofus.HerosWindow.call(action,undefined);
         }
      });
   }
   static function playerName()
   {
      var _p = _global.API.datacenter.Player;
      return _p.HW_NOM != undefined ? _p.HW_NOM : _p.Name;
   }
   static function call(action, cible)
   {
      var _loc3_ = dofus.HerosWindow.host() + "/heros/action?perso=" + escape(dofus.HerosWindow.playerName()) + "&a=" + action;
      if(cible != undefined)
      {
         _loc3_ += "&cible=" + escape(cible);
      }
      if(action == "coffre")
      {
         // la fenetre de stockage qui va s'ouvrir s'appellera "Coffre des heros"
         _global.HW_COFFRE = getTimer();
      }
      var _loc2_ = new LoadVars();
      _loc2_.onData = function(src)
      {
         var _loc2_ = dofus.HerosWindow.parse(src);
         dofus.HerosWindow.setMsg(_loc2_ == undefined ? "Serveur injoignable (port 8082)." : _loc2_.msg);
         if(dofus.HerosWindow._mc == undefined && action == "coffre" && (_loc2_ == undefined || _loc2_.msg.indexOf("ouvert sur") < 0))
         {
            // fenetre Mes heros fermee (bouton de l'inventaire) : le message va dans le chat
            _global.API.kernel.showMessage(undefined,_loc2_ == undefined ? "Serveur injoignable (port 8082)." : _loc2_.msg,"INFO_CHAT");
         }
         // l'action change l'etat : on force un rafraichissement complet tout de suite
         dofus.HerosWindow._last = undefined;
         dofus.HerosWindow._busy = false;
         dofus.HerosWindow.refresh();
      };
      dofus.HerosWindow.envoyer(_loc2_,_loc3_ + "&r=" + getTimer());
   }
   // coffre des heros : s'ouvre a gauche de l'inventaire, qui reste ouvert ; un second appel le ferme
   static function coffre()
   {
      var _loc1_ = _global.API;
      var _loc2_ = _loc1_.ui.getUIComponent("Storage");
      if(_loc2_ != undefined)
      {
         if(_loc2_.heros == true)
         {
            _loc2_.callClose();
         }
         return undefined;
      }
      if(_loc1_.datacenter.Game.isFight)
      {
         _loc1_.kernel.showMessage(undefined,"Coffre des héros : impossible en combat.","INFO_CHAT");
         return undefined;
      }
      dofus.HerosWindow.close();
      dofus.HerosWindow.call("coffre",undefined);
   }
   // requete au serveur (port 8082) sans toucher a la fenetre : cb(reponse JSON ou undefined)
   static function requete(action, cible, cb)
   {
      var _loc2_ = dofus.HerosWindow.host() + (action == undefined ? "/heros?" : "/heros/action?a=" + action + "&") + "perso=" + escape(dofus.HerosWindow.playerName());
      if(cible != undefined)
      {
         _loc2_ += "&cible=" + escape(cible);
      }
      var _loc3_ = new LoadVars();
      _loc3_.onData = function(src)
      {
         cb(dofus.HerosWindow.parse(src));
      };
      dofus.HerosWindow.envoyer(_loc3_,_loc2_ + "&r=" + getTimer());
   }
   static function setMsg(s)
   {
      if(dofus.HerosWindow._mc != undefined)
      {
         dofus.HerosWindow._msg.text = s == undefined ? "" : s;
         dofus.HerosWindow._msgT = getTimer();
      }
   }
   static function refresh()
   {
      if(dofus.HerosWindow._mc == undefined)
      {
         return undefined;
      }
      // fenetre detruite ailleurs (changement d'ecran) ou deconnexion : on arrete le minuteur
      if(dofus.HerosWindow._mc._name == undefined || dofus.HerosWindow.playerName() == undefined)
      {
         dofus.HerosWindow.close();
         return undefined;
      }
      dofus.HerosWindow.borner();
      if(dofus.HerosWindow._msg.text != "" && getTimer() - dofus.HerosWindow._msgT > 6000)
      {
         dofus.HerosWindow._msg.text = "";
      }
      if(dofus.HerosWindow._busy && getTimer() - dofus.HerosWindow._busyT < 8000)
      {
         return undefined;
      }
      dofus.HerosWindow._busy = true;
      dofus.HerosWindow._busyT = getTimer();
      var _loc2_ = new LoadVars();
      _loc2_.onData = function(src)
      {
         dofus.HerosWindow._busy = false;
         if(dofus.HerosWindow._mc == undefined)
         {
            return undefined;
         }
         if(src != undefined && src == dofus.HerosWindow._last)
         {
            return undefined;
         }
         var _loc2_ = dofus.HerosWindow.parse(src);
         if(_loc2_ == undefined)
         {
            dofus.HerosWindow.setMsg("Serveur injoignable (port 8082).");
            return undefined;
         }
         if(!_loc2_.ok)
         {
            dofus.HerosWindow.setMsg(_loc2_.msg);
            return undefined;
         }
         dofus.HerosWindow._last = src;
         var _tous = _loc2_.persos == undefined ? [] : _loc2_.persos;
         dofus.HerosWindow._persos = [];
         dofus.HerosWindow._horsLigne = [];
         var _k = 0;
         while(_k < _tous.length)
         {
            (!_tous[_k].horsLigne ? dofus.HerosWindow._persos : dofus.HerosWindow._horsLigne).push(_tous[_k]);
            _k = _k + 1;
         }
         dofus.HerosWindow._equipes = _loc2_.equipes == undefined ? [] : _loc2_.equipes;
         dofus.HerosWindow.draw(dofus.HerosWindow._persos);
      };
      dofus.HerosWindow.envoyer(_loc2_,dofus.HerosWindow.host() + "/heros?perso=" + escape(dofus.HerosWindow.playerName()) + "&r=" + getTimer());
   }
   // nouvelles donnees du serveur : bandeau d'infos + onglet actif (seuls les onglets qui en dependent)
   static function draw(persos)
   {
      if(dofus.HerosWindow._mc == undefined)
      {
         return undefined;
      }
      var _loc8_ = 0;
      var _loc9_ = 0;
      var _loc10_ = 0;
      while(_loc10_ < persos.length)
      {
         _loc8_ += persos[_loc10_].pp;
         _loc9_ += persos[_loc10_].niveau;
         _loc10_ = _loc10_ + 1;
      }
      var _loc11_ = dofus.HerosWindow.equipeActive(persos);
      dofus.HerosWindow.text(dofus.HerosWindow._mc,"info",20,26,91,dofus.HerosWindow.W - 80,18,"Prospection total : " + _loc8_ + " | Niveau total : " + _loc9_ + " | " + (_loc11_ == undefined ? "Aucune équipe associé" : "Équipe : " + _loc11_),0xFFFFFF,11,false);
      if(dofus.HerosWindow._tab == 0)
      {
         dofus.HerosWindow.majCartes(persos.concat(dofus.HerosWindow._horsLigne));
      }
      else if(dofus.HerosWindow._tab == 1)
      {
         // options : on ne redessine que si elles changent (sinon la liste ouverte se fermerait)
         if(dofus.HerosWindow.signatureOptions(persos) != dofus.HerosWindow._sigOpt)
         {
            dofus.HerosWindow.dessinerOnglet();
         }
      }
      else if(dofus.HerosWindow._tab == 2)
      {
         // onglet Equipes : on ne redessine que si la liste change (sinon le nom tape serait efface)
         if(dofus.HerosWindow.signatureEquipes() != dofus.HerosWindow._sigEq)
         {
            dofus.HerosWindow.dessinerOnglet();
         }
      }
   }
   // nom de l'equipe enregistree qui correspond exactement au groupe en cours
   static function equipeActive(persos)
   {
      var _loc2_ = [];
      var _loc3_ = 0;
      while(_loc3_ < persos.length)
      {
         if(persos[_loc3_].groupe)
         {
            _loc2_.push(persos[_loc3_].nom);
         }
         _loc3_ = _loc3_ + 1;
      }
      if(_loc2_.length == 0)
      {
         return undefined;
      }
      var _loc4_ = _loc2_.sort().join(",");
      _loc3_ = 0;
      while(_loc3_ < dofus.HerosWindow._equipes.length)
      {
         if(dofus.HerosWindow._equipes[_loc3_].membres.split(", ").sort().join(",") == _loc4_)
         {
            return dofus.HerosWindow._equipes[_loc3_].nom;
         }
         _loc3_ = _loc3_ + 1;
      }
      return undefined;
   }
   static function viderContenu()
   {
      var _loc1_ = dofus.HerosWindow._mc;
      _loc1_.bSauver.removeMovieClip();
      dofus.HerosWindow.libererPersos();
      dofus.HerosWindow._content.removeMovieClip();
      dofus.HerosWindow._content = _loc1_.createEmptyMovieClip("content",30);
      dofus.HerosWindow._content._y = dofus.HerosWindow.YC;
      return dofus.HerosWindow._content;
   }
   static function dessinerOnglet()
   {
      dofus.HerosWindow.fermerListe();
      var _loc1_ = dofus.HerosWindow.viderContenu();
      var _loc2_ = dofus.HerosWindow._persos == undefined ? [] : dofus.HerosWindow._persos;
      switch(dofus.HerosWindow._tab)
      {
         case 0:
            dofus.HerosWindow.ongletHeros(_loc1_,_loc2_);
            break;
         case 1:
            dofus.HerosWindow.ongletOptions(_loc1_,_loc2_);
            break;
         case 2:
            _loc1_._x = 2;
            _loc1_._y += 2;
            dofus.HerosWindow.ongletEquipes(_loc1_,_loc2_);
            break;
         case 3:
            _loc1_._x = 2;
            _loc1_._y += 2;
            dofus.HerosWindow.ongletCreation(_loc1_);
      }
   }
   // portrait de classe (artwork "faces") charge dans un clip, mis a la taille voulue
   static function portrait(mc, name, depth, x, y, taille, classe, sexe, sansFond)
   {
      var _loc2_ = mc.createEmptyMovieClip(name,depth);
      _loc2_._x = x;
      _loc2_._y = y;
      if(!sansFond)
      {
         dofus.HerosWindow.rect(_loc2_,0,0,taille,taille,0xD9D1AE,100,0xB8AE88,6,1);
      }
      var _loc3_ = _loc2_.createEmptyMovieClip("img",1);
      var _loc4_ = new MovieClipLoader();
      var _loc5_ = {};
      _loc5_.onLoadInit = function(cible)
      {
         var _loc2_ = Math.max(cible._width,cible._height);
         if(_loc2_ > 0)
         {
            var _loc3_ = taille / _loc2_ * 100;
            cible._xscale = cible._yscale = _loc3_;
         }
         var _loc4_ = cible.getBounds(cible._parent);
         cible._x -= _loc4_.xMin - (taille - cible._width) / 2;
         cible._y -= _loc4_.yMin - (taille - cible._height) / 2;
      };
      _loc4_.addListener(_loc5_);
      _loc4_.loadClip(dofus.Constants.GUILDS_FACES_PATH + classe + sexe + ".swf",_loc3_);
      return _loc2_;
   }
   // image du client (ou de src/assets/new/heros) posee a la taille voulue, en % ; sans clic
   static function image(mc, name, depth, x, y, lien, taille)
   {
      var _loc2_ = mc.createEmptyMovieClip(name,depth);
      _loc2_._x = x;
      _loc2_._y = y;
      _loc2_.attachMovie(lien,"i",1);
      _loc2_._xscale = _loc2_._yscale = taille;
      return _loc2_;
   }
   // ----- personnage entier (couleurs et equipement) pose sur son socle -----
   static var _persosDessines = {}; // numero de carte -> donnees du sprite, a detruire avec la carte
   static function libererPerso(n)
   {
      var _loc2_ = dofus.HerosWindow._persosDessines[n];
      if(_loc2_ != undefined)
      {
         _loc2_.mc.removeMovieClip();
         _loc2_.destroy();
         delete dofus.HerosWindow._persosDessines[n];
      }
   }
   static function libererPersos()
   {
      var _loc1_ = [];
      for(var k in dofus.HerosWindow._persosDessines)
      {
         _loc1_.push(k);
      }
      var _loc2_ = 0;
      while(_loc2_ < _loc1_.length)
      {
         dofus.HerosWindow.libererPerso(_loc1_[_loc2_]);
         _loc2_ = _loc2_ + 1;
      }
   }
   // p.look = gfx|couleur1|couleur2|couleur3|equipement
   static function perso(mc, depth, x, y, p, n, taille)
   {
      dofus.HerosWindow.libererPerso(n);
      var _loc2_ = mc.createEmptyMovieClip("perso",depth);
      _loc2_._x = x;
      _loc2_._y = y;
      var _loc3_ = p.look == undefined ? [String(p.classe) + String(p.sexe)] : p.look.split("|");
      var _loc4_ = new ank.battlefield.datacenter.Sprite("heros" + n,ank.battlefield.mc.Sprite,dofus.Constants.CLIPS_PERSOS_PATH + _loc3_[0] + ".swf",undefined,2);
      var _loc5_ = 1;
      while(_loc5_ <= 3)
      {
         _loc4_["color" + _loc5_] = _loc3_[_loc5_] == undefined ? -1 : Number(_loc3_[_loc5_]);
         _loc5_ = _loc5_ + 1;
      }
      if(_loc3_[4] != undefined && _loc3_[4] != "")
      {
         _global.API.kernel.CharactersManager.setSpriteAccessories(_loc4_,_loc3_[4]);
      }
      var _loc6_ = _loc2_.attachClassMovie(ank.battlefield.mc.Sprite,"sprite",1,[undefined,undefined,_loc4_]);
      _loc4_.mc = _loc6_;
      var _loc7_ = {};
      _loc7_.onLoadInit = function()
      {
         _loc6_.forcedXScale = _loc6_._yscale = taille;
         _loc6_.setAnim("Static",true,true);
      };
      _loc6_.addEventListener("onLoadInit",_loc7_);
      dofus.HerosWindow._persosDessines[n] = _loc4_;
      return _loc2_;
   }
   // barre de defilement : pos / total / visible dans la meme unite ; cb(nouvelle position)
   static function ascenseur(mc, depth, x, y, h, total, visible, pos, cb)
   {
      var _loc2_ = mc.createEmptyMovieClip("asc",depth);
      _loc2_._x = x;
      _loc2_._y = y;
      dofus.HerosWindow.rect(_loc2_,0,0,12,h,0xBDB795,100);
      var _loc3_ = 0;
      while(_loc3_ < 2)
      {
         var _loc4_ = _loc2_.createEmptyMovieClip("f" + _loc3_,1 + _loc3_);
         _loc4_._y = _loc3_ == 0 ? 0 : h - 12;
         dofus.HerosWindow.rect(_loc4_,0,0,12,12,0xBDB795,100);
         _loc4_.beginFill(dofus.HerosWindow.C_BRUN,100);
         if(_loc3_ == 0)
         {
            _loc4_.moveTo(6,3);
            _loc4_.lineTo(10,8);
            _loc4_.lineTo(2,8);
         }
         else
         {
            _loc4_.moveTo(6,9);
            _loc4_.lineTo(10,4);
            _loc4_.lineTo(2,4);
         }
         _loc4_.endFill();
         _loc4_.sens = _loc3_ == 0 ? -1 : 1;
         _loc4_.onRelease = function()
         {
            dofus.HerosWindow.roulette(- this.sens * 3);
         };
         _loc3_ = _loc3_ + 1;
      }
      if(total <= visible)
      {
         return _loc2_;
      }
      var _loc5_ = h - 26;
      var _loc6_ = Math.max(24,_loc5_ * visible / total);
      var _loc7_ = _loc2_.createEmptyMovieClip("curseur",5);
      dofus.HerosWindow.rect(_loc7_,1,0,10,_loc6_,dofus.HerosWindow.C_BRUN,100,undefined,4);
      _loc7_._y = 13 + (_loc5_ - _loc6_) * pos / (total - visible);
      _loc7_.onPress = function()
      {
         this.startDrag(false,0,13,0,13 + _loc5_ - _loc6_);
         this.onMouseMove = function()
         {
            cb((this._y - 13) / (_loc5_ - _loc6_) * (total - visible));
         };
      };
      _loc7_.onRelease = _loc7_.onReleaseOutside = function()
      {
         this.stopDrag();
         delete this.onMouseMove;
      };
      _loc2_.placer = function(p)
      {
         this.curseur._y = 13 + (_loc5_ - _loc6_) * p / (total - visible);
      };
      return _loc2_;
   }
   // molette et fleches : liste de la popup si elle est ouverte, sinon cartes
   static function roulette(d)
   {
      if(dofus.HerosWindow._mc.popup != undefined)
      {
         if(dofus.HerosWindow._lignes != undefined)
         {
            dofus.HerosWindow._posR = Math.max(0,Math.min(dofus.HerosWindow._posR - (d > 0 ? 1 : -1),dofus.HerosWindow._lignes.length - dofus.HerosWindow.NB_LIGNES));
            dofus.HerosWindow.lignesRecherche();
         }
         return undefined;
      }
      if(dofus.HerosWindow._tab == 0)
      {
         dofus.HerosWindow.defiler(dofus.HerosWindow._defil - d * 20);
         dofus.HerosWindow._content.asc.placer(dofus.HerosWindow._defil);
      }
   }
   static var _hauteur = 0; // hauteur totale des cartes
   static function defiler(p)
   {
      dofus.HerosWindow._defil = Math.max(0,Math.min(p,dofus.HerosWindow._hauteur - dofus.HerosWindow.HC));
      // fenetre de vue : coupe aussi les textes (un masque ne les couperait pas)
      dofus.HerosWindow._content.cartes.scrollRect = new flash.geom.Rectangle(0,dofus.HerosWindow._defil,dofus.HerosWindow.W - 33,dofus.HerosWindow.HC);
   }
   // ----- onglet Mes heros : grandes cartes, 4 par ligne, 16 emplacements au moins -----
   static function nbCartes(persos)
   {
      return Math.max(16,Math.ceil(persos.length / 4) * 4);
   }
   static function ongletHeros(c, persos)
   {
      persos = persos.concat(dofus.HerosWindow._horsLigne);
      var _loc4_ = dofus.HerosWindow.nbCartes(persos);
      dofus.HerosWindow._hauteur = 14 + _loc4_ / 4 * 178;
      var _loc5_ = c.createEmptyMovieClip("cartes",1);
      _loc5_._x = 10;
      _loc5_.nb = _loc4_;
      var _loc7_ = 0;
      while(_loc7_ < _loc4_)
      {
         dofus.HerosWindow.poserCarte(_loc5_,_loc7_,persos[_loc7_]);
         _loc7_ = _loc7_ + 1;
      }
      dofus.HerosWindow.ascenseur(c,3,dofus.HerosWindow.W - 23,0,dofus.HerosWindow.HC,dofus.HerosWindow._hauteur,dofus.HerosWindow.HC,dofus.HerosWindow._defil,dofus.HerosWindow.defiler);
      dofus.HerosWindow.defiler(dofus.HerosWindow._defil);
   }
   static function poserCarte(mc, i, p)
   {
      dofus.HerosWindow.libererPerso(i);
      var _loc2_ = mc.createEmptyMovieClip("c" + i,i + 1);
      _loc2_._x = 22 + i % 4 * 159;
      _loc2_._y = 14 + Math.floor(i / 4) * 178;
      _loc2_.sig = dofus.HerosWindow.signatureCarte(p);
      dofus.HerosWindow.carte(_loc2_,p,i);
   }
   static function signatureCarte(p)
   {
      return p == undefined ? "" : [p.nom,p.niveau,p.classe,p.sexe,p.look,p.maitre,p.groupe,p.horsLigne,p.sansFenetre,p.combat,p.tour,p.passe].join("|");
   }
   // nouvelles donnees : seules les cartes changees sont refaites, sinon juste les barres PV / Pods
   static function majCartes(persos)
   {
      var _loc2_ = dofus.HerosWindow._content.cartes;
      if(_loc2_ == undefined || _loc2_.nb != dofus.HerosWindow.nbCartes(persos))
      {
         dofus.HerosWindow.dessinerOnglet();
         return undefined;
      }
      var _loc3_ = 0;
      while(_loc3_ < _loc2_.nb)
      {
         var _loc4_ = persos[_loc3_];
         if(_loc2_["c" + _loc3_].sig != dofus.HerosWindow.signatureCarte(_loc4_))
         {
            dofus.HerosWindow.poserCarte(_loc2_,_loc3_,_loc4_);
         }
         else if(_loc4_ != undefined && !_loc4_.horsLigne)
         {
            dofus.HerosWindow.barres(_loc2_["c" + _loc3_],_loc4_);
         }
         _loc3_ = _loc3_ + 1;
      }
   }
   static function barres(mc, p)
   {
      dofus.HerosWindow.bar(mc,6,2,93,"PV",p.pv,p.pvMax,0xCC0000);
      dofus.HerosWindow.bar(mc,7,2,104,"Pods",p.pods,p.podsMax,0xFF6600);
   }
   // une carte 147 x 164 : bandeau du nom en bas ; p undefined = emplacement vide
   static function carte(mc, p, i)
   {
      var _loc3_ = p.maitre == true ? dofus.HerosWindow.C_OR : dofus.HerosWindow.C_BRUN;
      dofus.HerosWindow.rect(mc,0,0,147,164,dofus.HerosWindow.C_FOND,100,_loc3_,0,2);
      dofus.HerosWindow.rect(mc,1,140,145,23,dofus.HerosWindow.C_BRUN,100);
      if(p == undefined)
      {
         dofus.HerosWindow.image(mc,"socle",1,9.4,18.3,"heros/socle",95);
         return undefined;
      }
      dofus.HerosWindow.centrer(dofus.HerosWindow.text(mc,"n",2,2,143,143,18,(!p.maitre ? "" : "★ ") + p.nom,0xFFFFFF,11,true));
      dofus.HerosWindow.image(mc,"socle",1,34.2,19.2,"heros/socle",58);
      var _loc4_ = dofus.HerosWindow.perso(mc,3,73,59,p,i,125);
      var _loc5_ = dofus.HerosWindow.CLASSES[p.classe];
      dofus.HerosWindow.centrer(dofus.HerosWindow.text(mc,"c",4,0,76,147,17,(_loc5_ == undefined ? "?" : _loc5_) + " - Niveau " + p.niveau,dofus.HerosWindow.C_BRUN,10,true));
      if(p.horsLigne)
      {
         // heros deconnecte : carte palie + bouton Connecter (connexion sans fenetre)
         _loc4_._alpha = 45;
         dofus.HerosWindow.centrer(dofus.HerosWindow.text(mc,"s",8,0,94,147,17,"Déconnecté",0x8A8068,10,false));
         dofus.HerosWindow.persoButton(mc,9,14,117,119,"connecter",p.nom,"Connecter");
         return undefined;
      }
      // retirer ce heros du groupe (croix en haut a droite)
      if(p.groupe && !p.maitre && !p.combat)
      {
         mc.nom = p.nom;
         dofus.HerosWindow.button(mc,"bq",5,128,4,15,15,"x",function()
         {
            dofus.HerosWindow.call("quitter",this._parent.nom);
         });
      }
      if(p.sansFenetre && !p.combat)
      {
         dofus.HerosWindow.button(mc,"bd",13,4,4,36,15,"Déco",function()
         {
            dofus.HerosWindow.call("deconnecter",p.nom);
         });
      }
      else
      {
         var _loc6_ = !p.combat ? (!p.groupe ? "Hors groupe" : "") : (!p.tour ? "En combat" : "Son tour !");
         dofus.HerosWindow.text(mc,"s",8,1,1,72,16,_loc6_,!p.tour ? 0x8A8068 : 0x008800,9,p.tour == true);
      }
      dofus.HerosWindow.barres(mc,p);
      if(p.combat)
      {
         dofus.HerosWindow.persoButton(mc,9,3,119,69,"passe",p.nom,!p.passe ? "Auto : non" : "Auto : oui");
         dofus.HerosWindow.persoButton(mc,10,75,119,69,"finTour",p.nom,"Fin tour");
      }
      else
      {
         // jouer ce perso et ouvrir son sac, sa monture, ses sorts ou ses caracteristiques
         dofus.HerosWindow.iconeCarte(mc,9,24,"UI_BannerInventoryIcon","Sac","_btnInventory",p.nom);
         dofus.HerosWindow.iconeCarte(mc,10,57,"UI_BannerMountIcon","Monture","_btnMount",p.nom);
         dofus.HerosWindow.iconeCarte(mc,11,90,"UI_BannerSpellIcon","Sorts","_btnSpells",p.nom);
         dofus.HerosWindow.iconeCarte(mc,12,123,"UI_BannerStatsIcon","Caractéristiques","_btnStatsJob",p.nom);
      }
   }
   // petite icone cliquable d'une carte, centree en x ; son nom s'affiche en bas de la fenetre au survol
   static function iconeCarte(mc, depth, x, lien, label, bouton, nom)
   {
      var _loc2_ = mc.createEmptyMovieClip("b" + depth,depth);
      _loc2_._x = x;
      _loc2_._y = 126;
      dofus.HerosWindow.rect(_loc2_,-14,-11,28,23,0xFFFFFF,0);
      if(dofus.HerosWindow.image(_loc2_,"ic",1,0,0,lien,72).i == undefined)
      {
         // symbole absent : le nom a la place de l'icone
         dofus.HerosWindow.centrer(dofus.HerosWindow.text(_loc2_,"t",2,-16,-8,32,16,label.substr(0,5),dofus.HerosWindow.C_BRUN,8,true));
      }
      _loc2_.onRelease = function()
      {
         dofus.HerosWindow.jouer(nom,bouton);
      };
      _loc2_.onRollOver = function()
      {
         this.ic._xscale = this.ic._yscale = 88;
         dofus.HerosWindow.setMsg(label + " de " + nom);
      };
      _loc2_.onRollOut = _loc2_.onReleaseOutside = function()
      {
         this.ic._xscale = this.ic._yscale = 72;
         dofus.HerosWindow.setMsg("");
      };
   }
   // ce qui change l'onglet Mes options
   static var _sigOpt;
   static function signatureOptions(persos)
   {
      var _loc2_ = "";
      var _loc3_ = 0;
      while(_loc3_ < persos.length)
      {
         var _loc4_ = persos[_loc3_];
         _loc2_ += [_loc4_.nom,_loc4_.drops,_loc4_.kamas,_loc4_.passe,_loc4_.noxp,_loc4_.paBoss,_loc4_.paArchi,_loc4_.paTout,_loc4_.pret,_loc4_.soins].join("|") + ";";
         _loc3_ = _loc3_ + 1;
      }
      return _loc2_;
   }
   // ----- onglet Mes options : une liste deroulante par option, bouton Sauvegarder -----
   static var _optNom; // cle -> perso choisi dans la liste
   static var _optVal; // "cle~perso" -> case changee, pas encore sauvegardee
   static function persoNomme(nom)
   {
      var _loc2_ = 0;
      while(_loc2_ < dofus.HerosWindow._persos.length)
      {
         if(dofus.HerosWindow._persos[_loc2_].nom == nom)
         {
            return dofus.HerosWindow._persos[_loc2_];
         }
         _loc2_ = _loc2_ + 1;
      }
      return undefined;
   }
   static function optionCochee(cle, nom)
   {
      var _loc3_ = dofus.HerosWindow._optVal[cle + "~" + nom];
      return _loc3_ != undefined ? _loc3_ : dofus.HerosWindow.persoNomme(nom)[cle] == true;
   }
   static function ongletOptions(c, persos)
   {
      dofus.HerosWindow._sigOpt = dofus.HerosWindow.signatureOptions(persos);
      var y = 8;
      dofus.HerosWindow.text(c,"g",1,18,y,300,18,"Général",dofus.HerosWindow.C_BRUN,11,true);
      if(persos.length == 0)
      {
         dofus.HerosWindow.text(c,"vide",2,18,40,500,20,"Aucun personnage trouvé.",dofus.HerosWindow.C_BRUN,11,false);
         return undefined;
      }
      if(dofus.HerosWindow._optNom == undefined)
      {
         dofus.HerosWindow._optNom = {};
      }
      if(dofus.HerosWindow._optVal == undefined)
      {
         dofus.HerosWindow._optVal = {};
      }
      var _loc3_ = [["drops","Rassembler les drops des héros sur ce personnage"],["kamas","Rassembler les kamas des héros sur ce personnage"],["passe","Passer les tours automatiquement sur ce personnage"],["noxp","Empêcher le gain d'expérience sur ce personnage"],["paBoss","Equiper automatiquement une pierre d'âme à un combat de boss"],["paArchi","Equiper automatiquement une pierre d'âme à un combat d'archimonstre"],["paTout","Equiper automatiquement une pierre d'âme à chaque combat"]];
      var ICONES = {paBoss:"ame_boss",paArchi:"ame_archi",paTout:"ame_auto"};
      var _loc4_ = 0;
      y = 28;
      while(_loc4_ < _loc3_.length)
      {
         var _loc5_ = _loc3_[_loc4_][0];
         if(dofus.HerosWindow.persoNomme(dofus.HerosWindow._optNom[_loc5_]) == undefined)
         {
            dofus.HerosWindow._optNom[_loc5_] = dofus.HerosWindow.persoNomme(dofus.HerosWindow.playerName()) == undefined ? persos[0].nom : dofus.HerosWindow.playerName();
         }
         dofus.HerosWindow.choixPerso(c,10 + _loc4_ * 2,21,y,_loc5_);
         dofus.HerosWindow.caseOption(c,11 + _loc4_ * 2,175,y + 2,_loc3_[_loc4_][1],_loc5_,dofus.HerosWindow._optNom[_loc5_]);
         if(ICONES[_loc5_] != undefined)
         {
            dofus.HerosWindow.image(c,"ame" + _loc4_,50 + _loc4_,646,y,"heros/" + ICONES[_loc5_],50);
         }
         y += 27;
         _loc4_ = _loc4_ + 1;
      }
      dofus.HerosWindow.caseOption(c,40,21,y + 1,"Faire prêt automatiquement sur ce personnage et les héros","pret",dofus.HerosWindow.playerName());
      dofus.HerosWindow.caseOption(c,41,21,y + 23,"Soigne automatiquement les héros en même temps que ce personnage","soins",dofus.HerosWindow.playerName());
      dofus.HerosWindow.button(dofus.HerosWindow._mc,"bSauver",31,dofus.HerosWindow.W - 134,dofus.HerosWindow.YC + dofus.HerosWindow.HC - 24,110,19,"Sauvegarder",function()
      {
         dofus.HerosWindow.sauverOptions();
      });
   }
   static function sauverOptions()
   {
      var _loc2_ = [];
      for(var k in dofus.HerosWindow._optVal)
      {
         _loc2_.push(k + "~" + (dofus.HerosWindow._optVal[k] ? "1" : "0"));
      }
      if(_loc2_.length == 0)
      {
         dofus.HerosWindow.setMsg("Aucun changement à sauvegarder.");
         return undefined;
      }
      dofus.HerosWindow._optVal = {};
      dofus.HerosWindow._sigOpt = undefined;
      dofus.HerosWindow.call("options",_loc2_.join(","));
   }
   // ligne "case a cocher + texte" de l'option cle pour ce perso
   static function caseOption(c, depth, x, y, label, cle, nom)
   {
      var _loc2_ = c.createEmptyMovieClip("o" + depth,depth);
      _loc2_._x = x;
      _loc2_._y = y;
      dofus.HerosWindow.rect(_loc2_,0,0,460,17,0xFFFFFF,0);
      dofus.HerosWindow.caseCochee(_loc2_,1,0,2,dofus.HerosWindow.optionCochee(cle,nom));
      dofus.HerosWindow.text(_loc2_,"l",2,23,0,450,18,label,dofus.HerosWindow.C_BRUN,11,false);
      _loc2_.onRelease = function()
      {
         dofus.HerosWindow._optVal[cle + "~" + nom] = !dofus.HerosWindow.optionCochee(cle,nom);
         dofus.HerosWindow.dessinerOnglet();
      };
   }
   static function caseCochee(mc, depth, x, y, coche)
   {
      var _loc2_ = mc.createEmptyMovieClip("case",depth);
      _loc2_._x = x;
      _loc2_._y = y;
      dofus.HerosWindow.rect(_loc2_,0,0,12,12,0xFFFFFF,100,0x2E2A22,0,1);
      if(coche)
      {
         _loc2_.lineStyle(3,0x1E1B16,100);
         _loc2_.moveTo(3,6);
         _loc2_.lineTo(5,9);
         _loc2_.lineTo(9,3);
      }
   }
   // liste deroulante blanche (texte centre + triangle)
   static function deroulant(c, name, depth, x, y, w, label, cb)
   {
      var _loc2_ = c.createEmptyMovieClip(name,depth);
      _loc2_._x = x;
      _loc2_._y = y;
      dofus.HerosWindow.rect(_loc2_,0,0,w,20,0xFFFFFF,100,0xB8AE88,4,1);
      dofus.HerosWindow.centrer(dofus.HerosWindow.text(_loc2_,"t",1,2,1,w - 22,18,label,dofus.HerosWindow.C_BRUN,11,false));
      _loc2_.lineStyle();
      _loc2_.beginFill(0x1E1B16,100);
      _loc2_.moveTo(w - 16,9);
      _loc2_.lineTo(w - 6,9);
      _loc2_.lineTo(w - 11,14);
      _loc2_.endFill();
      _loc2_.onRelease = cb;
      return _loc2_;
   }
   static function choixPerso(c, depth, x, y, cle)
   {
      dofus.HerosWindow.deroulant(c,"d" + cle,depth,x,y,142,dofus.HerosWindow._optNom[cle],function()
      {
         var _loc2_ = [];
         var _loc3_ = 0;
         while(_loc3_ < dofus.HerosWindow._persos.length)
         {
            _loc2_.push(dofus.HerosWindow._persos[_loc3_].nom);
            _loc3_ = _loc3_ + 1;
         }
         dofus.HerosWindow.ouvrirListe(dofus.HerosWindow._mc,x,dofus.HerosWindow.YC + y + 21,142,_loc2_,function(nom)
         {
            dofus.HerosWindow._optNom[cle] = nom;
            dofus.HerosWindow.dessinerOnglet();
         });
      });
   }
   static var _liste;
   static function fermerListe()
   {
      dofus.HerosWindow._liste.removeMovieClip();
      dofus.HerosWindow._liste = undefined;
   }
   // choix d'une liste deroulante ; un second clic sur la liste la referme
   static function ouvrirListe(mc, x, y, w, noms, cb)
   {
      if(dofus.HerosWindow._liste != undefined && dofus.HerosWindow._liste._name != undefined)
      {
         dofus.HerosWindow.fermerListe();
         return undefined;
      }
      var _loc2_ = mc.createEmptyMovieClip("liste",90);
      dofus.HerosWindow._liste = _loc2_;
      _loc2_._x = x;
      _loc2_._y = Math.max(4,Math.min(y,dofus.HerosWindow.H - 6 - noms.length * 18 - mc._y * (mc == dofus.HerosWindow._mc ? 0 : 1)));
      dofus.HerosWindow.rect(_loc2_,0,0,w,noms.length * 18 + 2,0xFFFFFF,100,0x9A9078,0,1);
      var _loc3_ = 0;
      while(_loc3_ < noms.length)
      {
         var _loc4_ = _loc2_.createEmptyMovieClip("l" + _loc3_,_loc3_ + 1);
         _loc4_._x = 1;
         _loc4_._y = 1 + _loc3_ * 18;
         _loc4_.w = w - 2;
         dofus.HerosWindow.rect(_loc4_,0,0,w - 2,18,0xFFFFFF,100);
         dofus.HerosWindow.centrer(dofus.HerosWindow.text(_loc4_,"t",1,0,0,w - 2,18,noms[_loc3_],dofus.HerosWindow.C_BRUN,11,false));
         _loc4_.nom = noms[_loc3_];
         _loc4_.onRollOver = function()
         {
            this.clear();
            dofus.HerosWindow.rect(this,0,0,this.w,18,0xFF9C1A,100);
         };
         _loc4_.onRollOut = _loc4_.onReleaseOutside = function()
         {
            this.clear();
            dofus.HerosWindow.rect(this,0,0,this.w,18,0xFFFFFF,100);
         };
         _loc4_.onRelease = function()
         {
            var _loc2_ = this.nom;
            dofus.HerosWindow.fermerListe();
            cb(_loc2_);
         };
         _loc3_ = _loc3_ + 1;
      }
   }
   // ----- popups (Recherche de heros, Authentification) -----
   static var _lignes; // lignes de la recherche : {compte} ou {p}
   static var _choix; // nom -> coche
   static var _posR = 0;
   static var NB_LIGNES = 11;
   static function fermerPopup()
   {
      dofus.HerosWindow.fermerListe();
      dofus.HerosWindow._mc.popup.removeMovieClip();
      dofus.HerosWindow._lignes = undefined;
   }
   static function ouvrirPopup(x, y, w, h, titre)
   {
      dofus.HerosWindow.fermerPopup();
      var _loc2_ = dofus.HerosWindow._mc.createEmptyMovieClip("popup",60);
      // voile : les clics ne vont plus a la fenetre derriere
      var _loc3_ = _loc2_.createEmptyMovieClip("voile",1);
      dofus.HerosWindow.rect(_loc3_,0,0,dofus.HerosWindow.W,dofus.HerosWindow.H,0x000000,12);
      _loc3_.onRelease = function()
      {
         dofus.HerosWindow.fermerListe();
      };
      _loc3_.useHandCursor = false;
      var _loc4_ = _loc2_.createEmptyMovieClip("p",2);
      _loc4_._x = x;
      _loc4_._y = y;
      dofus.HerosWindow.rect(_loc4_,0,0,w,h,dofus.HerosWindow.C_FOND,100,0xFFFFFF,10,4);
      dofus.HerosWindow.barreTitre(_loc4_,w);
      dofus.HerosWindow.text(_loc4_,"t",1,8,4,w - 40,20,titre,0xFFFFFF,12,true);
      dofus.HerosWindow.button(_loc4_,"bx",2,w - 24,6,15,15,"X",function()
      {
         dofus.HerosWindow.fermerPopup();
      });
      return _loc4_;
   }
   static function popupRecherche()
   {
      // tous les persos des comptes joues sur ce PC, ranges par compte (sauf le mien)
      var _loc2_ = (dofus.HerosWindow._persos == undefined ? [] : dofus.HerosWindow._persos).concat(dofus.HerosWindow._horsLigne);
      var _loc3_ = {};
      var _loc4_ = [];
      var _loc5_ = 0;
      var n = 0;
      dofus.HerosWindow._choix = {};
      while(_loc5_ < _loc2_.length)
      {
         var _loc6_ = _loc2_[_loc5_];
         if(_loc6_.nom != dofus.HerosWindow.playerName())
         {
            n = n + 1;
            if(_loc3_[_loc6_.compte] == undefined)
            {
               _loc3_[_loc6_.compte] = [];
               _loc4_.push(_loc6_.compte);
            }
            _loc3_[_loc6_.compte].push(_loc6_);
            if(!_loc6_.horsLigne)
            {
               dofus.HerosWindow._choix[_loc6_.nom] = true;
            }
         }
         _loc5_ = _loc5_ + 1;
      }
      var _loc7_ = dofus.HerosWindow.ouvrirPopup(262,3,360,395,"Recherche de héros");
      dofus.HerosWindow._lignes = [];
      dofus.HerosWindow._posR = 0;
      _loc5_ = 0;
      while(_loc5_ < _loc4_.length)
      {
         dofus.HerosWindow._lignes.push({compte:_loc4_[_loc5_]});
         var _loc8_ = 0;
         while(_loc8_ < _loc3_[_loc4_[_loc5_]].length)
         {
            dofus.HerosWindow._lignes.push({p:_loc3_[_loc4_[_loc5_]][_loc8_]});
            _loc8_ = _loc8_ + 1;
         }
         _loc5_ = _loc5_ + 1;
      }
      dofus.HerosWindow.image(_loc7_,"tri",3,29,47,"heros/alerte",50);
      dofus.HerosWindow.text(_loc7_,"nb",4,66,47,260,20,n + " Héros trouvés",dofus.HerosWindow.C_BRUN,12,true);
      var _loc10_ = _loc7_.createEmptyMovieClip("tete",5);
      dofus.HerosWindow.rect(_loc10_,3,98,354,22,0x93866D,100);
      dofus.HerosWindow.text(_loc7_,"h1",6,28,100,110,18,"Compte (nom)",0xFFFFFF,11,false);
      dofus.HerosWindow.centrer(dofus.HerosWindow.text(_loc7_,"h2",7,142,100,110,18,"Guilde",0xFFFFFF,11,false));
      dofus.HerosWindow.text(_loc7_,"h3",8,258,100,60,18,"Niveau",0xFFFFFF,11,false);
      dofus.HerosWindow.button(_loc7_,"bTout",9,74,370,134,19,"Déselectionner tout",function()
      {
         dofus.HerosWindow._choix = {};
         dofus.HerosWindow.lignesRecherche();
      });
      dofus.HerosWindow.lignesRecherche();
   }
   static function nbChoix()
   {
      var _loc1_ = 0;
      for(var k in dofus.HerosWindow._choix)
      {
         if(dofus.HerosWindow._choix[k])
         {
            _loc1_ = _loc1_ + 1;
         }
      }
      return _loc1_;
   }
   static function lignesRecherche()
   {
      var _loc2_ = dofus.HerosWindow._mc.popup.p;
      var _loc3_ = _loc2_.createEmptyMovieClip("table",20);
      _loc3_._x = 3;
      _loc3_._y = 120;
      var _loc4_ = dofus.HerosWindow._lignes;
      var _loc5_ = _loc4_.length > dofus.HerosWindow.NB_LIGNES;
      var _loc6_ = 0;
      while(_loc6_ < dofus.HerosWindow.NB_LIGNES)
      {
         var _loc7_ = _loc4_[_loc6_ + dofus.HerosWindow._posR];
         var _loc8_ = _loc3_.createEmptyMovieClip("l" + _loc6_,_loc6_ + 1);
         _loc8_._y = _loc6_ * 22;
         var _loc9_ = _loc7_.p;
         var _loc10_ = _loc9_ != undefined && dofus.HerosWindow._choix[_loc9_.nom] == true;
         dofus.HerosWindow.rect(_loc8_,0,0,354,22,_loc10_ ? 0xFF9C1A : (_loc6_ % 2 == 0 ? 0xB3AA88 : 0xC9C19C),100);
         if(_loc7_.compte != undefined)
         {
            dofus.HerosWindow.text(_loc8_,"n",1,27,2,200,18,_loc7_.compte,dofus.HerosWindow.C_BRUN,11,true);
         }
         else
         {
            _loc8_.lineStyle(1,0xA39A7A,100);
            _loc8_.moveTo(141,0);
            _loc8_.lineTo(141,22);
            _loc8_.moveTo(252,0);
            _loc8_.lineTo(252,22);
            _loc8_.moveTo(309,0);
            _loc8_.lineTo(309,22);
         }
         if(_loc9_ != undefined)
         {
            dofus.HerosWindow.icone(_loc8_,"ic",2,7,3,16,_loc9_.classe);
            dofus.HerosWindow.text(_loc8_,"n",1,27,2,114,18,_loc9_.nom,dofus.HerosWindow.C_BRUN,11,true);
            dofus.HerosWindow.centrer(dofus.HerosWindow.text(_loc8_,"g",3,142,2,110,18,_loc9_.guilde == undefined || _loc9_.guilde == "" ? "Aucune" : _loc9_.guilde,dofus.HerosWindow.C_BRUN,11,true));
            dofus.HerosWindow.text(_loc8_,"v",4,256,2,50,18,String(_loc9_.niveau),dofus.HerosWindow.C_BRUN,11,true);
            dofus.HerosWindow.caseCochee(_loc8_,5,315,5,_loc10_);
            _loc8_.pe = _loc9_;
            _loc8_.onRelease = function()
            {
               dofus.HerosWindow.cocher(this.pe);
            };
         }
         _loc6_ = _loc6_ + 1;
      }
      if(_loc5_)
      {
         dofus.HerosWindow.ascenseur(_loc3_,30,341,0,dofus.HerosWindow.NB_LIGNES * 22,_loc4_.length,dofus.HerosWindow.NB_LIGNES,dofus.HerosWindow._posR,function(p)
         {
            // pendant le glisser on ne redessine pas la barre : la position est appliquee au relachement
            dofus.HerosWindow._posR = Math.round(p);
         });
         var _loc11_ = _loc3_.asc.curseur;
         _loc11_.onRelease = _loc11_.onReleaseOutside = function()
         {
            this.stopDrag();
            delete this.onMouseMove;
            dofus.HerosWindow.lignesRecherche();
         };
      }
      dofus.HerosWindow.button(_loc2_,"bVal",10,228,370,112,19,"Valider (" + dofus.HerosWindow.nbChoix() + ")",function()
      {
         dofus.HerosWindow.validerRecherche();
      });
   }
   // un seul perso par compte, 15 heros + le perso principal au plus
   static function cocher(p)
   {
      var _loc2_ = dofus.HerosWindow._choix[p.nom] != true;
      if(_loc2_)
      {
         var _loc3_ = 0;
         while(_loc3_ < dofus.HerosWindow._lignes.length)
         {
            var _loc4_ = dofus.HerosWindow._lignes[_loc3_].p;
            if(_loc4_ != undefined && _loc4_.compte == p.compte)
            {
               dofus.HerosWindow._choix[_loc4_.nom] = false;
            }
            _loc3_ = _loc3_ + 1;
         }
         if(dofus.HerosWindow.nbChoix() >= 15)
         {
            _loc2_ = false;
            dofus.HerosWindow.setMsg("16 personnages maximum (toi compris).");
         }
      }
      dofus.HerosWindow._choix[p.nom] = _loc2_;
      dofus.HerosWindow.lignesRecherche();
   }
   static function validerRecherche()
   {
      var _loc1_ = [];
      var _loc2_ = 0;
      while(_loc2_ < dofus.HerosWindow._lignes.length)
      {
         var _loc3_ = dofus.HerosWindow._lignes[_loc2_].p;
         if(_loc3_ != undefined && dofus.HerosWindow._choix[_loc3_.nom] == true)
         {
            _loc1_.push(_loc3_.nom);
         }
         _loc2_ = _loc2_ + 1;
      }
      dofus.HerosWindow.allerOnglet(0);
      dofus.HerosWindow.setMsg("Connexion des héros...");
      dofus.HerosWindow.call("valider",_loc1_.join(","));
   }
   // Creer un heros : choix du compte, puis classe / sexe / nom
   static var _compte = "";
   static var NOUVEAU = "Nouveau compte";
   static function popupCompte()
   {
      var _loc1_ = dofus.HerosWindow.ouvrirPopup(170,90,360,170,"Authentification");
      dofus.HerosWindow._compte = "";
      var _loc2_ = dofus.HerosWindow.centrer(dofus.HerosWindow.text(_loc1_,"a",3,20,40,320,36,"Selectionnez le compte sur lequel vous souhaitez créer votre héros",dofus.HerosWindow.C_BRUN,11,false));
      _loc2_.wordWrap = true;
      _loc2_.multiline = true;
      dofus.HerosWindow.listeComptes(_loc1_,[]);
      dofus.HerosWindow.button(_loc1_,"bVal",6,125,132,110,19,"Valider",function()
      {
         dofus.HerosWindow.allerOnglet(3);
      });
      // comptes vides dont le launcher connait le mot de passe
      var _loc3_ = new LoadVars();
      _loc3_.onData = function(src)
      {
         var _loc2_ = dofus.HerosWindow.parse(src);
         if(_loc1_._name != undefined && _loc2_.ok)
         {
            dofus.HerosWindow.listeComptes(_loc1_,_loc2_.comptes);
         }
      };
      _loc3_.load(dofus.HerosWindow.LAUNCHER + "/comptesLibres?r=" + getTimer());
   }
   static function listeComptes(mc, comptes)
   {
      dofus.HerosWindow.deroulant(mc,"dc",5,90,92,180,dofus.HerosWindow._compte == "" ? dofus.HerosWindow.NOUVEAU : dofus.HerosWindow._compte,function()
      {
         dofus.HerosWindow.ouvrirListe(mc,90,113,180,[dofus.HerosWindow.NOUVEAU].concat(comptes.slice(0,14)),function(nom)
         {
            dofus.HerosWindow._compte = nom == dofus.HerosWindow.NOUVEAU ? "" : nom;
            dofus.HerosWindow.listeComptes(mc,comptes);
         });
      });
   }
   // ----- onglet Equipes : liste a gauche, creation a droite -----
   static var _equipes = [];
   static var _sigEq;
   static var _icone = 1;
   static var _nomEq;
   static function signatureEquipes()
   {
      var _loc1_ = dofus.HerosWindow._equipes == undefined ? [] : dofus.HerosWindow._equipes;
      var _loc2_ = "";
      var _loc3_ = 0;
      while(_loc3_ < _loc1_.length)
      {
         _loc2_ += _loc1_[_loc3_].nom + "/" + _loc1_[_loc3_].icone + "/" + _loc1_[_loc3_].membres + ";";
         _loc3_ = _loc3_ + 1;
      }
      return _loc2_;
   }
   static function icone(mc, name, depth, x, y, taille, n)
   {
      var _loc2_ = mc.createEmptyMovieClip(name,depth);
      _loc2_._x = x;
      _loc2_._y = y;
      var _loc3_ = _loc2_.createEmptyMovieClip("img",1);
      var _loc4_ = new MovieClipLoader();
      var _loc5_ = {};
      _loc5_.onLoadInit = function(cible)
      {
         var _loc2_ = Math.max(cible._width,cible._height);
         if(_loc2_ > 0)
         {
            cible._xscale = cible._yscale = taille / _loc2_ * 100;
         }
         var _loc3_ = cible.getBounds(cible._parent);
         cible._x -= _loc3_.xMin - (taille - cible._width) / 2;
         cible._y -= _loc3_.yMin - (taille - cible._height) / 2;
      };
      _loc4_.addListener(_loc5_);
      _loc4_.loadClip(dofus.Constants.BREEDS_SYMBOL_PATH + (n < 1 || n > 12 ? 1 : n) + ".swf",_loc3_);
      return _loc2_;
   }
   static function ongletEquipes(c, persos)
   {
      var W = dofus.HerosWindow.W - 4;
      var _loc1_ = dofus.HerosWindow._equipes == undefined ? [] : dofus.HerosWindow._equipes;
      dofus.HerosWindow._sigEq = dofus.HerosWindow.signatureEquipes();
      // --- liste ---
      dofus.HerosWindow.rect(c,8,0,300,270,0xBDB48F,100,undefined,10);
      dofus.HerosWindow.rect(c,8,20,300,18,dofus.HerosWindow.C_BRUN,100);
      dofus.HerosWindow.text(c,"lt",1,14,1,200,18,"Liste des équipes",dofus.HerosWindow.C_BRUN,13,true);
      dofus.HerosWindow.text(c,"lh1",2,46,20,150,18,"Nom d'équipe",0xFFFFFF,11,true);
      dofus.HerosWindow.text(c,"lh2",3,196,20,50,18,"Taille",0xFFFFFF,11,true);
      if(_loc1_.length == 0)
      {
         var _loc9_ = dofus.HerosWindow.text(c,"lv",4,16,48,284,60,"Aucune équipe. Groupe tes héros, choisis un nom et une icône à droite puis clique sur « Créer ».",0x6B5D4B,11,false);
         _loc9_.wordWrap = true;
      }
      var _loc2_ = 0;
      while(_loc2_ < _loc1_.length && _loc2_ < 12)
      {
         var _loc3_ = _loc1_[_loc2_];
         var _loc4_ = c.createEmptyMovieClip("eq" + _loc2_,10 + _loc2_);
         _loc4_._x = 12;
         _loc4_._y = 40 + _loc2_ * 19;
         dofus.HerosWindow.rect(_loc4_,0,0,292,18,_loc2_ % 2 != 0 ? 0xDCD5B5 : 0xEFEAD2,100);
         dofus.HerosWindow.icone(_loc4_,"ic",1,2,1,16,_loc3_.icone);
         dofus.HerosWindow.text(_loc4_,"n",2,22,0,160,18,_loc3_.nom,dofus.HerosWindow.C_BRUN,11,true);
         dofus.HerosWindow.text(_loc4_,"t",3,186,0,40,18,String(_loc3_.taille),dofus.HerosWindow.C_BRUN,11,false);
         _loc4_.nom = _loc3_.nom;
         dofus.HerosWindow.button(_loc4_,"bg",4,214,1,56,16,"Grouper",function()
         {
            dofus.HerosWindow.call("equipe",this._parent.nom);
         });
         dofus.HerosWindow.button(_loc4_,"bs",5,274,1,16,16,"x",function()
         {
            dofus.HerosWindow.call("equipeSuppr",this._parent.nom);
         });
         _loc2_ = _loc2_ + 1;
      }
      // --- creation ---
      var X = 316;
      dofus.HerosWindow.rect(c,X,0,W - X - 8,270,0xBDB48F,100,undefined,10);
      
      dofus.HerosWindow.text(c,"ct",30,X + 6,1,250,18,"Création d'une équipe",dofus.HerosWindow.C_BRUN,13,true);
      dofus.HerosWindow.text(c,"cn",31,X + 8,26,60,18,"Nom :",dofus.HerosWindow.C_BRUN,11,true);
      c.createTextField("saisie",32,X + 56,25,W - X - 76,18);
      var _loc5_ = c.saisie;
      _loc5_.type = "input";
      _loc5_.selectable = true;
      _loc5_.border = true;
      _loc5_.borderColor = dofus.HerosWindow.C_BRUN;
      _loc5_.background = true;
      _loc5_.backgroundColor = 0xFFFFFF;
      _loc5_.maxChars = 20;
      var _loc6_ = new TextFormat();
      _loc6_.font = "Verdana";
      _loc6_.size = 11;
      _loc6_.color = 0x000000;
      _loc5_.setNewTextFormat(_loc6_);
      _loc5_.text = dofus.HerosWindow._nomEq == undefined ? "" : dofus.HerosWindow._nomEq;
      _loc5_.onChanged = function(tf)
      {
         dofus.HerosWindow._nomEq = tf.text;
      };
      dofus.HerosWindow.text(c,"ci",33,X + 8,50,100,18,"Icônes :",dofus.HerosWindow.C_BRUN,11,true);
      var _loc7_ = 1;
      while(_loc7_ <= 12)
      {
         var _loc8_ = c.createEmptyMovieClip("ico" + _loc7_,40 + _loc7_);
         _loc8_._x = X + 10 + (_loc7_ - 1) % 6 * 50;
         _loc8_._y = 70 + Math.floor((_loc7_ - 1) / 6) * 48;
         var _loc10_ = _loc7_ == dofus.HerosWindow._icone;
         dofus.HerosWindow.rect(_loc8_,0,0,44,44,!_loc10_ ? 0xD5CFAA : 0xFFF2C8,100,!_loc10_ ? 0x9A9078 : dofus.HerosWindow.C_OR);
         dofus.HerosWindow.icone(_loc8_,"ic",1,4,4,36,_loc7_);
         _loc8_.n = _loc7_;
         _loc8_.onRelease = function()
         {
            dofus.HerosWindow._icone = this.n;
            dofus.HerosWindow.dessinerOnglet();
         };
         _loc7_ = _loc7_ + 1;
      }
      dofus.HerosWindow.button(c,"bcree",60,X + 10,174,140,24,"Créer",function()
      {
         var _loc1_ = dofus.HerosWindow._nomEq == undefined ? "" : dofus.HerosWindow._nomEq;
         dofus.HerosWindow._nomEq = "";
         dofus.HerosWindow.call("equipeCreer",_loc1_ + "|" + dofus.HerosWindow._icone);
      });
      // equipe actuelle = membres du groupe en cours
      var _loc11_ = [];
      var _loc12_ = 0;
      while(_loc12_ < persos.length)
      {
         if(persos[_loc12_].groupe)
         {
            _loc11_.push(persos[_loc12_].nom);
         }
         _loc12_ = _loc12_ + 1;
      }
      dofus.HerosWindow.text(c,"ca",61,X + 10,204,W - X - 30,18,"Équipe actuelle (le groupe) :",dofus.HerosWindow.C_BRUN,11,true);
      var _loc13_ = dofus.HerosWindow.text(c,"cm",62,X + 10,220,W - X - 30,44,_loc11_.length == 0 ? "Pas de groupe : clique sur « Rechercher les héros »." : _loc11_.join(", "),0x6B5D4B,10,false);
      _loc13_.wordWrap = true;
   }
   // ----- onglet Creation : classe, sexe, nom -> launcher local (port 8084) cree compte + perso -----
   static var _cClasse = 9;
   static var _cSexe = 0;
   static var _cNom;
   static var LAUNCHER = "http://127.0.0.1:8084";
   static function ongletCreation(c)
   {
      var W = dofus.HerosWindow.W - 4;
      // classes
      dofus.HerosWindow.rect(c,8,0,232,270,0xBDB48F,100,undefined,10);
      dofus.HerosWindow.text(c,"tc",1,16,3,200,20,"Classe",dofus.HerosWindow.C_BRUN,13,true);
      var _loc2_ = 1;
      while(_loc2_ <= 12)
      {
         var _loc3_ = c.createEmptyMovieClip("cl" + _loc2_,10 + _loc2_);
         _loc3_._x = 18 + (_loc2_ - 1) % 4 * 54;
         _loc3_._y = 28 + Math.floor((_loc2_ - 1) / 4) * 64;
         var _loc4_ = _loc2_ == dofus.HerosWindow._cClasse;
         dofus.HerosWindow.rect(_loc3_,0,0,48,48,!_loc4_ ? 0xD5CFAA : 0xFFF2C8,100,!_loc4_ ? 0x9A9078 : dofus.HerosWindow.C_OR,6,!_loc4_ ? 1 : 2);
         dofus.HerosWindow.icone(_loc3_,"ic",1,4,4,40,_loc2_);
         var _loc5_ = dofus.HerosWindow.text(_loc3_,"n",2,-6,48,60,14,dofus.HerosWindow.CLASSES[_loc2_],dofus.HerosWindow.C_BRUN,9,_loc4_);
         var _loc6_ = new TextFormat();
         _loc6_.align = "center";
         _loc5_.setTextFormat(_loc6_);
         _loc3_.n = _loc2_;
         _loc3_.onRelease = function()
         {
            dofus.HerosWindow._cClasse = this.n;
            dofus.HerosWindow.dessinerOnglet();
         };
         _loc2_ = _loc2_ + 1;
      }
      // apercu + sexe
      var X = 248;
      dofus.HerosWindow.rect(c,X,0,170,270,0xBDB48F,100,undefined,10);
      var _loc7_ = dofus.HerosWindow.text(c,"tn",30,X,3,170,20,dofus.HerosWindow.CLASSES[dofus.HerosWindow._cClasse],dofus.HerosWindow.C_BRUN,13,true);
      var _loc8_ = new TextFormat();
      _loc8_.align = "center";
      _loc7_.setTextFormat(_loc8_);
      dofus.HerosWindow.portrait(c,"apercu",31,X + 25,30,120,dofus.HerosWindow._cClasse,dofus.HerosWindow._cSexe);
      dofus.HerosWindow.ongletDessin(c,"sx0",32,X + 15,166,68,22,"Mâle",dofus.HerosWindow._cSexe == 0,function()
      {
         dofus.HerosWindow._cSexe = 0;
         dofus.HerosWindow.dessinerOnglet();
      });
      dofus.HerosWindow.ongletDessin(c,"sx1",33,X + 87,166,68,22,"Femelle",dofus.HerosWindow._cSexe == 1,function()
      {
         dofus.HerosWindow._cSexe = 1;
         dofus.HerosWindow.dessinerOnglet();
      });
      var _loc9_ = dofus.HerosWindow.text(c,"tcoul",34,X + 8,200,154,60,"Couleurs par défaut : tu pourras les changer en jeu.",0x6B5D4B,10,false);
      _loc9_.wordWrap = true;
      // nom + creer
      var X2 = 426;
      dofus.HerosWindow.rect(c,X2,0,W - X2 - 8,270,0xBDB48F,100,undefined,10);
      dofus.HerosWindow.text(c,"tnom",40,X2 + 8,3,180,20,"Nom du héros",dofus.HerosWindow.C_BRUN,13,true);
      c.createTextField("saisieNom",41,X2 + 10,28,W - X2 - 28,20);
      var _loc10_ = c.saisieNom;
      _loc10_.type = "input";
      _loc10_.selectable = true;
      _loc10_.border = true;
      _loc10_.borderColor = dofus.HerosWindow.C_BRUN;
      _loc10_.background = true;
      _loc10_.backgroundColor = 0xFFFFFF;
      _loc10_.maxChars = 20;
      _loc10_.restrict = "A-Za-z";
      var _loc11_ = new TextFormat();
      _loc11_.font = "Verdana";
      _loc11_.size = 12;
      _loc11_.color = 0x000000;
      _loc10_.setNewTextFormat(_loc11_);
      _loc10_.text = dofus.HerosWindow._cNom == undefined ? "" : dofus.HerosWindow._cNom;
      _loc10_.onChanged = function(tf)
      {
         dofus.HerosWindow._cNom = tf.text;
      };
      var _loc12_ = dofus.HerosWindow.text(c,"aide",42,X2 + 10,52,W - X2 - 28,100,"Lettres seulement (3 à 20).\n\n" + (dofus.HerosWindow._compte == "" ? "Un nouveau compte est créé pour ce héros, une" : "Compte : " + dofus.HerosWindow._compte + ".\nUne fenêtre de jeu s'ouvre et le perso est créé tout seul, puis groupé avec toi.\n\nNécessite le launcher 1.50 sur ce PC."),0x6B5D4B,10,false);
      _loc12_.wordWrap = true;
      _loc12_.multiline = true;
      dofus.HerosWindow.button(c,"bcreer",43,X2 + 10,232,W - X2 - 28,26,"Créer",function()
      {
         dofus.HerosWindow.creerHeros();
      });
   }
   static function creerHeros()
   {
      var _loc1_ = dofus.HerosWindow._cNom == undefined ? "" : dofus.HerosWindow._cNom;
      if(_loc1_.length < 3)
      {
         dofus.HerosWindow.setMsg("Choisis un nom de 3 lettres minimum.");
         return undefined;
      }
      dofus.HerosWindow.setMsg("Création de " + _loc1_ + "...");
      var _loc2_ = new LoadVars();
      _loc2_.onData = function(src)
      {
         var _loc2_ = dofus.HerosWindow.parse(src);
         if(_loc2_ == undefined)
         {
            dofus.HerosWindow.setMsg("Launcher 1.50 injoignable : lance Launcher-150.bat sur ce PC.");
            return undefined;
         }
         dofus.HerosWindow.setMsg(_loc2_.msg);
         if(_loc2_.ok)
         {
            dofus.HerosWindow._cNom = "";
            if(dofus.HerosWindow._tab == 3)
            {
               dofus.HerosWindow.allerOnglet(0);
            }
         }
      };
      dofus.HerosWindow.lanceur(_loc2_,dofus.HerosWindow.LAUNCHER + "/creer?nom=" + escape(_loc1_) + "&classe=" + dofus.HerosWindow._cClasse + "&sexe=" + dofus.HerosWindow._cSexe + "&compte=" + escape(dofus.HerosWindow._compte) + "&principal=" + escape(dofus.HerosWindow.playerName()) + "&r=" + getTimer());
   }
   // bascule la fenetre sur ce perso (touche W ciblee), puis ouvre l'interface demandee de la banniere
   static function jouer(nom, bouton)
   {
      var _api = _global.API;
      // bRecharger : on vient de changer de perso joue. Une fenetre deja ouverte est rechargee
      // (le bouton du bandeau la refermait : l'inventaire disparaissait au lieu de montrer le nouveau heros)
      var _ouvrir = function(bRecharger)
      {
         var _uis = {_btnInventory:"Inventory",_btnSpells:"Spells",_btnStatsJob:"StatsJob",_btnMount:"Mount"};
         var _ui = _uis[bouton];
         var _ouverte = _ui != undefined && _api.ui.getUIComponent(_ui) != undefined;
         if(bouton == "_btnMount")
         {
            // monture du perso joue (envoyee par le serveur avec son inventaire), pas celle du sprite de la fenetre
            if(_api.datacenter.Player.mount == undefined)
            {
               if(_ouverte)
               {
                  _api.ui.unloadUIComponent("Mount");
               }
               dofus.HerosWindow.setMsg(nom + " n'a pas de monture.");
               return undefined;
            }
            _api.ui.loadUIAutoHideComponent("Mount","Mount",undefined,{bForceLoad:bRecharger == true});
         }
         else if(bRecharger == true && _ouverte)
         {
            _api.ui.loadUIAutoHideComponent(_ui,_ui,undefined,{bForceLoad:true});
         }
         else if(bouton != undefined)
         {
            _api.ui.getUIComponent("Banner").clickOnBannerButton(bouton);
         }
      };
      if(_api.datacenter.Player.Name == nom)
      {
         _ouvrir();
         return undefined;
      }
      dofus.HerosWindow.requete("suivant",nom,function(r)
      {
         dofus.HerosWindow.setMsg(r == undefined ? "Serveur injoignable (port 8082)." : r.msg);
         if(r != undefined && r.msg.indexOf("Tu joues") == 0)
         {
            // laisse arriver inventaire / sorts / stats avant d'ouvrir
            var _t = _global.setInterval(function()
            {
               _global.clearInterval(_t);
               _ouvrir(true);
            },400);
         }
      });
   }
   static function persoButton(mc, depth, x, y, w, action, nom, label)
   {
      dofus.HerosWindow.button(mc,"b" + depth,depth,x,y,w,18,label,function()
      {
         dofus.HerosWindow.call(action,nom);
      });
   }
   static function bar(mc, depth, x, y, label, v, max, color)
   {
      dofus.HerosWindow.text(mc,"l" + depth,depth * 10,x,y - 3,40,16,label,0x514A3C,10,false);
      var _loc2_ = mc.createEmptyMovieClip("bar" + depth,depth * 10 + 1);
      dofus.HerosWindow.rect(_loc2_,x + 36,y + 1,104,9,0x514A3C,100);
      var _loc3_ = max > 0 ? Math.min(1,v / max) : 0;
      if(_loc3_ > 0)
      {
         dofus.HerosWindow.rect(_loc2_,x + 36,y + 1,Math.max(1,104 * _loc3_),9,color,100);
      }
   }
   static function button(mc, name, depth, x, y, w, h, label, cb)
   {
      var _loc2_ = mc.createEmptyMovieClip(name,depth);
      _loc2_._x = x;
      _loc2_._y = y;
      var _loc5_ = label == "X" || label == "x" || w <= 24 ? 4 : h / 2;
      dofus.HerosWindow.degrade(_loc2_,0,0,w,h,0xFF8F3A,0xE4520A,_loc5_,0xB84006);
      // reflet clair en haut du bouton
      _loc2_.lineStyle();
      _loc2_.beginFill(0xFFFFFF,18);
      dofus.HerosWindow.contour(_loc2_,2,1,w - 4,h / 2 - 1,Math.max(0,_loc5_ - 2));
      _loc2_.endFill();
      var _loc3_ = dofus.HerosWindow.text(_loc2_,"t",1,0,Math.max(0,(h - 18) / 2),w,18,label,0xFFFFFF,h < 20 ? 10 : 11,true);
      var _loc4_ = new TextFormat();
      _loc4_.align = "center";
      _loc3_.setTextFormat(_loc4_);
      _loc2_.onRelease = cb;
      _loc2_.onRollOver = function()
      {
         var _loc2_ = new Color(this);
         _loc2_.setTransform({ra:100,rb:25,ga:100,gb:25,ba:100,bb:25,aa:100,ab:0});
      };
      _loc2_.onRollOut = _loc2_.onReleaseOutside = function()
      {
         var _loc2_ = new Color(this);
         _loc2_.setTransform({ra:100,rb:0,ga:100,gb:0,ba:100,bb:0,aa:100,ab:0});
      };
      return _loc2_;
   }
   // onglet facon Abrak (actif clair, inactif brun) reutilise ailleurs (coffre des heros)
   static function ongletDessin(mc, name, depth, x, y, w, h, label, actif, cb)
   {
      var _loc2_ = mc.createEmptyMovieClip(name,depth);
      _loc2_._x = x;
      _loc2_._y = y;
      if(actif)
      {
         dofus.HerosWindow.rect(_loc2_,0,0,w,h + 2,0xD5CFAA,100,undefined,5);
      }
      else
      {
         dofus.HerosWindow.degrade(_loc2_,0,1,w,h,0x6A604D,0x4A4335,5);
      }
      var _loc3_ = dofus.HerosWindow.text(_loc2_,"t",1,0,Math.max(0,(h - 17) / 2),w,18,label,!actif ? 0xFFFFFF : dofus.HerosWindow.C_BRUN,10,actif);
      var _loc4_ = new TextFormat();
      _loc4_.align = "center";
      _loc3_.setTextFormat(_loc4_);
      _loc2_.onRelease = cb;
      if(!actif)
      {
         _loc2_.onRollOver = function()
         {
            var _loc2_ = new Color(this);
            _loc2_.setTransform({ra:100,rb:25,ga:100,gb:25,ba:100,bb:25,aa:100,ab:0});
         };
         _loc2_.onRollOut = _loc2_.onReleaseOutside = function()
         {
            var _loc2_ = new Color(this);
            _loc2_.setTransform({ra:100,rb:0,ga:100,gb:0,ba:100,bb:0,aa:100,ab:0});
         };
      }
      return _loc2_;
   }
   static function text(mc, name, depth, x, y, w, h, s, color, size, bold)
   {
      mc.createTextField(name,depth,x,y,w,h);
      var _loc2_ = mc[name];
      _loc2_.selectable = false;
      var _loc3_ = new TextFormat();
      _loc3_.font = "Verdana";
      _loc3_.size = size;
      _loc3_.color = color;
      _loc3_.bold = bold;
      _loc2_.setNewTextFormat(_loc3_);
      _loc2_.text = s;
      return _loc2_;
   }
   static function rect(mc, x, y, w, h, fill, alpha, line, r, epaisseur)
   {
      if(line != undefined)
      {
         mc.lineStyle(epaisseur == undefined ? 2 : epaisseur,line,100);
      }
      else
      {
         mc.lineStyle();
      }
      mc.beginFill(fill,alpha);
      dofus.HerosWindow.contour(mc,x,y,w,h,r);
      mc.endFill();
   }
   // contour d'un rectangle, arrondi si r > 0
   static function contour(mc, x, y, w, h, r)
   {
      if(r == undefined || r <= 0)
      {
         mc.moveTo(x,y);
         mc.lineTo(x + w,y);
         mc.lineTo(x + w,y + h);
         mc.lineTo(x,y + h);
         mc.lineTo(x,y);
         return undefined;
      }
      r = Math.min(r,Math.min(w,h) / 2);
      mc.moveTo(x + r,y);
      mc.lineTo(x + w - r,y);
      mc.curveTo(x + w,y,x + w,y + r);
      mc.lineTo(x + w,y + h - r);
      mc.curveTo(x + w,y + h,x + w - r,y + h);
      mc.lineTo(x + r,y + h);
      mc.curveTo(x,y + h,x,y + h - r);
      mc.lineTo(x,y + r);
      mc.curveTo(x,y,x + r,y);
   }
   // degrade vertical (boutons, barres de titre)
   static function degrade(mc, x, y, w, h, c1, c2, r, line)
   {
      if(line != undefined)
      {
         mc.lineStyle(1,line,100);
      }
      else
      {
         mc.lineStyle();
      }
      mc.beginGradientFill("linear",[c1,c2],[100,100],[0,255],{matrixType:"box",x:x,y:y,w:w,h:h,r:Math.PI / 2});
      dofus.HerosWindow.contour(mc,x,y,w,h,r);
      mc.endFill();
   }
   static function ombre(mc)
   {
      var _loc2_ = _global.flash.filters.DropShadowFilter;
      if(_loc2_ != undefined)
      {
         mc.filters = [new _loc2_(4,60,0,0.45,10,10,1,2)];
      }
   }
   // Mini parseur JSON (objets, tableaux, chaines, nombres, booleens)
   static var _s;
   static var _p;
   static function parse(src)
   {
      if(src == undefined)
      {
         return undefined;
      }
      dofus.HerosWindow._s = src;
      dofus.HerosWindow._p = 0;
      return dofus.HerosWindow.val();
   }
   static function ws()
   {
      var _loc1_ = dofus.HerosWindow._s;
      while(dofus.HerosWindow._p < _loc1_.length && " \t\r\n".indexOf(_loc1_.charAt(dofus.HerosWindow._p)) >= 0)
      {
         dofus.HerosWindow._p++;
      }
   }
   static function val()
   {
      dofus.HerosWindow.ws();
      var _loc1_ = dofus.HerosWindow._s;
      var _loc2_ = _loc1_.charAt(dofus.HerosWindow._p);
      var _loc3_;
      var _loc4_;
      if(_loc2_ == "{")
      {
         _loc3_ = new Object();
         dofus.HerosWindow._p++;
         dofus.HerosWindow.ws();
         if(_loc1_.charAt(dofus.HerosWindow._p) == "}")
         {
            dofus.HerosWindow._p++;
            return _loc3_;
         }
         while(dofus.HerosWindow._p < _loc1_.length)
         {
            dofus.HerosWindow.ws();
            _loc4_ = dofus.HerosWindow.val();
            dofus.HerosWindow.ws();
            dofus.HerosWindow._p++;
            _loc3_[_loc4_] = dofus.HerosWindow.val();
            dofus.HerosWindow.ws();
            _loc2_ = _loc1_.charAt(dofus.HerosWindow._p++);
            if(_loc2_ != ",")
            {
               break;
            }
         }
         return _loc3_;
      }
      if(_loc2_ == "[")
      {
         _loc3_ = new Array();
         dofus.HerosWindow._p++;
         dofus.HerosWindow.ws();
         if(_loc1_.charAt(dofus.HerosWindow._p) == "]")
         {
            dofus.HerosWindow._p++;
            return _loc3_;
         }
         while(dofus.HerosWindow._p < _loc1_.length)
         {
            _loc3_.push(dofus.HerosWindow.val());
            dofus.HerosWindow.ws();
            _loc2_ = _loc1_.charAt(dofus.HerosWindow._p++);
            if(_loc2_ != ",")
            {
               break;
            }
         }
         return _loc3_;
      }
      if(_loc2_ == "\"")
      {
         // chaine lue par morceaux (indexOf + substring) : recoller caractere par caractere
         // etait quadratique et bloquait Flash sur un gros sac de heros (onglets du coffre des heros)
         _loc3_ = "";
         dofus.HerosWindow._p++;
         var _q;
         var _b;
         var _e;
         while(dofus.HerosWindow._p < _loc1_.length)
         {
            _q = _loc1_.indexOf("\"",dofus.HerosWindow._p);
            if(_q < 0)
            {
               _q = _loc1_.length;
            }
            _b = _loc1_.substring(dofus.HerosWindow._p,_q).indexOf("\\");
            if(_b >= 0)
            {
               _b += dofus.HerosWindow._p;
            }
            if(_b >= 0)
            {
               _loc3_ += _loc1_.substring(dofus.HerosWindow._p,_b);
               _e = _loc1_.charAt(_b + 1);
               dofus.HerosWindow._p = _b + 2;
               if(_e == "u")
               {
                  _e = String.fromCharCode(parseInt(_loc1_.substr(dofus.HerosWindow._p,4),16));
                  dofus.HerosWindow._p += 4;
               }
               else if(_e == "n")
               {
                  _e = "\n";
               }
               _loc3_ += _e;
            }
            else
            {
               _loc3_ += _loc1_.substring(dofus.HerosWindow._p,_q);
               dofus.HerosWindow._p = _q + 1;
               break;
            }
         }
         return _loc3_;
      }
      if(_loc1_.substr(dofus.HerosWindow._p,4) == "true")
      {
         dofus.HerosWindow._p += 4;
         return true;
      }
      if(_loc1_.substr(dofus.HerosWindow._p,5) == "false")
      {
         dofus.HerosWindow._p += 5;
         return false;
      }
      if(_loc1_.substr(dofus.HerosWindow._p,4) == "null")
      {
         dofus.HerosWindow._p += 4;
         return null;
      }
      _loc4_ = dofus.HerosWindow._p;
      while(dofus.HerosWindow._p < _loc1_.length && "-+.eE0123456789".indexOf(_loc1_.charAt(dofus.HerosWindow._p)) >= 0)
      {
         dofus.HerosWindow._p++;
      }
      return Number(_loc1_.substring(_loc4_,dofus.HerosWindow._p));
   }
}
