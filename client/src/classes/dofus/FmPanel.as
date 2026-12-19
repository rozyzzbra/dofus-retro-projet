// Fenetre de forgemagie a la maniere d'Abrak, par-dessus ForgemagusCraft. Mise en page mesuree sur une
// capture d'Abrak (1 unite = 1,818 pixel) ; l'inventaire a droite est place par 1149_UI_ForgemagusCraft/sprite.json.
// Le serveur pousse chaque resultat (EZF) et l'etat (EZE) : aucune minuterie, aucune interrogation.
// Le tableau est construit une fois ; seules les valeurs qui changent sont reecrites.
class dofus.FmPanel
{
   static var SABLE = 14012330;
   static var SOMBRE = 5327420;
   static var LIGNE_A = 11840653;
   static var LIGNE_B = 13221789;
   static var HAUT_LIGNE = 20;
   static var HAUT_ZONE = 263;
   static var X_TAB = 179;
   static var Y_TAB = 153;
   static var VERT = 1931805;
   static var ROUGE = 11807258;
   static var courant; // tableau de la fenetre ouverte (recoit les reponses du serveur)
   static var histo = []; // gardee d'une ouverture a l'autre
   static var avecHisto = true;
   static var nomsRunes = {};
   static var NOMS = {e125:"Vitalité",e118:"Force",e126:"Intelligence",e123:"Chance",e119:"Agilité",e124:"Sagesse",
      e111:"PA",e128:"PM",e117:"Portée",e115:"Coups critiques",e178:"Soins",e112:"Dommages",e121:"Dommages",
      e138:"% Dommages",e174:"Initiative",e158:"Pods",e176:"Prospection",e182:"Invocations",e225:"Dom. pièges",
      e226:"% Dom. pièges",e220:"Renvoi",e210:"% Rés. terre",e211:"% Rés. eau",e212:"% Rés. air",
      e213:"% Rés. feu",e214:"% Rés. neutre",e240:"Rés. terre",e241:"Rés. eau",e242:"Rés. air",e243:"Rés. feu",
      e244:"Rés. neutre",e157:"- Pods",e154:"- Agilité",e152:"- Chance",e155:"- Intelligence",e156:"- Sagesse",
      e153:"- Vitalité",e159:"- Force"};
   var _win;
   var _fond; // cadre de la fenetre
   var _mcHisto;
   var _mc; // tableau
   var _contenu; // lignes du tableau (defilent dans _mc.zone)
   var _lignes; // clips des lignes, reutilises
   var _etat; // {guid, lignes} ; undefined sans objet pose
   var _delta; // ecarts de la derniere fusion
   var _vientDeFusionner = false;
   var _eclats; // surbrillances en train de s'effacer
   var _defil = 0; // defilement voulu, en pixels
   var _defilMax = 0;
   var _popup; // fenetre "Runes en banque"
   var _dernierClic = 0;

   function FmPanel(win)
   {
      this._win = win;
      this._delta = {};
      this._lignes = [];
      this._eclats = [];
      dofus.FmPanel.courant = this;
      // sous les composants de la fenetre (profondeurs de timeline libres 20 a 22)
      this._fond = win.createEmptyMovieClip("_mcFmFond",-16364);
      this._mcHisto = win.createEmptyMovieClip("_mcFmHisto",-16363);
      this._mc = win.createEmptyMovieClip("_mc_Fm",-16362);
      this.dessinerFond();
      this.creerHisto();
      this.creerTableau();
      this.majTableau();
      this.personnage();
      this.envoyer("G");
   }
   function detruire()
   {
      this.fermerBanque();
      Mouse.removeListener(this._mc);
      this._fond.removeMovieClip();
      this._mc.removeMovieClip();
      this._mcHisto.removeMovieClip();
      this._win._mcFmPerso.removeMovieClip();
      this._win._mcFmMasque.removeMovieClip();
      if(dofus.FmPanel.courant == this)
      {
         dofus.FmPanel.courant = undefined;
      }
   }

   // ---------- cadre ----------

