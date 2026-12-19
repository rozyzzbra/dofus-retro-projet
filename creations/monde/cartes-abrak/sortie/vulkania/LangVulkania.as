// Textes du client pour les cartes reprises d'Abrak (vulkania) : aire, sous-zones, cartes, passeur.
// Genere par C:\DofusLocal\creations\monde\cartes-abrak\generer.py : ne pas modifier a la main.
class dofus.LangVulkania
{
   function LangVulkania()
   {
   }
   static function appliquer(sKey, o)
   {
      if(o == undefined || o == null)
      {
         return undefined;
      }
      if(sKey == "MA" && o.m != undefined && o.m[26010] == undefined)
      {
               o.a[90] = {n:"Vulkania",sua:0};
               o.a[61] = {n:"Vulkania",sua:5};
               o.sa[780] = {n:"Port de Vulkania",a:90,m:[262],v:[],tc:["7c8f2c","dcae8d","82d9b0","a2bd7d"],tt:"plage"};
               o.sa[781] = {n:"Ancien village de Vulkania",a:90,m:[262],v:[],tc:["7c8f2c","dcae8d","82d9b0","a2bd7d"],tt:"plage"};
               o.sa[782] = {n:"Plage de l'Aube Écarlate",a:90,m:[262],v:[],tc:["7c8f2c","dcae8d","82d9b0","a2bd7d"],tt:"plage"};
               o.sa[789] = {n:"Forêt des Rugissements",a:90,m:[262],v:[],tc:["4a1a10","a30000","ff6b42","6e3020"],tt:"montagne"};
               o.sa[790] = {n:"Jungle Vélocité",a:90,m:[262],v:[],tc:["4a1a10","a30000","ff6b42","6e3020"],tt:"montagne"};
               o.sa[791] = {n:"Sylve des Grands Reptiles",a:90,m:[262],v:[],tc:["4a1a10","a30000","ff6b42","6e3020"],tt:"montagne"};
               o.sa[792] = {n:"Forêt des Crocs Suspendus",a:90,m:[262],v:[],tc:["4a1a10","a30000","ff6b42","6e3020"],tt:"montagne"};
               o.sa[793] = {n:"Plage Secrete",a:90,m:[262],v:[],tc:["7c8f2c","dcae8d","82d9b0","a2bd7d"],tt:"plage"};
               o.sa[825] = {n:"Volcan Kakratao",a:90,m:[262],v:[],tc:["4a1a10","a30000","ff6b42","6e3020"],tt:"montagne"};
               o.sa[826] = {n:"Cratère Kakratao",a:90,m:[262],v:[],tc:["4a1a10","a30000","ff6b42","6e3020"],tt:"montagne"};
               o.sa[827] = {n:"Village de Vulkania",a:90,m:[262],v:[],tc:["4a1a10","a30000","ff6b42","6e3020"],tt:"montagne"};
               o.sa[828] = {n:"Musée de Vulkania",a:90,m:[262],v:[],tc:["4a1a10","a30000","ff6b42","6e3020"],tt:"montagne"};
               o.sa[841] = {n:"Vulkania",a:61,m:[262],v:[],tc:["a8d024","674f02","472e00","b9ce71"],tt:"plaine"};
               o.m[26010] = {x:0,y:0,sa:841,p1:"e1e2fffIfFf8glgm",p2:"decNc2dfducMdXdH",o:true,ep:2};
               o.m[26011] = {x:0,y:0,sa:841,p1:"fzf2f3guf4gvfAg9",p2:"gtg8gFg7g6gGg-hhg5",o:true,ep:2};
               o.m[26012] = {x:0,y:0,sa:841,p1:"cKb5cxbSckbFb9",p2:"f-gCfXgpfKgcfxf1",o:true,ep:2};
               o.m[26013] = {x:0,y:0,sa:841,p1:"gFgqgbfZfLfxfie5",p2:"eJeYfbeZeLexeMe1",o:true,ep:2};
               o.m[26014] = {x:0,y:0,sa:841,p1:"higRhjgSgpgTgqgo",p2:"d6dDd7dEdbdcda",o:true,ep:2};
               o.m[26015] = {x:0,y:0,sa:841,p1:"bqbFb8bGbVclcmcB",p2:"dnc_dacYdDdRd4dQ",o:true,ep:2};
               o.m[26016] = {x:0,y:0,sa:841,p1:"fwfie6eSe7fLfMfy",p2:"dadbdcddcMcjbSdH",o:true,ep:2};
               o.m[26017] = {x:0,y:0,sa:841,p1:"gFg9gGgdgHgefNgf",p2:"d6eyd7dEd8dFdcdG",o:true,ep:2};
               o.m[26018] = {x:0,y:0,sa:841,p1:"gafYgcgrgFgTgEfK",p2:"exejd7d5dQdCdodD",o:true,ep:2};
               o.m[26019] = {x:0,y:0,sa:841,p1:"fye7eEebe6eDeSeT",p2:"feeNekdTeleOeyez",o:true,ep:2};
               o.m[26020] = {x:0,y:0,sa:841,p1:"bEbTbUb9b-cnbVbF",p2:"fje6eRe5eQeBePeA",o:true,ep:2};
               o.m[26021] = {x:0,y:0,sa:841,p1:"dZdKdvdgc3dudJdY",p2:"d5eiexeMe1ejd6ey",o:true,ep:2};
               o.m[26022] = {x:0,y:0,sa:841,p1:"fJfheRepgbfLfjeT",p2:"dTdd",o:true,ep:2};
               o.m[32000] = {x:-67,y:41,sa:780,p1:"",p2:"",o:true,ep:2};
               o.m[32001] = {x:-67,y:40,sa:780,p1:"",p2:"",o:true,ep:2};
               o.m[32002] = {x:-66,y:40,sa:780,p1:"",p2:"",o:true,ep:2};
               o.m[32003] = {x:-65,y:40,sa:781,p1:"ezeMe0e2fcfdfrftfGfW",p2:"dudWebeDfkf0f3gH",o:true,ep:2};
               o.m[32004] = {x:-64,y:40,sa:781,p1:"fifjfwfxfyfKfLfMfNfZf0f1gcgdgr",p2:"eLfcfdfFfGfHf8f9gz",o:true,ep:2};
               o.m[32005] = {x:-65,y:41,sa:782,p1:"bGb9ckclcmcncAc3",p2:"bUbVb8b-czcBcOcP",o:true,ep:2};
               o.m[32006] = {x:-64,y:41,sa:782,p1:"dndCdPdRd4d6ehew",p2:"bBbQchcwcLc0c1de",o:true,ep:2};
               o.m[32007] = {x:-68,y:40,sa:781,p1:"clczcAcOcPc3c4dgdhdvdwdK",p2:"dqdEdFdTdUd8emeA",o:true,ep:2};
               o.m[32008] = {x:-68,y:41,sa:782,p1:"c1dedtdIejeyeNe2",p2:"drdFdGdTdUdVd8d9d-elemeA",o:true,ep:2};
               o.m[32009] = {x:-69,y:41,sa:782,p1:"b9b_cmcncBcPcQc3c5",p2:"bHb-czcAcCcDc4dv",o:true,ep:2};
               o.m[32010] = {x:-69,y:40,sa:782,p1:"cxcMc1dedRd6ejey",p2:"bPbQb3b4cgchcucv",o:true,ep:2};
               o.m[32011] = {x:-70,y:41,sa:782,p1:"eTfNf1f2gdge",p2:"cMc1dqdEdGeiekex",o:true,ep:2};
               o.m[32012] = {x:-70,y:40,sa:782,p1:"ePeRfffhfjfJfLf_gbgdgDgF",p2:"cKdadcdCdEd4d6ew",o:true,ep:2};
               o.m[32013] = {x:-71,y:40,sa:782,p1:"ebecepereDeEeFeGeSeUe7e8",p2:"dpdrdDdEdGdSdTdVd7d8ekelexezeMe1",o:true,ep:2};
               o.m[32014] = {x:-70,y:39,sa:789,p1:"eZfbfcfqfrfFfGfVf9",p2:"eweKeLeYe0fdfsfH",o:true,ep:2};
               o.m[32015] = {x:-69,y:39,sa:789,p1:"e1fdfefsfUf8f9gl",p2:"bbbDbFb5b7cxcNdd",o:true,ep:2};
               o.m[32016] = {x:-69,y:38,sa:789,p1:"dVd9d-ePe3e4fffhfJfXfYf_gb",p2:"babcbpbqbEb6b8cjckcydddeds",o:true,ep:2};
               o.m[32017] = {x:-69,y:37,sa:789,p1:"emfffgfhfWfXfYfZ",p2:"aIaJaKaLaMbDbEbFcy",o:true,ep:2};
               o.m[32018] = {x:-70,y:37,sa:789,p1:"cbcpcEdsdGdVdYeaepfJfKfY",p2:"a4bhbVb9eyeNe2e9flfEfU",o:true,ep:2};
               o.m[32019] = {x:-68,y:37,sa:789,p1:"dsdGdHdUdVd8d9el",p2:"cLcZc0c1dbdcdqd7",o:true,ep:2};
               o.m[32020] = {x:-68,y:38,sa:790,p1:"bhbGcwdLdWebe3gmgt",p2:"bvbUchdZepffgAgH",o:true,ep:2};
               o.m[32021] = {x:-68,y:39,sa:790,p1:"bebGbIb-dcdEdGd8",p2:"bsbtbHbVbWdqdrdFdTdUdZebecepeqeDeEeS",o:true,ep:2};
               o.m[32022] = {x:-67,y:39,sa:790,p1:"bobCbQbRcacpcDcE",p2:"b8ckcycBcMcQc0c5di",o:true,ep:2};
               o.m[32023] = {x:-66,y:39,sa:790,p1:"brbFbGbTbUbVb8b9cl",p2:"cvcJcKcXcYcZdadbdp",o:true,ep:2};
               o.m[32024] = {x:-65,y:39,sa:790,p1:"aOa2a3bfbgbtbubI",p2:"ara8a9bjbkblbmbnbzbAcf",o:true,ep:2};
               o.m[32025] = {x:-64,y:39,sa:790,p1:"aOa2a3bebfbgbtbubI",p2:"aGa9a-bbbnbpbqbAbBbEb3",o:true,ep:2};
               o.m[32026] = {x:-63,y:39,sa:790,p1:"babdbpbsbEbHbTbW",p2:"aXa3bgbvbKbPb4b_chcw",o:true,ep:2};
               o.m[32027] = {x:-62,y:39,sa:790,p1:"",p2:"",o:true,ep:2};
               o.m[32028] = {x:-62,y:38,sa:791,p1:"c-c_dmdndodBdCdQ",p2:"a8bkblbybzbAbNbOb2",o:true,ep:2};
               o.m[32029] = {x:-63,y:38,sa:791,p1:"cxcLcZdbeEeSe6fi",p2:"cwcKdedsdGdUdXd_eneBe7fj",o:true,ep:2};
               o.m[32030] = {x:-64,y:38,sa:790,p1:"a1bdbebrbsbtbGbHbV",p2:"e1fdfefrfsftfGfHfIfVfWfXf-f_gn",o:true,ep:2};
               o.m[32031] = {x:-65,y:38,sa:790,p1:"c0c1dcdddTd7ekey",p2:"bEbRbSb6cgcjftfIfJfXf_",o:true,ep:2};
               o.m[32032] = {x:-66,y:38,sa:790,p1:"dIdWdXd_eaeoeAeOePe3e4fg",p2:"bHbVbWb-b_chcncvcwcKeZfbfcfqfrfyfFfM",o:true,ep:2};
               o.m[32033] = {x:-67,y:38,sa:790,p1:"edereseGf8gkglgz",p2:"a2bebfbtbubIctcHcIcVcW",o:true,ep:2};
               o.m[32034] = {x:-67,y:37,sa:789,p1:"d6eiejexeyeMeNe1e2fe",p2:"dbdpdqdEdFdTdUd8d9elemeAeBeP",o:true,ep:2};
               o.m[32035] = {x:-66,y:37,sa:790,p1:"bQb4cgcufNf1gdgr",p2:"b5chcvcJdId-eAfyfMf0gc",o:true,ep:2};
               o.m[32036] = {x:-65,y:37,sa:791,p1:"eLeZe0fcfdfrfsfG",p2:"cycMcNc1c2dedfdtdudIfqfF",o:true,ep:2};
               o.m[32037] = {x:-64,y:37,sa:791,p1:"dQd5fNf1f2gegfgt",p2:"cYdadbdodpdDe9flfmfAfBfP",o:true,ep:2};
               o.m[32038] = {x:-63,y:37,sa:791,p1:"bobCbDbQbRb4b5ch",p2:"aXbEb3cKeCeQeRe4e5e6fhfifw",o:true,ep:2};
               o.m[32039] = {x:-62,y:37,sa:791,p1:"bkbmbybzbAbBbNbP",p2:"bldmdpdBdCdDdQdRd5",o:true,ep:2};
               o.m[32040] = {x:-62,y:36,sa:792,p1:"a9a-blbncfchcucv",p2:"b1c0egfEfHfSfTf6f7f8gjgkgy",o:true,ep:2};
               o.m[32041] = {x:-63,y:36,sa:792,p1:"bDbRbSb5cie3fffufvfJ",p2:"b6cjcwcxcLcPc4dhdwdKdYeaeAeOePe4fg",o:true,ep:2};
               o.m[32042] = {x:-64,y:36,sa:792,p1:"cCcRc4c6dhdudwdJdY",p2:"bdbqbvcbcxcAd9eDeGfwfy",o:true,ep:2};
               o.m[32043] = {x:-65,y:36,sa:792,p1:"cwcKcLcYc0dbdcdq",p2:"cgcjdDdHdVdWd9d_emeneB",o:true,ep:2};
               o.m[32044] = {x:-66,y:36,sa:792,p1:"fNf1f2gdge",p2:"ei",o:true,ep:2};
               o.m[32045] = {x:-67,y:36,sa:789,p1:"b7cjckcxcycMdKdYea",p2:"b6cOc2c3dedfdgdtdudIeb",o:true,ep:2};
               o.m[32046] = {x:-68,y:36,sa:789,p1:"cCc5dwdZeqeTfk",p2:"cLdcdedFdHdLd8d-ecezeBe2",o:true,ep:2};
               o.m[32047] = {x:-69,y:36,sa:789,p1:"c2c3dedfdgdtdudvdIdJdXdYea",p2:"eMe0e1fdfefrfsftfGfHfIfVfW",o:true,ep:2};
               o.m[32048] = {x:-70,y:36,sa:789,p1:"cadjdKerfifOgsgJ",p2:"cpdxdydYdZeFeGfwfxfzf2gugvgGgH",o:true,ep:2};
               o.m[32049] = {x:-69,y:35,sa:789,p1:"cWc-c_fifxfLgagogD",p2:"c5dhdidmdndodwdxdBdCdLe5fhfwfKfYfZgbgpgEgS",o:true,ep:2};
               o.m[32050] = {x:-68,y:35,sa:789,p1:"bIbObXb3e9fmfFfU",p2:"bgbmbubvbAbBbJbPflfzfAfO",o:true,ep:2};
               o.m[32051] = {x:-67,y:35,sa:789,p1:"eTfNf1gegpgs",p2:"cMc1dGeiekex",o:true,ep:2};
               o.m[32052] = {x:-66,y:35,sa:791,p1:"cyczcMcOc0c3dgdrdGdJdVdXd_",p2:"cjclcxcAcLcPc4dFdUdYd9eaemeo",o:true,ep:2};
               o.m[32053] = {x:-65,y:35,sa:791,p1:"bVb4b5b-chcnfqfFgcgdgr",p2:"bBbHbPbQbWb_fcfrfGfLfUfZf0",o:true,ep:2};
               o.m[32054] = {x:-64,y:35,sa:791,p1:"dbdpdDdGdVe5fhfv",p2:"dad8ekeleyezeAeNeOe2fw",o:true,ep:2};
               o.m[32055] = {x:-63,y:35,sa:792,p1:"dpdDdGe5fhfv",p2:"dad8ekeNe2fw",o:true,ep:2};
               o.m[32056] = {x:-62,y:35,sa:792,p1:"a9eYeZe0e1fbfcfdfqfr",p2:"blbmbzbAbBbNbObPbQfF",o:true,ep:2};
               o.m[32057] = {x:-62,y:34,sa:792,p1:"bpbDbEbSbTb7fTf8",p2:"bqbtb6dnfdfrfsfFfGfU",o:true,ep:2};
               o.m[32058] = {x:-63,y:34,sa:792,p1:"bobDbQb5cgcv",p2:"babpbCbRb4chcucJ",o:true,ep:2};
               o.m[32059] = {x:-64,y:34,sa:791,p1:"clcvc1c3dbebeygc",p2:"bacDcIdidod5exe9f1gE",o:true,ep:2};
               o.m[32060] = {x:-65,y:34,sa:791,p1:"drdGdVd7d-emeAeO",p2:"dqdEdSd6d9ejeyeN",o:true,ep:2};
               o.m[32061] = {x:-66,y:34,sa:791,p1:"cycNcOc2c3dedfdtdudJ",p2:"b7cjckcxczcMc1dgdvdIdKdXdYea",o:true,ep:2};
               o.m[32062] = {x:-67,y:34,sa:790,p1:"eTfNf2gdgpgs",p2:"dqdEdGeiekex",o:true,ep:2};
               o.m[32063] = {x:-68,y:34,sa:790,p1:"dhdvdwdJdKdLdYdZeb",p2:"c4dgdud0eceqgcgqgrgEgFgT",o:true,ep:2};
               o.m[32064] = {x:-67,y:33,sa:791,p1:"ePeTe3e4e7fffhfjfl",p2:"gagegpgqgrgsgEgFgG",o:true,ep:2};
               o.m[32065] = {x:-66,y:33,sa:791,p1:"eRe5fhfjfxfL",p2:"fffIfXgagpgEgF",o:true,ep:2};
               o.m[32066] = {x:-65,y:33,sa:791,p1:"flfrfAfFfPfTf3f8gfgl",p2:"fvfzfGfJfKfOfUfXfYfZf2f9gagbgp",o:true,ep:2};
               o.m[32067] = {x:-64,y:33,sa:791,p1:"fNf1f2gagegogpgD",p2:"fyfMfPfYgbgdgsgzgEgS",o:true,ep:2};
               o.m[32068] = {x:-63,y:33,sa:791,p1:"eyeNeTe1e7fefkfy",p2:"c1exeMeUe0e8fdflfzgq",o:true,ep:2};
               o.m[32069] = {x:-62,y:33,sa:791,p1:"fdfrfsfFfHfUfWf9f-gm",p2:"eZe1fbfef7gkgngB",o:true,ep:2};
               o.m[32070] = {x:-72,y:40,sa:782,p1:"dydMdNd0d1ecedeqereF",p2:"dEdPd3d4egehelevexezeOfs",o:true,ep:2};
               o.m[32071] = {x:-73,y:40,sa:782,p1:"dRd5d6ehejeweyeLeMe0",p2:"ebecepereDeGe6e7e9fkfl",o:true,ep:2};
               o.m[32072] = {x:-74,y:40,sa:782,p1:"c4dgdhdvdwdKdLdZd0ecedereseG",p2:"aYaZa0bbbcbqbEbFbTcZdbdqekeyeN",o:true,ep:2};
               o.m[32073] = {x:-68,y:35,sa:789,p1:"ejexeyeMeNe1e2fe",p2:"dfdtdudIdJdXdYea",o:true,ep:2};
               o.m[32074] = {x:-68,y:35,sa:789,p1:"fNfOf1f2f3gegfgsgtgugHgI",p2:"chckclcvcwcycKdEdJdSdXd8ekfq",o:true,ep:2};
               o.m[32075] = {x:-68,y:35,sa:789,p1:"eQe4e5fgfhfifvfwfK",p2:"chcvcwcJcLc_dndBdQd5",o:true,ep:2};
               o.m[32076] = {x:-67,y:38,sa:790,p1:"eiejexeLeMfeffftfHfI",p2:"bSb6b8cicjclcAcNc0dddfdgdsdudI",o:true,ep:2};
               o.m[32077] = {x:-67,y:38,sa:790,p1:"eze1e3ftfvfXfZf-gp",p2:"bVcncAcNcRc4dfdjdwdJd0ebeF",o:true,ep:2};
               o.m[32078] = {x:-67,y:38,sa:790,p1:"dId-eaeAeCeEe4e6fw",p2:"b5chcicvcwcxcJcKcLcXcYcZdadbdp",o:true,ep:2};
               o.m[32079] = {x:-64,y:37,sa:791,p1:"c1drdTeaeCeNe2e4",p2:"cMdcdedfdudEdGdXd8enepePeRfh",o:true,ep:2};
               o.m[32080] = {x:-64,y:37,sa:791,p1:"dsdGdHdUdVdWd9d-em",p2:"chcjczdpdYd6fifu",o:true,ep:2};
               o.m[32081] = {x:-64,y:37,sa:791,p1:"b9b-cmcncBcQd7ekeyezeNeO",p2:"cNc1c2dddfdrdudGdIdVdWd-",o:true,ep:2};
               o.m[32082] = {x:-63,y:34,sa:792,p1:"dedsdtdGdHdUdVd8d9ekelez",p2:"b8clexeMeSe7fkfwfyfLfMf0",o:true,ep:2};
               o.m[32083] = {x:-63,y:34,sa:792,p1:"dXd_enepeDeReTe7fj",p2:"cicKcLcMdadbdcdEflfN",o:true,ep:2};
               o.m[32084] = {x:-63,y:34,sa:792,p1:"cZdbdcdqdKdYdZebfWf-f_gn",p2:"dGdUeoeDeQe4e5fhfufJ",o:true,ep:2};
               o.m[32085] = {x:-66,y:36,sa:792,p1:"bDbFcvdhd7eSfhft",p2:"bpbUchdvdSe6fefv",o:true,ep:2};
               o.m[32086] = {x:-66,y:36,sa:792,p1:"dUd8d9ekelemezeAeO",p2:"cwcKcLcYcZdbeMeSe6e7fefifjfx",o:true,ep:2};
               o.m[32087] = {x:-66,y:36,sa:792,p1:"bFcwcBdDdZe6fega",p2:"bTcicndKdSeSftfY",o:true,ep:2};
               o.m[32088] = {x:-65,y:40,sa:781,p1:"",p2:"",o:true,ep:2};
               o.m[32089] = {x:-64,y:40,sa:781,p1:"",p2:"",o:true,ep:2};
               o.m[32091] = {x:-70,y:35,sa:793,p1:"c4dgdhdvdJdKdYeaebepeDeEeS",p2:"cYdadbdpdDdEdSd6d7ejexeyeM",o:true,ep:2};
               o.m[32092] = {x:-67,y:40,sa:780,p1:"",p2:"",o:true,ep:2};
               o.m[32099] = {x:-74,y:40,sa:782,p1:"",p2:"",o:true,ep:2};
               o.m[32100] = {x:-68,y:35,sa:789,p1:"",p2:"",o:true,ep:2};
               o.m[32101] = {x:-67,y:38,sa:790,p1:"",p2:"",o:true,ep:2};
               o.m[32102] = {x:-64,y:37,sa:791,p1:"",p2:"",o:true,ep:2};
               o.m[32103] = {x:-63,y:34,sa:792,p1:"",p2:"",o:true,ep:2};
               o.m[32104] = {x:-66,y:36,sa:792,p1:"",p2:"",o:true,ep:2};
               o.m[32305] = {x:-71,y:33,sa:825,p1:"",p2:"",o:true,ep:2};
               o.m[32306] = {x:-71,y:32,sa:825,p1:"",p2:"",o:true,ep:2};
               o.m[32307] = {x:-71,y:31,sa:825,p1:"",p2:"",o:true,ep:2};
               o.m[32308] = {x:-72,y:31,sa:825,p1:"",p2:"",o:true,ep:2};
               o.m[32309] = {x:-72,y:32,sa:825,p1:"",p2:"",o:true,ep:2};
               o.m[32310] = {x:-72,y:32,sa:826,p1:"ckcyczcNfdfrfsfG",p2:"cncwcCcKcLcQdidLdRdZd5d6ecf_gn",o:true,ep:2};
               o.m[32311] = {x:-72,y:32,sa:826,p1:"d9",p2:"fohga2cqgVfBaGbM",o:true,ep:2};
               o.m[32312] = {x:-62,y:30,sa:827,p1:"",p2:"",o:true,ep:2};
               o.m[32313] = {x:-61,y:30,sa:827,p1:"",p2:"",o:true,ep:2};
               o.m[32314] = {x:-62,y:31,sa:827,p1:"",p2:"",o:true,ep:2};
               o.m[32315] = {x:-61,y:31,sa:827,p1:"bgbvbKclcAcPekezeOfSf7gk",p2:"cpcDc1ddeCeQfsfG",o:true,ep:2};
               o.m[32316] = {x:-62,y:32,sa:827,p1:"",p2:"",o:true,ep:2};
               o.m[32317] = {x:-61,y:30,sa:827,p1:"",p2:"",o:true,ep:2};
               o.m[32318] = {x:-61,y:30,sa:827,p1:"d9eleAeNfifvfJfK",p2:"ezePe3e4fefgfhfI",o:true,ep:2};
               o.m[32319] = {x:-62,y:31,sa:828,p1:"",p2:"",o:true,ep:2};
               o.m[32320] = {x:-62,y:31,sa:828,p1:"dKeceoeSe4fwfIga",p2:"bSckcwc0dadEdQei",o:true,ep:2};
               o.m[32321] = {x:-62,y:31,sa:828,p1:"fKfifwfYgbfZfLfx",p2:"e1dTdedJ",o:true,ep:2};
               o.m[32322] = {x:-62,y:31,sa:828,p1:"cjcxcLcZfwfKfYga",p2:"dSdTd6d7d_eaeneo",o:true,ep:2};
               o.m[32323] = {x:-61,y:30,sa:827,p1:"",p2:"",o:true,ep:2};
               o.m[32324] = {x:-62,y:30,sa:827,p1:"",p2:"",o:true,ep:2};
               o.m[32325] = {x:-62,y:30,sa:827,p1:"d8eneyePfffjfLgb",p2:"dTd-ejeAe2e6fwfY",o:true,ep:2};
               o.m[32326] = {x:-62,y:31,sa:828,p1:"",p2:"",o:true,ep:2};
               o.m[32332] = {x:-72,y:32,sa:826,p1:"",p2:"",o:true,ep:2};
               o.m[32333] = {x:-72,y:32,sa:826,p1:"",p2:"",o:true,ep:2};
      }
      if(sKey == "N" && o.d != undefined && o.d[1640] == undefined)
      {
         o.d[1640] = {n:"Capitaine Brasier",a:[3]};
      }
      if(sKey == "D" && o.q != undefined && o.q[10340] == undefined)
      {
         o.q[10340] = "Ohé ! Je suis le Capitaine Brasier. Mon navire file vers Vulkania, une île brûlante où grondent les volcans et où rôdent de drôles de reptiles. \n \nLa traversée coûte 500 kamas.";
         o.q[10341] = "Tu as eu ton compte de lave et de cendres ? Je peux te ramener à la Baie de Cania. \n \nLa traversée coûte 500 kamas.";
         o.a[103400] = "Embarquer pour le Port de Vulkania (500 kamas).";
         o.a[103401] = "Retourner à la Baie de Cania (500 kamas).";
      }
      return undefined;
   }
}
