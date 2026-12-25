// Saca las capas de texto con fondo transparente, al doble de tamaño.
const { chromium } = require('playwright'); const path = require('path');
(async () => {
  const b = await chromium.launch(); const p = await b.newPage({ viewport:{ width:1080, height:1920 }, deviceScaleFactor:2 });
  await p.goto('file://'+path.join(__dirname, 'capas.html'), { waitUntil:'networkidle' }); await p.evaluate(() => document.fonts.ready);
  if (!(await p.evaluate(() => document.fonts.check('600 100px Oswald')))) throw new Error('no cargó Oswald');
  for (const id of ['r1','r2','r3','logo','palabra']) await p.locator('#'+id).screenshot({ path: path.join(__dirname, `capa_${id}.png`), omitBackground:true });
  await b.close();
})();