   function dessinerFond()
   {
      var f = this._fond;
      // grande fenetre : bord blanc, fond sable, bandeau de titre
      this.rond(f,1,16,512,410,9,16777215);
      this.rond(f,4,19,506,404,7,dofus.FmPanel.SABLE);
      this.rond(f,4,19,506,21,7,dofus.FmPanel.SOMBRE);
      this.rect(f,4,30,506,10,dofus.FmPanel.SOMBRE);
      // encadre des emplacements
      this.rond(f,179,45,325,80,10,dofus.FmPanel.SOMBRE);
      // rune de signature, collee sous l'inventaire
      this.rond(f,531,347,190,54,10,16777215);
      this.rect(f,531,344,3,20,16777215);
      this.rect(f,718,344,3,20,16777215);
      this.rect(f,532,348.5,188,10,16777215);
      this.rond(f,534,353,185,45,8,dofus.FmPanel.SOMBRE);
      f.attachMovie("forge/croix","croix",5,{_x:331.5,_y:73});
      f.croix._width = f.croix._height = 24;
      var oLang = _global.API.lang;
      this.texte(f,"titre",1,6,19,490,oLang.getText("SKILL") + " : " + oLang.getSkillText(this._win._nSkillId).d,16777215,11,"left",true);
      this.texte(f,"sig",2,572,359,144,"Rune de signature",16777215,11,"left",true);
      this.texte(f,"opt",3,572,372,144,"(Optionnelle)",16777215,10,"left");
      // chances de la derniere fusion, affichees apres "Fusionner" comme Abrak
      this.texte(f,"ch0",8,187,50,90,"",9226610,9,"left",true);
      this.texte(f,"ch1",9,187,63,90,"",16777215,9,"left",true);
      this.texte(f,"ch2",10,187,76,90,"",16748132,9,"left",true);
      this.pilule(f,"banque",6,187.5,106,92,16,"Runes en banque",this,this.ouvrirBanque);
      this.pilule(f,"fusion",7,288,106,108,16,"Fusionner",this._win,this._win.fusionner);
   }
   function personnage()
   {
      var oSource = ank.battlefield.datacenter.Sprite(_global.API.datacenter.Player.data);
      if(oSource == undefined)
      {
         return undefined;
      }
      var mc = this._win.createEmptyMovieClip("_mcFmPerso",this._win.getNextHighestDepth());
      mc._x = 434.5;
      mc._y = 60;
      mc._xscale = mc._yscale = 66;
      // coupe au bas de l'encadre, comme Abrak
      var masque = this._win.createEmptyMovieClip("_mcFmMasque",this._win.getNextHighestDepth());
      this.rect(masque,400,40,104,85,0);
      mc.setMask(masque);
      mc.attachMovie("SpriteViewer","vue",1,{autoLoad:true,centerContent:false,contentPath:"",enabled:false,scaleContent:false,styleName:"none",enableBlur:false,allowAnimations:false,zoom:200,enableBackground:false});
      this._win.addToQueue({object:this,method:this.montrerPersonnage,params:[oSource]});
   }
   function montrerPersonnage(oSource)
   {
      var vue = this._win._mcFmPerso.vue;
      var oCopie = new ank.battlefield.datacenter.Sprite("viewer",ank.battlefield.mc.Sprite,oSource.gfxFile,undefined,1);
      oCopie.color1 = oSource.color1;
      oCopie.color2 = oSource.color2;
      oCopie.color3 = oSource.color3;
      oCopie.accessories = oSource.accessories;
      vue.enableBackground = false;
      vue.zoom = 200;
      vue.sourceSpriteData = oSource;
      vue.spriteData = oCopie;
   }

   // ---------- echanges avec le serveur ----------

