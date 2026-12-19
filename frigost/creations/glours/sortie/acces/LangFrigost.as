// Textes du client pour Frigost (zone, sous-zones, cartes, PNJ du bateau).
// Genere par C:\DofusLocal\creations\donjons\frigost\generer_cartes.py : ne pas modifier a la main.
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
               o.a[52] = {n:"Île de Frigost",sua:0};
               o.sa[602] = {n:"Champs de glace",a:52,m:[128],v:[],tc:["708321","9dc7c8","6fa1a1","e6f4f5"],tt:"neige"};
               o.sa[611] = {n:"Mont Torrideau",a:52,m:[128],v:[],tc:["708321","9dc7c8","6fa1a1","e6f4f5"],tt:"neige"};
               o.m[16000] = {x:-84,y:-47,sa:602,p1:"eNe1e2fdfefffsft",p2:"cmcncAcBcCcPcQc4",o:true,ep:2};
               o.m[16001] = {x:-84,y:-48,sa:602,p1:"eNe1e2fdfefffsft",p2:"cmcncAcBcCcPcQc4",o:true,ep:2};
               o.m[16002] = {x:-84,y:-49,sa:602,p1:"eNe2fdfefffsftfH",p2:"cmcncAcBcPc3c4c5",o:true,ep:2};
               o.m[16016] = {x:-63,y:-73,sa:611,p1:"eNe1e2fdfefffsft",p2:"cAcBcCcPc3c4c5dh",o:true,ep:2};
               o.m[16017] = {x:-63,y:-74,sa:611,p1:"eNe1e2fdfefffsft",p2:"cmcAcBcCcPcQc3c4",o:true,ep:2};
               o.m[16018] = {x:-63,y:-75,sa:611,p1:"eNe1e2fdfefffsft",p2:"cmcncAcBcCcPcQc4",o:true,ep:2};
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
            }
      }
      return undefined;
   }
}
