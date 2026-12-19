// Musiques d'Abrak absentes du client 1.50 (numeros d'Abrak), mp3 externes dans audio/musics/.
// Genere par C:\DofusLocal\outils\abrak\musiques_abrak.py : ne pas modifier a la main.
// Appele par DofusTranslator.getValueFromSOXtra et MapsServersManager (musique de la carte).
class dofus.LangMusiques
{
   static var CARTES = {s600:229,s602:232,s608:231,s611:228,s617:230,s624:231,s653:219,s752:233,s807:242};
   function LangMusiques()
   {
   }
   static function musiqueCarte(nSousZone, nMusique)
   {
      var _loc3_ = dofus.LangMusiques.CARTES["s" + nSousZone];
      if(_loc3_ != undefined && (nMusique == undefined || nMusique == 0 || nMusique == 128))
      {
         return _loc3_;
      }
      return nMusique;
   }
   static function appliquer(sKey, o)
   {
      if(o == undefined || o == null)
      {
         return undefined;
      }
      if(sKey == "AUM" && o[200] == undefined)
      {
         o[200] = {f:"loc_vulkaplage.mp3",v:100,l:true,s:false,o:0,x:true};
         o[201] = {f:"fig_vulkania.mp3",v:100,l:true,s:false,o:0,x:true};
         o[202] = {f:"loc_vulkaforet.mp3",v:100,l:true,s:false,o:0,x:true};
         o[207] = {f:"loc_pantheon.mp3",v:100,l:true,s:false,o:0,x:true};
         o[208] = {f:"loc_ligueleader.mp3",v:100,l:true,s:false,o:0,x:true};
         o[209] = {f:"loc_research.mp3",v:100,l:true,s:false,o:0,x:true};
         o[210] = {f:"loc_gym.mp3",v:100,l:true,s:false,o:0,x:true};
         o[211] = {f:"loc_liguefirst.mp3",v:100,l:true,s:false,o:0,x:true};
         o[212] = {f:"loc_chambre.mp3",v:100,l:true,s:false,o:0,x:true};
         o[213] = {f:"loc_shop.mp3",v:100,l:true,s:false,o:0,x:true};
         o[214] = {f:"fig_ligueboss.mp3",v:100,l:true,s:false,o:0,x:true};
         o[215] = {f:"fig_bossarene.mp3",v:100,l:true,s:false,o:0,x:true};
         o[216] = {f:"fig_trainer.mp3",v:100,l:true,s:false,o:0,x:true};
         o[217] = {f:"loc_hall.mp3",v:100,l:true,s:false,o:0,x:true};
         o[218] = {f:"loc_wonka.mp3",v:100,l:true,s:false,o:0,x:true};
         o[219] = {f:"loc_sakai.mp3",v:100,l:true,s:false,o:0,x:true};
         o[220] = {f:"fig_sakai.mp3",v:100,l:true,s:false,o:0,x:true};
         o[223] = {f:"asc_exploration2.mp3",v:50,l:true,s:false,o:0,x:true};
         o[224] = {f:"asc_ulkhan.mp3",v:60,l:true,s:false,o:0,x:true};
         o[225] = {f:"fig_tower_normal.mp3",v:100,l:true,s:false,o:0,x:true};
         o[226] = {f:"fig_tower_final.mp3",v:100,l:true,s:false,o:0,x:true};
         o[227] = {f:"asc_combat.mp3",v:60,l:true,s:false,o:0,x:true};
         o[228] = {f:"frigost_theme.mp3",v:55,l:true,s:false,o:0,x:true};
         o[229] = {f:"frigost_port.mp3",v:50,l:true,s:false,o:0,x:true};
         o[230] = {f:"frigost_jardins_hiver.mp3",v:70,l:true,s:false,o:0,x:true};
         o[231] = {f:"frigost_crevasse.mp3",v:70,l:true,s:false,o:0,x:true};
         o[232] = {f:"frigost_champs_glace.mp3",v:75,l:true,s:false,o:0,x:true};
         o[233] = {f:"frigost_larmes_berceau.mp3",v:75,l:true,s:false,o:0,x:true};
         o[234] = {f:"frigost_caserne_belvedere.mp3",v:75,l:true,s:false,o:0,x:true};
         o[235] = {f:"frigost_fort_petrifie.mp3",v:80,l:true,s:false,o:0,x:true};
         o[236] = {f:"frigost_combat.mp3",v:80,l:true,s:false,o:0,x:true};
         o[237] = {f:"frigost_combat_v2.mp3",v:80,l:true,s:false,o:0,x:true};
         o[238] = {f:"frigost_combat_martegel.mp3",v:80,l:true,s:false,o:0,x:true};
         o[239] = {f:"abk_fel_jungle.mp3",v:59,l:true,s:false,o:0,x:true};
         o[240] = {f:"abk_kanigroula.mp3",v:58,l:true,s:false,o:0,x:true};
         o[241] = {f:"abk_kanigroula_combat.mp3",v:45,l:true,s:false,o:0,x:true};
         o[242] = {f:"abk_merkator.mp3",v:65,l:true,s:false,o:0,x:true};
         o[243] = {f:"abk_merkator_combat.mp3",v:55,l:true,s:false,o:0,x:true};
         o[244] = {f:"abk_peki_garou.mp3",v:66,l:true,s:false,o:0,x:true};
         o[245] = {f:"abk_peki_garou_combat.mp3",v:44,l:true,s:false,o:0,x:true};
         o[246] = {f:"abk_grolloum.mp3",v:62,l:true,s:false,o:0,x:true};
         o[247] = {f:"abk_grolloum_combat.mp3",v:51,l:true,s:false,o:0,x:true};
         o[248] = {f:"abk_pwak.mp3",v:68,l:true,s:false,o:0,x:true};
         o[249] = {f:"abk_pwak_combat.mp3",v:54,l:true,s:false,o:0,x:true};
         o[250] = {f:"abk_kwakwa.mp3",v:74,l:true,s:false,o:0,x:true};
         o[251] = {f:"abk_kwakwa_combat.mp3",v:50,l:true,s:false,o:0,x:true};
         o[252] = {f:"abk_pichon.mp3",v:78,l:true,s:false,o:0,x:true};
         o[253] = {f:"abk_pichon_combat.mp3",v:48,l:true,s:false,o:0,x:true};
         o[254] = {f:"abk_kanniboul.mp3",v:57,l:true,s:false,o:0,x:true};
         o[255] = {f:"abk_kanniboul_combat.mp3",v:42,l:true,s:false,o:0,x:true};
         o[256] = {f:"abk_maison_fantome.mp3",v:47,l:true,s:false,o:0,x:true};
         o[257] = {f:"abk_maison_fantome_combat.mp3",v:62,l:true,s:false,o:0,x:true};
         o[258] = {f:"abk_merveilles.mp3",v:47,l:true,s:false,o:0,x:true};
         o[259] = {f:"abk_merveilles_combat.mp3",v:54,l:true,s:false,o:0,x:true};
         o[260] = {f:"abk_hell_mina.mp3",v:48,l:true,s:false,o:0,x:true};
         o[261] = {f:"abk_hell_mina_combat.mp3",v:38,l:true,s:false,o:0,x:true};
         o[262] = {f:"abk_vulkania_combat.mp3",v:45,l:true,s:false,o:0,x:true};
         o[263] = {f:"abk_vulkania_village.mp3",v:51,l:true,s:false,o:0,x:true};
         o[264] = {f:"abk_vulkania_musee.mp3",v:72,l:true,s:false,o:0,x:true};
         o[265] = {f:"abk_vulkania_volcan.mp3",v:54,l:true,s:false,o:0,x:true};
         o[266] = {f:"abk_vulkania_donjon.mp3",v:67,l:true,s:false,o:0,x:true};
         o[267] = {f:"abk_pandala_sanctuaire.mp3",v:47,l:true,s:false,o:0,x:true};
         o[268] = {f:"abk_pandala_sanctuaire_combat.mp3",v:59,l:true,s:false,o:0,x:true};
         o[269] = {f:"abk_kardorim.mp3",v:58,l:true,s:false,o:0,x:true};
         o[270] = {f:"abk_kardorim_combat.mp3",v:51,l:true,s:false,o:0,x:true};
         o[271] = {f:"abk_kolizeum.mp3",v:54,l:true,s:false,o:0,x:true};
         o[272] = {f:"abk_kolizeum_combat.mp3",v:52,l:true,s:false,o:0,x:true};
         o[273] = {f:"abk_reine_nyee.mp3",v:56,l:true,s:false,o:0,x:true};
         o[274] = {f:"abk_reine_nyee_combat.mp3",v:56,l:true,s:false,o:0,x:true};
      }
      if(sKey == "AUMC" && o.ABK_MERKATOR == undefined)
      {
         o.ASCENSION = 223;
         o.ASCENSION_ULKHAN = 224;
         o.ASCENSION_FIGHT = 225;
         o.ASCENSION_FIGHT_FINAL = 226;
         o.ASCENSION_COMBAT = 227;
         o.FRIGOST_THEME = 228;
         o.FRIGOST_PORT = 229;
         o.FRIGOST_JARDINS_HIVER = 230;
         o.FRIGOST_CREVASSE = 231;
         o.FRIGOST_CHAMPS_GLACE = 232;
         o.FRIGOST_LARMES_BERCEAU = 233;
         o.FRIGOST_CASERNE_BELVEDERE = 234;
         o.FRIGOST_FORT_PETRIFIE = 235;
         o.FRIGOST_COMBAT = 236;
         o.FRIGOST_COMBAT_V2 = 237;
         o.FRIGOST_COMBAT_MARTEGEL = 238;
         o.ABK_FEL_JUNGLE = 239;
         o.ABK_KANIGROULA = 240;
         o.ABK_KANIGROULA_COMBAT = 241;
         o.ABK_MERKATOR = 242;
         o.ABK_MERKATOR_COMBAT = 243;
         o.ABK_PEKI_GAROU = 244;
         o.ABK_PEKI_GAROU_COMBAT = 245;
         o.ABK_GROLLOUM = 246;
         o.ABK_GROLLOUM_COMBAT = 247;
         o.ABK_PWAK = 248;
         o.ABK_PWAK_COMBAT = 249;
         o.ABK_KWAKWA = 250;
         o.ABK_KWAKWA_COMBAT = 251;
         o.ABK_PICHON = 252;
         o.ABK_PICHON_COMBAT = 253;
         o.ABK_KANNIBOUL = 254;
         o.ABK_KANNIBOUL_COMBAT = 255;
         o.ABK_MAISON_FANTOME = 256;
         o.ABK_MAISON_FANTOME_COMBAT = 257;
         o.ABK_MERVEILLES = 258;
         o.ABK_MERVEILLES_COMBAT = 259;
         o.ABK_HELL_MINA = 260;
         o.ABK_HELL_MINA_COMBAT = 261;
         o.ABK_VULKANIA_COMBAT = 262;
         o.ABK_VULKANIA_VILLAGE = 263;
         o.ABK_VULKANIA_MUSEE = 264;
         o.ABK_VULKANIA_VOLCAN = 265;
         o.ABK_VULKANIA_DONJON = 266;
         o.ABK_PANDALA_SANCTUAIRE = 267;
         o.ABK_PANDALA_SANCTUAIRE_COMBAT = 268;
         o.ABK_KARDORIM = 269;
         o.ABK_KARDORIM_COMBAT = 270;
         o.ABK_KOLIZEUM = 271;
         o.ABK_KOLIZEUM_COMBAT = 272;
         o.ABK_REINE_NYEE = 273;
         o.ABK_REINE_NYEE_COMBAT = 274;
      }
      if(sKey == "MA" && o.sa != undefined)
      {
         if(o.sa[600] != undefined && o.sa[600].m.join() == "128")
         {
            o.sa[600].m = [236,237];
         }
         if(o.sa[602] != undefined && o.sa[602].m.join() == "128")
         {
            o.sa[602].m = [236,237];
         }
         if(o.sa[608] != undefined && o.sa[608].m.join() == "128")
         {
            o.sa[608].m = [236,237];
         }
         if(o.sa[611] != undefined && o.sa[611].m.join() == "128")
         {
            o.sa[611].m = [236,237];
         }
         if(o.sa[617] != undefined && o.sa[617].m.join() == "128")
         {
            o.sa[617].m = [238];
         }
         if(o.sa[624] != undefined && o.sa[624].m.join() == "128")
         {
            o.sa[624].m = [238];
         }
         if(o.sa[653] != undefined && o.sa[653].m.join() == "128")
         {
            o.sa[653].m = [220];
         }
         if(o.sa[752] != undefined && o.sa[752].m.join() == "128")
         {
            o.sa[752].m = [238];
         }
         if(o.sa[807] != undefined && o.sa[807].m.join() == "128")
         {
            o.sa[807].m = [243];
         }
      }
   }
}