   function envoyer(sSuite)
   {
      _global.API.network.send("EZ" + sSuite,false);
   }
   static function onPaquet(sData)
   {
      var oPanneau = dofus.FmPanel.courant;
      if(oPanneau == undefined)
      {
         return undefined;
      }
      var sSuite = sData.substr(1);
      switch(sData.charAt(0))
      {
         case "E":
            oPanneau.recevoir(sSuite);
            break;
         case "F":
            oPanneau.resultat(sSuite);
            break;
         case "Q":
            oPanneau.montrerBanque(sSuite);
      }
   }
   // l'inventaire de l'atelier est une copie : la recaler sur le vrai sac, moins ce qui est pose
   static function synchroniser()
   {
      var oEchange = _global.API.datacenter.Exchange;
      var aSac = _global.API.datacenter.Player.Inventory;
      var aCopie = oEchange.inventory;
      if(aSac == undefined || aCopie == undefined)
      {
         return undefined;
      }
      var aPoses = oEchange.localGarbage;
      var oPoses = {};
      var oRangs = {};
      var oPresents = {};
      var i = 0;
      while(i < aPoses.length)
      {
         oPoses["o" + aPoses[i].ID] = aPoses[i].Quantity;
         i++;
      }
      i = 0;
      while(i < aCopie.length)
      {
         oRangs["o" + aCopie[i].ID] = i;
         i++;
      }
      i = 0;
      while(i < aSac.length)
      {
         var o = aSac[i];
         var sCle = "o" + o.ID;
         oPresents[sCle] = true;
         var nRang = oRangs[sCle];
         if(nRang == undefined)
         {
            nRang = aCopie.length;
            aCopie[nRang] = o.clone();
         }
         else if(aCopie[nRang].compressedEffects != o.compressedEffects)
         {
            aCopie[nRang] = o.clone();
         }
         var nPose = oPoses[sCle] == undefined ? 0 : oPoses[sCle];
         aCopie[nRang].Quantity = o.Quantity - nPose;
         aCopie[nRang].position = nPose > 0 && nPose >= o.Quantity ? -3 : o.position;
         i++;
      }
      i = aCopie.length - 1;
      while(i >= 0)
      {
         if(!oPresents["o" + aCopie[i].ID])
         {
            aCopie.splice(i,1);
         }
         i--;
      }
   }
   // "resultat;rune;effet:ecart,effet:ecart" ; l'etat (EZE) suit toujours dans la foulee
   function resultat(sData)
   {
      var a = sData.split(";");
      this._delta = {};
      this._vientDeFusionner = true;
      var aTextes = [];
      var aEcarts = a[2] == undefined || a[2] == "" ? [] : a[2].split(",");
      var i = 0;
      while(i < aEcarts.length)
      {
         var aE = aEcarts[i].split(":");
         var dv = Number(aE[1]);
         this._delta["e" + aE[0]] = dv;
         aTextes.push("<font color=\'" + (dv <= 0 ? "#b42a1a" : "#1d7a1d") + "\'>" + (dv < 0 ? String.fromCharCode(8722) : dv > 0 ? "+" : "") + Math.abs(dv) + String.fromCharCode(160) + this.nom("e" + aE[0]).split(" ").join(String.fromCharCode(160)) + "</font>");
         i++;
      }
      if(aTextes.length == 0)
      {
         aTextes.push("<font color=\'#6d6352\'>" + (a[0] == "2" ? "échec" : "rien") + "</font>");
      }
      this.chances(a[3]);
      var nRune = Number(a[1]);
      // la plus recente en haut
      dofus.FmPanel.histo.unshift("<b>" + (nRune > 0 ? this.nomRune(nRune) : "Fusion") + "</b> : " + aTextes.join(", "));
      if(dofus.FmPanel.histo.length > 80)
      {
         dofus.FmPanel.histo.pop();
      }
      this.majHisto();
   }
   function chances(s)
   {
      var c = s == undefined || s == "" ? undefined : s.split(",");
      this.poser(this._fond.ch0,c == undefined ? "" : "Succès : " + c[0] + " %");
      this.poser(this._fond.ch1,c == undefined ? "" : "Neutre : " + c[1] + " %");
      this.poser(this._fond.ch2,c == undefined ? "" : "Échec : " + c[2] + " %");
   }
   // "" sans objet, sinon "guid;enCours|effet,min,max,actuel,rune,qte,pa,qte,ra,qte|..."
   function recevoir(sData)
   {
      var sAvant = this._etat.guid;
      if(sData == "")
      {
         this._etat = undefined;
      }
      else
      {
         var aBlocs = sData.split("|");
         var oEtat = {guid:aBlocs[0].split(";")[0],lignes:[]};
         var i = 1;
         while(i < aBlocs.length)
         {
            var a = aBlocs[i].split(",");
            oEtat.lignes.push({eff:Number(a[0]),min:Number(a[1]),max:Number(a[2]),cur:Number(a[3]),
               runes:[{id:Number(a[4]),qte:Number(a[5])},{id:Number(a[6]),qte:Number(a[7])},{id:Number(a[8]),qte:Number(a[9])}]});
            i++;
         }
         this._etat = oEtat;
      }
      if(!this._vientDeFusionner && this._etat.guid != sAvant)
      {
         this._delta = {}; // un autre objet
         this.chances();
         this._defil = 0;
      }
      this.majTableau();
      this._vientDeFusionner = false;
   }
   // les demandes sont traitees dans l'ordre par le serveur : seul le double-clic involontaire est ecarte
   function peutCliquer()
   {
      if(this._etat == undefined || getTimer() - this._dernierClic < 100)
      {
         return false;
      }
      this._dernierClic = getTimer();
      return true;
   }
   function fusionner()
   {
      if(this.peutCliquer())
      {
         this.envoyer("F");
      }
   }
   function appliquer(b)
   {
      if(b.qte <= 0 || !this.peutCliquer())
      {
         return undefined;
      }
      this.quantite(b,b.qte - 1); // tout de suite ; le serveur confirme
      this.envoyer("R" + b.rune);
   }

