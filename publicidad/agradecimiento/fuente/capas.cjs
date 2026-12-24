// Dibuja el texto y el logo (capa_texto.png) y la silueta de la palabra (capa_palabra.png) desde capas.html
const { chromium } = require('playwright');
(async () => {
  const b = await chromium.launch();
  for (const [sel, out, dsf] of [['#texto','capa_texto.png',1],['#palabra','capa_palabra.png',2]]) {
    const p = await b.newPage({ viewport:{width:1080,height:3840}, deviceScaleFactor:dsf });
    await p.goto('file://'+__dirname+'/capas.html',{waitUntil:'networkidle'}); await p.evaluate(()=>document.fonts.ready);
    await p.locator(sel).screenshot({ path: __dirname+'/'+out, omitBackground: true }); await p.close();
  }
  await b.close();
})();
