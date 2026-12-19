// Client de test "Kosme Tik" : nom du PNJ, dialogue, et donnees des 24 cosmetiques (apparence g + nom).
// Genere par creations/extraction/abrak-skins/kosme-tik/kosme.py. Appele par DofusTranslator.getValueFromSOXtra.
class dofus.LangKosmeTik
{
   static var _oFait = {};
   function LangKosmeTik()
   {
   }
   static function appliquer(sKey, o)
   {
      if(o == undefined || o == null || dofus.LangKosmeTik._oFait[sKey] == o)
      {
         return undefined;
      }
      dofus.LangKosmeTik._oFait[sKey] = o;
      switch(sKey)
      {
         case "N":
            if(o.d != undefined)
            {
               o.d[1501] = {n:"Kosme Tik",a:[1,3]};
            }
            break;
         case "D":
            if(o.q != undefined)
            {
               o.q[91500] = "Bonjour ! Je suis Kosme Tik, pourvoyeuse d'apparences venues d'ailleurs. Tu veux essayer mes tenues de demonstration ?";
               o.q[91501] = "Voila ! Equipe-les pour admirer le resultat. Reviens quand tu veux.";
               o.a[191500] = "Oui, donne-moi les 24 cosmetiques de test.";
               o.a[191501] = "Non merci, au revoir.";
            }
            break;
         case "I":
            if(o.u != undefined)
            {
               o.u[43748] = {an:15,p:850,w:10,es:true,fm:true,wd:true,v:false,l:80,g:50135,ep:1,d:"Étant donné son poids, le Wa Wabbit ne sort cette couronne que pour les grandes occasions. Davantage conseillée pour les fortes têtes, elle pourra toujours vous servir comme d'un bouclier si vous ne vous sentez pas l'étoffe d'un wa.",t:16,nn:"COURONNE DU WA WOBOT",n:"Couronne du Wa Wobot"};
               o.u[43934] = {p:1400,w:5,es:true,fm:true,wd:true,v:false,l:174,g:16320,ep:5,d:"Vous venez d'adopter la même coiffure que celle que porte Daïgoro depuis sa plus tendre enfance. En revanche vous n'avez pas son excuse : lui n'a eu personne pour lui dire qu'elle est désormais démodée depuis une bonne décennie.",t:16,nn:"COIFFE DE DAIGORO",n:"Coiffe de Daïgoro"};
               o.u[44277] = {v:true,wd:true,es:true,fm:true,ep:1,g:40243,l:198,w:10,p:10000,d:"Cette coiffe vous donnera l'allure d'un Iop bestial, capable de terrifier les Astrubiens et peut-être même les Amaknéens. Par contre, il en faudra davantage pour impressionner Nevark.",t:16,nn:"COIFFE DE KANIGROULA",n:"Coiffe de Kanigroula"};
               o.u[43609] = {ep:1,p:5400,w:10,es:true,fm:true,wd:false,v:false,l:41,g:17218,d:"Avec cette cape qui, comme le Boostache, brille dans le noir, vous vous ferez repérer systématiquement lors de vos infiltrations, n'arriverez plus à dormir, et exaspérerez vos proches en soirée. Idéal pour se pimenter l'existence ou se faire passer pour une lumière.",t:17,nn:"CAPE DU BOOSTACHE",n:"Cape du Boostache"};
               o.u[43747] = {an:15,p:700,w:10,es:true,fm:true,wd:true,v:false,l:81,g:50140,ep:1,d:"Cette cape pèse bien lourd sur vos épaules. Est-ce le poids de la culpabilité du Wa Wabbit ou plutôt de la vôtre ?",t:17,nn:"CAPE DU WA WOBOT",n:"Cape du Wa Wobot"};
               o.u[43957] = {p:75000,w:20,es:true,fm:true,wd:true,v:false,l:199,g:40100,ep:22,d:"Cette cape servait autrefois d'ornement sur la statue principale du Temple Pandawa, avant que Péki Garou  ne décide de s'en servir comme tapis de sieste pendant un siècle ou deux. Résultat : elle imprègne son porteur d'une odeur de lait de bambou fermenté et d'une aura spectrale qui fait hérisser les poils de n'importe quel familier. On raconte que le fantôme du grand prêtre qui l'a tissée hante encore ses coutures, râlant sans cesse contre ceux qui ne savent pas tenir leur chope",t:17,nn:"CAPE DU TEMPLE PANDAWA",n:"Cape du Temple Pandawa"};
               o.u[44641] = {v:true,wd:true,es:true,fm:true,ep:1,g:17342,l:197,w:20,p:10000,d:"Une cape de toile noire qui frémit au moindre mouvement, comme si quelque chose y guettait encore. Mieux vaut ne pas regarder de trop près.",t:17,nn:"CAPE DE LA REINE NYEE",n:"Cape de la Reine Nyée"};
               o.u[18660] = {p:5000,w:30,es:true,fm:true,wd:true,v:false,l:1,g:82084,ep:18,d:"Ce bouclier est une réplique du trophée remporté par les gagnants de la célèbre course de dragodindes. Certes, cet objet est moins prestigieux que la coupe originale, mais il pourra vous éviter d'être coupé en deux par un mauvais coup, ce qui finalement peut s'avérer plus utile.",t:82,nn:"COUPE DE DRAGOKART",n:"Coupe de Dragokart"};
               o.u[18692] = {p:10000,w:30,es:true,fm:true,wd:true,v:false,l:1,g:82167,ep:18,d:"Ce bouclier fonctionne uniquement si vous faîtes face au soleil, son énorme pierre précieuse permettra alors d'éblouir vos adversaires. Ne fonctionne pas contre les cucurbitacées zombies et toutes les autres créatures aveugles mais dangereuses.",t:82,nn:"BOUCLIER PRECIEUX",n:"Bouclier précieux"};
               o.u[18694] = {p:10000,w:30,es:true,fm:true,wd:true,v:false,l:1,g:82165,ep:18,d:"Qui s'y frotte s'y pique.",t:82,nn:"RONCIER",n:"Roncier"};
               o.u[18695] = {p:10000,w:30,es:true,fm:true,wd:true,v:false,l:1,g:82164,ep:18,d:"Cette rondelle de Cawotte géante peut absorber de nombreuses attaques magiques mais ne résistera pas longtemps face aux morsures des Wabbits.",t:82,nn:"LA RONDELLE",n:"La Rondelle"};
               o.u[18696] = {p:10000,w:30,es:true,fm:true,wd:true,v:false,l:1,g:82159,ep:18,d:"Si cette ambre venait à se briser en combat, il est probable que la petite Arakne pouacre emprisonnée depuis 53 ans cherche à vous mordre.",t:82,nn:"AMBROUCLIER",n:"Ambrouclier"};
               o.u[18698] = {p:10000,w:30,es:true,fm:true,wd:true,v:false,l:1,g:82148,ep:18,d:"La serrure de ce bouclier est parfaite pour vous protéger des clefs de bras.",t:82,nn:"BOUCLIER DU SERRURIER",n:"Bouclier du serrurier"};
               o.u[18699] = {p:10000,w:30,es:true,fm:true,wd:true,v:false,l:1,g:82149,ep:18,d:"Ce bouclier peut résister à toutes les attaques, sauf à celle de l'arme utilisée pour tuer la bestiole qui pensait pouvoir se protéger avec cette carapace.",t:82,nn:"CARAPAR",n:"Carapar"};
               o.u[18701] = {p:10000,w:30,es:true,fm:true,wd:true,v:false,l:1,g:82151,ep:18,d:"Ce bouclier composé d'un miroir très fragile ne vous protégera pas longtemps mais si votre adversaire le brise, vous vous assurerez qu'il subisse sept ans de malheur. Une façon comme une autre de se consoler après une défaite humiliante.",t:82,nn:"SEPT ANS DE MALHEUR",n:"Sept ans de malheur"};
               o.u[18702] = {p:10000,w:30,es:true,fm:true,wd:true,v:false,l:1,g:82152,ep:18,d:"Prévu pour protéger le crâne, ce chapeau a été utilisé comme bouclier par un aventurier qui avait la tête dure.",t:82,nn:"DETOURNE ",n:"Détourné "};
               o.u[18703] = {p:10000,w:30,es:true,fm:true,wd:true,v:false,l:1,g:82160,ep:18,d:"Lorsqu'il fait trop chaud, ce bouclier s'ouvre et un jus maladorant s'en échappe. La nature dans toute sa splendeur.",t:82,nn:"BIVALVE",n:"Bivalve"};
               o.u[18709] = {p:10000,w:30,es:true,fm:true,wd:true,v:false,l:1,g:82161,ep:18,d:"L'hélice de ce bouclier vous permettra de décoiffer vos adversaires et ainsi prendre l'avantage pour effectuer une attaque d'opportunité.",t:82,nn:"BOUCLIER A HELICE",n:"Bouclier à hélice"};
               o.u[18711] = {p:10000,w:30,es:true,fm:true,wd:true,v:false,l:1,g:82162,ep:18,d:"Ne faites pas semblant de comprendre ce que l'artisan a voulu exprimer au travers de cette œuvre.",t:82,nn:"BOUCLIER CUBISTE",n:"Bouclier cubiste"};
               o.u[18712] = {p:10000,w:30,es:true,fm:true,wd:true,v:false,l:1,g:82163,ep:18,d:"Ce bouclier n'a malheureusement pas le goût du miel, juste celui de la défaite imminente.",t:82,nn:"BOUCLIER ALVEOLE ",n:"Bouclier alvéolé "};
               o.u[18715] = {p:10000,w:30,es:true,fm:true,wd:true,v:false,l:1,g:82156,ep:18,d:"Ce bouclier est conçu pour être porté sur le dos. Certains s'en servent pour protéger leurs arrières, d'autres pour tourner le dos à la moindre difficulté.",t:82,nn:"BOUCLIER DU STALAK",n:"Bouclier du Stalak"};
               o.u[18718] = {p:10000,w:30,es:true,fm:true,wd:true,v:false,l:1,g:82157,ep:18,d:"Ce bouclier a été conçu par Harry Stote. A défaut de vous éviter une mort certaine, il apportera de jolies courbes à votre silhouette.",t:82,nn:"BOUCLIER DU CYCLOIDE",n:"Bouclier du Cycloïde"};
            }
            break;
      }
   }
}