   // ---------- runes en banque ----------

   function ouvrirBanque()
   {
      this.envoyer("Q");
   }
   function montrerBanque(sData)
   {
      this.fermerBanque();
      if(this._etat != undefined)
      {
         this._popup = new dofus.FmBanque(this,this._win,sData);
      }
   }
   function fermerBanque()
   {
      this._popup.detruire();
      this._popup = undefined;
   }

   // ---------- historique ----------

   function nom(sCle)
   {
      var s = dofus.FmPanel.NOMS[sCle];
      return s != undefined ? s : "Effet " + sCle.substr(1);
   }
   function nomRune(nRune)
   {
      var s = dofus.FmPanel.nomsRunes["r" + nRune];
      if(s == undefined)
      {
         s = new dofus.datacenter.Item(0,nRune,1).name;
         dofus.FmPanel.nomsRunes["r" + nRune] = s;
      }
      return s;
   }
   function creerHisto()
   {
      var mc = this._mcHisto;
      this.rond(mc,9,45,160,371,10,dofus.FmPanel.LIGNE_B);
      this.rect(mc,9,400,160,16,dofus.FmPanel.LIGNE_B);
      this.rond(mc,9,45,160,28,10,dofus.FmPanel.SOMBRE);
      this.rect(mc,9,60,160,13,dofus.FmPanel.SOMBRE);
      this.texte(mc,"titre",1,16,48,100,"Historique",16777215,11,"left",true);
      var c = mc.createEmptyMovieClip("case_",2);
      c._x = 132;
      c._y = 54;
      this.rect(c,0,0,10,10,16777215);
      var v = c.createEmptyMovieClip("coche",1);
      v.lineStyle(2,0,100);
      v.moveTo(2,5);
      v.lineTo(4.5,7.5);
      v.lineTo(8,2.5);
      c.panneau = this;
      c.onRelease = function()
      {
         dofus.FmPanel.avecHisto = !dofus.FmPanel.avecHisto;
         this.panneau.majHisto();
      };
      mc.createTextField("liste",3,12,76,154,337);
      var tf = mc.liste;
      tf.html = true;
      tf.multiline = true;
      tf.wordWrap = true;
      tf.selectable = false;
      tf.mouseWheelEnabled = true;
      this.majHisto();
   }
   function majHisto()
   {
      var mc = this._mcHisto;
      mc.case_.coche._visible = dofus.FmPanel.avecHisto;
      mc.liste.htmlText = !dofus.FmPanel.avecHisto ? "" : "<font face=\'Verdana\' size=\'9\' color=\'#3a3227\'>" + dofus.FmPanel.histo.join("<br>") + "</font>";
      mc.liste.scroll = 1;
   }

