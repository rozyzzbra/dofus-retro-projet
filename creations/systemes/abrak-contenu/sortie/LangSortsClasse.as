// Sorts de classe reequilibres comme Abrak (serveur : creations\systemes\abrak-contenu\sorts_classe.py). Genere par lang_sorts.py : ne pas modifier a la main.
class dofus.LangSortsClasse
{
   static var _oFait = {};
   function LangSortsClasse()
   {
   }
   static function E(a, id, p1, p2, p3, t, de)
   {
      var _loc2_ = undefined;
      var _loc3_ = 0;
      while(a != undefined && a != null && _loc3_ < a.length)
      {
         if(a[_loc3_][0] == id)
         {
            _loc2_ = a[_loc3_].slice();
            break;
         }
         _loc3_ = _loc3_ + 1;
      }
      if(_loc2_ == undefined)
      {
         _loc2_ = [id,null,null,null,0,0,"",true,""];
      }
      _loc2_[0] = id;
      _loc2_[1] = p1;
      _loc2_[2] = p2;
      _loc2_[3] = p3;
      _loc2_[4] = t;
      if(de != "")
      {
         _loc2_[8] = de;
      }
      return _loc2_;
   }
   static function appliquer(sKey, o)
   {
      if(o == undefined || o == null || sKey != "S")
      {
         return undefined;
      }
      if(dofus.LangSortsClasse._oFait[sKey] == o)
      {
         return undefined;
      }
      dofus.LangSortsClasse._oFait[sKey] = o;
            if(o[12] != undefined)
            {
               if(o[12].l1 != undefined)
               {
                  o[12].l1[0] = [dofus.LangSortsClasse.E(o[12].l1[0],401,1505,1,3,1,"")];
                  o[12].l1[1] = null;
                  o[12].l1[2] = 3;
                  o[12].l1[3] = 0;
                  o[12].l1[4] = 4;
                  o[12].l1[5] = 0;
                  o[12].l1[14] = 0;
                  o[12].l1[15] = "Cc";
               }
               if(o[12].l2 != undefined)
               {
                  o[12].l2[0] = [dofus.LangSortsClasse.E(o[12].l2[0],401,1505,2,3,3,"")];
                  o[12].l2[1] = null;
                  o[12].l2[2] = 3;
                  o[12].l2[3] = 0;
                  o[12].l2[4] = 4;
                  o[12].l2[5] = 0;
                  o[12].l2[14] = 0;
                  o[12].l2[15] = "Cc";
               }
               if(o[12].l3 != undefined)
               {
                  o[12].l3[0] = [dofus.LangSortsClasse.E(o[12].l3[0],401,1505,3,3,3,"")];
                  o[12].l3[1] = null;
                  o[12].l3[2] = 3;
                  o[12].l3[3] = 0;
                  o[12].l3[4] = 4;
                  o[12].l3[5] = 0;
                  o[12].l3[14] = 0;
                  o[12].l3[15] = "Cc";
               }
               if(o[12].l4 != undefined)
               {
                  o[12].l4[0] = [dofus.LangSortsClasse.E(o[12].l4[0],401,1505,4,3,3,"")];
                  o[12].l4[1] = null;
                  o[12].l4[2] = 3;
                  o[12].l4[3] = 0;
                  o[12].l4[4] = 4;
                  o[12].l4[5] = 0;
                  o[12].l4[14] = 0;
                  o[12].l4[15] = "Cc";
               }
               if(o[12].l5 != undefined)
               {
                  o[12].l5[0] = [dofus.LangSortsClasse.E(o[12].l5[0],401,1505,5,3,3,"")];
                  o[12].l5[1] = null;
                  o[12].l5[2] = 3;
                  o[12].l5[3] = 0;
                  o[12].l5[4] = 4;
                  o[12].l5[5] = 0;
                  o[12].l5[14] = 0;
                  o[12].l5[15] = "Cc";
               }
               if(o[12].l6 != undefined)
               {
                  o[12].l6[0] = [dofus.LangSortsClasse.E(o[12].l6[0],401,1505,6,3,3,"")];
                  o[12].l6[1] = null;
                  o[12].l6[2] = 3;
                  o[12].l6[3] = 0;
                  o[12].l6[4] = 5;
                  o[12].l6[5] = 0;
                  o[12].l6[14] = 0;
                  o[12].l6[15] = "Cd";
               }
            }
            if(o[59] != undefined)
            {
               if(o[59].l1 != undefined)
               {
                  o[59].l1[0] = [dofus.LangSortsClasse.E(o[59].l1[0],108,100,null,null,0,"0d0+100"),dofus.LangSortsClasse.E(o[59].l1[0],140,1,null,null,1,""),dofus.LangSortsClasse.E(o[59].l1[0],950,null,null,40,4,""),dofus.LangSortsClasse.E(o[59].l1[0],108,200,null,null,0,"0d0+200")];
                  o[59].l1[1] = [dofus.LangSortsClasse.E(o[59].l1[1],108,80,null,null,0,"0d0+80"),dofus.LangSortsClasse.E(o[59].l1[1],140,1,null,null,0,""),dofus.LangSortsClasse.E(o[59].l1[1],950,null,null,40,4,""),dofus.LangSortsClasse.E(o[59].l1[1],108,220,null,null,0,"0d0+220")];
                  o[59].l1[2] = 7;
                  o[59].l1[3] = 1;
                  o[59].l1[4] = 5;
                  o[59].l1[5] = 50;
                  o[59].l1[14] = 10;
                  o[59].l1[15] = "PaPaC_PaPaPaC_Pa";
               }
               if(o[59].l2 != undefined)
               {
                  o[59].l2[0] = [dofus.LangSortsClasse.E(o[59].l2[0],108,100,null,null,0,"0d0+100"),dofus.LangSortsClasse.E(o[59].l2[0],140,1,null,null,1,""),dofus.LangSortsClasse.E(o[59].l2[0],950,null,null,40,4,""),dofus.LangSortsClasse.E(o[59].l2[0],108,210,null,null,0,"0d0+210")];
                  o[59].l2[1] = [dofus.LangSortsClasse.E(o[59].l2[1],108,80,null,null,0,"0d0+80"),dofus.LangSortsClasse.E(o[59].l2[1],140,1,null,null,0,""),dofus.LangSortsClasse.E(o[59].l2[1],950,null,null,40,4,""),dofus.LangSortsClasse.E(o[59].l2[1],108,230,null,null,0,"0d0+230")];
                  o[59].l2[2] = 7;
                  o[59].l2[3] = 1;
                  o[59].l2[4] = 5;
                  o[59].l2[5] = 50;
                  o[59].l2[14] = 9;
                  o[59].l2[15] = "PaPaC_PaPaPaC_Pa";
               }
               if(o[59].l3 != undefined)
               {
                  o[59].l3[0] = [dofus.LangSortsClasse.E(o[59].l3[0],108,100,null,null,0,"0d0+100"),dofus.LangSortsClasse.E(o[59].l3[0],140,1,null,null,1,""),dofus.LangSortsClasse.E(o[59].l3[0],950,null,null,40,4,""),dofus.LangSortsClasse.E(o[59].l3[0],108,220,null,null,0,"0d0+220")];
                  o[59].l3[1] = [dofus.LangSortsClasse.E(o[59].l3[1],108,80,null,null,0,"0d0+80"),dofus.LangSortsClasse.E(o[59].l3[1],140,1,null,null,0,""),dofus.LangSortsClasse.E(o[59].l3[1],950,null,null,40,4,""),dofus.LangSortsClasse.E(o[59].l3[1],108,240,null,null,0,"0d0+240")];
                  o[59].l3[2] = 7;
                  o[59].l3[3] = 1;
                  o[59].l3[4] = 5;
                  o[59].l3[5] = 50;
                  o[59].l3[14] = 8;
                  o[59].l3[15] = "PaPaC_PaPaPaC_Pa";
               }
               if(o[59].l4 != undefined)
               {
                  o[59].l4[0] = [dofus.LangSortsClasse.E(o[59].l4[0],108,100,null,null,0,"0d0+100"),dofus.LangSortsClasse.E(o[59].l4[0],140,1,null,null,1,""),dofus.LangSortsClasse.E(o[59].l4[0],950,null,null,40,4,""),dofus.LangSortsClasse.E(o[59].l4[0],108,230,null,null,0,"0d0+230")];
                  o[59].l4[1] = [dofus.LangSortsClasse.E(o[59].l4[1],108,80,null,null,0,"0d0+80"),dofus.LangSortsClasse.E(o[59].l4[1],140,1,null,null,0,""),dofus.LangSortsClasse.E(o[59].l4[1],950,null,null,40,4,""),dofus.LangSortsClasse.E(o[59].l4[1],108,250,null,null,0,"0d0+250")];
                  o[59].l4[2] = 7;
                  o[59].l4[3] = 1;
                  o[59].l4[4] = 5;
                  o[59].l4[5] = 50;
                  o[59].l4[14] = 7;
                  o[59].l4[15] = "PaPaC_PaPaPaC_Pa";
               }
               if(o[59].l5 != undefined)
               {
                  o[59].l5[0] = [dofus.LangSortsClasse.E(o[59].l5[0],108,100,null,null,0,"0d0+100"),dofus.LangSortsClasse.E(o[59].l5[0],140,1,null,null,1,""),dofus.LangSortsClasse.E(o[59].l5[0],950,null,null,40,4,""),dofus.LangSortsClasse.E(o[59].l5[0],108,240,null,null,0,"0d0+240")];
                  o[59].l5[1] = [dofus.LangSortsClasse.E(o[59].l5[1],108,80,null,null,0,"0d0+80"),dofus.LangSortsClasse.E(o[59].l5[1],140,1,null,null,0,""),dofus.LangSortsClasse.E(o[59].l5[1],950,null,null,40,4,""),dofus.LangSortsClasse.E(o[59].l5[1],108,260,null,null,0,"0d0+260")];
                  o[59].l5[2] = 7;
                  o[59].l5[3] = 1;
                  o[59].l5[4] = 5;
                  o[59].l5[5] = 50;
                  o[59].l5[14] = 6;
                  o[59].l5[15] = "PaPaC_PaPaPaC_Pa";
               }
               if(o[59].l6 != undefined)
               {
                  o[59].l6[0] = [dofus.LangSortsClasse.E(o[59].l6[0],108,100,null,null,0,"0d0+100"),dofus.LangSortsClasse.E(o[59].l6[0],140,1,null,null,1,""),dofus.LangSortsClasse.E(o[59].l6[0],950,null,null,40,4,""),dofus.LangSortsClasse.E(o[59].l6[0],108,260,null,null,0,"0d0+260")];
                  o[59].l6[1] = [dofus.LangSortsClasse.E(o[59].l6[1],108,80,null,null,0,"0d0+80"),dofus.LangSortsClasse.E(o[59].l6[1],140,1,null,null,0,""),dofus.LangSortsClasse.E(o[59].l6[1],950,null,null,40,4,""),dofus.LangSortsClasse.E(o[59].l6[1],108,280,null,null,0,"0d0+280")];
                  o[59].l6[2] = 7;
                  o[59].l6[3] = 1;
                  o[59].l6[4] = 5;
                  o[59].l6[5] = 50;
                  o[59].l6[14] = 5;
                  o[59].l6[15] = "PaPaC_PaPaPaC_Pa";
               }
            }
            if(o[89] != undefined)
            {
               if(o[89].l1 != undefined)
               {
                  o[89].l1[0] = [dofus.LangSortsClasse.E(o[89].l1[0],111,1,null,null,2,"0d0+1"),dofus.LangSortsClasse.E(o[89].l1[0],101,2,null,null,1,"0d0+2"),dofus.LangSortsClasse.E(o[89].l1[0],666,null,null,null,0,""),dofus.LangSortsClasse.E(o[89].l1[0],120,1,null,null,0,"0d0+1")];
                  o[89].l1[1] = null;
                  o[89].l1[2] = 6;
                  o[89].l1[3] = 0;
                  o[89].l1[4] = 0;
                  o[89].l1[5] = 0;
                  o[89].l1[14] = 5;
                  o[89].l1[15] = "XcPaPaPa";
               }
               if(o[89].l2 != undefined)
               {
                  o[89].l2[0] = [dofus.LangSortsClasse.E(o[89].l2[0],111,1,null,null,2,"0d0+1"),dofus.LangSortsClasse.E(o[89].l2[0],101,2,null,null,1,"0d0+2"),dofus.LangSortsClasse.E(o[89].l2[0],666,null,null,null,0,""),dofus.LangSortsClasse.E(o[89].l2[0],120,1,null,null,0,"0d0+1")];
                  o[89].l2[1] = null;
                  o[89].l2[2] = 5;
                  o[89].l2[3] = 0;
                  o[89].l2[4] = 0;
                  o[89].l2[5] = 0;
                  o[89].l2[14] = 4;
                  o[89].l2[15] = "XcPaPaPa";
               }
               if(o[89].l3 != undefined)
               {
                  o[89].l3[0] = [dofus.LangSortsClasse.E(o[89].l3[0],111,1,2,null,2,"1d2+0"),dofus.LangSortsClasse.E(o[89].l3[0],101,2,null,null,1,"0d0+2"),dofus.LangSortsClasse.E(o[89].l3[0],666,null,null,null,0,""),dofus.LangSortsClasse.E(o[89].l3[0],120,1,null,null,0,"0d0+1")];
                  o[89].l3[1] = null;
                  o[89].l3[2] = 4;
                  o[89].l3[3] = 0;
                  o[89].l3[4] = 0;
                  o[89].l3[5] = 0;
                  o[89].l3[14] = 4;
                  o[89].l3[15] = "XcPaPaPa";
               }
               if(o[89].l4 != undefined)
               {
                  o[89].l4[0] = [dofus.LangSortsClasse.E(o[89].l4[0],111,1,2,null,2,"1d2+0"),dofus.LangSortsClasse.E(o[89].l4[0],101,2,null,null,1,"0d0+2"),dofus.LangSortsClasse.E(o[89].l4[0],666,null,null,null,0,""),dofus.LangSortsClasse.E(o[89].l4[0],120,1,null,null,0,"0d0+1")];
                  o[89].l4[1] = null;
                  o[89].l4[2] = 3;
                  o[89].l4[3] = 0;
                  o[89].l4[4] = 0;
                  o[89].l4[5] = 0;
                  o[89].l4[14] = 4;
                  o[89].l4[15] = "XcPaPaPa";
               }
               if(o[89].l5 != undefined)
               {
                  o[89].l5[0] = [dofus.LangSortsClasse.E(o[89].l5[0],111,2,null,null,2,"0d0+2"),dofus.LangSortsClasse.E(o[89].l5[0],101,3,null,null,1,"0d0+3"),dofus.LangSortsClasse.E(o[89].l5[0],666,null,null,null,0,""),dofus.LangSortsClasse.E(o[89].l5[0],120,1,null,null,0,"0d0+1")];
                  o[89].l5[1] = null;
                  o[89].l5[2] = 2;
                  o[89].l5[3] = 0;
                  o[89].l5[4] = 0;
                  o[89].l5[5] = 0;
                  o[89].l5[14] = 3;
                  o[89].l5[15] = "XcPaPaPa";
               }
               if(o[89].l6 != undefined)
               {
                  o[89].l6[0] = [dofus.LangSortsClasse.E(o[89].l6[0],111,2,null,null,2,"0d0+2"),dofus.LangSortsClasse.E(o[89].l6[0],101,2,null,null,1,"0d0+2"),dofus.LangSortsClasse.E(o[89].l6[0],666,null,null,null,0,""),dofus.LangSortsClasse.E(o[89].l6[0],120,1,null,null,0,"0d0+1")];
                  o[89].l6[1] = null;
                  o[89].l6[2] = 2;
                  o[89].l6[3] = 0;
                  o[89].l6[4] = 0;
                  o[89].l6[5] = 0;
                  o[89].l6[14] = 3;
                  o[89].l6[15] = "XdPaPaPa";
               }
            }
            if(o[106] != undefined)
            {
               if(o[106].l1 != undefined)
               {
                  o[106].l1[0] = [dofus.LangSortsClasse.E(o[106].l1[0],138,100,null,null,2,"0d0+100"),dofus.LangSortsClasse.E(o[106].l1[0],89,1,5,null,0,"1d5+0")];
                  o[106].l1[1] = [dofus.LangSortsClasse.E(o[106].l1[1],138,200,null,null,3,"0d0+200")];
                  o[106].l1[2] = 6;
                  o[106].l1[3] = 0;
                  o[106].l1[4] = 1;
                  o[106].l1[5] = 50;
                  o[106].l1[14] = 5;
                  o[106].l1[15] = "PaPaPa";
               }
               if(o[106].l2 != undefined)
               {
                  o[106].l2[0] = [dofus.LangSortsClasse.E(o[106].l2[0],138,100,null,null,2,"0d0+100"),dofus.LangSortsClasse.E(o[106].l2[0],89,1,5,null,0,"1d5+0")];
                  o[106].l2[1] = [dofus.LangSortsClasse.E(o[106].l2[1],138,200,null,null,3,"0d0+200")];
                  o[106].l2[2] = 5;
                  o[106].l2[3] = 0;
                  o[106].l2[4] = 1;
                  o[106].l2[5] = 50;
                  o[106].l2[14] = 5;
                  o[106].l2[15] = "PaPaPa";
               }
               if(o[106].l3 != undefined)
               {
                  o[106].l3[0] = [dofus.LangSortsClasse.E(o[106].l3[0],138,100,null,null,2,"0d0+100"),dofus.LangSortsClasse.E(o[106].l3[0],89,1,5,null,0,"1d5+0")];
                  o[106].l3[1] = [dofus.LangSortsClasse.E(o[106].l3[1],138,200,null,null,3,"0d0+200")];
                  o[106].l3[2] = 4;
                  o[106].l3[3] = 0;
                  o[106].l3[4] = 1;
                  o[106].l3[5] = 50;
                  o[106].l3[14] = 5;
                  o[106].l3[15] = "PaPaPa";
               }
               if(o[106].l4 != undefined)
               {
                  o[106].l4[0] = [dofus.LangSortsClasse.E(o[106].l4[0],138,100,null,null,2,"0d0+100"),dofus.LangSortsClasse.E(o[106].l4[0],89,1,5,null,0,"1d5+0")];
                  o[106].l4[1] = [dofus.LangSortsClasse.E(o[106].l4[1],138,200,null,null,3,"0d0+200")];
                  o[106].l4[2] = 3;
                  o[106].l4[3] = 0;
                  o[106].l4[4] = 1;
                  o[106].l4[5] = 50;
                  o[106].l4[14] = 5;
                  o[106].l4[15] = "PaPaPa";
               }
               if(o[106].l5 != undefined)
               {
                  o[106].l5[0] = [dofus.LangSortsClasse.E(o[106].l5[0],138,100,null,null,2,"0d0+100"),dofus.LangSortsClasse.E(o[106].l5[0],89,1,5,null,0,"1d5+0")];
                  o[106].l5[1] = [dofus.LangSortsClasse.E(o[106].l5[1],138,200,null,null,3,"0d0+200")];
                  o[106].l5[2] = 2;
                  o[106].l5[3] = 0;
                  o[106].l5[4] = 1;
                  o[106].l5[5] = 50;
                  o[106].l5[14] = 5;
                  o[106].l5[15] = "PaPaPa";
               }
               if(o[106].l6 != undefined)
               {
                  o[106].l6[0] = [dofus.LangSortsClasse.E(o[106].l6[0],138,100,null,null,2,"0d0+100"),dofus.LangSortsClasse.E(o[106].l6[0],89,1,5,null,0,"1d5+0")];
                  o[106].l6[1] = [dofus.LangSortsClasse.E(o[106].l6[1],138,200,null,null,3,"0d0+200")];
                  o[106].l6[2] = 2;
                  o[106].l6[3] = 0;
                  o[106].l6[4] = 1;
                  o[106].l6[5] = 50;
                  o[106].l6[14] = 4;
                  o[106].l6[15] = "PaPaPa";
               }
            }
            if(o[145] != undefined)
            {
               if(o[145].l1 != undefined)
               {
                  o[145].l1[0] = [dofus.LangSortsClasse.E(o[145].l1[0],98,6,14,null,0,"1d9+5"),dofus.LangSortsClasse.E(o[145].l1[0],112,1,null,null,3,"0d0+1")];
                  o[145].l1[1] = [dofus.LangSortsClasse.E(o[145].l1[1],98,16,null,null,0,"0d0+16"),dofus.LangSortsClasse.E(o[145].l1[1],112,2,null,null,3,"0d0+2")];
                  o[145].l1[2] = 5;
                  o[145].l1[3] = 0;
                  o[145].l1[4] = 0;
                  o[145].l1[5] = 40;
                  o[145].l1[14] = 0;
                  o[145].l1[15] = "XbXbXb";
               }
               if(o[145].l2 != undefined)
               {
                  o[145].l2[0] = [dofus.LangSortsClasse.E(o[145].l2[0],98,7,15,null,0,"1d9+6"),dofus.LangSortsClasse.E(o[145].l2[0],112,1,null,null,3,"0d0+1")];
                  o[145].l2[1] = [dofus.LangSortsClasse.E(o[145].l2[1],98,17,null,null,0,"0d0+17"),dofus.LangSortsClasse.E(o[145].l2[1],112,2,null,null,3,"0d0+2")];
                  o[145].l2[2] = 5;
                  o[145].l2[3] = 0;
                  o[145].l2[4] = 0;
                  o[145].l2[5] = 40;
                  o[145].l2[14] = 0;
                  o[145].l2[15] = "XbXbXb";
               }
               if(o[145].l3 != undefined)
               {
                  o[145].l3[0] = [dofus.LangSortsClasse.E(o[145].l3[0],98,8,16,null,0,"1d9+7"),dofus.LangSortsClasse.E(o[145].l3[0],112,2,null,null,3,"0d0+2")];
                  o[145].l3[1] = [dofus.LangSortsClasse.E(o[145].l3[1],98,18,null,null,0,"0d0+18"),dofus.LangSortsClasse.E(o[145].l3[1],112,3,null,null,3,"0d0+3")];
                  o[145].l3[2] = 5;
                  o[145].l3[3] = 0;
                  o[145].l3[4] = 0;
                  o[145].l3[5] = 40;
                  o[145].l3[14] = 0;
                  o[145].l3[15] = "XbXbXb";
               }
               if(o[145].l4 != undefined)
               {
                  o[145].l4[0] = [dofus.LangSortsClasse.E(o[145].l4[0],98,9,17,null,0,"1d9+8"),dofus.LangSortsClasse.E(o[145].l4[0],112,2,null,null,3,"0d0+2")];
                  o[145].l4[1] = [dofus.LangSortsClasse.E(o[145].l4[1],98,19,null,null,0,"0d0+19"),dofus.LangSortsClasse.E(o[145].l4[1],112,3,null,null,3,"0d0+3")];
                  o[145].l4[2] = 5;
                  o[145].l4[3] = 0;
                  o[145].l4[4] = 0;
                  o[145].l4[5] = 40;
                  o[145].l4[14] = 0;
                  o[145].l4[15] = "XbXbXb";
               }
               if(o[145].l5 != undefined)
               {
                  o[145].l5[0] = [dofus.LangSortsClasse.E(o[145].l5[0],98,10,18,null,0,"1d9+9"),dofus.LangSortsClasse.E(o[145].l5[0],112,2,null,null,3,"0d0+2")];
                  o[145].l5[1] = [dofus.LangSortsClasse.E(o[145].l5[1],98,20,null,null,0,"0d0+20"),dofus.LangSortsClasse.E(o[145].l5[1],112,3,null,null,3,"0d0+3")];
                  o[145].l5[2] = 4;
                  o[145].l5[3] = 0;
                  o[145].l5[4] = 0;
                  o[145].l5[5] = 40;
                  o[145].l5[14] = 0;
                  o[145].l5[15] = "XbXbXb";
               }
               if(o[145].l6 != undefined)
               {
                  o[145].l6[0] = [dofus.LangSortsClasse.E(o[145].l6[0],98,12,20,null,0,"1d9+11"),dofus.LangSortsClasse.E(o[145].l6[0],112,3,null,null,3,"0d0+3")];
                  o[145].l6[1] = [dofus.LangSortsClasse.E(o[145].l6[1],98,22,null,null,0,"0d0+22"),dofus.LangSortsClasse.E(o[145].l6[1],112,4,null,null,3,"0d0+4")];
                  o[145].l6[2] = 3;
                  o[145].l6[3] = 0;
                  o[145].l6[4] = 0;
                  o[145].l6[5] = 40;
                  o[145].l6[14] = 0;
                  o[145].l6[15] = "XbXbXb";
               }
            }
            if(o[170] != undefined)
            {
               if(o[170].l1 != undefined)
               {
                  o[170].l1[0] = [dofus.LangSortsClasse.E(o[170].l1[0],96,3,4,null,0,"1d2+2"),dofus.LangSortsClasse.E(o[170].l1[0],77,1,null,null,1,"0d0+1")];
                  o[170].l1[1] = [dofus.LangSortsClasse.E(o[170].l1[1],96,4,5,null,0,"1d2+3"),dofus.LangSortsClasse.E(o[170].l1[1],77,1,null,null,0,"0d0+1")];
                  o[170].l1[2] = 2;
                  o[170].l1[3] = 1;
                  o[170].l1[4] = 5;
                  o[170].l1[5] = 40;
                  o[170].l1[14] = 0;
                  o[170].l1[15] = "PaPaPaPa";
               }
               if(o[170].l2 != undefined)
               {
                  o[170].l2[0] = [dofus.LangSortsClasse.E(o[170].l2[0],96,4,5,null,0,"1d2+3"),dofus.LangSortsClasse.E(o[170].l2[0],77,1,null,null,1,"0d0+1")];
                  o[170].l2[1] = [dofus.LangSortsClasse.E(o[170].l2[1],96,5,6,null,0,"1d2+4"),dofus.LangSortsClasse.E(o[170].l2[1],77,1,null,null,0,"0d0+1")];
                  o[170].l2[2] = 2;
                  o[170].l2[3] = 1;
                  o[170].l2[4] = 6;
                  o[170].l2[5] = 40;
                  o[170].l2[14] = 0;
                  o[170].l2[15] = "PaPaPaPa";
               }
               if(o[170].l3 != undefined)
               {
                  o[170].l3[0] = [dofus.LangSortsClasse.E(o[170].l3[0],96,5,6,null,0,"1d2+4"),dofus.LangSortsClasse.E(o[170].l3[0],77,1,null,null,1,"0d0+1")];
                  o[170].l3[1] = [dofus.LangSortsClasse.E(o[170].l3[1],96,6,7,null,0,"1d2+5"),dofus.LangSortsClasse.E(o[170].l3[1],77,1,null,null,0,"0d0+1")];
                  o[170].l3[2] = 2;
                  o[170].l3[3] = 1;
                  o[170].l3[4] = 7;
                  o[170].l3[5] = 40;
                  o[170].l3[14] = 0;
                  o[170].l3[15] = "PaPaPaPa";
               }
               if(o[170].l4 != undefined)
               {
                  o[170].l4[0] = [dofus.LangSortsClasse.E(o[170].l4[0],96,6,7,null,0,"1d2+5"),dofus.LangSortsClasse.E(o[170].l4[0],77,1,null,null,1,"0d0+1")];
                  o[170].l4[1] = [dofus.LangSortsClasse.E(o[170].l4[1],96,9,10,null,0,"1d2+8"),dofus.LangSortsClasse.E(o[170].l4[1],77,1,null,null,0,"0d0+1")];
                  o[170].l4[2] = 2;
                  o[170].l4[3] = 1;
                  o[170].l4[4] = 8;
                  o[170].l4[5] = 40;
                  o[170].l4[14] = 0;
                  o[170].l4[15] = "PaPaPaPa";
               }
               if(o[170].l5 != undefined)
               {
                  o[170].l5[0] = [dofus.LangSortsClasse.E(o[170].l5[0],96,7,8,null,0,"1d2+6"),dofus.LangSortsClasse.E(o[170].l5[0],77,1,null,null,1,"0d0+1")];
                  o[170].l5[1] = [dofus.LangSortsClasse.E(o[170].l5[1],96,10,11,null,0,"1d2+9"),dofus.LangSortsClasse.E(o[170].l5[1],77,1,null,null,0,"0d0+1")];
                  o[170].l5[2] = 2;
                  o[170].l5[3] = 1;
                  o[170].l5[4] = 9;
                  o[170].l5[5] = 40;
                  o[170].l5[14] = 0;
                  o[170].l5[15] = "PaPaPaPa";
               }
               if(o[170].l6 != undefined)
               {
                  o[170].l6[0] = [dofus.LangSortsClasse.E(o[170].l6[0],96,9,10,null,0,"1d2+8"),dofus.LangSortsClasse.E(o[170].l6[0],77,1,null,null,1,"0d0+1")];
                  o[170].l6[1] = [dofus.LangSortsClasse.E(o[170].l6[1],96,12,13,null,0,"1d2+11"),dofus.LangSortsClasse.E(o[170].l6[1],77,1,null,null,0,"0d0+1")];
                  o[170].l6[2] = 2;
                  o[170].l6[3] = 1;
                  o[170].l6[4] = 10;
                  o[170].l6[5] = 40;
                  o[170].l6[14] = 0;
                  o[170].l6[15] = "PaPaPaPa";
               }
            }
            if(o[441] != undefined)
            {
               if(o[441].l1 != undefined)
               {
                  o[441].l1[0] = [dofus.LangSortsClasse.E(o[441].l1[0],788,125,60,2,2,""),dofus.LangSortsClasse.E(o[441].l1[0],950,null,null,42,2,"")];
                  o[441].l1[1] = [dofus.LangSortsClasse.E(o[441].l1[1],788,125,70,2,2,""),dofus.LangSortsClasse.E(o[441].l1[1],950,null,null,42,2,"")];
                  o[441].l1[2] = 3;
                  o[441].l1[3] = 0;
                  o[441].l1[4] = 0;
                  o[441].l1[5] = 45;
                  o[441].l1[14] = 4;
                  o[441].l1[15] = "PaPaPaPa";
               }
               if(o[441].l2 != undefined)
               {
                  o[441].l2[0] = [dofus.LangSortsClasse.E(o[441].l2[0],788,125,80,2,2,""),dofus.LangSortsClasse.E(o[441].l2[0],950,null,null,42,2,"")];
                  o[441].l2[1] = [dofus.LangSortsClasse.E(o[441].l2[1],788,125,90,2,2,""),dofus.LangSortsClasse.E(o[441].l2[1],950,null,null,42,2,"")];
                  o[441].l2[2] = 3;
                  o[441].l2[3] = 0;
                  o[441].l2[4] = 0;
                  o[441].l2[5] = 45;
                  o[441].l2[14] = 4;
                  o[441].l2[15] = "PaPaPaPa";
               }
               if(o[441].l3 != undefined)
               {
                  o[441].l3[0] = [dofus.LangSortsClasse.E(o[441].l3[0],788,125,100,2,2,""),dofus.LangSortsClasse.E(o[441].l3[0],950,null,null,42,2,"")];
                  o[441].l3[1] = [dofus.LangSortsClasse.E(o[441].l3[1],788,125,110,2,2,""),dofus.LangSortsClasse.E(o[441].l3[1],950,null,null,42,2,"")];
                  o[441].l3[2] = 3;
                  o[441].l3[3] = 0;
                  o[441].l3[4] = 0;
                  o[441].l3[5] = 45;
                  o[441].l3[14] = 4;
                  o[441].l3[15] = "PaPaPaPa";
               }
               if(o[441].l4 != undefined)
               {
                  o[441].l4[0] = [dofus.LangSortsClasse.E(o[441].l4[0],788,125,120,2,2,""),dofus.LangSortsClasse.E(o[441].l4[0],950,null,null,42,2,"")];
                  o[441].l4[1] = [dofus.LangSortsClasse.E(o[441].l4[1],788,125,130,2,2,""),dofus.LangSortsClasse.E(o[441].l4[1],950,null,null,42,2,"")];
                  o[441].l4[2] = 3;
                  o[441].l4[3] = 0;
                  o[441].l4[4] = 0;
                  o[441].l4[5] = 45;
                  o[441].l4[14] = 4;
                  o[441].l4[15] = "PaPaPaPa";
               }
               if(o[441].l5 != undefined)
               {
                  o[441].l5[0] = [dofus.LangSortsClasse.E(o[441].l5[0],788,125,140,2,2,""),dofus.LangSortsClasse.E(o[441].l5[0],950,null,null,42,2,"")];
                  o[441].l5[1] = [dofus.LangSortsClasse.E(o[441].l5[1],788,125,150,2,2,""),dofus.LangSortsClasse.E(o[441].l5[1],950,null,null,42,2,"")];
                  o[441].l5[2] = 3;
                  o[441].l5[3] = 0;
                  o[441].l5[4] = 0;
                  o[441].l5[5] = 45;
                  o[441].l5[14] = 4;
                  o[441].l5[15] = "PaPaPaPa";
               }
               if(o[441].l6 != undefined)
               {
                  o[441].l6[0] = [dofus.LangSortsClasse.E(o[441].l6[0],788,125,200,2,2,""),dofus.LangSortsClasse.E(o[441].l6[0],950,null,null,42,2,"")];
                  o[441].l6[1] = [dofus.LangSortsClasse.E(o[441].l6[1],788,125,220,2,2,""),dofus.LangSortsClasse.E(o[441].l6[1],950,null,null,42,2,"")];
                  o[441].l6[2] = 3;
                  o[441].l6[3] = 0;
                  o[441].l6[4] = 0;
                  o[441].l6[5] = 45;
                  o[441].l6[14] = 4;
                  o[441].l6[15] = "PaPaPaPa";
               }
            }
            if(o[140] != undefined)
            {
               if(o[140].l1 != undefined)
               {
                  o[140].l1[0] = [dofus.LangSortsClasse.E(o[140].l1[0],108,101,200,null,0,"1d100+100")];
                  o[140].l1[1] = [dofus.LangSortsClasse.E(o[140].l1[1],108,301,null,null,0,"0d0+301")];
                  o[140].l1[2] = 8;
                  o[140].l1[3] = 0;
                  o[140].l1[4] = 4;
                  o[140].l1[5] = 50;
                  o[140].l1[14] = 10;
                  o[140].l1[15] = "PaPa";
               }
               if(o[140].l2 != undefined)
               {
                  o[140].l2[0] = [dofus.LangSortsClasse.E(o[140].l2[0],108,101,200,null,0,"1d100+100")];
                  o[140].l2[1] = [dofus.LangSortsClasse.E(o[140].l2[1],108,301,null,null,0,"0d0+301")];
                  o[140].l2[2] = 7;
                  o[140].l2[3] = 0;
                  o[140].l2[4] = 5;
                  o[140].l2[5] = 50;
                  o[140].l2[14] = 10;
                  o[140].l2[15] = "PaPa";
               }
               if(o[140].l3 != undefined)
               {
                  o[140].l3[0] = [dofus.LangSortsClasse.E(o[140].l3[0],108,151,250,null,0,"1d100+150")];
                  o[140].l3[1] = [dofus.LangSortsClasse.E(o[140].l3[1],108,351,null,null,0,"0d0+351")];
                  o[140].l3[2] = 7;
                  o[140].l3[3] = 0;
                  o[140].l3[4] = 5;
                  o[140].l3[5] = 50;
                  o[140].l3[14] = 10;
                  o[140].l3[15] = "PaPa";
               }
               if(o[140].l4 != undefined)
               {
                  o[140].l4[0] = [dofus.LangSortsClasse.E(o[140].l4[0],108,201,300,null,0,"1d100+200")];
                  o[140].l4[1] = [dofus.LangSortsClasse.E(o[140].l4[1],108,451,null,null,0,"0d0+451")];
                  o[140].l4[2] = 7;
                  o[140].l4[3] = 0;
                  o[140].l4[4] = 5;
                  o[140].l4[5] = 50;
                  o[140].l4[14] = 10;
                  o[140].l4[15] = "PaPa";
               }
               if(o[140].l5 != undefined)
               {
                  o[140].l5[0] = [dofus.LangSortsClasse.E(o[140].l5[0],108,301,400,null,0,"1d100+300")];
                  o[140].l5[1] = [dofus.LangSortsClasse.E(o[140].l5[1],108,651,null,null,0,"0d0+651")];
                  o[140].l5[2] = 6;
                  o[140].l5[3] = 0;
                  o[140].l5[4] = 6;
                  o[140].l5[5] = 50;
                  o[140].l5[14] = 7;
                  o[140].l5[15] = "PaPa";
               }
               if(o[140].l6 != undefined)
               {
                  o[140].l6[0] = [dofus.LangSortsClasse.E(o[140].l6[0],108,401,500,null,0,"1d100+400")];
                  o[140].l6[1] = [dofus.LangSortsClasse.E(o[140].l6[1],108,851,null,null,0,"0d0+851")];
                  o[140].l6[2] = 4;
                  o[140].l6[3] = 0;
                  o[140].l6[4] = 7;
                  o[140].l6[5] = 45;
                  o[140].l6[14] = 7;
                  o[140].l6[15] = "PaPa";
               }
            }
            if(o[138] != undefined)
            {
               if(o[138].l1 != undefined)
               {
                  o[138].l1[0] = [dofus.LangSortsClasse.E(o[138].l1[0],101,3,null,null,0,"0d0+3"),dofus.LangSortsClasse.E(o[138].l1[0],101,3,null,null,1,"0d0+3")];
                  o[138].l1[1] = [dofus.LangSortsClasse.E(o[138].l1[1],101,4,null,null,0,"0d0+4"),dofus.LangSortsClasse.E(o[138].l1[1],101,4,null,null,1,"0d0+4")];
                  o[138].l1[2] = 6;
                  o[138].l1[3] = 0;
                  o[138].l1[4] = 1;
                  o[138].l1[5] = 50;
                  o[138].l1[14] = 3;
                  o[138].l1[15] = "CcCcCcCc";
               }
               if(o[138].l2 != undefined)
               {
                  o[138].l2[0] = [dofus.LangSortsClasse.E(o[138].l2[0],101,3,null,null,1,"0d0+3"),dofus.LangSortsClasse.E(o[138].l2[0],101,3,null,null,0,"0d0+3")];
                  o[138].l2[1] = [dofus.LangSortsClasse.E(o[138].l2[1],101,4,null,null,0,"0d0+4"),dofus.LangSortsClasse.E(o[138].l2[1],101,4,null,null,1,"0d0+4")];
                  o[138].l2[2] = 5;
                  o[138].l2[3] = 0;
                  o[138].l2[4] = 1;
                  o[138].l2[5] = 50;
                  o[138].l2[14] = 3;
                  o[138].l2[15] = "CcCcCcCc";
               }
               if(o[138].l3 != undefined)
               {
                  o[138].l3[0] = [dofus.LangSortsClasse.E(o[138].l3[0],101,4,null,null,1,"0d0+4"),dofus.LangSortsClasse.E(o[138].l3[0],101,4,null,null,0,"0d0+4")];
                  o[138].l3[1] = [dofus.LangSortsClasse.E(o[138].l3[1],101,5,null,null,0,"0d0+5"),dofus.LangSortsClasse.E(o[138].l3[1],101,5,null,null,1,"0d0+5")];
                  o[138].l3[2] = 5;
                  o[138].l3[3] = 0;
                  o[138].l3[4] = 1;
                  o[138].l3[5] = 50;
                  o[138].l3[14] = 3;
                  o[138].l3[15] = "CcCcCcCc";
               }
               if(o[138].l4 != undefined)
               {
                  o[138].l4[0] = [dofus.LangSortsClasse.E(o[138].l4[0],101,4,null,null,1,"0d0+4"),dofus.LangSortsClasse.E(o[138].l4[0],101,4,null,null,0,"0d0+4")];
                  o[138].l4[1] = [dofus.LangSortsClasse.E(o[138].l4[1],101,5,null,null,0,"0d0+5"),dofus.LangSortsClasse.E(o[138].l4[1],101,5,null,null,1,"0d0+5")];
                  o[138].l4[2] = 5;
                  o[138].l4[3] = 0;
                  o[138].l4[4] = 1;
                  o[138].l4[5] = 50;
                  o[138].l4[14] = 3;
                  o[138].l4[15] = "CdCdCdCd";
               }
               if(o[138].l5 != undefined)
               {
                  o[138].l5[0] = [dofus.LangSortsClasse.E(o[138].l5[0],101,5,null,null,1,"0d0+5"),dofus.LangSortsClasse.E(o[138].l5[0],101,5,null,null,0,"0d0+5")];
                  o[138].l5[1] = [dofus.LangSortsClasse.E(o[138].l5[1],101,6,null,null,0,"0d0+6"),dofus.LangSortsClasse.E(o[138].l5[1],101,6,null,null,1,"0d0+6")];
                  o[138].l5[2] = 4;
                  o[138].l5[3] = 0;
                  o[138].l5[4] = 1;
                  o[138].l5[5] = 50;
                  o[138].l5[14] = 3;
                  o[138].l5[15] = "CdCdCdCd";
               }
               if(o[138].l6 != undefined)
               {
                  o[138].l6[0] = [dofus.LangSortsClasse.E(o[138].l6[0],101,5,null,null,1,"0d0+5"),dofus.LangSortsClasse.E(o[138].l6[0],101,5,null,null,0,"0d0+5")];
                  o[138].l6[1] = [dofus.LangSortsClasse.E(o[138].l6[1],101,6,null,null,0,"0d0+6"),dofus.LangSortsClasse.E(o[138].l6[1],101,6,null,null,1,"0d0+6")];
                  o[138].l6[2] = 3;
                  o[138].l6[3] = 0;
                  o[138].l6[4] = 1;
                  o[138].l6[5] = 45;
                  o[138].l6[14] = 3;
                  o[138].l6[15] = "CeCeCeCe";
               }
            }
   }
}
