'use strict';
// Abrak : en mode heros (plusieurs fenetres), Chromium ralentit les fenetres en arriere-plan ou reduites.
// Le serveur attend la fin de chaque animation chez tous les clients du combat : un client ralenti
// rend tout le combat saccade. On coupe ce ralentissement.
{
  const { app } = require('electron')
  app.commandLine.appendSwitch('disable-renderer-backgrounding')
  app.commandLine.appendSwitch('disable-background-timer-throttling')
  app.commandLine.appendSwitch('disable-backgrounding-occluded-windows')
}
const fs = require('fs')
const path = require("path")
if (fs.existsSync(path.join(__dirname, "main.jsc"))) {
  // Muhuhu
  require("bytenode")
  require(path.join(__dirname, "main.jsc"))
} else if (process.defaultApp && fs.existsSync(path.join(__dirname, "main.js"))) {
  // Quelle aubaine, un fichier source tout beau tout lisible ! On le charge...
  require(path.join(__dirname, "main.js"))
} else {
  // N'arrive jamais sauf si la matrice est quelque peu distordue
  const app = require("electron").app
  app.exit(666) // (°~°)
}