   // ---------- tableau ----------

   function creerTableau()
   {
      var mc = this._mc;
      var xT = dofus.FmPanel.X_TAB;
      var yT = dofus.FmPanel.Y_TAB;
      var tete = mc.createEmptyMovieClip("tete",1);
      tete._x = xT;
      tete._y = yT - 20;
      this.rect(tete,0,0,325,20,dofus.FmPanel.SOMBRE);
      this.texte(tete,"min",1,0,1,31,"Min",16777215,10,"center");
      this.texte(tete,"max",2,30,1,31,"Max",16777215,10,"center");
      this.texte(tete,"eff",3,62,1,152,"Effets",16777215,10,"center");
      this.texte(tete,"mod",4,208,1,46,"Modif",16777215,10,"center");
      this.texte(tete,"r1",5,266,1,24,"Pa",16777215,10,"center");
      this.texte(tete,"r2",6,289,1,24,"Ra",16777215,10,"center");
      var zone = mc.createEmptyMovieClip("zone",2);
      zone._x = xT;
      zone._y = yT;
      this._contenu = zone.createEmptyMovieClip("contenu",1);
      var masque = zone.createEmptyMovieClip("masque",2);
      this.rect(masque,0,0,325,dofus.FmPanel.HAUT_ZONE,0);
      this._contenu.setMask(masque);
      // repere de defilement, seulement si l'objet a plus de 13 lignes
      var sb = mc.createEmptyMovieClip("ascenseur",3);
      sb._x = xT + 317;
      sb._y = yT + 2;
      this.rond(sb,0,0,5,dofus.FmPanel.HAUT_ZONE - 4,2,dofus.FmPanel.SABLE);
      var pouce = sb.createEmptyMovieClip("pouce",1);
      this.rond(pouce,0,0,5,60,2,dofus.FmPanel.SOMBRE);
      pouce.panneau = this;
      pouce.onPress = function()
      {
         this.decalage = this._ymouse * this._yscale / 100;
         this.onMouseMove = function()
         {
            this.panneau.glisser(this._parent._ymouse - this.decalage);
         };
      };
      pouce.onRelease = function()
      {
         delete this.onMouseMove;
      };
      pouce.onReleaseOutside = pouce.onRelease;
      sb._visible = false;
      mc.panneau = this;
      mc.onMouseWheel = function(nDelta)
      {
         this.panneau.molette(nDelta);
      };
      Mouse.addListener(mc);
      var i = 0;
      while(i < 14)
      {
         this.creerLigne(i);
         i++;
      }
   }
   function creerLigne(i)
   {
      var l = this._contenu.createEmptyMovieClip("l" + i,i + 1);
      l._y = i * dofus.FmPanel.HAUT_LIGNE;
      this.rect(l,0,0,325,dofus.FmPanel.HAUT_LIGNE,i % 2 == 0 ? dofus.FmPanel.LIGNE_A : dofus.FmPanel.LIGNE_B);
      var e = l.createEmptyMovieClip("eclat",1);
      e._visible = false;
      this.texte(l,"min",2,0,2,31,"",3813927,9,"center");
      this.texte(l,"max",3,30,2,31,"",3813927,9,"center");
      this.texte(l,"eff",4,62,1,152,"",3813927,10,"center");
      this.texte(l,"dv",5,214,1,34,"",3813927,10,"center",true);
      var t = 0;
      while(t < 3)
      {
         this.creerBoutonRune(l,t);
         t++;
      }
      this._lignes[i] = l;
      return l;
   }
   // case d'une rune : son image si le sac en contient, sinon une case grise ; la quantite est dans l'infobulle
   function creerBoutonRune(l,t)
   {
      var b = l.createEmptyMovieClip("b" + t,10 + t);
      b._x = 244.5 + t * 23;
      b._y = 0.5;
      var plein = b.createEmptyMovieClip("plein",1);
      this.rond(plein,0,0,22,19,3,10393941);
      this.rond(plein,0.8,0.8,20.4,17.4,2.5,15262682);
      var survol = b.createEmptyMovieClip("survol",2);
      this.rond(survol,0,0,22,19,3,16736512);
      this.rond(survol,1.2,1.2,19.6,16.6,2.5,16773344);
      survol._visible = false;
      var vide = b.createEmptyMovieClip("vide",3);
      this.rond(vide,0,0,22,19,3,10393941);
      this.rond(vide,0.8,0.8,20.4,17.4,2.5,12958123);
      b.panneau = this;
      b.onRollOver = function()
      {
         this.survol._visible = this.qte > 0;
         this.dessus = true;
         this.panneau.infobulle(this);
      };
      b.onRollOut = function()
      {
         this.survol._visible = false;
         this.dessus = false;
         this.icone._y = 0.5;
         _global.API.ui.hideTooltip();
      };
      b.onDragOut = b.onRollOut;
      b.onPress = function()
      {
         this.icone._y = 1.5;
      };
      b.onRelease = function()
      {
         this.icone._y = 0.5;
         this.panneau.appliquer(this);
      };
      b._visible = false;
   }
   function infobulle(b)
   {
      _global.API.ui.showTooltip(this.nomRune(b.rune) + " (x" + b.qte + ")");
   }
   function quantite(b,n)
   {
      if(n > 0 && b.image != b.rune)
      {
         this.chargerIcone(b);
      }
      if(b.qte == n)
      {
         return undefined;
      }
      b.qte = n;
      b.vide._visible = n <= 0;
      b.plein._visible = n > 0;
      b.icone._visible = n > 0;
      b.useHandCursor = n > 0;
      if(n <= 0)
      {
         b.survol._visible = false;
      }
      if(b.dessus)
      {
         this.infobulle(b);
      }
   }
   // chargee une seule fois par rune : rien n'est recharge d'une fusion a l'autre
   function chargerIcone(b)
   {
      if(b.icone == undefined)
      {
         b.attachMovie("Container","icone",4,{_x:2,_y:0.5,dragAndDrop:false,enabled:false,highlightRenderer:"",styleName:"none",showLabel:false,margin:0});
         b.icone.setSize(18,18);
      }
      b.image = b.rune;
      b.icone.contentData = new dofus.datacenter.Item(0,b.rune,1);
   }
   function majTableau()
   {
      var aLignes = this._etat == undefined ? [] : this._etat.lignes;
      var n = Math.max(14,aLignes.length);
      var i = this._lignes.length;
      while(i < n)
      {
         this.creerLigne(i);
         i++;
      }
      i = 0;
      while(i < this._lignes.length)
      {
         this._lignes[i]._visible = i < n;
         this.majLigne(this._lignes[i],aLignes[i]);
         i++;
      }
      this._defilMax = Math.max(0,aLignes.length * dofus.FmPanel.HAUT_LIGNE - dofus.FmPanel.HAUT_ZONE);
      this._mc.ascenseur._visible = this._defilMax > 0;
      this.defiler(this._defil);
   }
   // ecrit seulement ce qui a change
   function poser(tf,sTexte,nCouleur)
   {
      if(tf.text != sTexte)
      {
         tf.text = sTexte;
      }
      if(nCouleur != undefined && tf.textColor != nCouleur)
      {
         tf.textColor = nCouleur;
      }
   }
   function majLigne(mcL,l)
   {
      var t = 0;
      if(l == undefined)
      {
         if(mcL.vide != true)
         {
            mcL.vide = true;
            mcL.min.text = "";
            mcL.max.text = "";
            mcL.eff.text = "";
            mcL.dv.text = "";
            mcL.eclat._visible = false;
            while(t < 3)
            {
               mcL["b" + t]._visible = false;
               t++;
            }
         }
         return undefined;
      }
      mcL.vide = false;
      var bExo = l.min == 0 && l.max == 0;
      var nCouleur = 2911775;
      if(bExo)
      {
         nCouleur = 8011424;
      }
      else if(l.cur > l.max)
      {
         nCouleur = 1924776;
      }
      else if(l.cur < 0)
      {
         nCouleur = 11807258;
      }
      this.poser(mcL.min,bExo ? "" : String(l.min));
      this.poser(mcL.max,bExo ? "" : String(l.max));
      this.poser(mcL.eff,l.cur + " " + this.nom("e" + l.eff),nCouleur);
      var dv = this._delta["e" + l.eff];
      if(dv == undefined)
      {
         this.poser(mcL.dv,"");
      }
      else
      {
         this.poser(mcL.dv,(dv <= 0 ? "" : "+") + dv,dv <= 0 ? dofus.FmPanel.ROUGE : dofus.FmPanel.VERT);
         if(this._vientDeFusionner)
         {
            this.eclairer(mcL.eclat,dv <= 0 ? 14699344 : 9226610);
         }
      }
      while(t < 3)
      {
         var b = mcL["b" + t];
         var r = l.runes[t];
         b._visible = r.id > 0;
         if(r.id > 0)
         {
            b.rune = r.id;
            this.quantite(b,r.qte);
         }
         t++;
      }
   }

