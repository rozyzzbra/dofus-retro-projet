// Antre d'Hell Mina comme Abrak : salles 32440-32444 (sous-zone 872), boss Hell Mina, sorts, objets, panoplie, recettes, gardien.
// Genere par C:\DofusLocal\creations\donjons\hell-mina\generer.py : ne pas modifier a la main. Appele par DofusTranslator.getValueFromSOXtra.
class dofus.LangHellMina
{
   static var _oFait = {};
   function LangHellMina()
   {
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
   static function appliquer(sKey, o)
   {
      if(o == undefined || o == null)
      {
         return undefined;
      }
      if(dofus.LangHellMina._oFait[sKey] == o)
      {
         return undefined;
      }
      dofus.LangHellMina._oFait[sKey] = o;
      switch(sKey)
      {
         case "M":
            o[10224] = {n:"Hell Mina",nn:"HELL MINA",g:9690,b:8,a:-1,k:false,d:true,s:true,e:true,colors:{acc:"0,0,0,0",c1:-1,c2:-1,c3:-1},spawn:{a:[],sa:[]},g1:{l:400,r:[-17,17,29,24,24,190,190],e:true,lp:15900,ap:12,mp:6,i:15000,s:[{i:9750,l:1},{i:9749,l:1},{i:9752,l:1},{i:9748,l:1},{i:9751,l:1},{i:9747,l:1}]},g2:{l:400,r:[-17,17,29,24,24,190,190],e:true,lp:15900,ap:12,mp:6,i:15000,s:[{i:9750,l:1},{i:9749,l:1},{i:9752,l:1},{i:9748,l:1},{i:9751,l:1},{i:9747,l:1}]},g3:{l:400,r:[-17,17,29,24,24,190,190],e:true,lp:15900,ap:12,mp:6,i:15000,s:[{i:9750,l:1},{i:9749,l:1},{i:9752,l:1},{i:9748,l:1},{i:9751,l:1},{i:9747,l:1}]},g4:{l:400,r:[-17,17,29,24,24,190,190],e:true,lp:15900,ap:12,mp:6,i:15000,s:[{i:9750,l:1},{i:9749,l:1},{i:9752,l:1},{i:9748,l:1},{i:9751,l:1},{i:9747,l:1}]},g5:{l:400,r:[-17,17,29,24,24,190,190],e:true,lp:15900,ap:12,mp:6,i:15000,s:[{i:9750,l:1},{i:9749,l:1},{i:9752,l:1},{i:9748,l:1},{i:9751,l:1},{i:9747,l:1}]}};
            break;
         case "MD":
            o[10224] = new Object();
            o[10224][737] = {t:[0.03,0.03,0.03,0.03,0.03],pp:0,c:false};
            o[10224][43753] = {t:[3,3,3,3,3],pp:0,c:false};
            break;
         case "S":
            o[9747] = {n:"Colère d\'Hell Mina",d:"Hell Mina entre dans une colère noire : ses dommages augmentent de 25 % jusqu\'à la fin du combat. Une seule fois par combat.",i:{up:-1,pc:[16777215,16777215,6573677,15921906],b:1,fc:[16777215,16777215,3677252,15527148],bc:[6972745,7105644,16777215,2039581]},p:false,g:false,b:0,t:0,o:0,c:0,l1:[[[138,25,null,null,63,0,"",true,"0d0+25"]],null,0,0,0,0,0,false,false,false,false,0,1,0,63,"Pa",[],[1,3,18,19,41],0,false,970001],l2:[[[138,25,null,null,63,0,"",true,"0d0+25"]],null,0,0,0,0,0,false,false,false,false,0,1,0,63,"Pa",[],[1,3,18,19,41],0,false,970002],l3:[[[138,25,null,null,63,0,"",true,"0d0+25"]],null,0,0,0,0,0,false,false,false,false,0,1,0,63,"Pa",[],[1,3,18,19,41],0,false,970003],l4:[[[138,25,null,null,63,0,"",true,"0d0+25"]],null,0,0,0,0,0,false,false,false,false,0,1,0,63,"Pa",[],[1,3,18,19,41],0,false,970004],l5:[[[138,25,null,null,63,0,"",true,"0d0+25"]],null,0,0,0,0,0,false,false,false,false,0,1,0,63,"Pa",[],[1,3,18,19,41],0,false,970005],l6:[[[138,25,null,null,63,0,"",true,"0d0+25"]],null,0,0,0,0,0,false,false,false,false,0,1,0,63,"Pa",[],[1,3,18,19,41],0,false,970006]};
            o[9748] = {n:"Bond Maléfique",d:"Hell Mina bondit, repousse de 3 cases les ennemis autour d\'elle, leur inflige des dommages Feu et réduit leur vitalité de 20 % pendant 1 tour.",i:{up:-1,pc:[16777215,16777215,6573677,15921906],b:1,fc:[16777215,16777215,3677252,15527148],bc:[6972745,7105644,16777215,2039581]},p:false,g:false,b:0,t:0,o:0,c:0,l1:[[[4,null,null,null,0,0,"",true],[5,3,null,null,0,0,"",true],[99,34,48,null,0,0,"",true,"1d15+33"],[776,20,null,null,1,0,"",true,"0d0+20"]],null,1,1,6,0,0,false,false,true,false,0,1,0,3,"PaXbXbXb",[],[1,3,18,19,41],0,false,970011],l2:[[[4,null,null,null,0,0,"",true],[5,3,null,null,0,0,"",true],[99,34,48,null,0,0,"",true,"1d15+33"],[776,20,null,null,1,0,"",true,"0d0+20"]],null,1,1,6,0,0,false,false,true,false,0,1,0,3,"PaXbXbXb",[],[1,3,18,19,41],0,false,970012],l3:[[[4,null,null,null,0,0,"",true],[5,3,null,null,0,0,"",true],[99,34,48,null,0,0,"",true,"1d15+33"],[776,20,null,null,1,0,"",true,"0d0+20"]],null,1,1,6,0,0,false,false,true,false,0,1,0,3,"PaXbXbXb",[],[1,3,18,19,41],0,false,970013],l4:[[[4,null,null,null,0,0,"",true],[5,3,null,null,0,0,"",true],[99,34,48,null,0,0,"",true,"1d15+33"],[776,20,null,null,1,0,"",true,"0d0+20"]],null,1,1,6,0,0,false,false,true,false,0,1,0,3,"PaXbXbXb",[],[1,3,18,19,41],0,false,970014],l5:[[[4,null,null,null,0,0,"",true],[5,3,null,null,0,0,"",true],[99,34,48,null,0,0,"",true,"1d15+33"],[776,20,null,null,1,0,"",true,"0d0+20"]],null,1,1,6,0,0,false,false,true,false,0,1,0,3,"PaXbXbXb",[],[1,3,18,19,41],0,false,970015],l6:[[[4,null,null,null,0,0,"",true],[5,3,null,null,0,0,"",true],[99,34,48,null,0,0,"",true,"1d15+33"],[776,20,null,null,1,0,"",true,"0d0+20"]],null,1,1,6,0,0,false,false,true,false,0,1,0,3,"PaXbXbXb",[],[1,3,18,19,41],0,false,970016]};
            o[9749] = {n:"Fatalité",d:"Dommages Feu en ligne ; attire la cible de 4 cases.",i:{up:-1,pc:[16777215,16777215,6573677,15921906],b:1,fc:[16777215,16777215,3677252,15527148],bc:[6972745,7105644,16777215,2039581]},p:false,g:false,b:0,t:0,o:0,c:0,l1:[[[99,36,42,null,0,0,"",true,"1d7+35"],[6,4,null,null,0,0,"",true]],[[99,42,54,null,0,0,"",true,"1d13+41"],[6,4,null,null,0,0,"",true]],4,2,5,50,100,true,true,false,false,0,1,1,0,"PaPaPaPa",[],[1,3,18,19,41],0,false,970021],l2:[[[99,36,42,null,0,0,"",true,"1d7+35"],[6,4,null,null,0,0,"",true]],[[99,42,54,null,0,0,"",true,"1d13+41"],[6,4,null,null,0,0,"",true]],4,2,5,50,100,true,true,false,false,0,1,1,0,"PaPaPaPa",[],[1,3,18,19,41],0,false,970022],l3:[[[99,36,42,null,0,0,"",true,"1d7+35"],[6,4,null,null,0,0,"",true]],[[99,42,54,null,0,0,"",true,"1d13+41"],[6,4,null,null,0,0,"",true]],4,2,5,50,100,true,true,false,false,0,1,1,0,"PaPaPaPa",[],[1,3,18,19,41],0,false,970023],l4:[[[99,36,42,null,0,0,"",true,"1d7+35"],[6,4,null,null,0,0,"",true]],[[99,42,54,null,0,0,"",true,"1d13+41"],[6,4,null,null,0,0,"",true]],4,2,5,50,100,true,true,false,false,0,1,1,0,"PaPaPaPa",[],[1,3,18,19,41],0,false,970024],l5:[[[99,36,42,null,0,0,"",true,"1d7+35"],[6,4,null,null,0,0,"",true]],[[99,42,54,null,0,0,"",true,"1d13+41"],[6,4,null,null,0,0,"",true]],4,2,5,50,100,true,true,false,false,0,1,1,0,"PaPaPaPa",[],[1,3,18,19,41],0,false,970025],l6:[[[99,36,42,null,0,0,"",true,"1d7+35"],[6,4,null,null,0,0,"",true]],[[99,42,54,null,0,0,"",true,"1d13+41"],[6,4,null,null,0,0,"",true]],4,2,5,50,100,true,true,false,false,0,1,1,0,"PaPaPaPa",[],[1,3,18,19,41],0,false,970026]};
            o[9750] = {n:"Extermination Iopesque",d:"Dommages Terre au corps à corps ; repousse de 6 cases.",i:{up:-1,pc:[16777215,16777215,6573677,15921906],b:1,fc:[16777215,16777215,3677252,15527148],bc:[6972745,7105644,16777215,2039581]},p:false,g:false,b:0,t:0,o:0,c:0,l1:[[[97,25,29,null,0,0,"",true,"1d5+24"],[5,6,null,null,0,0,"",true]],[[97,30,35,null,0,0,"",true,"1d6+29"],[5,6,null,null,0,0,"",true]],3,1,1,50,100,false,false,false,false,0,3,0,0,"PaPaPaPa",[],[1,3,18,19,41],0,false,970031],l2:[[[97,25,29,null,0,0,"",true,"1d5+24"],[5,6,null,null,0,0,"",true]],[[97,30,35,null,0,0,"",true,"1d6+29"],[5,6,null,null,0,0,"",true]],3,1,1,50,100,false,false,false,false,0,3,0,0,"PaPaPaPa",[],[1,3,18,19,41],0,false,970032],l3:[[[97,25,29,null,0,0,"",true,"1d5+24"],[5,6,null,null,0,0,"",true]],[[97,30,35,null,0,0,"",true,"1d6+29"],[5,6,null,null,0,0,"",true]],3,1,1,50,100,false,false,false,false,0,3,0,0,"PaPaPaPa",[],[1,3,18,19,41],0,false,970033],l4:[[[97,25,29,null,0,0,"",true,"1d5+24"],[5,6,null,null,0,0,"",true]],[[97,30,35,null,0,0,"",true,"1d6+29"],[5,6,null,null,0,0,"",true]],3,1,1,50,100,false,false,false,false,0,3,0,0,"PaPaPaPa",[],[1,3,18,19,41],0,false,970034],l5:[[[97,25,29,null,0,0,"",true,"1d5+24"],[5,6,null,null,0,0,"",true]],[[97,30,35,null,0,0,"",true,"1d6+29"],[5,6,null,null,0,0,"",true]],3,1,1,50,100,false,false,false,false,0,3,0,0,"PaPaPaPa",[],[1,3,18,19,41],0,false,970035],l6:[[[97,25,29,null,0,0,"",true,"1d5+24"],[5,6,null,null,0,0,"",true]],[[97,30,35,null,0,0,"",true,"1d6+29"],[5,6,null,null,0,0,"",true]],3,1,1,50,100,false,false,false,false,0,3,0,0,"PaPaPaPa",[],[1,3,18,19,41],0,false,970036]};
            o[9751] = {n:"Folie à deux",d:"Hell Mina appelle son promis, le Dark Vlad, à ses côtés. Une seule fois par combat.",i:{up:-1,pc:[16777215,16777215,6573677,15921906],b:1,fc:[16777215,16777215,3677252,15527148],bc:[6972745,7105644,16777215,2039581]},p:false,g:false,b:0,t:0,o:0,c:0,l1:[[[181,107,5,null,0,0,"",true]],null,1,1,1,0,0,false,false,true,false,0,1,0,63,"Pa",[],[1,3,18,19,41],0,false,970041],l2:[[[181,107,5,null,0,0,"",true]],null,1,1,1,0,0,false,false,true,false,0,1,0,63,"Pa",[],[1,3,18,19,41],0,false,970042],l3:[[[181,107,5,null,0,0,"",true]],null,1,1,1,0,0,false,false,true,false,0,1,0,63,"Pa",[],[1,3,18,19,41],0,false,970043],l4:[[[181,107,5,null,0,0,"",true]],null,1,1,1,0,0,false,false,true,false,0,1,0,63,"Pa",[],[1,3,18,19,41],0,false,970044],l5:[[[181,107,5,null,0,0,"",true]],null,1,1,1,0,0,false,false,true,false,0,1,0,63,"Pa",[],[1,3,18,19,41],0,false,970045],l6:[[[181,107,5,null,0,0,"",true]],null,1,1,1,0,0,false,false,true,false,0,1,0,63,"Pa",[],[1,3,18,19,41],0,false,970046]};
            o[9752] = {n:"Tempête d\'Hell Mina",d:"Dommages Air dans un grand cercle.",i:{up:-1,pc:[16777215,16777215,6573677,15921906],b:1,fc:[16777215,16777215,3677252,15527148],bc:[6972745,7105644,16777215,2039581]},p:false,g:false,b:0,t:0,o:0,c:0,l1:[[[98,35,48,null,0,0,"",true,"1d14+34"]],null,4,2,6,0,0,true,true,false,false,0,1,0,0,"Cd",[],[1,3,18,19,41],0,false,970051],l2:[[[98,35,48,null,0,0,"",true,"1d14+34"]],null,4,2,6,0,0,true,true,false,false,0,1,0,0,"Cd",[],[1,3,18,19,41],0,false,970052],l3:[[[98,35,48,null,0,0,"",true,"1d14+34"]],null,4,2,6,0,0,true,true,false,false,0,1,0,0,"Cd",[],[1,3,18,19,41],0,false,970053],l4:[[[98,35,48,null,0,0,"",true,"1d14+34"]],null,4,2,6,0,0,true,true,false,false,0,1,0,0,"Cd",[],[1,3,18,19,41],0,false,970054],l5:[[[98,35,48,null,0,0,"",true,"1d14+34"]],null,4,2,6,0,0,true,true,false,false,0,1,0,0,"Cd",[],[1,3,18,19,41],0,false,970055],l6:[[[98,35,48,null,0,0,"",true,"1d14+34"]],null,4,2,6,0,0,true,true,false,false,0,1,0,0,"Cd",[],[1,3,18,19,41],0,false,970056]};
            break;
         case "I":
            if(o.u != undefined)
            {
               o.u[43750] = {n:"Alliance d\'Hell Mina",nn:"ALLIANCE D\'HELL MINA",t:9,d:"Il vous suffit de passer cet anneau à votre doigt pour ressentir la fureur brûlante d\'Hell Mina. Imaginez alors ce qu\'il en serait en endossant son équipement au complet !",ep:1,g:9365,l:146,wd:true,fm:true,es:true,w:10,p:1500,drop:[],s:221,ef:{}};
               o.u[43751] = {n:"Cape d\'Hell Mina",nn:"CAPE D\'HELL MINA",t:17,d:"Cette cape de bonne manufacture vous accorde une allure triomphante au cœur de la bataille, comme pour accompagner la détermination ardente contenue dans chacun de vos coups.",ep:1,g:17525,l:148,wd:true,fm:true,es:true,w:10,p:1500,drop:[],s:221,ef:{}};
               o.u[43752] = {n:"Pertuisane d\'Hell Mina",nn:"PERTUISANE D\'HELL MINA",t:4,d:"On raconte que la flamme éternelle qui crépite au bout de la pertuisane d\'Hell Mina fut allumée par le Dark Vlad. Bien que vous ayez réussi à vous en procurer une copie, il est fortement conseillé d\'entretenir cette arme en l\'enduisant régulièrement de pétrooll.",ep:1,g:4142,l:150,wd:true,fm:true,es:true,w:10,p:1500,drop:[],s:221,e:[5,4,1,1,50,50,false,false],ef:{}};
               o.u[43753] = {n:"Mèche Rebelle d\'Hell Mina",nn:"MECHE REBELLE D\'HELL MINA",t:54,d:"La chevelure d\'Hell Mina est réputée aussi indomptable que sa propriétaire, si bien qu\'elle est obligée de porter un serre-tête pour éviter que son champ de vision soit obstrué lorsqu\'elle combat. L\'accessoire ne semble cependant pas vraiment avoir l\'effet escompté, mais bon ! Cela fait tout de même partie de son charme.",ep:1,g:54715,l:150,wd:true,fm:true,es:true,w:1,p:100,drop:[10224],ef:{}};
               o.u[43754] = {n:"Clef de l\'Antre d\'Hell Mina",nn:"CLEF DE L\'ANTRE D\'HELL MINA",t:84,d:"Les flammes de cette clef sont issues directement de la pertuisane d\'Hell Mina. Tout aventurier qui ouvrira les portes de l\'Antre à mains nues sera digne de rencontrer sa gardienne, car il est aussi inconscient qu\'elle.",ep:1,g:84789,l:150,wd:true,fm:true,es:true,w:2,p:100,drop:[],ef:{}};
            }
            break;
         case "IS":
            o[221] = {n:"Panoplie d\'Hell Mina",i:[43750,43751,43752],b:{e2:"76#1e#0#0,77#1e#0#0,70#5#0#0",e3:"76#28#0#0,77#28#0#0,70#a#0#0,80#1#0#0"}};
            break;
         case "CR":
            o[43750] = [[467,20],[316,20],[8495,20],[2283,17],[315,8],[838,7],[2527,1],[6468,1]];
            o[43751] = [[376,100],[433,25],[8405,16],[43753,15],[2285,10],[2281,10],[2299,6],[8400,1]];
            o[43752] = [[375,100],[432,30],[429,30],[315,17],[302,5],[8386,5],[8387,1],[7193,1]];
            o[43754] = [[350,10],[460,10],[1652,10],[2271,10],[409,10],[2323,5],[2642,3],[1326,1]];
            break;
         case "SK":
            if(o[11] != undefined && o[11].cl != undefined && !dofus.LangHellMina.contient(o[11].cl,43750))
            {
               o[11].cl.push(43750);
            }
            if(o[64] != undefined && o[64].cl != undefined && !dofus.LangHellMina.contient(o[64].cl,43751))
            {
               o[64].cl.push(43751);
            }
            if(o[17] != undefined && o[17].cl != undefined && !dofus.LangHellMina.contient(o[17].cl,43752))
            {
               o[17].cl.push(43752);
            }
            if(o[182] != undefined && o[182].cl != undefined && !dofus.LangHellMina.contient(o[182].cl,43754))
            {
               o[182].cl.push(43754);
            }
            break;
         case "N":
            if(o.d != undefined)
            {
               o.d[1650] = {n:"Gardien de l\'Antre d\'Hell Mina",a:[1,3]};
            }
            break;
         case "D":
            if(o.q != undefined && o.a != undefined)
            {
               o.q[31448] = "Halt.\nNul ne descend sans accepter le poids de sa tombe.\n\nHell-Mina... la Dame des Profondeurs... promise du Dark Vlad... dévore les âmes impatientes.\n\nJ\'ai voulu l\'approcher.\nMe voilà réduit à ce qui te parle.\n\nSi tu avances, souviens-toi :\ncertains murs ici retiennent plus que les cris...";
               o.a[31449] = "Donner la clef de l\'Antre ou utiliser le trousseau.";
            }
            break;
         case "MA":
            if(o.m != undefined && o.sa != undefined)
            {
               o.sa[872] = {n:"Antre d\'Hell Mina",a:0,m:[261],v:[22],tc:["457000","7d5f17","547737","b9ce71"],tt:"foret"};
               o.m[32440] = {x:-4,y:18,sa:872,d:4,p1:"d7eze3fXeMfrfGf-",p2:"cQcCcSc6didMdydY",ep:2};
               o.m[32441] = {x:-4,y:18,sa:872,d:4,p1:"dodReieLdndQeheK",p2:"dudXeoeRfifLgcgF",ep:2};
               o.m[32442] = {x:-4,y:18,sa:872,d:4,p1:"fIgaeOfvfxgqe5d9",p2:"clbVcncPbtbGcmcQ",ep:2};
               o.m[32443] = {x:-4,y:18,sa:872,d:4,p1:"g7gFfifygaeoeQfg",p2:"b2b4bnbDb5b6cZcw",ep:2};
               o.m[32444] = {x:-4,y:18,sa:872,d:4,p1:"bUb9cmcBc6djbSdh",p2:"f8e0fdf_gohhfefI",ep:2};
            }
      }
      return undefined;
   }
}
