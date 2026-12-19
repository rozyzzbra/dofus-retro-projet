class dofus.graphics.gapi.ui.Storage extends dofus.graphics.gapi.core.DofusAdvancedComponent
{
   var _bMount;
   var _btnClose;
   var _itvItemViewer;
   var _ivInventoryViewer;
   var _ivInventoryViewer2;
   var _oData;
   var _pbPods;
   var _winInventory;
   var _winInventory2;
   var _winItemViewer;
   var addToQueue;
   static var CLASS_NAME = "Storage";
   var heros; // vrai : coffre des heros (mode heros StarLoco), colle a gauche de l'inventaire qui reste ouvert
   var _bhFond;
   var _pwPoids;
   var _oEcoute;
   var _sHeros; // heros dont l'inventaire est affiche (undefined = perso de cette fenetre)
   var _mcOnglets;
   function Storage()
   {
      super();
   }
   function set data(oData)
   {
      this._oData = oData;
   }
   function set isMount(bMount)
   {
      this._bMount = bMount;
   }
   function get currentOverItem()
   {
      if(this._ivInventoryViewer != undefined && this._ivInventoryViewer.currentOverItem != undefined)
      {
         return this._ivInventoryViewer.currentOverItem;
      }
      if(this._ivInventoryViewer2 != undefined && this._ivInventoryViewer2.currentOverItem != undefined)
      {
         return this._ivInventoryViewer2.currentOverItem;
      }
      return undefined;
   }
   function get itemViewer()
   {
      return this._itvItemViewer;
   }
   function init()
   {
      super.init(false,dofus.graphics.gapi.ui.Storage.CLASS_NAME);
   }
   function callClose()
   {
      if(this._bMount == true)
      {
         this.api.ui.loadUIComponent("Mount","Mount");
      }
      this.api.network.Exchange.leave();
      return true;
   }
   function createChildren()
   {
      if(this._bMount != true)
      {
         this._pbPods._visible = false;
      }
      if(this.heros)
      {
         // l'inventaire du jeu remplace le cote droit ; le fond ne doit pas bloquer ses clics
         this._bhFond._visible = false;
         this._winInventory._visible = false;
         this._ivInventoryViewer._visible = false;
         this._pwPoids._visible = false;
         this._ivInventoryViewer2._visible = false;
         this._ivInventoryViewer2["_bTout"] = true;
      }
      this.addToQueue({object:this,method:this.addListeners});
      this.addToQueue({object:this,method:this.initData});
      this.addToQueue({object:this,method:this.initTexts});
      if(this.heros)
      {
         this.addToQueue({object:this,method:this.placerHeros});
      }
      this.hideItemViewer(true);
   }
   function addListeners()
   {
      this._btnClose.addEventListener("click",this);
      this._ivInventoryViewer.addEventListener("selectedItem",this);
      this._ivInventoryViewer.addEventListener("dblClickItem",this);
      this._ivInventoryViewer.addEventListener("dropItem",this);
      this._ivInventoryViewer.addEventListener("dragKama",this);
      this._ivInventoryViewer2.addEventListener("selectedItem",this);
      this._ivInventoryViewer2.addEventListener("dblClickItem",this);
      this._ivInventoryViewer2.addEventListener("dropItem",this);
      this._ivInventoryViewer2.addEventListener("dragKama",this);
      if(this._oData != undefined)
      {
         this._oData.addEventListener("modelChanged",this);
      }
      else
      {
         ank.utils.Logger.err("[Storage] il n\'y a pas de data");
      }
   }
   function initTexts()
   {
      this._winInventory.title = this.api.datacenter.Player.data.name;
      if(this.heros)
      {
         this.majTitre();
      }
      else if(this._bMount != true)
      {
         this._winInventory2.title = this.api.lang.getText("STORAGE");
      }
      else
      {
         this._winInventory2.title = this.api.lang.getText("MY_MOUNT");
      }
   }
   function initData()
   {
      if(this._bMount == true)
      {
         this._ivInventoryViewer.showKamas = false;
         this._ivInventoryViewer2.showKamas = false;
      }
      this._ivInventoryViewer.dataProvider = this.api.datacenter.Player.Inventory;
      this._ivInventoryViewer.kamasProvider = this.api.datacenter.Player;
      this._ivInventoryViewer2.kamasProvider = this._oData;
      this._ivInventoryViewer.checkPlayerPods = true;
      this._ivInventoryViewer2.checkMountPods = this._bMount;
      this._ivInventoryViewer.canTransfer = true;
      this.modelChanged();
   }
   // ---------- Coffre des heros : fenetre a gauche de l'inventaire, 6 x 4 cases ----------
   function inventaire()
   {
      return this.api.ui.getUIComponent("Inventory");
   }
   function majTitre()
   {
      var _loc2_ = this._oData.inventory.length;
      this._winInventory2.title = "Coffre des Héros (" + (_loc2_ == undefined ? 0 : _loc2_) + ")";
   }
   function placerHeros()
   {
      var _loc2_ = this._winInventory2;
      _loc2_._x = 10;
      _loc2_._y = 18;
      _loc2_.setSize(222,192);
      this._btnClose._x = 211;
      this._btnClose._y = 26;
      var _loc3_ = this._ivInventoryViewer2;
      _loc3_._x = 18;
      _loc3_._y = 50;
      var _loc4_ = ["_btnFilterNonEquipement","_btnFilterEquipement","_btnFilterRessoureces","_btnFilterSoul","_btnFilterRunes","_btnFilterCards","_btnFilterCeremonials","_btnMoreChoice","_btnSearch","_cbTypes"];
      var _loc5_ = 0;
      while(_loc5_ < _loc4_.length)
      {
         _loc3_[_loc4_[_loc5_]]._x = -3000;
         _loc5_ = _loc5_ + 1;
      }
      // recherche en bas a gauche, toujours visible (sans prendre le clavier a l'ouverture)
      _loc4_ = ["_srSearch","_tiSearch"];
      _loc5_ = 0;
      while(_loc5_ < _loc4_.length)
      {
         var _loc7_ = _loc3_[_loc4_[_loc5_]];
         _loc7_._x = 0;
         _loc7_._y = 133;
         _loc7_.setSize(104,20);
         _loc7_._visible = true;
         _loc5_ = _loc5_ + 1;
      }
      _loc4_ = ["_bShowKamas","_mcKamaSymbol","_lblKama","_btnDragKama"];
      _loc5_ = 0;
      while(_loc5_ < _loc4_.length)
      {
         _loc3_[_loc4_[_loc5_]]._x += 34;
         _loc3_[_loc4_[_loc5_]]._y -= 149;
         _loc5_ = _loc5_ + 1;
      }
      var _loc6_ = _loc3_["_cgGrid"];
      _loc6_.visibleColumnCount = 6;
      _loc6_.visibleRowCount = 4;
      // la grille d'origine a 35 cases : on enleve celles en trop
      _loc5_ = 24;
      while(_loc5_ < 35)
      {
         _loc6_["_mcScrollContent"]["c" + _loc5_].removeMovieClip();
         _loc5_ = _loc5_ + 1;
      }
      _loc6_["_eaVisibleContainers"].splice(24,11);
      _loc6_._x = 0;
      _loc6_._y = 0;
      _loc6_.setSize(206,128);
      _loc6_.layoutContent();
      _loc3_._visible = true;
      _loc3_.modelChanged();
      this.majTitre();
      this.inventaire().coffreOuvert();
      this.chargerOngletsHeros();
   }
   function dansCoffre(oItem)
   {
      return this._oData.inventory.findFirstItem("ID",oItem.ID).index != -1;
   }
   // deplacement demande depuis l'inventaire : bAdd = vers le coffre
   function deplacer(oItem, bAdd, nQuantite)
   {
      nQuantite = Math.min(Number(nQuantite),oItem.Quantity);
      if(_global.isNaN(nQuantite) || nQuantite < 1)
      {
         return undefined;
      }
      if(bAdd && oItem.position != -1)
      {
         this.api.kernel.showMessage(undefined,"Retire d'abord cet objet de ton équipement (coffre fermé).","INFO_CHAT");
         return undefined;
      }
      if(this._sHeros != undefined)
      {
         this.transfertHeros(bAdd ? "deposer" : "retirer",oItem,nQuantite);
         return undefined;
      }
      if(!bAdd)
      {
         nQuantite = Math.min(nQuantite,this.api.datacenter.Player.getPossibleItemReceiveQuantity(oItem,false));
         if(nQuantite <= 0)
         {
            this.api.kernel.showMessage(this.api.lang.getText("INFORMATIONS"),this.api.lang.getText("SRV_MSG_6"),"ERROR_BOX",{name:undefined});
            return undefined;
         }
      }
      this.api.network.Exchange.movementItem(bAdd,oItem,nQuantite);
   }
   function kamasHeros(sAction, nQuantite)
   {
      nQuantite = Math.floor(Number(nQuantite));
      if(_global.isNaN(nQuantite) || nQuantite < 1)
      {
         return undefined;
      }
      var self = this;
      dofus.HerosWindow.requete(sAction,this._sHeros + "|0|" + nQuantite,function(o)
      {
         if(o == undefined)
         {
            self.api.kernel.showMessage(undefined,"Serveur injoignable (port 8082).","INFO_CHAT");
         }
         else if(o.msg != undefined && o.msg != "")
         {
            self.api.kernel.showMessage(undefined,o.msg,"INFO_CHAT");
         }
         if(self._name != undefined && self._sHeros != undefined)
         {
            self.chargerInvHeros();
         }
      });
   }
   function deposerKamas(nQuantite)
   {
      this.dragKama({target:this._ivInventoryViewer,quantity:nQuantite});
   }
   function destroy()
   {
      if(this.heros)
      {
         this._oData.inventory.removeEventListener("modelChanged",this._oEcoute);
         this.inventaire().coffreFerme();
      }
      this.gapi.hideTooltip();
   }
   // ---------- Onglets de persos (coffre des heros) ----------
   function chargerOngletsHeros()
   {
      var self = this;
      dofus.HerosWindow.requete(undefined,undefined,function(o)
      {
         if(o != undefined && o.ok && self._name != undefined)
         {
            self.dessinerOnglets(o.persos);
         }
      });
   }
   function dessinerOnglets(persos)
   {
      this._mcOnglets.removeMovieClip();
      var _loc3_ = this.createEmptyMovieClip("_mcOnglets",this.getNextHighestDepth());
      this._mcOnglets = _loc3_;
      // au-dessus de l'inventaire (x 242, largeur 490) : choix du sac affiche a droite
      _loc3_._x = 246;
      _loc3_._y = 0;
      var _loc5_ = [this.api.datacenter.Player.Name];
      var _loc6_ = 0;
      while(_loc6_ < persos.length)
      {
         // heros deconnectes exclus : le serveur ne peut pas lire leur sac (Perso introuvable)
         if(persos[_loc6_].nom != this.api.datacenter.Player.Name && persos[_loc6_].horsLigne != true)
         {
            _loc5_.push(persos[_loc6_].nom);
         }
         _loc6_ = _loc6_ + 1;
      }
      var _loc7_ = Math.min(80,Math.floor(482 / _loc5_.length) - 2);
      var _loc8_ = 0;
      while(_loc8_ < _loc5_.length)
      {
         var _loc9_ = _loc5_[_loc8_];
         var _loc10_ = _loc8_ == 0 ? this._sHeros == undefined : this._sHeros == _loc9_;
         var _loc11_ = dofus.HerosWindow.ongletDessin(_loc3_,"o" + _loc8_,_loc8_ + 1,_loc8_ * (_loc7_ + 2),0,_loc7_,18,_loc9_,_loc10_,function()
         {
            this._parent._parent.choisirHeros(this.nomHeros);
         });
         _loc11_.nomHeros = _loc8_ == 0 ? undefined : _loc9_;
         _loc8_ = _loc8_ + 1;
      }
   }
   function choisirHeros(nom)
   {
      this._sHeros = nom;
      if(nom == undefined)
      {
         this.inventaire().montrerHeros(undefined,undefined);
      }
      else
      {
         this.inventaire().montrerHeros(new ank.utils.ExtendedArray(),nom);
         this.chargerInvHeros();
      }
      this.chargerOngletsHeros();
   }
   function chargerInvHeros()
   {
      var self = this;
      var _loc3_ = this._sHeros;
      dofus.HerosWindow.requete("inv",_loc3_,function(o)
      {
         if(self._name == undefined || self._sHeros != _loc3_)
         {
            return undefined;
         }
         if(o == undefined)
         {
            self.api.kernel.showMessage(undefined,"Serveur injoignable (port 8082).","INFO_CHAT");
            return undefined;
         }
         var _loc2_ = new ank.utils.ExtendedArray();
         var _loc4_ = String(o.msg).split(";");
         var _oInfos;
         var _loc5_ = 0;
         while(_loc5_ < _loc4_.length)
         {
            if(_loc4_[_loc5_].charAt(0) == "K" && _loc4_[_loc5_].indexOf("~") < 0)
            {
               // K kamas|pods|podsMax
               var _aK = _loc4_[_loc5_].substr(1).split("|");
               _oInfos = {kamas:Number(_aK[0]),pods:Number(_aK[1]),podsMax:Number(_aK[2])};
            }
            else if(_loc4_[_loc5_].indexOf("~") > 0)
            {
               var _loc6_ = self.api.kernel.CharactersManager.getItemObjectFromData(_loc4_[_loc5_]);
               if(_loc6_ != undefined)
               {
                  _loc2_.push(_loc6_);
               }
            }
            _loc5_ = _loc5_ + 1;
         }
         self.inventaire().montrerHeros(_loc2_,_loc3_,_oInfos);
      });
   }
   // coffre ouvert : equiper / desequiper un objet du perso affiche (moi ou le heros de l'onglet), via le serveur
   function equiper(oItem, nPos)
   {
      if(oItem == undefined)
      {
         return undefined;
      }
      var self = this;
      var _sNom = this._sHeros != undefined ? this._sHeros : dofus.HerosWindow.playerName();
      dofus.HerosWindow.requete("equiper",_sNom + "|" + oItem.ID + "|" + nPos,function(o)
      {
         if(o == undefined)
         {
            self.api.kernel.showMessage(undefined,"Serveur injoignable (port 8082).","INFO_CHAT");
         }
         else if(o.msg != undefined && o.msg != "")
         {
            self.api.kernel.showMessage(undefined,o.msg,"INFO_CHAT");
         }
         if(self._name != undefined && self._sHeros != undefined)
         {
            self.chargerInvHeros();
         }
      });
   }
   // depot / retrait pour le heros affiche (le serveur deplace l'objet entre son sac et le coffre)
   function transfertHeros(action, oItem, nQuantite)
   {
      if(oItem == undefined || nQuantite == undefined || nQuantite <= 0)
      {
         return undefined;
      }
      var self = this;
      dofus.HerosWindow.requete(action,this._sHeros + "|" + oItem.ID + "|" + nQuantite,function(o)
      {
         if(o == undefined)
         {
            self.api.kernel.showMessage(undefined,"Serveur injoignable (port 8082).","INFO_CHAT");
         }
         else if(o.msg != undefined && o.msg != "")
         {
            self.api.kernel.showMessage(undefined,o.msg,"INFO_CHAT");
         }
         if(self._name != undefined && self._sHeros != undefined)
         {
            self.chargerInvHeros();
         }
      });
      this.hideItemViewer(true);
   }
   function hideItemViewer(bHide)
   {
      this._itvItemViewer._visible = !bHide;
      this._winItemViewer._visible = !bHide;
   }
   function click(oEvent)
   {
      var _loc0_;
      var _temp_1 = _loc0_ = oEvent.target;
      this.callClose();
      _temp_1;
   }
   function selectedItem(oEvent)
   {
      if(this.heros)
      {
         this.inventaire().showItemInfos(oEvent.item);
         return undefined;
      }
      if(oEvent.item == undefined)
      {
         this.hideItemViewer(true);
      }
      else
      {
         this.hideItemViewer(false);
         this._itvItemViewer.itemData = oEvent.item;
         switch(oEvent.target._name)
         {
            case "_ivInventoryViewer":
               this._ivInventoryViewer2.setFilter(this._ivInventoryViewer.currentFilterID);
               break;
            case "_ivInventoryViewer2":
               this._ivInventoryViewer.setFilter(this._ivInventoryViewer2.currentFilterID);
            default:
               return;
         }
      }
   }
   function dblClickItem(oEvent)
   {
      var _loc3_ = oEvent.item;
      var _loc4_ = oEvent.targets;
      if(_loc3_ == undefined)
      {
         return undefined;
      }
      var _loc5_ = Key.isDown(dofus.Constants.SELECT_MULTIPLE_ITEMS_KEY);
      if(this._sHeros != undefined)
      {
         this.transfertHeros("retirer",_loc3_,!_loc5_ ? 1 : _loc3_.Quantity);
         return undefined;
      }
      switch(oEvent.target._name)
      {
         case "_ivInventoryViewer":
            if(_loc5_ && _loc4_.length > 1)
            {
               this.moveItems(_loc4_,true);
            }
            else
            {
               this.moveItem(_loc3_,true,_loc5_);
            }
            break;
         case "_ivInventoryViewer2":
            if(_loc5_ && _loc4_.length > 1)
            {
               this.moveItems(_loc4_,false);
            }
            else
            {
               this.moveItem(_loc3_,false,_loc5_);
            }
         default:
            return;
      }
   }
   function transferItems(sViewer, aItems, bExisting)
   {
      if(this._sHeros != undefined)
      {
         return undefined;
      }
      var bAdd = sViewer == "_ivInventoryViewer";
      if(bExisting)
      {
         var oAutre = !bAdd ? this._ivInventoryViewer : this._ivInventoryViewer2;
         aItems = this.dejaPresents(aItems,oAutre.dataProvider);
      }
      if(aItems.length > 0)
      {
         this.moveItems(aItems,bAdd);
      }
   }
   function dejaPresents(aItems, eaAutre)
   {
      var oPresents = {};
      for(var k in eaAutre)
      {
         if(eaAutre[k].position == -1)
         {
            oPresents[eaAutre[k].unicID] = true;
         }
      }
      var a = [];
      var i = 0;
      while(i < aItems.length)
      {
         if(oPresents[aItems[i].unicID])
         {
            a.push(aItems[i]);
         }
         i++;
      }
      return a;
   }
   function moveItems(aItems, bAdd)
   {
      if((bAdd && this._bMount || !bAdd) && !this.api.datacenter.Player.canReceiveItems(aItems,bAdd && this._bMount))
      {
         this.api.kernel.showMessage(this.api.lang.getText("INFORMATIONS"),this.api.lang.getText("SRV_MSG_6"),"ERROR_BOX",{name:undefined});
         return undefined;
      }
      var _loc4_ = [];
      var _loc5_ = !this.itemViewer._visible;
      var _loc6_ = 0;
      var _loc7_;
      while(_loc6_ < aItems.length)
      {
         _loc7_ = aItems[_loc6_];
         _loc4_.push({Add:bAdd,ID:_loc7_.ID,Quantity:_loc7_.Quantity});
         if(!_loc5_)
         {
            this.hideItemViewerForDynamicEffects(_loc7_);
         }
         _loc6_ = _loc6_ + 1;
      }
      this.api.network.Exchange.movementItems(_loc4_);
   }
   function moveItem(oItem, bAdd, bMoveMultipleItems)
   {
      var _loc5_ = oItem.Quantity;
      if(bAdd && this._bMount || !bAdd)
      {
         _loc5_ = this.api.datacenter.Player.getPossibleItemReceiveQuantity(oItem,bAdd && this._bMount);
         if(_loc5_ <= 0)
         {
            this.api.kernel.showMessage(this.api.lang.getText("INFORMATIONS"),this.api.lang.getText("SRV_MSG_6"),"ERROR_BOX",{name:undefined});
            return undefined;
         }
      }
      var _loc6_ = 1;
      if(bMoveMultipleItems)
      {
         _loc6_ = _loc5_;
      }
      this.api.network.Exchange.movementItem(bAdd,oItem,_loc6_);
      this.hideItemViewerForDynamicEffects(oItem);
   }
   function hideItemViewerForDynamicEffects(oItem_)
   {
      if(oItem_.dynamicIDEffect && oItem_.ID == this.itemViewer.itemData.ID)
      {
         this.hideItemViewer(true);
         return true;
      }
      return false;
   }
   function modelChanged(oEvent)
   {
      this._ivInventoryViewer2.dataProvider = this._oData.inventory;
      if(this.heros)
      {
         // nombre d'objets dans le titre, a chaque depot / retrait
         var self = this;
         if(this._oEcoute == undefined)
         {
            this._oEcoute = {};
            this._oEcoute.modelChanged = function()
            {
               self.majTitre();
            };
         }
         this._oData.inventory.removeEventListener("modelChanged",this._oEcoute);
         this._oData.inventory.addEventListener("modelChanged",this._oEcoute);
         this.majTitre();
      }
   }
   function dropItem(oEvent)
   {
      var _loc3_ = oEvent.item;
      if(_loc3_ == undefined)
      {
         return undefined;
      }
      if(_loc3_.isShortcut)
      {
         return undefined;
      }
      if(this.heros)
      {
         // lache sur la grille du coffre : depot depuis l'inventaire
         if(!this.dansCoffre(_loc3_))
         {
            this.deplacer(_loc3_,true,oEvent.quantity);
         }
         return undefined;
      }
      switch(oEvent.target._name)
      {
         case "_ivInventoryViewer":
            this.api.network.Exchange.movementItem(false,_loc3_,oEvent.quantity);
            break;
         case "_ivInventoryViewer2":
            this.api.network.Exchange.movementItem(true,_loc3_,oEvent.quantity);
      }
      this.hideItemViewerForDynamicEffects(_loc3_);
   }
   function dragKama(oEvent)
   {
      var _loc3_;
      var _loc4_;
      if(this._sHeros != undefined)
      {
         // heros de l'onglet : ses kamas vont au coffre (ou en reviennent) via le serveur
         this.kamasHeros(oEvent.target == this._ivInventoryViewer2 ? "kamasRetirer" : "kamasDeposer",oEvent.quantity);
         return undefined;
      }
      switch(oEvent.target)
      {
         case this._ivInventoryViewer:
            _loc3_ = dofus.Constants.isIntAdditionOverFlow(oEvent.quantity,this._oData.Kama);
            if(_loc3_)
            {
               this.api.kernel.showMessage(undefined,this.api.lang.getText("ERROR_70"),"ERROR_BOX");
               return undefined;
            }
            this.api.network.Exchange.movementKama(oEvent.quantity);
            break;
         case this._ivInventoryViewer2:
            _loc4_ = dofus.Constants.isIntAdditionOverFlow(oEvent.quantity,this.api.datacenter.Player.Kama);
            if(_loc4_)
            {
               this.api.kernel.showMessage(undefined,this.api.lang.getText("ERROR_70"),"ERROR_BOX");
               return undefined;
            }
            this.api.network.Exchange.movementKama(- oEvent.quantity);
         default:
            return;
      }
   }
}