   // ---------- mouvements ----------

   // surbrillance de la ligne modifiee, qui s'efface en un quart de seconde
   function eclairer(e,nCouleur)
   {
      e.clear();
      this.rect(e,0,0,325,dofus.FmPanel.HAUT_LIGNE,nCouleur);
      e._alpha = 75;
      e._visible = true;
      var i = 0;
      while(i < this._eclats.length)
      {
         if(this._eclats[i] == e)
         {
            return undefined;
         }
         i++;
      }
      this._eclats.push(e);
      this.animer();
   }
   function molette(nDelta)
   {
      var z = this._mc.zone;
      if(this._popup != undefined)
      {
         this._popup.molette(nDelta);
      }
      else if(z._xmouse >= 0 && z._xmouse <= 325 && z._ymouse >= 0 && z._ymouse <= dofus.FmPanel.HAUT_ZONE)
      {
         this.defiler(this._defil - (nDelta <= 0 ? -40 : 40));
      }
   }
   function glisser(nY)
   {
      this.defiler(nY / (dofus.FmPanel.HAUT_ZONE - 64) * this._defilMax);
   }
   function defiler(nVoulu)
   {
      this._defil = Math.max(0,Math.min(this._defilMax,nVoulu));
      if(this._defilMax > 0)
      {
         this._mc.ascenseur.pouce._y = this._defil / this._defilMax * (dofus.FmPanel.HAUT_ZONE - 64);
      }
      if(this._contenu._y != - this._defil)
      {
         this.animer();
      }
   }
   function animer()
   {
      if(this._mc.onEnterFrame == undefined)
      {
         this._mc.onEnterFrame = function()
         {
            this.panneau.image();
         };
      }
   }
   function image()
   {
      var i = this._eclats.length - 1;
      while(i >= 0)
      {
         var e = this._eclats[i];
         e._alpha -= 6;
         if(e._alpha <= 0)
         {
            e._visible = false;
            this._eclats.splice(i,1);
         }
         i--;
      }
      var nReste = - this._defil - this._contenu._y;
      if(Math.abs(nReste) < 1)
      {
         this._contenu._y = - this._defil;
         if(this._eclats.length == 0)
         {
            delete this._mc.onEnterFrame;
         }
      }
      else
      {
         this._contenu._y += nReste * 0.45;
      }
   }

