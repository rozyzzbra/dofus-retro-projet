// Minotoror / Minotot et Dragon Cochon comme Abrak : 4 salles 21210-21213, Clef du Dragon Cochon, dialogues de Fwoued et Lorkos.
// Genere par C:\DofusLocal\creations\donjons\cochon-tot\generer.py : ne pas modifier a la main. Appele avant LangEncyclo et LangDonjons.
class dofus.LangCochonTot
{
   function LangCochonTot()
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
         case "MA":
            if(o.m != undefined && o.m[21210] == undefined)
            {
               o.m[21210] = {x:-41,y:-17,sa:210,d:4,p1:"b6cicLcYcZdadDdR",p2:"dYeaeDeRfifvfwfJ",ep:2};
               o.m[21211] = {x:-41,y:-17,sa:210,d:4,p1:"cgdddsdHeDe5e6fy",p2:"drdGdVdWemeneCfj",ep:2};
               o.m[21212] = {x:-41,y:-17,sa:210,d:4,p1:"c3dfdgdtdvdIdJdX",p2:"bEb7cwcxczcAc1ds",ep:2};
               o.m[21213] = {x:-41,y:-17,sa:210,d:4,p1:"c3dfdgdtdIdJdXdu",p2:"cOc1dsdWeQeRd9eB",ep:2};
            }
            break;
         case "I":
            if(o.u != undefined && o.u[44649] == undefined)
            {
            o.u[44649] = {n:"Clef du Dragon Cochon",nn:"CLEF DU DRAGON COCHON",t:84,d:"Fusion de la Clef du labyrinthe et de la Clef de l\'antre du Dragon Cochon : Fwoued vous fera entrer directement dans l\'antre.",ep:1,g:802,l:1,wd:true,fm:true,es:true,w:1,drop:[],ef:{}};
            }
            break;
         case "CR":
            if(o[44649] == undefined)
            {
            o[44649] = [[901,5],[2516,2],[2647,2],[7511,1],[8320,1]];
            o[8320] = [[2515,10],[8390,1],[8391,1],[8392,1]];
            }
            break;
         case "SK":
            if(o[182] != undefined && o[182].cl != undefined)
            {
               var i = 0;
               while(i < o[182].cl.length)
               {
                  if(o[182].cl[i] == 44649)
                  {
                     return undefined;
                  }
                  i = i + 1;
               }
               o[182].cl.push(44649);
            }
            break;
         case "D":
            if(o.q != undefined && o.a != undefined && o.a[30987] == undefined)
            {
               o.q[3213] = "Je n\'en reviens pas, comment as-tu fait pour vaincre le seul, l\'unique, l\'horrible, le  redouté, le malodorant, le Minotot ! \nBon, il est temps que tu sortes maintenant, je dois t\'avouer que tu es franchement quelqu\'un d\'ennuyeux. \nSuis-moi, nous repartons à l\'entrée !";
               o.q[3214] = "Pour entrer chez le Dragon Cochon, il te faudra une clef. Un Bricoleur expérimenté pourra te fabriquer la Clef du Dragon Cochon : elle se fabrique à partir de la Clef du labyrinthe et de la Clef de l\'antre, avec des ressources des créatures locales. \nLe labyrinthe, lui, est fermé : donne-moi la clef et je te mène directement dans l\'antre.";
               o.q[3216] = "Salut l\'aventurier, comment vas-tu ? Tu veux une Greuvette ? \nNe réponds pas, en fait je m\'en fiche. \nLe labyrinthe ? Fermé : trop de touristes s\'y perdaient et ça faisait fuir les clients. Donne-moi la Clef du Dragon Cochon et je te mène directement chez lui. Je te retrouverai à la sortie... enfin, s\'il reste quelque chose de toi.";
               o.q[3223] = "Te voilà enfin devant la porte de l\'antre du Dragon Cochon ! \nDonne-moi la Clef du Dragon Cochon si tu veux rentrer. Arrête de prendre cet air étonné, les touristes sont faits pour être arnaqués, c\'est bien connu. Je te laisserai te promener dans son antre et je te retrouverai à la sortie.";
               o.a[2841] = "Affronter le Minotot avec la clef ou le trousseau";
               o.a[2847] = "Donner la Clef du Dragon Cochon ou utiliser le trousseau";
               o.a[2856] = "Donner la Clef du Dragon Cochon ou utiliser le trousseau";
               o.a[30987] = "Donner la clef du Labyrinthe du Minotoror ou utiliser le trousseau.";
            }
      }
      return undefined;
   }
}
