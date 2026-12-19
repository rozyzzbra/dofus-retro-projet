// Textes du client pour Frigost (zone, sous-zones, cartes, PNJ du bateau).
// Genere par C:\DofusLocal\creations\frigost\generer_cartes.py : ne pas modifier a la main.
class dofus.LangFrigost
{
   function LangFrigost()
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
            if(o.m != undefined && o.m[16000] == undefined)
            {
               o.a[52] = {n:"Île de Frigost",sua:52};
               o.sua[52] = "Île de Frigost";
               o.sa[602] = {n:"Champs de glace",a:52,m:[128],v:[],tc:["708321","9dc7c8","6fa1a1","e6f4f5"],tt:"neige"};
               o.sa[611] = {n:"Mont Torrideau",a:52,m:[128],v:[],tc:["708321","9dc7c8","6fa1a1","e6f4f5"],tt:"neige"};
               o.sa[608] = {n:"Crocs de verre",a:52,m:[128],v:[],tc:["708321","9dc7c8","6fa1a1","e6f4f5"],tt:"neige"};
               o.sa[600] = {n:"Port de givre",a:52,m:[128],v:[],tc:["708321","9dc7c8","6fa1a1","e6f4f5"],tt:"neige"};
               o.m[16000] = {x:-84,y:-47,sa:602,p1:"ekeyezeMeNeOe1e2",p2:"c3dfdgdtdudvdJdX",o:true,ep:2};
               o.m[16001] = {x:-84,y:-48,sa:602,p1:"dVdWd9d-emeAeBeP",p2:"cCcDcQcRcSc5c6di",o:true,ep:2};
               o.m[16002] = {x:-84,y:-49,sa:602,p1:"gOgPgQg3g4hfhghh",p2:"fMfZf0gagbgcgpgq",o:true,ep:2};
               o.m[16016] = {x:-64,y:-74,sa:611,p1:"ekelezeAeNePe2e3",p2:"c4dgdhdudvdwdJdK",o:true,ep:2};
               o.m[16017] = {x:-63,y:-74,sa:611,p1:"dSd6d7eiejekexey",p2:"czcNcOc1c2c3dedf",o:true,ep:2};
               o.m[16018] = {x:-63,y:-75,sa:611,p1:"eMeNe0e1e2fdfefs",p2:"dtdudHdIdJdWdXd_",o:true,ep:2};
               o.m[16026] = {x:-61,y:-67,sa:608,p1:"dQdRdSd5d6eheiew",p2:"cxcycMcNc0c1c2de",o:true,ep:2};
               o.m[16027] = {x:-61,y:-68,sa:608,p1:"d7ejekexeyezeMeN",p2:"dddsdIdJdVdWdXd_",o:true,ep:2};
               o.m[16028] = {x:-61,y:-69,sa:608,p1:"fHfIfJfWfXf-gagD",p2:"eoeCeRe5e6fifjfx",o:true,ep:2};
               o.m[16019] = {x:-81,y:-37,sa:600,p1:"dedrdsdFdGdHdUdV",p2:"bHbVbWb9b-b_cmcn",o:true,ep:2};
            }
            break;
         case "N":
            if(o.d != undefined && o.d[1610] == undefined)
            {
               o.d[1610] = {n:"Capitaine Ardier",a:[3]};
            }
            break;
         case "D":
            if(o.q != undefined && o.q[10210] == undefined)
            {
               o.q[10210] = "Ahoy ! Je suis le Capitaine Ardier. Mon navire brise-glace fait la traversée jusqu\'à l\'île de Frigost, une terre gelée où règne un froid mordant. \n \nLa traversée coûte 500 kamas. Couvre-toi bien, moussaillon !";
               o.q[10211] = "Le continent te manque déjà ? Je peux te ramener à la Baie de Cania, ou te déposer ailleurs sur l\'île. \n \nChaque traversée coûte 500 kamas.";
               o.a[103110] = "Aller aux Champs de glace, sur l\'île de Frigost (500 kamas).";
               o.a[103111] = "Retourner à la Baie de Cania (500 kamas).";
               o.a[103112] = "Aller au Mont Torrideau, sur l\'île de Frigost (500 kamas).";
               o.a[103113] = "Aller aux Crocs de verre, sur l\'île de Frigost (500 kamas).";
               o.a[103114] = "Aller au Port de givre, sur l\'île de Frigost (500 kamas).";
            }
      }
      return undefined;
   }
}