   // ---------- dessin ----------

   // rectangle plein ajoute au dessin du clip
   function rect(mc,x,y,w,h,nCouleur)
   {
      mc.beginFill(nCouleur,100);
      mc.moveTo(x,y);
      mc.lineTo(x + w,y);
      mc.lineTo(x + w,y + h);
      mc.lineTo(x,y + h);
      mc.lineTo(x,y);
      mc.endFill();
   }
   // rectangle plein a coins arrondis
   function rond(mc,x,y,w,h,r,nCouleur)
   {
      mc.beginFill(nCouleur,100);
      var a = r * 0.4142;
      var d = r * 0.2929;
      var X = x + w;
      var Y = y + h;
      mc.moveTo(x + r,y);
      mc.lineTo(X - r,y);
      mc.curveTo(X - r + a,y,X - d,y + d);
      mc.curveTo(X,y + r - a,X,y + r);
      mc.lineTo(X,Y - r);
      mc.curveTo(X,Y - r + a,X - d,Y - d);
      mc.curveTo(X - r + a,Y,X - r,Y);
      mc.lineTo(x + r,Y);
      mc.curveTo(x + r - a,Y,x + d,Y - d);
      mc.curveTo(x,Y - r + a,x,Y - r);
      mc.lineTo(x,y + r);
      mc.curveTo(x,y + r - a,x + d,y + d);
      mc.curveTo(x + r - a,y,x + r,y);
      mc.endFill();
   }
   function texte(mc,sNom,nProf,x,y,w,sTexte,nCouleur,nTaille,sAlign,bGras)
   {
      mc.createTextField(sNom,nProf,x,y,w,nTaille + 8);
      var tf = mc[sNom];
      tf.selectable = false;
      var f = new TextFormat();
      f.font = "Verdana";
      f.size = nTaille;
      f.color = nCouleur;
      f.align = sAlign;
      f.bold = bGras == true;
      tf.setNewTextFormat(f);
      tf.text = sTexte;
      return tf;
   }
   function bouton(mc,sNom,nProf,x,y,w,h,sTexte,nFond,nCouleur)
   {
      var b = mc.createEmptyMovieClip(sNom,nProf);
      b._x = x;
      b._y = y;
      b.lineStyle(1,10393941,100);
      this.rond(b,0,0,w,h,3,nFond);
      this.texte(b,"t",1,0,Math.floor((h - Math.min(h,14)) / 2) - 1,w,sTexte,nCouleur,9,"center",true);
      return b;
   }
   // bouton orange arrondi d'Abrak ; bActif = false : grise
   function pilule(mc,sNom,nProf,x,y,w,h,sTexte,oCible,fClic,bActif)
   {
      var b = mc.createEmptyMovieClip(sNom,nProf);
      b._x = x;
      b._y = y;
      var r = h / 2;
      var bOk = bActif != false;
      this.rond(b,0,0,w,h,r,bOk ? 9124864 : 5910784);
      this.rond(b,0.6,0.6,w - 1.2,h - 1.2,r - 0.6,bOk ? 16743470 : 11028224);
      this.rond(b,0.6,1.6,w - 1.2,h - 2.6,r - 1.3,bOk ? 16736512 : 10174720);
      var s = b.createEmptyMovieClip("survol",1);
      this.rond(s,0.6,0.6,w - 1.2,h - 1.2,r - 0.6,16777215);
      s._alpha = 0;
      this.texte(b,"t",2,-4,Math.round((h - 18) / 2),w + 8,sTexte,bOk ? 16777215 : 12105912,10,"center");
      if(!bOk)
      {
         return b;
      }
      b.yTexte = b.t._y;
      b.onRollOver = function()
      {
         this.survol._alpha = 18;
      };
      b.onRollOut = function()
      {
         this.survol._alpha = 0;
         this.t._y = this.yTexte;
      };
      b.onDragOut = b.onRollOut;
      b.onPress = function()
      {
         this.t._y = this.yTexte + 1;
      };
      b.onRelease = function()
      {
         this.t._y = this.yTexte;
         fClic.call(oCible);
      };
      return b;
   }
}
