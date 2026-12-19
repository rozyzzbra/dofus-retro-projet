// Objets, panoplies et recettes d'Abrak absents du serveur local (205 objets, 5 panoplies, 42 recettes).
// Genere par C:\\DofusLocal\\creations\\abrak-monstres\\generer_objets.py
class dofus.LangObjetsAbrak
{
   static var _oFait = {};
   function LangObjetsAbrak()
   {
   }
   static function appliquer(sKey, o)
   {
      if(o == undefined || o == null || dofus.LangObjetsAbrak._oFait[sKey] == o)
      {
         return undefined;
      }
      switch(sKey)
      {
         case "I":
            if(o.u == undefined)
            {
               return undefined;
            }
            dofus.LangObjetsAbrak._oFait[sKey] = o;
            o = o.u;
            dofus.LangObjetsAbrak.u0(o);
            dofus.LangObjetsAbrak.u1(o);
            dofus.LangObjetsAbrak.u2(o);
            dofus.LangObjetsAbrak.u3(o);
            dofus.LangObjetsAbrak.u4(o);
            dofus.LangObjetsAbrak.u5(o);
            dofus.LangObjetsAbrak.u6(o);
            dofus.LangObjetsAbrak.u7(o);
            dofus.LangObjetsAbrak.u8(o);
            dofus.LangObjetsAbrak.u9(o);
            dofus.LangObjetsAbrak.u10(o);
            break;
         case "IS":
            dofus.LangObjetsAbrak._oFait[sKey] = o;
            dofus.LangObjetsAbrak.p0(o);
            break;
         case "CR":
            dofus.LangObjetsAbrak._oFait[sKey] = o;
            dofus.LangObjetsAbrak.c0(o);
            dofus.LangObjetsAbrak.c1(o);
            dofus.LangObjetsAbrak.c2(o);
            break;
         case "SK":
            dofus.LangObjetsAbrak._oFait[sKey] = o;
            dofus.LangObjetsAbrak.k0(o);
            dofus.LangObjetsAbrak.k1(o);
            dofus.LangObjetsAbrak.k2(o);
      }
      return undefined;
   }
   static function u0(o)
   {
      o[10907] = {p:1,w:5,es:true,fm:true,wd:true,v:false,l:1,g:23017,c:"",ep:1,d:"Vous y étiez, vous l'avez fait : participer au plus grand contrôle de natalité draconique. Conséquence de quoi vous avez dû manger des omelettes pendant des semaines.",t:23,nn:"DOKILLE",n:"Dokille"};
      o[13100] = {n:"Orbe Fantosmyque",nn:"ORBE FANTOSMYQUE",t:15,d:"Cette boule magique ressemble à une crème glacée, mais il n'en est rien. Manifestation physique de la malédiction d'Halouine, elle concentre toute les caractéristiques de son hôte original, il est d'ailleurs essentiel de la conserver au frais au risque qu'elle s'évapore. Bon, à bien y réfléchir ça se rapproche pas mal d'une crème glacée...",ep:0,g:785,l:1,wd:false,v:false,es:true,fm:true,w:1,p:1000,ef:{}};
      o[13166] = {n:"Pandalache",nn:"PANDALACHE",t:19,d:"La Pandalache est une hache fantôme légendaire, connue pour sa lame intangible qui traverse la matière. Selon la légende, un courageux Pandawa a passé toute sa vie à essayer de couper un bois de bambou sacré avec cette hache. Cependant, la lame spectrale passait à travers le bambou sans l'abîmer, condamnant l'artisan à une quête sans fin. ",ep:23,g:59,l:194,wd:true,v:false,es:true,fm:true,w:15,an:17,e:[5,4,1,1,50,50,false,false],c:"CA>300&CS>300",s:216,p:54854,ef:{c44:150,c11:250,c10:50,c14:65,c12:40,c48:25,c33:5,c36:5,c80:7,c26:1}};
      o[13167] = {n:"Coiffe de Bill de Grobe",nn:"COIFFE DE BILL DE GROBE",t:16,d:"La Coiffe de Bill de Grobe, ornée de motifs mystiques, est imprégnée de l'énergie spirituelle de l'île de Grobe. Légère et intangible, elle semble flotter autour de la tête de celui qui la porte. ",ep:19,g:364,l:196,wd:true,v:false,es:true,fm:true,w:50,s:216,p:36880,ef:{c11:300,c10:50,c14:50,c17:20,c12:30,c48:25,c33:10,c80:10,c18:4,c19:1}};
      o[13168] = {n:"L'amulette Grobe Bambou",nn:"L'AMULETTE GROBE BAMBOU",t:1,d:"L'amulette Grobe Bambou émet une douce lueur et amplifie les énergies spirituelles environnantes. Pour éviter de la perdre, on doit la garder constamment autour du cou, car elle pourrait traverser le sol. ",ep:9,g:174,l:196,wd:true,v:false,es:true,fm:true,w:2,s:216,p:5700,ef:{c11:300,c10:50,c14:50,c12:30,c48:30,c34:10,c80:10,c26:1,c18:4,c19:1,c1:1}};
      o[13169] = {n:"Les Grollbes",nn:"LES GROLLBES",t:11,d:"Les Grollbes sont des sandales fantômes qui semblent rigides et inconfortables à première vue. Cependant, lorsqu'on les porte, on a la sensation agréable d'avoir les pieds enveloppés dans un nuage, procurant un confort inattendu. ",ep:23,g:164,l:195,wd:true,v:false,es:true,fm:true,w:15,s:216,p:57000,ef:{c11:250,c10:65,c14:50,c12:35,c48:30,c37:10,c36:10,c80:10,c18:4,c23:1}};
      o[13170] = {n:"Le Kumokan",nn:"LE KUMOKAN",t:16,d:"La légende raconte qu'une personne aux mœurs douteuses avait créé une panoplie d'équipements spectrales pour se montrer. Ces objets disparaissaient visuellement de manière aléatoire, laissant le porteur totalement nu à certains moments. Après l'arrestation de cette personne par la milice d'Amakna, les autres équipements, furent perdus, ne laissant derrière que le Kumokan, qui continue de s'éclipser de temps à autre, rappelant cette étrange anecdote.",ep:19,g:365,l:198,wd:true,v:false,es:true,fm:true,w:50,p:36880,ef:{c11:300,c13:60,c17:20,c12:40,c48:30,c37:10,c34:10,c80:10,c49:5,c18:5}};
      o[13171] = {n:"Le Grobouclier",nn:"LE GROBOUCLIER",t:82,d:"Le Grobouclier est une pièce d'équipement aussi intrigante qu'inutile. À part vous protéger des coups de fantômes, il n'arrête pas grand-chose. En somme, parfait pour parader dans l'au-delà, mais pas idéal pour une vraie bataille !",ep:16,g:186,l:11,wd:true,v:false,es:true,fm:true,w:1,p:1,ef:{}};
      o[13173] = {n:"Artefact Pandawushu Air Fantomatique",nn:"ARTEFACT PANDAWUSHU AIR FANTOMATIQUE",t:50,d:"Cet artefact magique est utilisé par les disciples Pandawushu pour enchanter leur équipement.",ep:18,g:710,l:1,wd:true,v:false,es:true,fm:true,w:1,p:1,ef:{}};
      o[13174] = {n:"Artefact Pandawushu Eau Fantomatique",nn:"ARTEFACT PANDAWUSHU EAU FANTOMATIQUE",t:50,d:"Cet artefact magique est utilisé par les disciples Pandawushu pour enchanter leur équipement.",ep:1,g:709,l:1,wd:true,v:false,es:true,fm:true,w:1,p:1,ef:{}};
      o[13175] = {n:"Artefact Pandawushu Feu Fantomatique",nn:"ARTEFACT PANDAWUSHU FEU FANTOMATIQUE",t:50,d:"Cet artefact magique est utilisé par les disciples Pandawushu pour enchanter leur équipement.",ep:18,g:712,l:1,wd:true,v:false,es:true,fm:true,w:1,p:1,ef:{}};
      o[13176] = {n:"Sublime Artefact Pandawushu Fantomatique",nn:"SUBLIME ARTEFACT PANDAWUSHU FANTOMATIQUE",t:50,d:"Magnifique et rare, cet artefact permet d'imprégner les boucliers d'une magie spectrale, offrant grâce et puissance éthérée à son porteur.",ep:18,g:713,l:1,wd:true,v:false,es:true,fm:true,w:1,p:1,ef:{}};
      o[13177] = {n:"Riz Kar",nn:"RIZ KAR",t:34,d:"Le Riz Kar est un riz légendaire de Pandala qui dégage des vapeurs enivrantes semblables à de l'alcool. Ces émanations ont provoqué des hallucinations chez 51 paysans, les plongeant dans un délire collectif lors d'une soirée. L'incident faillit même causer un incendie qui aurait dévasté toute l'île de Pandala.",ep:18,g:552,l:20,wd:true,v:false,es:true,fm:true,w:2,p:0,ef:{}};
      o[13178] = {n:"Etoffe Fantôme du Péki Garou",nn:"ETOFFE FANTOME DU PEKI GAROU",t:55,d:"L'étoffe du Péki Garou, malgré son origine fantomatique, dégage une odeur désagréable et persistante. Cette ressource rare, obtenue lors de l'affrontement avec le monstre, rappelle que même les fantômes peuvent finalement sentir mauvais.",ep:18,g:730,l:800,wd:true,v:false,es:true,fm:true,w:10,p:100,ef:{}};
      o[13180] = {n:"Viande Fantôme**",nn:"VIANDE FANTOME**",t:63,d:"La viande de fantôme est une substance vaporeuse et lumineuse, difficile à obtenir. Sa date de péremption reste inconnue, ajoutant à son mystère.",ep:0,g:379,l:90,wd:false,v:false,es:true,fm:true,w:1,p:1,ef:{}};
      o[13181] = {n:"Viande Fantôme***",nn:"VIANDE FANTOME***",t:63,d:"La viande de fantôme est une substance vaporeuse et lumineuse, difficile à obtenir. Sa date de péremption reste inconnue, ajoutant à son mystère.",ep:0,g:380,l:90,wd:false,v:false,es:true,fm:true,w:1,p:1,ef:{}};
      o[13182] = {n:"Viande Fantôme****",nn:"VIANDE FANTOME****",t:63,d:"La viande de fantôme est une substance vaporeuse et lumineuse, difficile à obtenir. Sa date de péremption reste inconnue, ajoutant à son mystère.",ep:0,g:381,l:90,wd:false,v:false,es:true,fm:true,w:1,p:1,ef:{}};
      o[13282] = {p:845,c:"CC>10&CI>28",e:[5,5,1,1,40,40,false,true],an:15,w:25,es:true,fm:true,wd:true,l:32,g:75,ep:1,d:"Une massue imposante qui dégage une forte odeur de cawotte, signe qu'elle a longuement séjourné dans le terrier du Wa Wabbit. Bien que redoutable en combat, elle sert surtout de cale-porte pour le Wa Wabbit.",t:7,nn:"GWOSSE MASSUE WABBIT",n:"Gwosse Massue Wabbit",ef:{c1:1}};
      o[16181] = {v:true,wd:true,es:true,fm:true,ep:1,g:164061,l:190,c:"",w:1,p:100,d:"Cette boule jaune et luisante qui ornait l'abdomen de la Reine Nyée est probablement un organe sensoriel, à moins qu'il ne s'agisse d'un signe distinctif pour éviter la confusion avec les autres Arak-haï… Peu importe sa fonction originelle, la seule chose qui compte à présent, c'est son prix à l'hôtel des ventes, non ?",t:15,nn:"GLOBULE DE NYEE",n:"Globule de Nyée"};
      o[16215] = {v:true,wd:true,es:true,fm:true,ep:1,g:164064,l:190,c:"",w:1,p:100,d:"Les amateurs de substances toxiques trouveront sans doute une utilité à cet organe quelque peu répugnant… Mais cela justifie-t-il le fait que vous vous promeniez avec un truc pareil dans votre sac ?",t:15,nn:"GLANDE D'ARAK-HAI ",n:"Glande d'Arak-haï "};
   }
   static function u1(o)
   {
      o[17138] = {v:true,wd:true,es:true,fm:true,ep:1,g:337,l:190,c:"",w:1,p:1,d:"",t:63,nn:"VIANDE RASSIE",n:"Viande Rassie"};
      o[17139] = {v:true,wd:true,es:true,fm:true,ep:1,g:335,l:190,c:"",w:1,p:1,d:"",t:63,nn:"BIDOCHE RASSIE",n:"Bidoche Rassie"};
      o[17755] = {v:true,wd:true,es:true,fm:true,ep:18,g:null,l:1,c:"",w:1,p:160,d:"",t:82,nn:"BOUCLIER UNIQUE",n:"Bouclier unique"};
      o[18660] = {p:5000,c:"PP>9",w:30,es:true,fm:true,wd:true,v:false,l:1,g:82084,ep:18,d:"Ce bouclier est une réplique du trophée remporté par les gagnants de la célèbre course de dragodindes. Certes, cet objet est moins prestigieux que la coupe originale, mais il pourra vous éviter d'être coupé en deux par un mauvais coup, ce qui finalement peut s'avérer plus utile.",t:82,nn:"COUPE DE DRAGOKART",n:"Coupe de Dragokart"};
      o[18692] = {p:10000,c:"PP>2",w:30,es:true,fm:true,wd:true,v:false,l:1,g:82167,ep:18,d:"Ce bouclier fonctionne uniquement si vous faîtes face au soleil, son énorme pierre précieuse permettra alors d'éblouir vos adversaires. Ne fonctionne pas contre les cucurbitacées zombies et toutes les autres créatures aveugles mais dangereuses.",t:82,nn:"BOUCLIER PRECIEUX",n:"Bouclier précieux"};
      o[18694] = {p:10000,c:"PP>8",w:30,es:true,fm:true,wd:true,v:false,l:1,g:82165,ep:18,d:"Qui s'y frotte s'y pique.",t:82,nn:"RONCIER",n:"Roncier"};
      o[18695] = {p:10000,c:"PP>9",w:30,es:true,fm:true,wd:true,v:false,l:1,g:82164,ep:18,d:"Cette rondelle de Cawotte géante peut absorber de nombreuses attaques magiques mais ne résistera pas longtemps face aux morsures des Wabbits.",t:82,nn:"LA RONDELLE",n:"La Rondelle"};
      o[18696] = {p:10000,c:"PP>3",w:30,es:true,fm:true,wd:true,v:false,l:1,g:82159,ep:18,d:"Si cette ambre venait à se briser en combat, il est probable que la petite Arakne pouacre emprisonnée depuis 53 ans cherche à vous mordre.",t:82,nn:"AMBROUCLIER",n:"Ambrouclier"};
      o[18698] = {p:10000,c:"PP>8",w:30,es:true,fm:true,wd:true,v:false,l:1,g:82148,ep:18,d:"La serrure de ce bouclier est parfaite pour vous protéger des clefs de bras.",t:82,nn:"BOUCLIER DU SERRURIER",n:"Bouclier du serrurier"};
      o[18699] = {p:10000,c:"PP>7",w:30,es:true,fm:true,wd:true,v:false,l:1,g:82149,ep:18,d:"Ce bouclier peut résister à toutes les attaques, sauf à celle de l'arme utilisée pour tuer la bestiole qui pensait pouvoir se protéger avec cette carapace.",t:82,nn:"CARAPAR",n:"Carapar"};
      o[18701] = {p:10000,c:"PP>6",w:30,es:true,fm:true,wd:true,v:false,l:1,g:82151,ep:18,d:"Ce bouclier composé d'un miroir très fragile ne vous protégera pas longtemps mais si votre adversaire le brise, vous vous assurerez qu'il subisse sept ans de malheur. Une façon comme une autre de se consoler après une défaite humiliante.",t:82,nn:"SEPT ANS DE MALHEUR",n:"Sept ans de malheur"};
      o[18702] = {p:10000,c:"PP>6",w:30,es:true,fm:true,wd:true,v:false,l:1,g:82152,ep:18,d:"Prévu pour protéger le crâne, ce chapeau a été utilisé comme bouclier par un aventurier qui avait la tête dure.",t:82,nn:"DETOURNE ",n:"Détourné "};
      o[18703] = {p:10000,c:"PP>5",w:30,es:true,fm:true,wd:true,v:false,l:1,g:82160,ep:18,d:"Lorsqu'il fait trop chaud, ce bouclier s'ouvre et un jus maladorant s'en échappe. La nature dans toute sa splendeur.",t:82,nn:"BIVALVE",n:"Bivalve"};
      o[18709] = {p:10000,c:"PP>7",w:30,es:true,fm:true,wd:true,v:false,l:1,g:82161,ep:18,d:"L'hélice de ce bouclier vous permettra de décoiffer vos adversaires et ainsi prendre l'avantage pour effectuer une attaque d'opportunité.",t:82,nn:"BOUCLIER A HELICE",n:"Bouclier à hélice"};
      o[18711] = {p:10000,c:"PP>5",w:30,es:true,fm:true,wd:true,v:false,l:1,g:82162,ep:18,d:"Ne faites pas semblant de comprendre ce que l'artisan a voulu exprimer au travers de cette œuvre.",t:82,nn:"BOUCLIER CUBISTE",n:"Bouclier cubiste"};
      o[18712] = {p:10000,c:"PP>4",w:30,es:true,fm:true,wd:true,v:false,l:1,g:82163,ep:18,d:"Ce bouclier n'a malheureusement pas le goût du miel, juste celui de la défaite imminente.",t:82,nn:"BOUCLIER ALVEOLE ",n:"Bouclier alvéolé "};
      o[18715] = {p:10000,c:"PP>3",w:30,es:true,fm:true,wd:true,v:false,l:1,g:82156,ep:18,d:"Ce bouclier est conçu pour être porté sur le dos. Certains s'en servent pour protéger leurs arrières, d'autres pour tourner le dos à la moindre difficulté.",t:82,nn:"BOUCLIER DU STALAK",n:"Bouclier du Stalak"};
      o[18718] = {p:10000,c:"PP>0",w:30,es:true,fm:true,wd:true,v:false,l:1,g:82157,ep:18,d:"Ce bouclier a été conçu par Harry Stote. A défaut de vous éviter une mort certaine, il apportera de jolies courbes à votre silhouette.",t:82,nn:"BOUCLIER DU CYCLOIDE",n:"Bouclier du Cycloïde"};
      o[19077] = {p:10000,c:"PP>0",w:30,es:true,fm:true,wd:true,v:false,l:1,g:82173,ep:18,d:"Certaines goules, dans un élan de lucidité, se mettent soudainement à attaquer leur maître. Anerice a initialement conçu ce bouclier pour pouvoir se défendre dans ce genre de situation, cela n’a jamais réellement fonctionné et elle a jusqu’ici toujours fini par les assommer avec.",t:82,nn:"BOUCLIER D'ANERICE",n:"Bouclier d'Anerice"};
      o[19598] = {p:10000,c:"PP>1",w:30,es:true,fm:true,wd:true,v:false,l:1,g:82188,ep:18,d:"Ce bouclier réfléchit les lumières. Ne cherchez donc pas à y voir votre reflet : tout comme celui de Solar, il n'y apparaîtra pas.",t:82,nn:"BOUCLIER DE SOLAR",n:"Bouclier de Solar"};
   }
   static function u2(o)
   {
      o[20278] = {v:true,wd:true,es:true,fm:true,ep:1,g:432,l:1,c:"",w:1,p:1,d:"Croire que cet équipement peut encore vous protéger du froid... Vous êtes bien naïf !",t:16,nn:"LE BENNET",n:"Le Bennêt"};
      o[20926] = {p:1,s:468,w:1,es:true,fm:true,wd:true,v:false,l:180,g:82228,ep:1,d:" mais puisque vous ne pratiquez pas la chocomancie",t:82,nn:"BOUCLIER DES CHOCOMANCIENS",n:"Bouclier des Chocomanciens"};
      o[21225] = {p:10000,c:"PP>1",w:30,es:true,fm:true,wd:true,v:false,l:1,g:82235,ep:18,d:"Les écailles d'un crocodaille sont aussi dures qu'une tête de Iop. Ce bouclier en étant recouvert est un accessoire indispensable à tout aventurier aimant se jeter sans réfléchir dans la mêlée.",t:82,nn:"CROCLIER",n:"Croclier"};
      o[22191] = {p:10000,c:"PP>2",w:30,es:true,fm:true,wd:true,v:false,l:1,g:82255,ep:18,d:"D'après une rumeur qui court dans les rangs des Sanguinaires, le bouclier de Guerre serait une représentation de sa véritable apparence. Étonnement, personne n'a osé lui poser la question de vive voix.",t:82,nn:"FORTERESSE DE GUERRE",n:"Forteresse de Guerre"};
      o[23621] = {p:10000,c:"PP>9",w:30,es:true,fm:true,wd:true,v:false,l:1,g:82283,ep:18,d:"Ce bouclier est à l'effigie d'un Yokomaïnu, le yokai protecteur des temples. Selon la tradition, il est capable de repousser les mauvais esprits. À défaut il vous permettra de faire fuir ces enfants agaçants qui vous demandent des bonbons à la période d'Halouine.",t:82,nn:"BOUCLIER DU YOKOMAINU",n:"Bouclier du Yokomaïnu"};
      o[40087] = {p:0,w:5,es:true,fm:true,wd:true,v:false,l:1,g:18,ep:1,d:"Le Nobodus est une sorte de faux dofus, qui procure de la sagesse a son porteur.",t:23,nn:"NOOBODUS",n:"Noobodus"};
      o[40196] = {p:10,w:2,es:true,fm:true,wd:true,v:false,l:200,g:700,ep:18,d:"Cette racine de Bulbig n'est pas comme les autres racines, elle peut être mâchée longuement sans vous faire perdre toutes vos dents. Attention, contrairement aux vraies sucreries, elle a très mauvais goût.",t:98,nn:"RACINE DU FANTOME BULBIG",n:"Racine du Fantôme Bulbig"};
      o[40197] = {p:20,w:2,es:true,fm:true,wd:true,v:false,l:200,g:710,ep:18,d:"Cette écorce magique est aussi résistante qu'un Bouclier du Captain Amakna, mais beaucoup moins belle tout de même.",t:96,nn:"ECORCE MAGIQUE DU FANTOME BULBIG",n:"Ecorce magique du Fantôme Bulbig"};
      o[40248] = {p:100,w:10,es:true,fm:true,wd:true,v:false,l:198,g:65751,ep:1,d:"Cette queue est si magique, qu'elle frétille encore, même après avoir été coupée, séchée, et empaillée. En cherchant bien, vous pourrez lui trouver une utilité autre que décorative.",t:65,nn:"QUEUE MAGIQUE DU PEKI GAROU",n:"Queue Magique du Péki Garou"};
      o[40249] = {p:1,w:1,es:true,fm:true,wd:true,v:false,l:158,g:54006,ep:1,d:"Qui aurait pu croire que le Péki Garou accepterait de se délester d'une touffe de poils pour vos beaux yeux ? Personne, à part Joche Banette, célèbre idiot du village d'Amakna, réputé pour son affection maladive pour les Pékis empaillés.",t:54,nn:"POIL DU PEKI GAROU",n:"Poil du Péki Garou"};
      o[40250] = {p:100,w:10,es:true,fm:true,wd:true,v:false,l:198,g:55721,ep:1,d:"Cette étoffe recouvrait les fesses poilues du Péki Garou avant que vous ne décidiez de le caresser à rebrousse-poils.",t:55,nn:"ETOFFE DU PEKI GAROU",n:"Etoffe du Péki Garou"};
      o[40285] = {p:0,c:"PG=7",w:10,es:true,fm:true,wd:false,v:false,l:1,g:13,d:"La légende raconte que la première forme de vie dans le monde des douze fût un arbre, le Sinople. Ses racines parcourent ce monde en y insufflant l'énergie et ses fruits contiennent le battement de douze cœurs.",t:23,nn:"DOFUS SINOPLE",n:"Dofus Sinople"};
      o[40286] = {p:0,c:"PG=3",w:10,es:true,fm:true,wd:false,v:false,l:1,g:13,d:"La légende raconte que la première forme de vie dans le monde des douze fût un arbre, le Sinople. Ses racines parcourent ce monde en y insufflant l'énergie et ses fruits contiennent le battement de douze cœurs.",t:23,nn:"DOFUS SINOPLE",n:"Dofus Sinople"};
      o[40287] = {p:0,c:"PG=5",w:10,es:true,fm:true,wd:false,v:false,l:1,g:13,d:"La légende raconte que la première forme de vie dans le monde des douze fût un arbre, le Sinople. Ses racines parcourent ce monde en y insufflant l'énergie et ses fruits contiennent le battement de douze cœurs.",t:23,nn:"DOFUS SINOPLE",n:"Dofus Sinople"};
      o[40288] = {p:0,c:"PG=4",w:10,es:true,fm:true,wd:false,v:false,l:1,g:13,d:"La légende raconte que la première forme de vie dans le monde des douze fût un arbre, le Sinople. Ses racines parcourent ce monde en y insufflant l'énergie et ses fruits contiennent le battement de douze cœurs.",t:23,nn:"DOFUS SINOPLE",n:"Dofus Sinople"};
      o[40289] = {p:0,c:"PG=11",w:10,es:true,fm:true,wd:false,v:false,l:1,g:13,d:"La légende raconte que la première forme de vie dans le monde des douze fût un arbre, le Sinople. Ses racines parcourent ce monde en y insufflant l'énergie et ses fruits contiennent le battement de douze cœurs.",t:23,nn:"DOFUS SINOPLE",n:"Dofus Sinople"};
      o[40290] = {p:0,c:"PG=1",w:10,es:true,fm:true,wd:false,v:false,l:1,g:13,d:"La légende raconte que la première forme de vie dans le monde des douze fût un arbre, le Sinople. Ses racines parcourent ce monde en y insufflant l'énergie et ses fruits contiennent le battement de douze cœurs.",t:23,nn:"DOFUS SINOPLE",n:"Dofus Sinople"};
      o[40291] = {p:0,c:"PG=2",w:10,es:true,fm:true,wd:false,v:false,l:1,g:13,d:"La légende raconte que la première forme de vie dans le monde des douze fût un arbre, le Sinople. Ses racines parcourent ce monde en y insufflant l'énergie et ses fruits contiennent le battement de douze cœurs.",t:23,nn:"DOFUS SINOPLE",n:"Dofus Sinople"};
      o[40292] = {p:0,c:"PG=8",w:10,es:true,fm:true,wd:false,v:false,l:1,g:13,d:"La légende raconte que la première forme de vie dans le monde des douze fût un arbre, le Sinople. Ses racines parcourent ce monde en y insufflant l'énergie et ses fruits contiennent le battement de douze cœurs.",t:23,nn:"DOFUS SINOPLE",n:"Dofus Sinople"};
      o[40293] = {p:0,c:"PG=6",w:10,es:true,fm:true,wd:false,v:false,l:1,g:13,d:"La légende raconte que la première forme de vie dans le monde des douze fût un arbre, le Sinople. Ses racines parcourent ce monde en y insufflant l'énergie et ses fruits contiennent le battement de douze cœurs.",t:23,nn:"DOFUS SINOPLE",n:"Dofus Sinople"};
   }
   static function u3(o)
   {
      o[40294] = {p:0,c:"PG=9",w:10,es:true,fm:true,wd:false,v:false,l:1,g:13,d:"La légende raconte que la première forme de vie dans le monde des douze fût un arbre, le Sinople. Ses racines parcourent ce monde en y insufflant l'énergie et ses fruits contiennent le battement de douze cœurs.",t:23,nn:"DOFUS SINOPLE",n:"Dofus Sinople"};
      o[40295] = {p:0,c:"PG=12",w:10,es:true,fm:true,wd:false,v:false,l:1,g:13,d:"La légende raconte que la première forme de vie dans le monde des douze fût un arbre, le Sinople. Ses racines parcourent ce monde en y insufflant l'énergie et ses fruits contiennent le battement de douze cœurs.",t:23,nn:"DOFUS SINOPLE",n:"Dofus Sinople"};
      o[40296] = {p:0,c:"PG=10",w:10,es:true,fm:true,wd:false,v:false,l:1,g:13,d:"La légende raconte que la première forme de vie dans le monde des douze fût un arbre, le Sinople. Ses racines parcourent ce monde en y insufflant l'énergie et ses fruits contiennent le battement de douze cœurs.",t:23,nn:"DOFUS SINOPLE",n:"Dofus Sinople"};
      o[40404] = {p:0,u:true,w:1,es:true,fm:true,wd:true,v:false,l:1,g:15,ep:1,d:"Sans son jumeaux, ce Dofus ne vaux rien",t:23,nn:"DOFUS BISCORNU",n:"Dofus Biscornu"};
      o[40405] = {p:0,u:true,w:1,es:true,fm:true,wd:true,v:false,l:1,g:17,ep:1,d:"Sans son jumeaux, ce Dofus ne vaux rien",t:23,nn:"DOFUS CORNU",n:"Dofus Cornu"};
      o[40753] = {p:10000,w:30,es:true,fm:true,wd:false,v:false,l:170,g:82154,ep:18,s:501,d:"wip.",t:82,nn:"BOUCLIER CROCOBURIO",n:"Bouclier Crocoburio"};
      o[41160] = {p:100000,w:5,es:true,fm:true,wd:true,v:false,l:1,g:23026,ep:1,d:"De par son aspect, et sa difformité, on réalise bien vite que ce faux Dofus provient très certainement d'un Shushu. Bien que l'on ignore de quelle manière, l'âme d'un de ces démons est enfermée à l'intérieur et ce dernier scrute intensément l'extérieur. Ses yeux, greffés aux parois de l’œuf, lui permettent de tout voir et de tout épier. Vous pouvez parfois entendre des chuchotements émaner du Shushu captif.",t:23,nn:"DOFUSHU",n:"Dofushu"};
      o[41206] = {nn:"DOFUS DE NOWEL",n:"Dofus de Nowel",t:23,d:"Ce Dofus, crée par le Père Nowel lui même, vous a été gracieusement offert pour votre bon comportement (pas forcément mérité), celui-ci vous offre un peu de puissance dans toutes les statistiques ainsi que de la vitalité.De quoi vous réchauffer le cœur et les miches en cette rude période.Faites attention à ne pas l'ingurgiter, vous aurez du mal à le digérer.",ep:1,g:26,l:1,wd:true,v:false,es:true,fm:false,w:1,p:1};
      o[41339] = {p:10,w:1,es:true,fm:true,wd:true,v:false,l:129,g:800,ep:16,d:"Ces poils de Fantôme Kitsou Nae sont doux comme la croupe d'une femelle Trool. De quoi vous rappeler de bons souvenirs.",t:54,nn:"POILS DE FANTOME KITSOU NAE",n:"Poils de Fantôme Kitsou Nae"};
      o[41340] = {p:10,w:1,es:true,fm:true,wd:true,v:false,l:191,g:801,ep:18,d:"Ces poils de Fantôme Kitsou Nufeu sont doux comme la croupe d'une femelle Trool. De quoi vous rappeler de bons souvenirs.",t:54,nn:"POILS DE FANTOME KITSOU NUFEU",n:"Poils de Fantôme Kitsou Nufeu"};
      o[41341] = {p:10,w:1,es:true,fm:true,wd:true,v:false,l:180,g:802,ep:16,d:"Ces poils de Fantôme Kitsou Nere sont doux comme la croupe d'une femelle Trool. De quoi vous rappeler de bons souvenirs.",t:54,nn:"POILS DE FANTOME KITSOU NERE",n:"Poils de Fantôme Kitsou Nere"};
      o[41342] = {p:10,w:1,es:true,fm:true,wd:true,v:false,l:160,g:803,ep:1,d:"Ces poils de Fantôme Kitsou Nakwa sont doux comme la croupe d'une femelle Trool. De quoi vous rappeler de bons souvenirs.",t:54,nn:"POILS DE FANTOME KITSOU NAKWA",n:"Poils de Fantôme Kitsou Nakwa"};
      o[41343] = {p:10,w:2,es:true,fm:true,wd:true,v:false,l:119,g:800,ep:18,d:"Cette peau de Fantôme Kitsou Nae est d'une qualité exceptionnelle, découpée en de multiples lanières, elle pourrait faire un excellent fouet. C'est le cadeau idéal à offrir aux parents dont les enfants sont trop effrontés.",t:59,nn:"PEAU DE FANTOME KITSOU NAE",n:"Peau de Fantôme Kitsou Nae"};
      o[41344] = {p:10,w:2,es:true,fm:true,wd:true,v:false,l:191,g:801,ep:18,d:"Cette peau de Fantôme Kitsou Nufeu est d'une qualité exceptionnelle, découpée en de multiples lanières, elle pourrait faire un excellent fouet. C'est le cadeau idéal à offrir aux parents dont les enfants sont trop effrontés.",t:59,nn:"PEAU DE FANTOME KITSOU NUFEU",n:"Peau de Fantôme Kitsou Nufeu"};
      o[41345] = {p:10,w:2,es:true,fm:true,wd:true,v:false,l:180,g:802,ep:18,d:"Cette peau de Fantôme Kitsou Nere est d'une qualité exceptionnelle, découpée en de multiples lanières, elle pourrait faire un excellent fouet. C'est le cadeau idéal à offrir aux parents dont les enfants sont trop effrontés.",t:59,nn:"PEAU DE FANTOME KITSOU NERE",n:"Peau de Fantôme Kitsou Nere"};
      o[41346] = {p:10,w:2,es:true,fm:true,wd:true,v:false,l:160,g:803,ep:1,d:"Cette peau de Fantôme Kitsou Nakwa est d'une qualité exceptionnelle, découpée en de multiples lanières, elle pourrait faire un excellent fouet. C'est le cadeau idéal à offrir aux parents dont les enfants sont trop effrontés.",t:59,nn:"PEAU DE FANTOME KITSOU NAKWA",n:"Peau de Fantôme Kitsou Nakwa"};
      o[41347] = {p:100,w:2,es:true,fm:true,wd:true,v:false,l:195,g:804,ep:1,d:"Cette énorme peau distendue du Fantôme Maître Tanukouï San pourrait faire une excellente bourse pour ranger vos kamas.",t:59,nn:"PEAU DU FANTOME MAITRE TANUKOUI SAN",n:"Peau du Fantôme Maître Tanukouï San"};
      o[41348] = {p:100,w:2,es:true,fm:true,wd:true,v:false,l:195,g:804,ep:1,d:"Ces poils de Tanukouï San ne sentent pas très bon, mais qu'importe, ce sont tout de même des poils de Tanukouï San.",t:54,nn:"POILS DE FANTOME MAITRE TANUKOUI SAN",n:"Poils de Fantôme Maître Tanukouï San"};
      o[41349] = {p:10,w:200,es:true,fm:true,wd:true,v:false,l:195,g:1000,ep:1,d:"Ces énormes testicules sont recouverts d'un très doux duvet qui prévient à merveille les attaques magiques, mais aussi des coups d'échasses que le Tanukouï San se donne lorsqu'il ne fait pas attention, ou lorsqu'il entre en transe lors de l'invocation d'une femelle Tanuki Chan. Dans tous les cas, vous n'avez pas n'importe quoi entre les mains.",t:15,nn:"TESTICULES DU FANTOME MAITRE TANUKOUI SAN",n:"Testicules du Fantôme Maître Tanukouï San"};
      o[41354] = {p:0,w:1,es:true,fm:true,wd:true,v:false,l:20,g:950,ep:1,d:"Ce trèfle constitue un élément essentiel de la nourriture des Tabis. Les éleveurs font tout de même attention dans la mesure où le Trèfle à 5 feuilles provoque des ballonnements chez les tabis.",t:36,nn:"TREFLE A 5 FEUILLES MAGIQUE",n:"Trèfle à 5 feuilles Magique"};
   }
   static function u4(o)
   {
      o[41358] = {p:10,w:1,es:true,fm:true,wd:true,v:false,l:200,g:805,ep:18,d:"Une fois de plus le Maître Pandore a voulu faire le malin, et s'est pris une bonne leçon qu'il n'oubliera pas de si tôt. Il aurait mieux fait de rester au fond de sa boîte.",t:54,nn:"POILS DU FANTOME MAITRE PANDORE",n:"Poils du Fantôme Maître Pandore"};
      o[41359] = {p:10,w:1,es:true,fm:true,wd:true,v:false,l:200,g:804,ep:18,d:"Usée par les attaques magiques, desséchée par le vent de l'île de Pandala, cette peau est désormais d'une piètre qualité, et pourtant vous semblez vous y attacher, comme si vous cherchiez à garder un précieux souvenir de ce brave Maître Pandore, qui a tout de même failli vous ôter la vie plusieurs fois sans aucun remord. C'est dans ce genre de situations que l'on reconnaît un véritable monstre d'une petite nature.",t:59,nn:"PEAU DU FANTOME MAITRE PANDORE",n:"Peau du Fantôme Maître Pandore"};
      o[41360] = {p:1,w:1,es:true,fm:true,wd:true,v:false,l:400,g:806,ep:18,d:"Qui aurait pu croire que le Péki accepterait de se délester d'une touffe de poils pour vos beaux yeux ? Personne, à part Joche Banette, célèbre idiot du village d'Amakna, réputé pour son affection maladive pour les Pékis empaillés.",t:54,nn:"POIL DU FANTOME PEKI PEKI",n:"Poil du Fantôme Péki Péki"};
      o[41361] = {p:100,w:10,es:true,fm:true,wd:true,v:false,l:400,g:800,ep:18,d:"Cette étoffe recouvrait les fesses poilues du Péki avant que vous ne décidiez de le caresser à rebrousse-poils.",t:55,nn:"ETOFFE DU FANTOME PEKI PEKI",n:"Etoffe du Fantôme Péki Péki"};
      o[41362] = {p:100,w:10,es:true,fm:true,wd:true,v:false,l:400,g:800,ep:18,d:"Cette queue est si magique, qu'elle frétille encore, même après avoir été coupée, séchée, et empaillée. En cherchant bien, vous pourrez lui trouver une utilité autre que décorative.",t:65,nn:"QUEUE MAGIQUE DU FANTOME PEKI PEKI",n:"Queue Magique du Fantôme Péki Péki"};
      o[41465] = {nn:"BATON DE FECA",n:"Bâton de Feca",t:4,d:"Cette arme vous est prêtée par Notend Less qui voit en vous du potentiel... Bon, en réalité c'est plutôt votre côté \"bête de foire\" qui l'intéressait. Pas très élogieux. Dans tous les cas, elle vous permet de revêtir temporairement les traits d'une classe et c'est déjà pas si mal.",ep:12,g:42,l:50,wd:false,v:false,es:true,fm:false,w:0,an:12,e:[5,4,1,1,40,40,false,false],c:"PB=86",p:100};
      o[41473] = {nn:"ARC DE CRA ",n:"Arc de Crâ ",t:2,d:"Cette arme vous est prêtée par Notend Less qui voit en vous du potentiel... Bon, en réalité c'est plutôt votre côté \"bête de foire\" qui l'intéressait. Pas très élogieux. Dans tous les cas, elle vous permet de revêtir temporairement les traits d'une classe et c'est déjà pas si mal.",ep:9,g:39,l:50,wd:false,v:false,es:true,fm:false,w:0,an:10,e:[10,4,2,7,30,50,false,true],c:"PB=86",p:100};
      o[41474] = {nn:"BATON DE SADIDA",n:"Bâton de Sadida",t:4,d:"Cette arme vous est prêtée par Notend Less qui voit en vous du potentiel... Bon, en réalité c'est plutôt votre côté \"bête de foire\" qui l'intéressait. Pas très élogieux. Dans tous les cas, elle vous permet de revêtir temporairement les traits d'une classe et c'est déjà pas si mal.",ep:12,g:54,l:50,wd:false,v:false,es:true,fm:false,w:0,an:12,e:[5,4,1,1,40,40,false,false],c:"PB=86",p:100};
      o[41642] = {p:1,w:1,es:true,fm:true,wd:true,v:false,l:1,g:9022,ep:1,d:"Cet anneau, forgé à partir des essences de l'arbre Eniripsa et incrusté de minuscules éclats de pierre Pandawa, brille d'une lumière douce. Conçu spécialement pour les débutants, il accorde à son porteur la sagesse des anciens et la puissance du combat.",t:9,nn:"ANNEAU DU NOVICE ECLAIRE ",n:"Anneau du Novice Éclairé "};
      o[41643] = {p:1,w:5,es:true,fm:true,wd:true,v:false,l:1,g:16,c:"PO=41645",ep:1,d:"Cet œuf de dragon, plus petit et moins brillant que ses illustres aînés, est souvent le premier que les aventuriers trouvent sur leur chemin. Il brille d'une lueur douce, rappelant les premières étapes de tout grand voyage. Les sages disent que chaque grand héro a débuté avec un Dofus Émergent, lui permettant de se familiariser avec la puissance des véritables Dofus. (Ne peut être équipé avec un autre Dofus ; se déséquipe automatiquement si un autre est équipé.)",t:23,nn:"DOFUS EMERGENT",n:"Dofus Émergent"};
      o[42380] = {nn:"DAGUES SACRIEUR ENCHANTE ",n:"Dagues Sacrieur enchanté ",t:5,d:"Cette arme, prêtée par Allister en personne, vous sera indispensable pour triompher des brèches surgissant dans le monde des Douze.",ep:18,g:43,l:50,wd:false,v:false,es:true,fm:false,w:0,an:13,e:[15,3,1,1,35,50,false,false],c:"",p:100};
      o[42381] = {nn:"BATON DE FECA ENCHANTE ",n:"Bâton de Feca enchanté ",t:4,d:"Cette arme, prêtée par Allister en personne, vous sera indispensable pour triompher des brèches surgissant dans le monde des Douze.",ep:12,g:42,l:50,wd:false,v:false,es:true,fm:false,w:0,an:12,e:[5,4,1,1,40,40,false,false],c:"",p:100};
      o[42382] = {nn:"MARTEAU OSAMODAS ENCHANTE ",n:"Marteau Osamodas enchanté ",t:7,d:"Cette arme, prêtée par Allister en personne, vous sera indispensable pour triompher des brèches surgissant dans le monde des Douze.",ep:9,g:37,l:50,wd:false,v:false,es:true,fm:false,w:0,an:15,e:[10,4,1,1,50,50,false,false],c:"",p:100};
      o[42383] = {nn:"PELLE ENUTROF ENCHANTE ",n:"Pelle Enutrof enchanté ",t:8,d:"Cette arme, prêtée par Allister en personne, vous sera indispensable pour triompher des brèches surgissant dans le monde des Douze.",ep:1,g:4,l:50,wd:false,v:false,es:true,fm:false,w:0,an:16,e:[5,4,1,1,50,50,false,false],c:"",p:100};
      o[42384] = {nn:"DAGUES SRAM ENCHANTE ",n:"Dagues Sram enchanté ",t:5,d:"Cette arme, prêtée par Allister en personne, vous sera indispensable pour triompher des brèches surgissant dans le monde des Douze.",ep:18,g:34,l:50,wd:false,v:false,es:true,fm:false,w:0,an:13,e:[15,3,1,1,30,50,false,false],c:"",p:100};
      o[42385] = {nn:"MARTEAU XELOR ENCHANTE ",n:"Marteau Xelor enchanté ",t:7,d:"Cette arme, prêtée par Allister en personne, vous sera indispensable pour triompher des brèches surgissant dans le monde des Douze.",ep:9,g:43,l:50,wd:false,v:false,es:true,fm:false,w:0,an:15,e:[10,4,1,1,50,50,false,false],c:"",p:100};
      o[42386] = {nn:"EPEE ECAFLIP ENCHANTE ",n:"Epée Ecaflip enchanté ",t:6,d:"Cette arme, prêtée par Allister en personne, vous sera indispensable pour triompher des brèches surgissant dans le monde des Douze.",ep:1,g:41,l:50,wd:false,v:false,es:true,fm:false,w:0,an:14,e:[15,4,1,1,40,50,false,false],c:"",p:100};
      o[42387] = {nn:"BAGUETTE D'ENIRIPSA ENCHANTE ",n:"Baguette d'Eniripsa enchanté ",t:3,d:"Cette arme, prêtée par Allister en personne, vous sera indispensable pour triompher des brèches surgissant dans le monde des Douze.",ep:9,g:39,l:50,wd:false,v:false,es:true,fm:false,w:0,an:11,e:[10,4,2,4,50,50,false,true],c:"",p:100};
      o[42388] = {nn:"EPEE DE IOP ENCHANTE ",n:"Epée de Iop enchanté ",t:6,d:"Cette arme, prêtée par Allister en personne, vous sera indispensable pour triompher des brèches surgissant dans le monde des Douze.",ep:1,g:16,l:50,wd:false,v:false,es:true,fm:false,w:0,an:14,e:[15,4,1,1,40,50,false,false],c:"",p:100};
      o[42389] = {nn:"ARC DE CRA ENCHANTE ",n:"Arc de Crâ enchanté ",t:2,d:"Cette arme, prêtée par Allister en personne, vous sera indispensable pour triompher des brèches surgissant dans le monde des Douze.",ep:9,g:39,l:50,wd:false,v:false,es:true,fm:false,w:0,an:10,e:[10,4,2,7,30,50,false,true],c:"",p:100};
   }
   static function u5(o)
   {
      o[42390] = {nn:"BATON DE SADIDA ENCHANTE ",n:"Bâton de Sadida enchanté ",t:4,d:"Cette arme, prêtée par Allister en personne, vous sera indispensable pour triompher des brèches surgissant dans le monde des Douze.",ep:12,g:54,l:50,wd:false,v:false,es:true,fm:false,w:0,an:12,e:[5,4,1,1,40,40,false,false],c:"",p:100};
      o[42391] = {nn:"HACHE DU PANDAWA ENCHANTE ",n:"Hache du Pandawa enchanté ",t:19,d:"Cette arme, prêtée par Allister en personne, vous sera indispensable pour triompher des brèches surgissant dans le monde des Douze.",ep:18,g:32,l:50,wd:false,v:false,es:true,fm:false,w:0,an:17,e:[5,4,1,1,50,50,false,false],c:"",p:100};
      o[42392] = {nn:"DAGUES SACRIEUR ENCHANTE ",n:"Dagues Sacrieur enchanté ",t:5,d:"Cette arme, prêtée par Allister en personne, vous sera indispensable pour triompher des brèches surgissant dans le monde des Douze.",ep:18,g:43,l:50,wd:false,v:false,es:true,fm:false,w:0,an:13,e:[15,3,1,1,35,50,false,false],c:"",p:100};
      o[42393] = {nn:"BATON DE FECA ENCHANTE ",n:"Bâton de Feca enchanté ",t:4,d:"Cette arme, prêtée par Allister en personne, vous sera indispensable pour triompher des brèches surgissant dans le monde des Douze.",ep:12,g:42,l:50,wd:false,v:false,es:true,fm:false,w:0,an:12,e:[5,4,1,1,40,40,false,false],c:"",p:100};
      o[42394] = {nn:"MARTEAU OSAMODAS ENCHANTE ",n:"Marteau Osamodas enchanté ",t:7,d:"Cette arme, prêtée par Allister en personne, vous sera indispensable pour triompher des brèches surgissant dans le monde des Douze.",ep:9,g:37,l:50,wd:false,v:false,es:true,fm:false,w:0,an:15,e:[10,4,1,1,50,50,false,false],c:"",p:100};
      o[42395] = {nn:"PELLE ENUTROF ENCHANTE ",n:"Pelle Enutrof enchanté ",t:8,d:"Cette arme, prêtée par Allister en personne, vous sera indispensable pour triompher des brèches surgissant dans le monde des Douze.",ep:1,g:4,l:50,wd:false,v:false,es:true,fm:false,w:0,an:16,e:[5,4,1,1,50,50,false,false],c:"",p:100};
      o[42396] = {nn:"DAGUES SRAM ENCHANTE ",n:"Dagues Sram enchanté ",t:5,d:"Cette arme, prêtée par Allister en personne, vous sera indispensable pour triompher des brèches surgissant dans le monde des Douze.",ep:18,g:34,l:50,wd:false,v:false,es:true,fm:false,w:0,an:13,e:[15,3,1,1,30,50,false,false],c:"",p:100};
      o[42397] = {nn:"MARTEAU XELOR ENCHANTE ",n:"Marteau Xelor enchanté ",t:7,d:"Cette arme, prêtée par Allister en personne, vous sera indispensable pour triompher des brèches surgissant dans le monde des Douze.",ep:9,g:43,l:50,wd:false,v:false,es:true,fm:false,w:0,an:15,e:[10,4,1,1,50,50,false,false],c:"",p:100};
      o[42398] = {nn:"EPEE ECAFLIP ENCHANTE ",n:"Epée Ecaflip enchanté ",t:6,d:"Cette arme, prêtée par Allister en personne, vous sera indispensable pour triompher des brèches surgissant dans le monde des Douze.",ep:1,g:41,l:50,wd:false,v:false,es:true,fm:false,w:0,an:14,e:[15,4,1,1,40,50,false,false],c:"",p:100};
      o[42399] = {nn:"BAGUETTE D'ENIRIPSA ENCHANTE ",n:"Baguette d'Eniripsa enchanté ",t:3,d:"Cette arme, prêtée par Allister en personne, vous sera indispensable pour triompher des brèches surgissant dans le monde des Douze.",ep:9,g:39,l:50,wd:false,v:false,es:true,fm:false,w:0,an:11,e:[10,4,2,4,50,50,false,true],c:"",p:100};
      o[42400] = {nn:"EPEE DE IOP ENCHANTE ",n:"Epée de Iop enchanté ",t:6,d:"Cette arme, prêtée par Allister en personne, vous sera indispensable pour triompher des brèches surgissant dans le monde des Douze.",ep:1,g:16,l:50,wd:false,v:false,es:true,fm:false,w:0,an:14,e:[15,4,1,1,40,50,false,false],c:"",p:100};
      o[42401] = {nn:"ARC DE CRA ENCHANTE ",n:"Arc de Crâ enchanté ",t:2,d:"Cette arme, prêtée par Allister en personne, vous sera indispensable pour triompher des brèches surgissant dans le monde des Douze.",ep:9,g:39,l:50,wd:false,v:false,es:true,fm:false,w:0,an:10,e:[10,4,2,7,30,50,false,true],c:"",p:100};
      o[42402] = {nn:"BATON DE SADIDA ENCHANTE ",n:"Bâton de Sadida enchanté ",t:4,d:"Cette arme, prêtée par Allister en personne, vous sera indispensable pour triompher des brèches surgissant dans le monde des Douze.",ep:12,g:54,l:50,wd:false,v:false,es:true,fm:false,w:0,an:12,e:[5,4,1,1,40,40,false,false],c:"",p:100};
      o[42403] = {nn:"HACHE DU PANDAWA ENCHANTE ",n:"Hache du Pandawa enchanté ",t:19,d:"Cette arme, prêtée par Allister en personne, vous sera indispensable pour triompher des brèches surgissant dans le monde des Douze.",ep:18,g:32,l:50,wd:false,v:false,es:true,fm:false,w:0,an:17,e:[5,4,1,1,50,50,false,false],c:"",p:100};
      o[43220] = {n:"Coquillage Ité ",nn:"COQUILLAGE ITE ",t:15,d:"Comme ce coquillage ne tient pas en place, une blague très en vogue à Vulkania consiste à le glisser dans le maillot de bain des surfeurs.",ep:0,g:24943,l:1,wd:false,v:false,es:true,fm:true,w:1,p:1000};
      o[43221] = {n:"Coquillage Enstouriste",nn:"COQUILLAGE ENSTOURISTE",t:15,d:"Face au succès grandissant de la cueillette journalière des coquillages, et craignant une pénurie des coquillages vulkains, l'Agence Touriste a importé ce coquillage qui, à l'instar des touristes en été, se reproduit extrêmement vite.",ep:0,g:24941,l:1,wd:false,v:false,es:true,fm:true,w:1,p:1000};
      o[43222] = {n:"Coquillage Enda",nn:"COQUILLAGE ENDA",t:15,d:"Quelle que soit la période de l'année, ce coquillage est toujours à l'heure.",ep:0,g:24942,l:1,wd:false,v:false,es:true,fm:true,w:1,p:1000};
      o[43223] = {n:"Coquillage Accio",nn:"COQUILLAGE ACCIO",t:15,d:"De nature sanguinaire, ce coquillage déteste les touristes et se laisse très rarement attraper. C'est pour cette raison qu'il est l'objet le plus prisé lors des concours de cueillette de coquillages.",ep:0,g:24944,l:1,wd:false,v:false,es:true,fm:true,w:1,p:1000};
      o[43224] = {n:"Coquillage Ité magique",nn:"COQUILLAGE ITE MAGIQUE",t:15,d:"Comme ce coquillage ne tient pas en place, une blague très en vogue à Vulkania consiste à le glisser dans le maillot de bain des surfeurs.",ep:0,g:24943,l:1,wd:false,v:false,es:true,fm:true,w:1,p:1000};
      o[43225] = {n:"Coquillage Enstouriste magique",nn:"COQUILLAGE ENSTOURISTE MAGIQUE",t:15,d:"Face au succès grandissant de la cueillette journalière des coquillages, et craignant une pénurie des coquillages vulkains, l'Agence Touriste a importé ce coquillage qui, à l'instar des touristes en été, se reproduit extrêmement vite.",ep:0,g:24941,l:1,wd:false,v:false,es:true,fm:true,w:1,p:1000};
   }
   static function u6(o)
   {
      o[43226] = {n:"Coquillage Enda magique",nn:"COQUILLAGE ENDA MAGIQUE",t:15,d:"Quelle que soit la période de l'année, ce coquillage est toujours à l'heure.",ep:0,g:24942,l:1,wd:false,v:false,es:true,fm:true,w:1,p:1000};
      o[43227] = {n:"Coquillage Accio magique",nn:"COQUILLAGE ACCIO MAGIQUE",t:15,d:"De nature sanguinaire, ce coquillage déteste les touristes et se laisse très rarement attraper. C'est pour cette raison qu'il est l'objet le plus prisé lors des concours de cueillette de coquillages.",ep:0,g:24944,l:1,wd:false,v:false,es:true,fm:true,w:1,p:1000};
      o[43274] = {p:10,w:5,es:true,fm:true,wd:true,v:false,l:50,g:24264,ep:20,d:"Cet éklat usé par le temps semble trop poli pour être honnête.",t:15,nn:"EKLAT DE KROKILLE",n:"Eklat de Krokille"};
      o[43397] = {p:10,w:1,es:true,fm:true,wd:true,v:false,l:100,g:1,ep:19,d:"A force de supporter le poids incommensurable de ses énormes testicules, les os du Tanukouï San ont fini par devenir incroyablement résistants.",t:47,nn:"OS DU FANTOME MAITRE TANUKOUI SAN",n:"Os du Fantôme Maître Tanukouï San"};
      o[43480] = {p:1,w:1,es:true,fm:true,wd:true,v:false,l:181,g:900,ep:1,d:"Cet œil semble indissociable de son verre de lunette. Dommage, vous auriez peut-être pu essayer de le gober.",t:109,nn:"ŒIL DE SAPEUR",n:"Œil de Sapeur"};
      o[43481] = {p:1,w:5,es:true,fm:true,wd:true,v:false,l:189,g:900,ep:1,d:"Il est illusoire de croire que les Gobus sont issus d'œufs puisque ce sont des créatures mécaniques. Si l'on suit la logique des Gobelins, les œufs sont donc eux aussi mécaniques. Vous comprenez soudainement pourquoi les Gobelins sont tout en bas de l'échelle du règne animal, juste à côté des larves.",t:105,nn:"ŒUF DE GOBUS",n:"Œuf de Gobus"};
      o[43560] = {nn:"CARNIFLORE",n:"Carniflore",t:35,d:"Cette jolie fleur témoigne de la sensibilité de son ancien propriétaire. Même le plus féroce des Kannibouls peut avoir un côté fleur bleue !",ep:5,g:35636,l:60,v:false,wd:true,es:true,fm:true,w:1,p:10};
      o[43576] = {p:57000,e:[7,4,1,1,30,100,false,false],an:12,w:15,es:true,fm:true,wd:true,v:false,l:176,g:59,ep:19,d:"Ce bâton étrange, est une version améliorée du célèbre God Rod. En effet, ce bâton a été imaginé et confectionné après les nombreux tests du God Rod effectués par les Prêtresses de l'Amour. Ce modèle a même été utilisé et usé par Kuri en personne, ce qui en fait en quelque sorte une pièce unique.",t:4,nn:"ROD GERSE DU BETA-TESTEUR",n:"Rod Gerse du Bêta-Testeur"};
      o[43577] = {p:54854,s:120,e:[5,4,1,1,50,50,false,false],an:17,w:15,es:true,fm:true,wd:true,v:false,l:176,g:51,ep:23,d:"Les différentes lamelles de cette hache permettent de couper très rapidement le saucisson. Un seul coup de hache permet de couper trois tranches. Pour tuer les ennemis, c'est un peu moins utile, sauf si vous avez l'habitude de les manger en tranches.",t:19,nn:"HACHE A LAMELLES DU BETA-TESTEUR",n:"Hache à Lamelles du Bêta-Testeur"};
      o[43578] = {nn:"L'ARC ADIE DU BETA-TESTEUR",n:"L'Arc Adie du Bêta-Testeur",t:2,d:"Cet arc a été assemblé avec des matériaux d'une grande qualité. En le saisissant, un grand pouvoir s'en dégage et cela se ressent également dans les flèches tirées. ",ep:1,g:69,l:195,wd:true,v:false,es:true,fm:true,w:20,an:10,e:[7,5,2,7,50,50,false,true],s:163,p:350};
      o[43606] = {ep:1,p:5200,s:195,w:10,es:true,fm:true,wd:false,v:false,l:48,g:1186,d:"La plupart des aventuriers trouvent cette amulette particulièrement difficile à porter : non pas à cause de son poids trop élevé, de ses prérequis trop hauts ou de sa puissance trop faible, mais à cause de la moustache qui l'orne. C'est d'ailleurs probablement parce qu'il assume entièrement la sienne que le Boostache est un monstre aussi respecté.",t:1,nn:"AMULETTE DU BOOSTACHE",n:"Amulette du Boostache"};
      o[43607] = {ep:11,p:5200,s:195,w:10,es:true,fm:true,wd:false,v:false,l:44,g:9214,d:"Peu importe au Boostache d'avoir perdu son anneau, puisqu'il n'a pas de doigts. D'ailleurs la seule chose qui lui importe c'est sa moustache. C'est un bien petit trophée que vous tenez là.",t:9,nn:"ANNEAU DU BOOSTACHE",n:"Anneau du Boostache"};
      o[43608] = {ep:1,p:5200,s:195,w:10,es:true,fm:true,wd:false,v:false,l:45,g:10197,d:"Enfant, le Boostache ne cessait de jouer à 1, 2, 3, soleil. Encore aujourd'hui, il adore se faufiler dans le dos des aventuriers, s'arrêter net s'ils se retournent, l'air de rien, pour les attaquer sauvagement une fois qu'il a fini par les atteindre. C'est puéril et exaspérant, mais cette technique a fait ses preuves.",t:10,nn:"CEINTURE DU BOOSTACHE",n:"Ceinture du Boostache"};
      o[43609] = {ep:1,p:5400,s:195,w:10,es:true,fm:true,wd:false,v:false,l:41,g:17218,d:"Avec cette cape qui, comme le Boostache, brille dans le noir, vous vous ferez repérer systématiquement lors de vos infiltrations, n'arriverez plus à dormir, et exaspérerez vos proches en soirée. Idéal pour se pimenter l'existence ou se faire passer pour une lumière.",t:17,nn:"CAPE DU BOOSTACHE",n:"Cape du Boostache"};
      o[43623] = {nn:"BOOSTOPLASME",n:"Boostoplasme",t:15,d:"Nul ne sait comment Boostache sécrète cette curieuse substance. Tout ce qu'on peut dire, c'est qu'elle est blanche, collante et qu'elle brille dans la nuit...",ep:5,g:15786,l:40,v:false,wd:true,es:true,fm:true,w:1,p:10};
      o[43624] = {nn:"MOUSTACHE DE BOOSTACHE",n:"Moustache de Boostache",t:54,d:"Le Boostache a toujours été complexé de ne pas avoir de poils au menton... et de ne pas avoir de menton du tout, d'ailleurs ! C'est donc pour compenser qu'il s'est laissé pousser ces superbes moustaches.",ep:5,g:54680,l:40,v:false,wd:true,es:true,fm:true,w:1,p:10};
      o[43640] = {p:1,w:5,es:true,fm:true,wd:false,v:false,l:1,g:17,ep:1,d:"Œuf issu de la parfaite fusion entre Grozilla et Grasmera. Ses cornes laissent présager qu'une créature féroce sommeille à l'intérieur",t:23,nn:"DOKILLE",n:"Dokille"};
      o[43656] = {p:100,a:true,w:0,es:true,fm:true,wd:true,l:1,g:24953,ep:13,d:"Ces jetons rares peuvent être obtenus en éliminant les puissants monstres de Vulkania. Une fois que vous en avez collecté 25, vous pourrez les échanger auprès de Henry Encore contre une récompense spéciale.",t:15,nn:"JETON DRACONIQUE",n:"Jeton Draconique"};
      o[43712] = {p:100,w:2,es:true,fm:true,wd:true,v:false,l:200,g:15841,ep:1,d:"Ce cœur rouillé n'a pas battu la chamade depuis bien longtemps.",t:15,nn:"CŒUR DE MERKATOR",n:"Cœur de Merkator"};
      o[43719] = {p:100,w:1,es:true,fm:true,wd:true,v:false,l:80,g:54694,ep:1,d:"Cette barbe ira à merveille avec votre panoplie de Nowel. Voilà de quoi effrayer encore davantage les enfants !",t:54,nn:"BARBE DU WA WOBOT",n:"Barbe du Wa Wobot"};
   }
   static function u7(o)
   {
      o[43720] = {p:100,w:1,es:true,fm:true,wd:true,v:false,l:80,g:150007,ep:1,d:"La garde rapprochée du Wa Wabbit utilise ce genre de boulon comme porte-bonheur. Cela les aiderait à garder les pieds sur terre",t:15,nn:"BOULON WABBIT",n:"Boulon Wabbit"};
      o[43722] = {p:100,w:4,es:true,fm:true,wd:true,v:false,l:1,g:7,ep:1,d:"WIP.",t:9,nn:"ANNEAU TEST PRESSION",n:"Anneau test Pression"};
      o[43723] = {p:100,w:4,es:true,fm:true,wd:true,v:false,l:1,g:7,ep:1,d:"WIP.",t:9,nn:"ANNEAU TEST PRESSION",n:"Anneau test Pression"};
      o[43724] = {p:100,w:4,es:true,fm:true,wd:true,v:false,l:1,g:7,ep:1,d:"WIP.",t:9,nn:"ANNEAU PANDATAK",n:"Anneau Pandatak"};
      o[43747] = {an:15,s:220,p:700,w:10,es:true,fm:true,wd:true,v:false,l:81,g:50140,ep:1,d:"Cette cape pèse bien lourd sur vos épaules. Est-ce le poids de la culpabilité du Wa Wabbit ou plutôt de la vôtre ?",t:17,nn:"CAPE DU WA WOBOT",n:"Cape du Wa Wobot"};
      o[43748] = {an:15,s:220,p:850,w:10,es:true,fm:true,wd:true,v:false,l:80,g:50135,ep:1,d:"Étant donné son poids, le Wa Wabbit ne sort cette couronne que pour les grandes occasions. Davantage conseillée pour les fortes têtes, elle pourra toujours vous servir comme d'un bouclier si vous ne vous sentez pas l'étoffe d'un wa.",t:16,nn:"COURONNE DU WA WOBOT",n:"Couronne du Wa Wobot"};
      o[43749] = {an:15,s:220,p:830,w:10,es:true,fm:true,wd:true,v:false,l:83,g:10253,ep:1,d:"Cette ceinture est en réalité totalement creuse et abrite une des réserves de cawottes personnelle du Wa Wabbit. Cela pourrait bien vous sauver la vie si un jour vous vous perdez au fin fond de la forêt des pins perdus.",t:10,nn:"CEINTURE DU WA WOBOT",n:"Ceinture du Wa Wobot"};
      o[43929] = {p:1,w:1,es:true,fm:true,wd:true,v:false,l:170,g:54684,ep:1,d:"Ces poils ont été arrachés à Daïgoro lors d'un violent combat. Heureusement pour lui, les poils de Pandawa repoussent vite.",t:54,nn:"POILS DE DAIGORO",n:"Poils de Daïgoro"};
      o[43930] = {p:1,w:1,es:true,fm:true,wd:true,v:false,l:170,g:15796,ep:1,d:"Qui aurait pu croire qu'à son âge, Daïgoro portait encore des couches ? Ca vous fait au moins ça en commun..",t:15,nn:"COUCHE DE DAIGORO",n:"Couche de Daïgoro"};
      o[43931] = {p:100,w:4,es:true,fm:true,wd:true,v:false,l:170,g:1210,s:222,ep:1,d:"Daïgoro a récupéré ce collier de perles couleur sang sur la dépouille du chef des Kitsous ayant attaqué son village jadis, Red. Espérez que personne ne vous demande où vous avez récupéré le vôtre : avouer que vous en avez simplement demandé une copie à votre bijoutier ne vous fera pas passer pour un maître du Pandawushu.",t:1,nn:"COLLIER ROUGE DE DAIGORO",n:"Collier Rouge de Daïgoro"};
      o[43932] = {e:[5,4,1,1,40,50,false,false],s:222,v:true,wd:true,es:true,fm:true,an:12,ep:2,g:4108,l:172,c:"CI>4",w:18,p:10000,d:"Daïgoro s'est fabriqué ce bâton à partir des restes encore fumants de son village, après sa destruction. Il a bien failli pouvoir s'en créer un autre à partir des vôtres.",t:4,nn:"BATON DE DAIGORO",n:"Bâton de Daïgoro"};
      o[43933] = {p:3000,w:20,es:true,fm:true,wd:true,v:false,l:175,s:222,g:10216,ep:1,d:"Ce pagne porte les stigmates de l'entraînement acharné que s'est imposé Daïgoro des années durant dans le seul but de parvenir à vaincre Zatoïshwan un jour. Étonnamment, il ne sent le renfermé que depuis que vous l'avez enfilé.",t:10,nn:"PAGNE DE DAIGORO",n:"Pagne de Daïgoro"};
      o[43934] = {p:1400,w:5,es:true,fm:true,wd:true,v:false,l:174,s:222,g:16320,ep:5,d:"Vous venez d'adopter la même coiffure que celle que porte Daïgoro depuis sa plus tendre enfance. En revanche vous n'avez pas son excuse : lui n'a eu personne pour lui dire qu'elle est désormais démodée depuis une bonne décennie.",t:16,nn:"COIFFE DE DAIGORO",n:"Coiffe de Daïgoro"};
      o[43957] = {p:75000,w:20,es:true,fm:true,wd:true,v:false,l:199,g:40100,ep:22,d:"Cette cape servait autrefois d'ornement sur la statue principale du Temple Pandawa, avant que Péki Garou  ne décide de s'en servir comme tapis de sieste pendant un siècle ou deux. Résultat : elle imprègne son porteur d'une odeur de lait de bambou fermenté et d'une aura spectrale qui fait hérisser les poils de n'importe quel familier. On raconte que le fantôme du grand prêtre qui l'a tissée hante encore ses coutures, râlant sans cesse contre ceux qui ne savent pas tenir leur chope",t:17,nn:"CAPE DU TEMPLE PANDAWA",n:"Cape du Temple Pandawa"};
      o[43990] = {nn:"ESSENCE DE FANTOME",n:"Essence de Fantôme",t:12,d:"Cette fiole ne contient pas seulement un liquide, mais un tourbillon d'âmes tourmentées. En mélangeant les résidus éthérés des quatre plus grands gardiens de l'île, vous avez obtenu une substance si instable qu'elle semble vouloir s'échapper du verre par la pensée. On raconte que celui qui oserait en boire pourrait parler aux ancêtres... ou simplement finir par hanter sa propre maison.",ep:18,g:15100,l:1,v:false,wd:true,es:true,fm:true,w:1,p:1000};
      o[44237] = {p:1,w:0,es:true,fm:false,wd:true,v:false,l:1,g:40237,ep:1,d:"Cet étrange œuf draconique semble réagir à la présence de ses semblables. Chaque Krokille vaincue lui transmet une infime part de son énergie, accélérant lentement son développement. À force de combats et de patience, la coquille finira par se fissurer, révélant la créature qui sommeille en son sein. Qui sait quelle puissance se cache à l'intérieur ?",t:18,nn:"KROKILLE ROUGE",n:"Krokille rouge"};
      o[44239] = {p:1,w:0,es:true,fm:false,wd:true,v:false,l:1,g:40240,ep:1,d:"Cet étrange œuf draconique semble réagir à la présence de ses semblables. Chaque Krokille vaincue lui transmet une infime part de son énergie, accélérant lentement son développement. À force de combats et de patience, la coquille finira par se fissurer, révélant la créature qui sommeille en son sein. Qui sait quelle puissance se cache à l'intérieur ?",t:18,nn:"KROKILLE NOIR",n:"Krokille noir"};
      o[44263] = {v:true,wd:true,es:true,fm:true,ep:1,g:47834,l:190,c:"",w:2,p:100,d:"Cette griffe est si effilée et pointue qu'elle est utilisée à la fois dans les travaux de découpe et de rafistolage chirurgicaux.",t:47,nn:"GRIFFE DE FELYGIENE",n:"Griffe de Félygiène"};
      o[44264] = {v:true,wd:true,es:true,fm:true,ep:1,g:47835,l:190,c:"",w:2,p:100,d:"Avec deux canines de ce type montées en dentier, vous aussi vous pourrez vous amuser à mordre les fesses de votre partenaire jusqu'au sang.",t:47,nn:"CANINE DE FELYGIENE",n:"Canine de Félygiène"};
      o[44265] = {v:true,wd:true,es:true,fm:true,ep:1,g:164036,l:191,c:"",w:50,p:100,d:"Quand on compare le volume de son boulet à celui de sa boule, on se dit que le Panthègros a quelque chose à compenser.",t:15,nn:"BOULE DE PANTHEGROS",n:"Boule de Panthègros"};
   }
   static function u8(o)
   {
      o[44266] = {v:true,wd:true,es:true,fm:true,ep:1,g:164035,l:190,c:"",w:40,p:100,d:"Passée autour de votre cou, de vos poignets et de vos chevilles avant votre évaluation de plongée sous-marine, cette lourde chaîne fera de votre belle-mère la plus heureuse des femmes.",t:15,nn:"CHAINE DE PANTHEGROS",n:"Chaîne de Panthègros"};
      o[44267] = {v:true,wd:true,es:true,fm:true,ep:1,g:106640,l:190,c:"",w:2,p:100,d:"Bouchée, cette oreille n'entendra rien. Arrachée à son propriétaire, il en sera de même.",t:106,nn:"OREILLE DE KANIBLOU",n:"Oreille de Kaniblou"};
      o[44268] = {v:true,wd:true,es:true,fm:true,ep:18,g:55738,l:190,c:"",w:10,p:100,d:"Cette étoffe est plus rare que celle des Kanigrous pour la simple raison qu'il est plus difficile pour un Astrubien de venir à bout d'un Kaniblou que d'un Kanigrou.",t:55,nn:"ETOFFE DE KANIBLOU",n:"Étoffe de Kaniblou"};
      o[44269] = {v:true,wd:true,es:true,fm:true,ep:1,g:164037,l:190,c:"",w:10,p:100,d:"Les Orfélins n'ayant pas beaucoup d'imagination, ils ont copié leur boucle de ceinture sur celle de chachas venus du Krosmoz lors d'un coup de tonnerre.",t:15,nn:"BOUCLE D'ORFELIN",n:"Boucle d'Orfélin"};
      o[44270] = {v:true,wd:true,es:true,fm:true,ep:1,g:54701,l:190,c:"",w:5,p:100,d:"La rumeur veut que Nevark ait rasé la crinière de tous les Orfélins en une seule journée après ne leur avoir laissé qu'un seul œil pour pleurer. Le Chasseur lui-même est incapable de confirmer si tous les Orfélins étaient présents car il n'avait que deux ans au moment des faits et ne savait pas encore compter",t:54,nn:"CRINIERE D'ORFELIN",n:"Crinière d'Orfélin"};
      o[44271] = {v:true,wd:true,es:true,fm:true,ep:1,g:54699,l:190,c:"",w:2,p:100,d:"Qu'on le croit ou non, les Kanihilans naissent avec une tignasse immaculée. Elle prend une couleur rouge terre suite aux années passées par les Kanihilans à chercher de la nourriture en fourrant leurs têtes dans les entrailles des Iops venus massacrer les Alhyènes.",t:54,nn:"TIGNASSE DE KANIHILAN",n:"Tignasse de Kanihilan"};
      o[44272] = {v:true,wd:true,es:true,fm:true,ep:1,g:59641,l:190,c:"",w:2,p:100,d:"À force de creuser la terre et casser des cailloux à mains nues, la peau des Kanihilans est devenue aussi dure que de la roche.",t:59,nn:"PEAU DE KANIHILAN",n:"Peau de Kanihilan"};
      o[44273] = {v:true,wd:true,es:true,fm:true,ep:1,g:54698,l:200,c:"",w:2,p:100,d:"L'odeur de fauve dégagée par ces poils soyeux décuple le taux de testostérone de quiconque la respire, ce qui explique leur prix excessif au marché noir. Malheureusement pour les collectionneurs Enutrofs, nombreux sont les chasseurs à être devenus gibiers après avoir tenté de s'approvisionner directement à la source.",t:54,nn:"POILS DE KANIGROULA",n:"Poils de Kanigroula"};
      o[44274] = {v:true,wd:true,es:true,fm:true,ep:1,g:65766,l:200,c:"",w:2,p:100,d:"Cette queue couverte de poils soyeux est à la fois souple, solide et lavable en machine. Vous lui trouverez de nombreuses utilisations pour peu que vous ayez de l'imagination.",t:65,nn:"QUEUE DE KANIGROULA",n:"Queue de Kanigroula"};
      o[44275] = {s:224,v:true,wd:true,es:true,fm:true,ep:1,g:1251,l:195,c:"",w:10,p:10000,d:"On s'est toujours demandé où était passé le deuxième œil des Orfélins, à l'exception des possesseurs de cette amulette qui connaissaient déjà la réponse mais la gardaient pour eux.",t:1,nn:"AMULETTE DE KANIGROULA",n:"Amulette de Kanigroula"};
      o[44276] = {s:224,v:true,wd:true,es:true,fm:true,ep:1,g:10265,l:193,c:"",w:10,p:10000,d:"Le nombre de marques rouges sur cette ceinture sert à déterminer les talents de chasse de l'Orfélin. Chaque fois qu'il dévore une proie vivante, il doit desserrer la ceinture d'une marque pour ne pas comprimer sa bedaine. Quant à vous, vous pourrez vous en servir pour compter les bières descendues à la taverne.",t:10,nn:"CEINTURE DE KANIGROULA",n:"Ceinture de Kanigroula"};
      o[44277] = {s:224,v:true,wd:true,es:true,fm:true,ep:1,g:40243,l:198,c:"",w:10,p:10000,d:"Cette coiffe vous donnera l'allure d'un Iop bestial, capable de terrifier les Astrubiens et peut-être même les Amaknéens. Par contre, il en faudra davantage pour impressionner Nevark.",t:16,nn:"COIFFE DE KANIGROULA",n:"Coiffe de Kanigroula"};
      o[44282] = {s:224,v:true,wd:true,es:true,fm:true,ep:1,g:11384,l:196,c:"",w:10,p:10000,d:"Forgées dans les terres sauvages où règne la terrible Kanigroula, ces bottes sont confectionnées à partir de son épaisse fourrure et renforcées par des griffes aussi tranchantes que l'acier. Elles offrent à leur porteur une excellente stabilité sur tous les terrains et une agilité redoutable, même face aux créatures les plus féroces.",t:11,nn:"PATTE DE KANIGROULA",n:"Patte de Kanigroula"};
      o[44638] = {s:225,v:true,wd:true,es:true,fm:true,ep:1,g:1268,l:198,c:"",w:5,p:10000,d:"Une goutte de venin figée dans l'ambre, arrachée au cœur de l'Antre. On raconte que la Reine Nyée y voyait battre le pouls de chacune de ses proies.",t:1,nn:"PENDENTIF DE LA REINE NYEE",n:"Pendentif de la Reine Nyée"};
      o[44639] = {s:225,v:true,wd:true,es:true,fm:true,ep:1,g:11287,l:196,c:"",w:20,p:10000,d:"Huit pattes, c'est beaucoup trop pour un aventurier. Deux suffisent pour courir sur les toiles sans s'y prendre, et c'est déjà pas mal.",t:11,nn:"PATTES DE LA REINE NYEE",n:"Pattes de la Reine Nyée"};
      o[44640] = {s:225,v:true,wd:true,es:true,fm:true,ep:1,g:10291,l:195,c:"",w:20,p:10000,d:"Tissée d'un seul fil par les Dardalaines de la Reine. Elle ne se déchire jamais, mais elle colle un peu les jours de pluie.",t:10,nn:"CEINTURE DE SOIE NYEE",n:"Ceinture de Soie Nyée"};
      o[44641] = {s:225,v:true,wd:true,es:true,fm:true,ep:1,g:17342,l:197,c:"",w:20,p:10000,d:"Une cape de toile noire qui frémit au moindre mouvement, comme si quelque chose y guettait encore. Mieux vaut ne pas regarder de trop près.",t:17,nn:"CAPE DE LA REINE NYEE",n:"Cape de la Reine Nyée"};
      o[44642] = {v:true,wd:true,es:true,fm:true,ep:1,g:15800,l:190,c:"",w:1,p:1,d:"Quand le Maître des clefs, hilare, vous a affirmé que ce casque inutilisable était la plus belle des récompenses qu'il puisse vous offrir, vous avez d'abord cru à une plaisanterie. D'abord la relique des Robill, maintenant ça ! Vous devriez quand même essayer de le retaper, au cas où.",t:15,nn:"CASQUE MACHOUILLE",n:"Casque Mâchouillé"};
      o[44643] = {v:true,wd:true,es:true,fm:true,ep:1,g:16333,l:190,c:"",w:10,p:10000,d:"Quand vous êtes venu le voir pour la première fois, tout frêle que vous étiez, Metag Robill a confié au Maître des clefs : « Si celui-là fait le tour du monde, je mange mon chapeau. » Ça aura pris du temps, et redonner forme au casque n'était pas une mince affaire, mais ça en valait totalement la peine.",t:16,nn:"CASQUE DE METAG ROBILL",n:"Casque de Metag Robill"};
      o[44645] = {v:true,wd:true,es:true,fm:true,ep:1,g:44645,l:100,c:"",w:10,p:10000,d:"Ce Dofus change de couleur en fonction des saisons. Chaud et doré au cœur de l'été, il devient froid comme la glace à l'approche de l'hiver. Il aurait été pondu par un dragon tombé amoureux d'un colporteur qui se serait présenté à l'entrée de sa caverne pour lui refourguer un vieux calendrier.",t:23,nn:"DOLMANAX",n:"Dolmanax"};
   }
   static function u9(o)
   {
      o[177541] = {p:1,w:5,es:true,fm:true,wd:true,v:false,l:40,g:177541,ep:11,d:"Cette ressource est le résultat de votre triomphe contre une redoutable créature de l'île de Vulkania, il semblerait que les frères Henry puisse vous fournir une belle pièce en échange de votre bravoure",t:111,nn:"COQUILLE DE KROKILLE JUVENILE HUMIDE",n:"Coquille de Krokille Juvenile Humide"};
      o[177542] = {p:1,w:5,es:true,fm:true,wd:true,v:false,l:90,g:177541,ep:11,d:"Cette ressource est le résultat de votre triomphe contre une redoutable créature de l'île de Vulkania, il semblerait que les frères Henry puisse vous fournir une belle pièce en échange de votre bravoure",t:111,nn:"COQUILLE DE KROKILLE NOVICE HUMIDE",n:"Coquille de Krokille Novice Humide"};
      o[177543] = {p:1,w:5,es:true,fm:true,wd:true,v:false,l:140,g:177541,ep:11,d:"Cette ressource est le résultat de votre triomphe contre une redoutable créature de l'île de Vulkania, il semblerait que les frères Henry puisse vous fournir une belle pièce en échange de votre bravoure",t:111,nn:"COQUILLE DE KROKILLE MATURE HUMIDE",n:"Coquille de Krokille Mature Humide"};
      o[177544] = {p:1,w:5,es:true,fm:true,wd:true,v:false,l:198,g:177541,ep:11,d:"Cette ressource est le résultat de votre triomphe contre une redoutable créature de l'île de Vulkania, il semblerait que les frères Henry puisse vous fournir une belle pièce en échange de votre bravoure",t:111,nn:"COQUILLE DE KROKILLE VENERABLE HUMIDE",n:"Coquille de Krokille Vénérable Humide"};
      o[177545] = {p:1,w:5,es:true,fm:true,wd:true,v:false,l:40,g:177545,ep:11,d:"Cette ressource est le résultat de votre triomphe contre une redoutable créature de l'île de Vulkania, il semblerait que les frères Henry puisse vous fournir une belle pièce en échange de votre bravoure",t:111,nn:"COQUILLE DE KROKILLE JUVENILE INCANDESCENTE ",n:"Coquille de Krokille Juvenile Incandescente "};
      o[177546] = {p:1,w:5,es:true,fm:true,wd:true,v:false,l:90,g:177545,ep:11,d:"Cette ressource est le résultat de votre triomphe contre une redoutable créature de l'île de Vulkania, il semblerait que les frères Henry puisse vous fournir une belle pièce en échange de votre bravoure",t:111,nn:"COQUILLE DE KROKILLE NOVICE INCANDESCENTE",n:"Coquille de Krokille Novice Incandescente"};
      o[177547] = {p:1,w:5,es:true,fm:true,wd:true,v:false,l:140,g:177545,ep:11,d:"Cette ressource est le résultat de votre triomphe contre une redoutable créature de l'île de Vulkania, il semblerait que les frères Henry puisse vous fournir une belle pièce en échange de votre bravoure",t:111,nn:"COQUILLE DE KROKILLE MATURE INCANDESCENTE",n:"Coquille de Krokille Mature Incandescente"};
      o[177548] = {p:1,w:5,es:true,fm:true,wd:true,v:false,l:198,g:177545,ep:11,d:"Cette ressource est le résultat de votre triomphe contre une redoutable créature de l'île de Vulkania, il semblerait que les frères Henry puisse vous fournir une belle pièce en échange de votre bravoure",t:111,nn:"COQUILLE DE KROKILLE VENERABLE INCANDESCENTE",n:"Coquille de Krokille Vénérable Incandescente"};
      o[177549] = {p:1,w:5,es:true,fm:true,wd:true,v:false,l:40,g:177549,ep:11,d:"Cette ressource est le résultat de votre triomphe contre une redoutable créature de l'île de Vulkania, il semblerait que les frères Henry puisse vous fournir une belle pièce en échange de votre bravoure",t:111,nn:"COQUILLE DE KROKILLE JUVENILE BOUEUSE",n:"Coquille de Krokille Juvenile Boueuse"};
      o[177550] = {p:1,w:5,es:true,fm:true,wd:true,v:false,l:90,g:177549,ep:11,d:"Cette ressource est le résultat de votre triomphe contre une redoutable créature de l'île de Vulkania, il semblerait que les frères Henry puisse vous fournir une belle pièce en échange de votre bravoure",t:111,nn:"COQUILLE DE KROKILLE NOVICE BOUEUSE",n:"Coquille de Krokille Novice Boueuse"};
      o[177551] = {p:1,w:5,es:true,fm:true,wd:true,v:false,l:140,g:177549,ep:11,d:"Cette ressource est le résultat de votre triomphe contre une redoutable créature de l'île de Vulkania, il semblerait que les frères Henry puisse vous fournir une belle pièce en échange de votre bravoure",t:111,nn:"COQUILLE DE KROKILLE MATURE BOUEUSE",n:"Coquille de Krokille Mature Boueuse"};
      o[177552] = {p:1,w:5,es:true,fm:true,wd:true,v:false,l:198,g:177549,ep:11,d:"Cette ressource est le résultat de votre triomphe contre une redoutable créature de l'île de Vulkania, il semblerait que les frères Henry puisse vous fournir une belle pièce en échange de votre bravoure",t:111,nn:"COQUILLE DE KROKILLE VENERABLE BOUEUSE",n:"Coquille de Krokille Vénérable Boueuse"};
      o[177553] = {p:1,w:5,es:true,fm:true,wd:true,v:false,l:40,g:177553,ep:11,d:"Cette ressource est le résultat de votre triomphe contre une redoutable créature de l'île de Vulkania, il semblerait que les frères Henry puisse vous fournir une belle pièce en échange de votre bravoure",t:111,nn:"COQUILLE DE KROKILLE JUVENILE SECHE",n:"Coquille de Krokille Juvenile Sèche"};
      o[177554] = {p:1,w:5,es:true,fm:true,wd:true,v:false,l:90,g:177553,ep:11,d:"Cette ressource est le résultat de votre triomphe contre une redoutable créature de l'île de Vulkania, il semblerait que les frères Henry puisse vous fournir une belle pièce en échange de votre bravoure",t:111,nn:"COQUILLE DE KROKILLE NOVICE SECHE",n:"Coquille de Krokille Novice Sèche"};
      o[177555] = {p:1,w:5,es:true,fm:true,wd:true,v:false,l:140,g:177553,ep:11,d:"Cette ressource est le résultat de votre triomphe contre une redoutable créature de l'île de Vulkania, il semblerait que les frères Henry puisse vous fournir une belle pièce en échange de votre bravoure",t:111,nn:"COQUILLE DE KROKILLE MATURE SECHE",n:"Coquille de Krokille Mature Sèche"};
      o[177556] = {p:1,w:5,es:true,fm:true,wd:true,v:false,l:198,g:177553,ep:11,d:"Cette ressource est le résultat de votre triomphe contre une redoutable créature de l'île de Vulkania, il semblerait que les frères Henry puisse vous fournir une belle pièce en échange de votre bravoure",t:111,nn:"COQUILLE DE KROKILLE VENERABLE SECHE",n:"Coquille de Krokille Vénérable Sèche"};
      o[177557] = {p:1,w:5,es:true,fm:true,wd:true,v:false,l:40,g:177557,ep:11,d:"Cette ressource est le résultat de votre triomphe contre une redoutable créature de l'île de Vulkania, il semblerait que les frères Henry puisse vous fournir une belle pièce en échange de votre bravoure",t:111,nn:"COQUILLE DE KROKILLE JUVENILE INSIPIDE",n:"Coquille de Krokille Juvenile Insipide"};
      o[177558] = {p:1,w:5,es:true,fm:true,wd:true,v:false,l:90,g:177557,ep:11,d:"Cette ressource est le résultat de votre triomphe contre une redoutable créature de l'île de Vulkania, il semblerait que les frères Henry puisse vous fournir une belle pièce en échange de votre bravoure",t:111,nn:"COQUILLE DE KROKILLE NOVICE INSIPIDE",n:"Coquille de Krokille Novice Insipide"};
      o[177559] = {p:1,w:5,es:true,fm:true,wd:true,v:false,l:140,g:177557,ep:11,d:"Cette ressource est le résultat de votre triomphe contre une redoutable créature de l'île de Vulkania, il semblerait que les frères Henry puisse vous fournir une belle pièce en échange de votre bravoure",t:111,nn:"COQUILLE DE KROKILLE MATURE INSIPIDE",n:"Coquille de Krokille Mature Insipide"};
      o[177560] = {p:1,w:5,es:true,fm:true,wd:true,v:false,l:198,g:177557,ep:11,d:"Cette ressource est le résultat de votre triomphe contre une redoutable créature de l'île de Vulkania, il semblerait que les frères Henry puisse vous fournir une belle pièce en échange de votre bravoure",t:111,nn:"COQUILLE DE KROKILLE VENERABLE INSIPIDE",n:"Coquille de Krokille Vénérable Insipide"};
   }
   static function u10(o)
   {
      o[177561] = {p:1,w:5,es:true,fm:true,wd:true,v:false,l:40,g:177561,ep:11,d:"Cette ressource est le résultat de votre triomphe contre une redoutable créature de l'île de Vulkania, il semblerait que les frères Henry puisse vous fournir une belle pièce en échange de votre bravoure",t:111,nn:"COQUILLE DE KROKILLE JUVENILE CRUE",n:"Coquille de Krokille Juvenile Crue"};
      o[177562] = {p:1,w:5,es:true,fm:true,wd:true,v:false,l:90,g:177561,ep:11,d:"Cette ressource est le résultat de votre triomphe contre une redoutable créature de l'île de Vulkania, il semblerait que les frères Henry puisse vous fournir une belle pièce en échange de votre bravoure",t:111,nn:"COQUILLE DE KROKILLE NOVICE CRUE",n:"Coquille de Krokille Novice Crue"};
      o[177563] = {p:1,w:5,es:true,fm:true,wd:true,v:false,l:140,g:177561,ep:11,d:"Cette ressource est le résultat de votre triomphe contre une redoutable créature de l'île de Vulkania, il semblerait que les frères Henry puisse vous fournir une belle pièce en échange de votre bravoure",t:111,nn:"COQUILLE DE KROKILLE MATURE CRUE",n:"Coquille de Krokille Mature Crue"};
      o[177564] = {p:1,w:5,es:true,fm:true,wd:true,v:false,l:198,g:177561,ep:11,d:"Cette ressource est le résultat de votre triomphe contre une redoutable créature de l'île de Vulkania, il semblerait que les frères Henry puisse vous fournir une belle pièce en échange de votre bravoure",t:111,nn:"COQUILLE DE KROKILLE VENERABLE CRUE",n:"Coquille de Krokille Vénérable Crue"};
      o[177612] = {p:1,w:1,es:true,fm:true,wd:true,v:false,l:6,g:177611,ep:22,d:"Cette clef permet de rentrer dans le Rivage des Ecailles. Attention, elle sera détruite après utilisation.",t:84,nn:"CLEF DU RIVAGE DES ECAILLES",n:"Clef du Rivage des Ecailles"};
   }
   static function p0(o)
   {
      o[195] = {i:[43606,43607,43608,43609],b:{e4:"6f#1#0#0,7d#64#0#0,7b#32#0#0,77#32#0#0,7c#19#0#0",e3:"7d#3c#0#0,7b#23#0#0,77#23#0#0,7c#f#0#0",e2:"7d#1e#0#0,7b#14#0#0,77#14#0#0,7c#a#0#0"},n:"Panoplie du Boostache"};
      o[220] = {i:[43747,43748,43749],b:{e3:"76#1e#0#0,7e#1e#0#0,b2#14#0#0,80#1#0#0",e2:"76#1e#0#0,7e#1e#0#0,b2#14#0#0"},n:"Panoplie du Wa Wobot"};
      o[222] = {i:[43931,43932,43933,43934],b:{e4:"7d#c8#0#0,7c#1e#0#0,77#32#0#0,70#3#0#0,75#1#0#0",e3:"7d#64#0#0,7c#14#0#0,77#1e#0#0,70#2#0#0",e2:"7d#32#0#0,7c#a#0#0,77#f#0#0,b0#5#0#0"},n:"Panoplie de Daïgoro"};
      o[224] = {i:[44277,44276,44275,44282],b:{e4:"6f#1#0#0,76#32#0#0,77#32#0#0,b0#1e#0#0,70#5#0#0",e3:"76#1e#0#0,77#1e#0#0,b0#14#0#0,70#2#0#0",e2:"76#a#0#0,77#a#0#0,b0#a#0#0"},n:"Panoplie de Kanigroula"};
      o[225] = {i:[44638,44639,44640,44641],b:{e4:"7c#14#0#0,70#5#0#0,73#3#0#0,75#2#0#0",e3:"77#28#0#0,7c#f#0#0,70#3#0#0,75#1#0#0",e2:"77#14#0#0,7c#a#0#0,7d#28#0#0,75#1#0#0"},n:"Panoplie de la Reine Nyée"};
   }
   static function c0(o)
   {
      o[13166] = [[7028,40],[9278,38],[8796,29],[7411,23],[11532,18],[11526,6],[40250,6],[8934,1]];
      o[13167] = [[8058,97],[41359,26],[8082,24],[6738,23],[8798,16],[9401,15],[40250,6],[6988,1]];
      o[13168] = [[9279,36],[8803,26],[43397,22],[7408,21],[7027,18],[8398,16],[13177,5],[8863,1]];
      o[13169] = [[8785,96],[8084,33],[7384,20],[7026,19],[2561,9],[40250,8],[2525,6],[8869,1]];
      o[13170] = [[8054,24],[7403,24],[7026,20],[2580,10],[2299,9],[8998,8],[40250,6],[9394,1]];
      o[13171] = [[7297,15],[7260,10],[7059,9],[7287,9],[7032,7],[13176,2],[7284,2],[7312,2]];
      o[13173] = [[7223,8]];
      o[13174] = [[7222,8]];
      o[13175] = [[7225,8]];
      o[13282] = [[649,10],[2288,8],[305,5],[361,4],[360,3]];
      o[18660] = [[41345,100],[41360,50],[41362,35],[41361,35],[41358,35],[41359,20],[40196,20],[40197,20]];
      o[18692] = [[41343,10],[41344,10],[41340,8],[41341,8],[7027,5],[7028,5],[41347,3],[41349,2]];
      o[18694] = [[7265,50],[7264,50],[40196,20],[7269,20],[40197,15],[7268,10],[7370,5]];
      o[18695] = [[41344,100],[41360,50],[41362,35],[41361,35],[41358,35],[41359,20],[40196,20],[40197,20]];
      o[18696] = [[315,20],[7403,15],[745,15],[7381,10],[41348,10],[41347,5],[41349,1]];
      o[18698] = [[8782,50],[41341,30],[8399,20],[41359,10],[2561,10],[8137,5],[8789,5],[41362,1]];
      o[18699] = [[8800,100],[8804,50],[7035,35],[7036,35],[41349,10],[41362,10],[41359,10],[11529,5]];
      o[18701] = [[8787,90],[8783,70],[9267,45],[466,20],[2487,15],[8361,13],[2623,2],[41361,1]];
      o[18702] = [[8798,24],[8760,12],[746,10],[41345,9],[41341,9],[41339,8],[41343,8],[41362,1]];
      o[18703] = [[600,80],[464,40],[7305,20],[7270,10],[7272,5],[2019,3],[1537,1]];
   }
   static function c1(o)
   {
      o[18709] = [[419,100],[8785,50],[7035,35],[7036,35],[41349,10],[41362,10],[41359,10],[11533,5]];
      o[18711] = [[7433,150],[6441,15],[7014,10],[750,8],[7035,5],[8058,5],[8488,5],[8775,1]];
      o[18712] = [[470,25],[2357,12],[2552,10],[450,5],[41340,5],[6457,4],[2480,2],[8998,1]];
      o[18715] = [[7035,20],[6458,15],[7408,10],[7383,10],[40197,5],[1892,5],[8916,3]];
      o[18718] = [[41346,4],[41345,4],[41343,4],[41344,4]];
      o[19077] = [[41342,4],[41339,4],[41340,4],[41341,4]];
      o[19598] = [[41346,4],[41345,4],[41340,4],[41339,4],[40196,3],[40197,1]];
      o[21225] = [[41343,4],[41344,4],[41341,4],[41342,4],[40197,3],[40196,1]];
      o[22191] = [[41346,10],[41343,10],[41342,8],[41339,8],[7027,5],[7028,5],[41348,3],[41349,2]];
      o[43606] = [[310,8],[2280,6],[2283,2],[43623,1]];
      o[43607] = [[375,8],[2669,4],[746,3],[43623,2]];
      o[43608] = [[8801,7],[485,4],[746,3],[43624,2]];
      o[43609] = [[2300,8],[376,6],[43623,4],[43624,3]];
      o[43747] = [[361,6],[418,4],[419,3],[406,1],[43720,2],[43719,1]];
      o[43748] = [[361,10],[654,4],[360,3],[43720,2],[406,1],[43719,1]];
      o[43749] = [[361,10],[336,3],[749,2],[406,2],[43720,2],[43719,1]];
      o[43957] = [[8251,100],[8380,50],[8381,40],[40249,30],[40248,20],[40250,9],[13178,4],[43990,1]];
      o[43990] = [[40197,20],[40196,20],[41358,20],[41359,20],[41348,20],[41347,20],[41360,20],[41361,20]];
      o[44275] = [[316,100],[44263,64],[44270,26],[44265,22],[44273,12],[43753,12],[43712,2],[44274,2]];
      o[44276] = [[2480,100],[44272,72],[44266,24],[44269,20],[8402,12],[44273,12],[6904,8],[44274,2]];
   }
   static function c2(o)
   {
      o[44277] = [[44267,36],[44271,24],[44264,20],[8487,15],[8997,15],[44273,12],[44274,2],[13178,1]];
      o[44282] = [[2559,40],[44270,24],[44271,20],[44268,20],[44273,12],[8789,6],[44274,2],[40250,1]];
   }
   static function k0(o)
   {
      if(o[65] != undefined && o[65].cl != undefined) { o[65].cl.push(13166); }
      if(o[63] != undefined && o[63].cl != undefined) { o[63].cl.push(13167); }
      if(o[12] != undefined && o[12].cl != undefined) { o[12].cl.push(13168); }
      if(o[13] != undefined && o[13].cl != undefined) { o[13].cl.push(13169); }
      if(o[63] != undefined && o[63].cl != undefined) { o[63].cl.push(13170); }
      if(o[156] != undefined && o[156].cl != undefined) { o[156].cl.push(13171); }
      if(o[48] != undefined && o[48].cl != undefined) { o[48].cl.push(13173); }
      if(o[48] != undefined && o[48].cl != undefined) { o[48].cl.push(13174); }
      if(o[48] != undefined && o[48].cl != undefined) { o[48].cl.push(13175); }
      if(o[19] != undefined && o[19].cl != undefined) { o[19].cl.push(13282); }
      if(o[156] != undefined && o[156].cl != undefined) { o[156].cl.push(18660); }
      if(o[156] != undefined && o[156].cl != undefined) { o[156].cl.push(18692); }
      if(o[156] != undefined && o[156].cl != undefined) { o[156].cl.push(18694); }
      if(o[156] != undefined && o[156].cl != undefined) { o[156].cl.push(18695); }
      if(o[156] != undefined && o[156].cl != undefined) { o[156].cl.push(18696); }
      if(o[156] != undefined && o[156].cl != undefined) { o[156].cl.push(18698); }
      if(o[156] != undefined && o[156].cl != undefined) { o[156].cl.push(18699); }
      if(o[156] != undefined && o[156].cl != undefined) { o[156].cl.push(18701); }
      if(o[156] != undefined && o[156].cl != undefined) { o[156].cl.push(18702); }
      if(o[156] != undefined && o[156].cl != undefined) { o[156].cl.push(18703); }
   }
   static function k1(o)
   {
      if(o[156] != undefined && o[156].cl != undefined) { o[156].cl.push(18709); }
      if(o[156] != undefined && o[156].cl != undefined) { o[156].cl.push(18711); }
      if(o[156] != undefined && o[156].cl != undefined) { o[156].cl.push(18712); }
      if(o[156] != undefined && o[156].cl != undefined) { o[156].cl.push(18715); }
      if(o[156] != undefined && o[156].cl != undefined) { o[156].cl.push(18718); }
      if(o[156] != undefined && o[156].cl != undefined) { o[156].cl.push(19077); }
      if(o[156] != undefined && o[156].cl != undefined) { o[156].cl.push(19598); }
      if(o[156] != undefined && o[156].cl != undefined) { o[156].cl.push(21225); }
      if(o[156] != undefined && o[156].cl != undefined) { o[156].cl.push(22191); }
      if(o[12] != undefined && o[12].cl != undefined) { o[12].cl.push(43606); }
      if(o[11] != undefined && o[11].cl != undefined) { o[11].cl.push(43607); }
      if(o[14] != undefined && o[14].cl != undefined) { o[14].cl.push(43608); }
      if(o[64] != undefined && o[64].cl != undefined) { o[64].cl.push(43609); }
      if(o[64] != undefined && o[64].cl != undefined) { o[64].cl.push(43747); }
      if(o[63] != undefined && o[63].cl != undefined) { o[63].cl.push(43748); }
      if(o[14] != undefined && o[14].cl != undefined) { o[14].cl.push(43749); }
      if(o[64] != undefined && o[64].cl != undefined) { o[64].cl.push(43957); }
      if(o[23] != undefined && o[23].cl != undefined) { o[23].cl.push(43990); }
      if(o[12] != undefined && o[12].cl != undefined) { o[12].cl.push(44275); }
      if(o[14] != undefined && o[14].cl != undefined) { o[14].cl.push(44276); }
   }
   static function k2(o)
   {
      if(o[63] != undefined && o[63].cl != undefined) { o[63].cl.push(44277); }
      if(o[13] != undefined && o[13].cl != undefined) { o[13].cl.push(44282); }
   }
}
