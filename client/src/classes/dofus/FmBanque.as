// Fenetre "Runes en banque" de la forgemagie (a la maniere d'Abrak, mesuree sur capture) : on choisit
// combien de chaque rune passer de la banque au sac. Ouverte par FmPanel, donnees : paquet EZQ.
// Toutes les lignes sont construites a l'ouverture ; defiler ne fait que les deplacer.
class dofus.FmBanque
{
   static var X = 143;
   static var Y = 44;
   static var VISIBLES = 6;
   static var HAUT_LIGNE = 34;
   static var Y_ZONE = 112;
   var _panel;
   var _mc;
   var _f;
   var _contenu;
   var _sb;
   var _cout;
   var _lignes;
   var _saisie; // idRune -> quantite demandee
   var _actif; // etat du bouton Transferer
   var _cible = 0;

   function FmBanque(panel, win, sData)
   {
      this._panel = panel;
      this._saisie = {};
      this._lignes = [];
      var aBlocs = sData.split("|");
      this._cout = Number(aBlocs[0]);
      var i = 1;
      while(i < aBlocs.length)
      {
         var a = aBlocs[i].split(",");
         this._lignes.push({eff:Number(a[0]),cur:Number(a[1]),max:Number(a[2]),
            runes:[{id:Number(a[3]),banque:Number(a[4]),sac:Number(a[5])},{id:Number(a[6]),banque:Number(a[7]),sac:Number(a[8])},{id:Number(a[9]),banque:Number(a[10]),sac:Number(a[11])}]});
         i++;
      }
      this._mc = win.createEmptyMovieClip("_mcFmBanque",win.getNextHighestDepth());
      // voile : bloque les clics sur la fenetre de forge derriere
      var voile = this._mc.createEmptyMovieClip("voile",1);
      panel.rect(voile,0,0,742,432,0);
      voile._alpha = 35;
      voile.onPress = function()
      {
      };
      voile.useHandCursor = false;
      this.dessinerCadre(win._ctrItem.contentData);
      this.dessinerLignes();
      this.majPied();
   }
   function detruire()
   {
      this._mc.removeMovieClip();
   }
   function dessinerCadre(oItem)
   {
      var p = this._panel;
      var f = this._mc.createEmptyMovieClip("f",2);
      this._f = f;
      f._x = dofus.FmBanque.X;
      f._y = dofus.FmBanque.Y;
      p.rond(f,-3,-3,461,350,6,16777215);
      p.rect(f,0,0,455,344,dofus.FmPanel.SABLE);
      p.rect(f,0,0,455,19,dofus.FmPanel.SOMBRE);
      p.texte(f,"titre",1,0,0,300,"Runes en banque",16777215,11,"left",true);
      var x = f.attachMovie("Button","fermer",2,{backgroundDown:"ButtonCloseDown",backgroundUp:"ButtonCloseUp",icon:"",label:"",styleName:"OrangeButton",toggle:false,selected:false});
      x._x = 442;
      x._y = 2;
      x.setSize(12,12);
      x.addEventListener("click",this);
      p.texte(f,"consigne",3,3,18,440,"Choisis les runes à transférer de ta banque vers ton inventaire.",dofus.FmPanel.SOMBRE,10,"left");
      p.rond(f,3,40,449,45,9,dofus.FmPanel.SOMBRE);
      p.texte(f,"nom",4,49,43,270,oItem.name,16777215,11,"left",true);
      p.texte(f,"niveau",5,49,61,270,"Niveau " + oItem.level + " - " + _global.API.lang.getItemTypeText(oItem.type).n,16777215,10,"left");
      this.icone(f,"objet",6,11,46,32,oItem);
      p.texte(f,"compte",15,320,52,122,"",16777215,11,"right",true);
      p.rect(f,3,91,449,21,dofus.FmPanel.SOMBRE);
      p.texte(f,"h0",7,6,92,150,"Effet",16777215,10,"center");
      p.texte(f,"h1",8,158,92,90,"Rune",16777215,10,"center");
      p.texte(f,"h2",9,253,92,90,"Pa",16777215,10,"center");
      p.texte(f,"h3",10,348,92,90,"Ra",16777215,10,"center");
      p.pilule(f,"tout",16,3,321,110,18,"Tout transférer",this,this.toutTransferer);
      f.attachMovie("KamaSymbol","kama",21,{_x:123,_y:324});
      p.texte(f,"cout",17,141,321,98,"Coût : " + this._cout,dofus.FmPanel.SOMBRE,10,"left",true);
      p.pilule(f,"annuler",18,241,321,100,18,"Annuler",p,p.fermerBanque);
   }
   function click(oEvent)
   {
      this._panel.fermerBanque();
   }
   function icone(mc,sNom,nProf,x,y,nTaille,oItem)
   {
      var ctr = mc.attachMovie("Container",sNom,nProf,{_x:x,_y:y,dragAndDrop:false,enabled:false,highlightRenderer:"",styleName:"none",showLabel:false,margin:1});
      ctr.setSize(nTaille,nTaille);
      ctr.contentData = oItem;
   }
   function dessinerLignes()
   {
      var p = this._panel;
      var nH = dofus.FmBanque.HAUT_LIGNE;
      var z = this._f.createEmptyMovieClip("zone",20);
      z._x = 3;
      z._y = dofus.FmBanque.Y_ZONE;
      this._contenu = z.createEmptyMovieClip("contenu",1);
      var masque = z.createEmptyMovieClip("masque",2);
      p.rect(masque,0,0,449,nH * dofus.FmBanque.VISIBLES,0);
      this._contenu.setMask(masque);
      var nRangs = Math.max(dofus.FmBanque.VISIBLES,this._lignes.length);
      var n = 0;
      while(n < nRangs)
      {
         var mc = this._contenu.createEmptyMovieClip("l" + n,n + 1);
         mc._y = n * nH;
         p.rect(mc,0,0,449,nH,n % 2 == 0 ? dofus.FmPanel.LIGNE_A : dofus.FmPanel.LIGNE_B);
         var l = this._lignes[n];
         if(l != undefined)
         {
            p.texte(mc,"eff",1,6,1,150,l.cur + " " + p.nom("e" + l.eff),26112,10,"left");
            if(l.max != 0)
            {
               p.texte(mc,"max",2,6,15,150,"Max : " + l.max,dofus.FmPanel.SOMBRE,9,"left");
            }
            var t = 0;
            while(t < 3)
            {
               if(l.runes[t].id > 0)
               {
                  this.cellule(mc,t,154 + t * 95,l.runes[t]);
               }
               t++;
            }
         }
         n++;
      }
      var nMax = this._lignes.length - dofus.FmBanque.VISIBLES;
      if(nMax > 0)
      {
         this._sb = this._f.attachMovie("ScrollBar","sb",22,{styleName:"BrownScrollBar"});
         this._sb.setSize(nH * dofus.FmBanque.VISIBLES);
         this._sb._x = 452 - this._sb.width;
         this._sb._y = dofus.FmBanque.Y_ZONE;
         this._sb.setScrollProperties(dofus.FmBanque.VISIBLES * nMax / this._lignes.length,0,nMax);
         this._sb.scrollPosition = 0;
         this._sb.addEventListener("scroll",this);
      }
   }
   function scroll(oEvent)
   {
      this._cible = (- this._sb.scrollPosition) * dofus.FmBanque.HAUT_LIGNE;
      if(this._contenu.onEnterFrame != undefined)
      {
         return undefined;
      }
      var banque = this;
      this._contenu.onEnterFrame = function()
      {
         var nReste = banque._cible - this._y;
         if(Math.abs(nReste) < 1)
         {
            this._y = banque._cible;
            delete this.onEnterFrame;
         }
         else
         {
            this._y += nReste * 0.45;
         }
      };
   }
   function molette(nDelta)
   {
      if(this._sb != undefined)
      {
         this._sb.scrollPosition = this._sb.scrollPosition + (nDelta <= 0 ? 1 : -1);
      }
   }
   function cellule(mc,t,x,r)
   {
      var p = this._panel;
      p.rond(mc,x,5,24,24,1,14407359);
      this.icone(mc,"i" + t,10 + t,x,5,24,new dofus.datacenter.Item(0,r.id,1));
      mc.createTextField("q" + t,20 + t,x + 28,2,32,16);
      var tf = mc["q" + t];
      tf.type = "input";
      tf.background = true;
      tf.backgroundColor = 15460569;
      var fmt = new TextFormat();
      fmt.font = "Verdana";
      fmt.size = 10;
      fmt.color = 3355443;
      tf.setNewTextFormat(fmt);
      tf.restrict = "0-9";
      tf.maxChars = 5;
      tf.text = "";
      var banque = this;
      tf.onChanged = function()
      {
         var n = Math.min(r.banque,Number(this.text));
         if(this.text != "" && String(n) != this.text)
         {
            this.text = String(n);
         }
         banque._saisie[r.id] = n;
         banque.majPied();
      };
      // 33 unites de large jusqu'a l'image suivante : les grands nombres sont ecrits plus petit
      var bCourt = r.banque < 1000;
      var nTaille = bCourt ? 10 : r.banque < 10000 ? 9 : 8;
      p.texte(mc,"b" + t,30 + t,x + 61,bCourt ? 1 : 2,40,"/ " + (r.banque > 99999 ? Math.floor(r.banque / 1000) + "k" : r.banque),dofus.FmPanel.SOMBRE,nTaille,"left",bCourt);
      p.texte(mc,"s" + t,40 + t,x + 28,17,60,"Inv. " + r.sac,dofus.FmPanel.SOMBRE,9,"left");
   }
   function total()
   {
      var n = 0;
      var k;
      for(k in this._saisie)
      {
         n += this._saisie[k];
      }
      return n;
   }
   function majPied()
   {
      var n = this.total();
      this._f.compte.text = n + (n > 1 ? " runes" : " rune");
      var bActif = n > 0;
      if(this._actif != bActif)
      {
         this._actif = bActif;
         this._panel.pilule(this._f,"ok",19,350,321,102,18,"Transférer",this,this.transferer,bActif);
      }
   }
   function toutTransferer()
   {
      var i = 0;
      while(i < this._lignes.length)
      {
         var t = 0;
         while(t < 3)
         {
            var r = this._lignes[i].runes[t];
            if(r.id > 0 && r.banque > 0)
            {
               this._saisie[r.id] = r.banque;
            }
            t++;
         }
         i++;
      }
      if(this.total() > 0)
      {
         this.transferer();
      }
   }
   function transferer()
   {
      var a = [];
      var k;
      for(k in this._saisie)
      {
         if(this._saisie[k] > 0)
         {
            a.push(k + ":" + this._saisie[k]);
         }
      }
      this._panel.envoyer("T" + a.join(";")); // le serveur renvoie l'etat a jour
      this._panel.fermerBanque();
   }
}
