// Textes du client pour les cartes reprises d'Abrak (sakai) : aire, sous-zones, cartes, passeur.
// Genere par C:\DofusLocal\creations\monde\cartes-abrak\generer.py : ne pas modifier a la main.
class dofus.LangSakaiIle
{
   function LangSakaiIle()
   {
   }
   static function appliquer(sKey, o)
   {
      if(o == undefined || o == null)
      {
         return undefined;
      }
      if(sKey == "MA" && o.m != undefined && o.m[32366] == undefined)
      {
               o.a[72] = {n:"Île de Sakaï",sua:0};
               o.sa[862] = {n:"Plaine de Sakaï",a:72,m:[220],v:[],tc:["708321","9dc7c8","6fa1a1","e6f4f5"],tt:"neige"};
               o.sa[863] = {n:"Forêt enneigée",a:72,m:[220],v:[],tc:["9db8c9","dfe9f0","ffffff","b8ccd9"],tt:"neige"};
               o.sa[864] = {n:"Mine Uskule",a:72,m:[220],v:[],tc:["3a3430","6e6257","b5a58c","8a7d6d"],tt:"souterrain"};
               o.sa[865] = {n:"Grotte Arcie",a:72,m:[220],v:[],tc:["2e3a4a","4a5c6e","8aa3b5","6d7f8a"],tt:"souterrain"};
               o.sa[866] = {n:"Taverne de Sakaï",a:72,m:[220],v:[],tc:["708321","9dc7c8","6fa1a1","e6f4f5"],tt:"neige"};
               o.sa[867] = {n:"Donjon de la mine de Sakaï",a:72,m:[247],v:[],tc:["69685f","7a7453","d19f29","d1c5a7"],tt:"souterrain"};
               o.m[32366] = {x:-51,y:-40,sa:862,p1:"",p2:"",o:true,ep:2};
               o.m[32367] = {x:-52,y:-41,sa:862,p1:"bqbFbUb9d5eiexeM",p2:"bRb6cjcydpdEdTd8",o:true,ep:2};
               o.m[32368] = {x:-53,y:-41,sa:862,p1:"bebGbIb-ebedeFeKeY",p2:"babob8ckclczcOc2dedfdtf7gjgkgy",o:true,ep:2};
               o.m[32369] = {x:-54,y:-41,sa:862,p1:"bdbrbsbGdfd_e8fkflfz",p2:"bcbqbFcOc2c3dXeaeofNfOf2",o:true,ep:2};
               o.m[32370] = {x:-54,y:-42,sa:862,p1:"cBeneCeQe5fhfwfxfyfLfMfN",p2:"bUbVbWb9b-b_cocCcRc5die6",o:true,ep:2};
               o.m[32371] = {x:-53,y:-42,sa:862,p1:"bmbAbBbObPb2b3cf",p2:"epeDeEeReSe6e8fkflfyfzfN",o:true,ep:2};
               o.m[32372] = {x:-52,y:-42,sa:862,p1:"bQbUb2b4b5b8b9cecfchclctcZdbdcdq",p2:"eGeOeUeVe2e3e9fffhfvfwfKgqgEgFgT",o:true,ep:2};
               o.m[32373] = {x:-51,y:-42,sa:862,p1:"brbFbGbTb7b8cjcyeYfq",p2:"cncCcRc3c4c5dfdudJfb",o:true,ep:2};
               o.m[32374] = {x:-54,y:-43,sa:862,p1:"bVb8cCcNcPdjdudwebed",p2:"eOe4fefufGfKfWgagC",o:true,ep:2};
               o.m[32375] = {x:-53,y:-43,sa:862,p1:"bBb3b4ctcufkflfMfNgd",p2:"bPbQcfcgcIe8fyfzf0f1",o:true,ep:2};
               o.m[32376] = {x:-52,y:-43,sa:863,p1:"e1frftfTfVfXglgngP",p2:"dedsdtdvdHdJdKdYeEeSeTe7",o:true,ep:2};
               o.m[32377] = {x:-51,y:-43,sa:863,p1:"aXa_babnbobCdcdqdrdEdFdT",p2:"eBeFePeQeTeUe3e4e7e8fgfk",o:true,ep:2};
               o.m[32378] = {x:-50,y:-43,sa:863,p1:"dRd5ebeieqeEgQgRg5",p2:"d6ejepexeDeSgogCgD",o:true,ep:2};
               o.m[32379] = {x:-52,y:-44,sa:863,p1:"bCbQbRb5fYgagbgp",p2:"bVb9b-clcmcAdWd-d_eneoeC",o:true,ep:2};
               o.m[32380] = {x:-51,y:-44,sa:863,p1:"cMc0c1ddebeqeDeFeReTe5e7fifx",p2:"epeEeSe6fbfjfpfqfE",o:true,ep:2};
               o.m[32381] = {x:-50,y:-44,sa:863,p1:"ewexeyeLeMeZe0e1fcfdfqfrfs",p2:"b9b-b_cmcncAcBcCcPcQc3c4",o:true,ep:2};
               o.m[32382] = {x:-50,y:-45,sa:863,p1:"fcfFfUfVftdTfXgQ",p2:"enc2dKeDe5figndD",o:true,ep:2};
               o.m[32383] = {x:-51,y:-45,sa:863,p1:"c6c7didjdxdydLdM",p2:"cMc0dddre1fdfsfGgFgGgTgU",o:true,ep:2};
               o.m[32384] = {x:-52,y:-45,sa:863,p1:"c1dedtdudIf-gngCgDgR",p2:"ckcyczcOc3eMe0e1feft",o:true,ep:2};
               o.m[32385] = {x:-52,y:-45,sa:867,p1:"gEfKgcfMfifkeLejdTdr",p2:"eieMdSekdqdUgbfLfjgd",o:true,ep:2};
               o.m[32386] = {x:-52,y:-45,sa:867,p1:"g3f_fveadKeceEddcN",p2:"hggOfWgofgfKdZepc2ds",o:true,ep:2};
               o.m[32387] = {x:-52,y:-45,sa:867,p1:"gGg8gcgEeMekbEb8cAc4",p2:"ejeNgqgUcmbUdUdsemdW",o:true,ep:2};
               o.m[32388] = {x:-52,y:-45,sa:867,p1:"hggQdidxcjbRdfdJ",p2:"gzf9dXdtcibSc5dM",o:true,ep:2};
               o.m[32389] = {x:-52,y:-45,sa:867,p1:"ejexeiewehffftfIfWf_",p2:"dtdfckbqbrdKdxdycBcP",o:true,ep:2};
               o.m[32390] = {x:-52,y:-45,sa:867,p1:"",p2:"",o:true,ep:2};
               o.m[32391] = {x:-50,y:-45,sa:865,p1:"eKeLeMeNfefHf-fd",p2:"dfcOdgcldhdIdedH",o:true,ep:2};
               o.m[32392] = {x:-51,y:-44,sa:864,p1:"ezeOe3eNe2fffeeA",p2:"dudgc4cQc3cPdvdh",o:true,ep:2};
               o.m[32393] = {x:-51,y:-44,sa:864,p1:"e1eNezfee2eOeyej",p2:"drddc1dVdHdtdUd8",o:true,ep:2};
               o.m[32394] = {x:-51,y:-44,sa:864,p1:"d7ekezeOdTd8eleA",p2:"czcOc3dgclcAcPc4",o:true,ep:2};
               o.m[32395] = {x:-52,y:-41,sa:866,p1:"",p2:"",o:true,ep:2};
      }
      if(sKey == "N" && o.d != undefined && o.d[1641] == undefined)
      {
         o.d[1641] = {n:"John Loque",a:[3]};
      }
      if(sKey == "D" && o.q != undefined && o.q[32290] == undefined)
      {
         o.q[32290] = "Salut moussaillon ! Sais-tu ce qui m'est arrivé ? Il y a quelques temps déjà, je naviguais au nord-ouest à la recherche de Greuvette. Je suis persuadé qu'il y a des tonnes de Greuvettes dans le coin. Je jetais tout juste mon filet de pêche que j'apercevais une île toute blanche. Je sais bien qu'il n'y a pas d'île sur les cartes et j'ai bien cru que je devenais fou. Ça arrive en mer parfois. Bref, j'avais voguer un peu trop au nord on dirait.";
         o.q[32292] = "J'ai donc remonté mon filet fissa et j'ai mis les voiles sur cette île. La curiosité, tu comprends. Il commençait à faire très froid. J'ai accosté contre un ponton gelé et débarqué prudemment. Je n'étais pas le premier à poser les pieds dans le coin. Dès que je suis arrivé sur la plage, j'ai vu un vieux bâtiment en ruine. Une taverne ou quelque chose du genre. Je ne suis pas allé très loin que des espèces de monstres en bois et métal m'ont attaqué ! J'ai pas demandé mon reste et j'ai fichu le camp.";
         o.q[32294] = "Bref, je suis rentré en vitesse à Madrestam. De retour, il y a un gusse qui m'a demandé de l'emmener là-bas. Un siphonné j'te dis. Je sais plus comment il s'appelait. Je ne l'ai pas revu depuis d'ailleurs. Mais bon il m'a donné pas mal de kamas et une voile neuve pour le conduire, donc j'ai pas fait la fine bouche. Si tu veux, je peux t'emmener là-bas aussi. Mais je te préviens, moi, je ne fais pas le guide, je reste près de mon bateau et je ne t'accompagne pas. Si ça tonne, je me sauve.";
         o.q[32296] = "Alors moussaillon, tu te gèles le bonnet ? Tu veux rentrer en Amakna ?";
         o.a[32291] = "Continuer";
         o.a[32293] = "Continuer";
         o.a[32295] = "Naviguer vers l'île";
         o.a[32297] = "Retourner à Madrestam";
      }
      if(sKey == "IO" && o.g != undefined && o.d != undefined)
      {
         o.g[9278] = 150;
         o.d[150] = {sk:[201],t:1,n:"Obsidienne"};
      }
      if(sKey == "SK" && (o[201] == undefined || o[201].io != 150))
      {
         o[201] = {d:"Collecter",j:24,io:150,c:"J?V:-",i:20519};
      }
      return undefined;
   }
}
