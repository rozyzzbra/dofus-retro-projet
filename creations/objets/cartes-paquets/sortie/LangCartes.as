// Textes du client pour Lainu Prof (classeur de cartes, recycleur, quete). Genere par creations\objets\cartes-paquets\lainu.py : ne pas modifier a la main.
// Appele par DofusTranslator.getValueFromSOXtra (ligne dofus.LangCartes.appliquer ajoutee par installer_lainu.py).
class dofus.LangCartes
{
   static var _oFait = {};
   function LangCartes()
   {
   }
   static function appliquer(sKey, o)
   {
      if(o == undefined || o == null)
      {
         return undefined;
      }
      if(dofus.LangCartes._oFait[sKey] == o)
      {
         return undefined;
      }
      dofus.LangCartes._oFait[sKey] = o;
      switch(sKey)
      {
         case "N":
            if(o.d != undefined)
            {
               o.d[1452] = {n:"Lainu Prof",a:[1,3]};
            }
            break;
         case "TTG":
            // cartes brillantes : la carte n + 464 est la version brillante de la carte n (meme entite, variante 1)
            if(o.c != undefined)
            {
               var i = 1;
               while(i <= 464)
               {
                  if(o.c[i] != undefined && o.c[i + 464] == undefined)
                  {
                     o.c[i + 464] = {i:i + 464,o:o.c[i].o + 464,e:o.c[i].e,v:1};
                  }
                  i = i + 1;
               }
            }
            break;
         case "I":
            if(o.u != undefined)
            {
               var j = 1;
               var s;
               var t;
               var k;
               while(j <= 464)
               {
                  s = o.u[15000 + j];
                  if(s != undefined && o.u[15000 + j + 464] == undefined)
                  {
                     t = {};
                     for(k in s)
                     {
                        t[k] = s[k];
                     }
                     t.n = s.n + " (brillante)";
                     t.nn = s.nn + " (BRILLANTE)";
                     t.g = j + 464;
                     o.u[15000 + j + 464] = t;
                  }
                  j = j + 1;
               }
            }
            break;
         case "D":
            if(o.q != undefined)
            {
               o.q[91400] = "Bonjour je suis Lainu Prof, érudit excentrique, génie incompris et surtout scientifique modeste. Ancien disciple d\'Otomaï, j\'ai décidé de tracer mon propre chemin. Je trouvais ses méthodes trop portées sur la préservation. Au bout de quelques années de stagnation avec lui, j\'ai réalisé que seul le résultat comptait qu\'importe les pertes. \n \nQue puis-je faire pour vous ?";
               o.q[91401] = "A la bonne heure ! Voici le classeur.";
               o.q[91402] = "C\'est simple ! Vous collerez les cartes que vous trouverez dans la famille du monstre correspondante. Elles ont toutes leur propre intercalaire et chaque fois que vous en avez terminé une, ramenez-moi le classeur pour que je puisse vous évaluer et récupérer les informations. \n \nL\'ordre dans lequel vous le complétez n\'a pas d\'importance. \n \nVous vouliez savoir autre chose ?";
               o.q[91403] = "Lorsque vous remportez un combat contre une créature, vous avez une chance de retrouver un paquet de cartes sur sa dépouille. Une fois ouverte, vous obtiendrez une carte de cette famille. Si vous l\'avez déjà, à vous de voir si vous préférez la vendre, l\'échanger ou la recycler.";
               o.q[91404] = "Le recycleur est une machine formidable qui vous aidera à compléter votre classeur. Elle fait revenir vos cartes, une fois réduites en poussière et grâce à un procédé très complexe, à l\'état de paquet de carte. Plus vous mettez des cartes rares et plus sa magie a des chances de fonctionner. \n \nGénial n\'est-ce pas ? C\'est normal, vous ne devriez pas douter de mon intelligence.";
               o.q[91408] = "Vous êtes fin observateur à ce que je vois ! En effet, voici deux chefs-d\'œuvre de ma création. La table magique et le recycleur de cartes ! \n \nLa première vous servira à fusionner trois fois la même carte afin d\'en obtenir une version brillante. Cette table est particulièrement intelligente car elle pourra utiliser une carte déjà insérée dans votre classeur, vous n\'aurez ainsi plus que deux exemplaires à ajouter. La carte ainsi obtenue ira directement dans le classeur. \n \nOn raconte qu\'une personne chercherait quelqu\'un ayant accompli l\'exploit de remplir tout le classeur de cette façon... Mais je ne sais pas qui ça peut bien être.";
               o.q[91405] = "Impressionnant ! Vous avez terminé de nouvelles familles de monstres : voici votre récompense. Continuez, le classeur n\'a pas encore livré tous ses secrets.";
               o.q[91406] = "Je ne vois aucune nouvelle famille terminée dans votre classeur. Revenez me voir quand vous en aurez complété une.";
               o.q[91407] = "Mes instruments sont en panne... Revenez me voir dans un instant.";
               o.a[191400] = "Je voudrais te poser une autre question.";
               o.a[191401] = "Comment fonctionne le classeur ?";
               o.a[191402] = "D\'où viennent les paquets de cartes ?";
               o.a[191403] = "À quoi sert le recycleur de cartes ?";
               o.a[191404] = "Je voudrais recycler des cartes.";
               o.a[191408] = "Qu\'est-ce que la table magique ?";
               o.a[191409] = "Je voudrais fusionner des cartes en version brillante.";
               o.a[191405] = "J\'ai terminé une famille du classeur.";
               o.a[191406] = "Je voudrais un classeur.";
               o.a[191407] = "Merci, au revoir.";
            }
            break;
      }
   }
}
