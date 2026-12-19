// Textes manquants du client officiel (audit des PNJ) : dialogues et menus au clic.
// Ajoute en memoire aux donnees de langue (DofusTranslator.getValueFromSOXtra), une seule fois par donnee.
class dofus.LangPerso
{
   static var _oFait = {};
   function LangPerso()
   {
   }
   static function appliquer(sKey, o)
   {
      if(sKey != "N" && sKey != "D")
      {
         return undefined;
      }
      if(o == undefined || o == null || dofus.LangPerso._oFait[sKey] == o)
      {
         return undefined;
      }
      if(sKey == "N" && o.d != undefined)
      {
         dofus.LangPerso._oFait[sKey] = o;
         dofus.LangPerso.menusPnj(o.d);
      }
      if(sKey == "D" && o.q != undefined && o.a != undefined)
      {
         dofus.LangPerso._oFait[sKey] = o;
         dofus.LangPerso.textesPnj(o.q,o.a);
      }
      return undefined;
   }
   // Textes manquants du client officiel (audit des PNJ du 12/12/2026)
   static function textesPnj(q, a)
   {
      if(q[7467] == undefined || q[7467] == "?")
      {
         q[7467] = "Ce second pouvoir remet tes caractéristiques à zéro, mais tu gardes les points gagnés avec les parchemins.";
      }
      if(q[7469] == undefined || q[7469] == "?")
      {
         q[7469] = "Attention, tous les points de caractéristiques que tu as investis vont t\'être rendus. Veux-tu vraiment utiliser ce pouvoir ?";
      }
      if(a[1216] == undefined)
      {
         a[1216] = "Attaquer les gelées (15 flaques de chaque couleur).";
      }
      if(a[2579] == undefined)
      {
         a[2579] = "Donner la clef et entrer.";
      }
      if(a[2909] == undefined)
      {
         a[2909] = "Apprendre : Cordomage.";
      }
      if(a[2910] == undefined)
      {
         a[2910] = "Apprendre : Costumage.";
      }
      if(a[2911] == undefined)
      {
         a[2911] = "Apprendre : Joaillomage.";
      }
      if(a[2912] == undefined)
      {
         a[2912] = "Apprendre : Forgemagie de Haches.";
      }
      if(a[2914] == undefined)
      {
         a[2914] = "Apprendre : Sculptemagie d\'Arcs.";
      }
      if(a[2915] == undefined)
      {
         a[2915] = "Apprendre : Forgemagie de Dagues.";
      }
      if(a[2916] == undefined)
      {
         a[2916] = "Apprendre : Forgemagie de Marteaux.";
      }
      if(a[2918] == undefined)
      {
         a[2918] = "Apprendre : Forgemagie de Pelles.";
      }
      if(a[2919] == undefined)
      {
         a[2919] = "Apprendre : Sculptemagie de Bâtons.";
      }
      if(a[2920] == undefined)
      {
         a[2920] = "Apprendre : Forgemagie d\'Épées.";
      }
      if(a[2921] == undefined)
      {
         a[2921] = "Apprendre : Sculptemagie de Baguettes.";
      }
      if(a[6641] == undefined)
      {
         a[6641] = "Utiliser le trousseau de clefs.";
      }
      if(a[6769] == undefined)
      {
         a[6769] = "Relever le défi : vaincre les douze dopeuls.";
      }
      if(a[6772] == undefined)
      {
         a[6772] = "Relever le défi : vaincre les douze dopeuls.";
      }
      if(a[6773] == undefined)
      {
         a[6773] = "Relever le défi : vaincre les douze dopeuls.";
      }
      if(a[6774] == undefined)
      {
         a[6774] = "Relever le défi : vaincre les douze dopeuls.";
      }
      if(a[6775] == undefined)
      {
         a[6775] = "Relever le défi : vaincre les douze dopeuls.";
      }
      if(a[6776] == undefined)
      {
         a[6776] = "Relever le défi : vaincre les douze dopeuls.";
      }
      if(a[6777] == undefined)
      {
         a[6777] = "Relever le défi : vaincre les douze dopeuls.";
      }
      if(a[6778] == undefined)
      {
         a[6778] = "Relever le défi : vaincre les douze dopeuls.";
      }
      if(a[6779] == undefined)
      {
         a[6779] = "Relever le défi : vaincre les douze dopeuls.";
      }
      if(a[6780] == undefined)
      {
         a[6780] = "Relever le défi : vaincre les douze dopeuls.";
      }
      if(a[6781] == undefined)
      {
         a[6781] = "Relever le défi : vaincre les douze dopeuls.";
      }
      if(a[6782] == undefined)
      {
         a[6782] = "Relever le défi : vaincre les douze dopeuls.";
      }
      if(a[7262] == undefined)
      {
         a[7262] = "Utiliser ce pouvoir.";
      }
      if(a[7264] == undefined)
      {
         a[7264] = "Utiliser ce pouvoir.";
      }
      if(a[8208] == undefined)
      {
         a[8208] = "Précédent...";
      }
   }
   // Menu au clic : 1 acheter/vendre, 2 echanger, 3 parler, 5-6 hotel de vente
   static function menusPnj(d)
   {
      if(d[23] != undefined)
      {
         d[23].a = [1,3];
      }
      if(d[53] != undefined)
      {
         d[53].a = [2,3];
      }
      if(d[90] != undefined)
      {
         d[90].a = [3];
      }
      if(d[127] != undefined)
      {
         d[127].a = [3];
      }
      if(d[262] != undefined)
      {
         d[262].a = [1,3];
      }
      if(d[292] != undefined)
      {
         d[292].a = [3];
      }
      if(d[295] != undefined)
      {
         d[295].a = [3];
      }
      if(d[321] != undefined)
      {
         d[321].a = [3];
      }
      if(d[323] != undefined)
      {
         d[323].a = [3];
      }
      if(d[326] != undefined)
      {
         d[326].a = [3];
      }
      if(d[328] != undefined)
      {
         d[328].a = [3];
      }
      if(d[397] != undefined)
      {
         d[397].a = [3];
      }
      if(d[398] != undefined)
      {
         d[398].a = [3];
      }
      if(d[401] != undefined)
      {
         d[401].a = [3];
      }
      if(d[402] != undefined)
      {
         d[402].a = [3];
      }
      if(d[404] != undefined)
      {
         d[404].a = [3];
      }
      if(d[467] != undefined)
      {
         d[467].a = [3];
      }
      if(d[552] != undefined)
      {
         d[552].a = [5,6];
      }
      if(d[555] != undefined)
      {
         d[555].a = [5,6];
      }
      if(d[562] != undefined)
      {
         d[562].a = [5,6];
      }
      if(d[569] != undefined)
      {
         d[569].a = [5,6];
      }
      if(d[573] != undefined)
      {
         d[573].a = [5,6];
      }
      if(d[575] != undefined)
      {
         d[575].a = [5,6];
      }
      if(d[576] != undefined)
      {
         d[576].a = [5,6];
      }
      if(d[578] != undefined)
      {
         d[578].a = [5,6];
      }
      if(d[579] != undefined)
      {
         d[579].a = [5,6];
      }
      if(d[580] != undefined)
      {
         d[580].a = [5,6];
      }
      if(d[581] != undefined)
      {
         d[581].a = [5,6];
      }
      if(d[582] != undefined)
      {
         d[582].a = [5,6];
      }
      if(d[583] != undefined)
      {
         d[583].a = [5,6];
      }
      if(d[586] != undefined)
      {
         d[586].a = [5,6];
      }
      if(d[588] != undefined)
      {
         d[588].a = [5,6];
      }
      if(d[589] != undefined)
      {
         d[589].a = [5,6];
      }
      if(d[590] != undefined)
      {
         d[590].a = [5,6];
      }
      if(d[605] != undefined)
      {
         d[605].a = [1,3];
      }
      if(d[608] != undefined)
      {
         d[608].a = [3];
      }
      if(d[623] != undefined)
      {
         d[623].a = [3];
      }
      if(d[644] != undefined)
      {
         d[644].a = [3];
      }
      if(d[678] != undefined)
      {
         d[678].a = [5,6];
      }
      if(d[683] != undefined)
      {
         d[683].a = [3];
      }
      if(d[698] != undefined)
      {
         d[698].a = [5,6];
      }
      if(d[699] != undefined)
      {
         d[699].a = [5,6];
      }
      if(d[711] != undefined)
      {
         d[711].a = [3];
      }
      if(d[716] != undefined)
      {
         d[716].a = [5,6];
      }
      if(d[717] != undefined)
      {
         d[717].a = [5,6];
      }
      if(d[718] != undefined)
      {
         d[718].a = [5,6];
      }
      if(d[719] != undefined)
      {
         d[719].a = [5,6];
      }
      if(d[720] != undefined)
      {
         d[720].a = [5,6];
      }
      if(d[721] != undefined)
      {
         d[721].a = [5,6];
      }
      if(d[722] != undefined)
      {
         d[722].a = [5,6];
      }
      if(d[723] != undefined)
      {
         d[723].a = [5,6];
      }
      if(d[790] != undefined)
      {
         d[790].a = [1];
      }
      if(d[1080] != undefined)
      {
         d[1080].a = [3];
      }
      if(d[1121] != undefined)
      {
         d[1121].a = [3];
      }
      if(d[1127] != undefined)
      {
         d[1127].a = [3];
      }
      if(d[1285] != undefined)
      {
         d[1285].a = [1];
      }
      if(d[1549] != undefined)
      {
         d[1549].a = [1];
      }
   }
}
