// Dibuja cada renglón del video, y el logo, como imagen de letras blancas (al doble de tamaño). Para cambiar una frase, edita FRASES y corre: node letras.cjs
const {chromium} = require('playwright'), fs = require('fs'), path = require('path');
// negra en que entra, negra en que se va, altura del centro, renglones: [texto, estilo, tamaño máximo, golpe]
const FRASES = [
  {de: 0, a: 5.55, y: 690, r: [['Si 2026 cupiera', 'marfil', 132, -1.15], ['en un frasco,', 'oro', 156, .66]]},
  {de: 6.66, a: 12, y: 706, r: [['olería a ti.', 'oro', 208, 0]]},
  {de: 12, a: 18, y: 696, r: [['A esa primera cita,', 'marfil', 104, 0], ['a esa noche de fiesta', 'marfil', 104, 1], ['y a ese abrazo largo.', 'oro', 114, 2]]},
  {de: 18, a: 24, y: 674, r: [['Gracias por', 'marfil', 128, 0], ['llevarnos contigo', 'marfil', 128, .66], ['a todos lados.', 'oro', 142, 1.66]]},
  {de: 24, a: 31.5, y: 690, r: [['¿A qué va a oler', 'marfil', 126, 0], ['tu 2027?', 'oro', 216, 1]]},
  {de: 32, a: 99, y: 655, r: [['¡Feliz', 'oro', 178, 0], ['Año Nuevo!', 'oro', 178, .5]]},
  {de: 34.66, a: 99, y: 916, r: [['Que huela a puras cosas buenas.', 'marfil', 64, 0]]}];
const ANCHO = 920;
(async () => {
  const b = await chromium.launch(), p = await b.newPage({viewport: {width: 1080, height: 520}, deviceScaleFactor: 2}), D = path.join(__dirname, 'letras'), f = s => 'data:font/woff2;base64,'+fs.readFileSync(`${D}/libre-caslon-text-latin-400-${s}.woff2`).toString('base64');
  await p.setContent(`<style>@font-face{font-family:C;src:url(${f('normal')})}@font-face{font-family:C;font-style:italic;src:url(${f('italic')})}body{margin:0;background:transparent;color:#fff;font-family:C;font-kerning:normal;}#t{position:absolute;left:0;top:130px;width:1080px;text-align:center;white-space:nowrap;line-height:1}#t span{display:inline-block}</style><div id=t><span id=s></span></div>`);
  await p.evaluate(() => Promise.all([document.fonts.load('100px C', 'aá¡'), document.fonts.load('italic 100px C', 'aá¡')])); const O = [];
  for (const [i, q] of FRASES.entries()) {
    const mide = (t, e, z) => p.evaluate(([t, e, z]) => { const s = document.getElementById('s'); s.style.fontStyle = e == 'oro' ? 'italic' : 'normal'; s.style.fontVariantLigatures = e == 'oro' ? 'none' : 'normal'; s.style.fontSize = z+'px'; s.textContent = t; return s.getBoundingClientRect().width; }, [t, e, z]);
    const k = {}; for (const [t, e, z] of q.r) k[e] = Math.min(k[e] ?? 1, ANCHO/await mide(t, e, z));                      // cada estilo se ajusta al ancho por su cuenta
    const z = q.r.map(([, e, m]) => m*k[e]), salto = z.map((v, j) => j ? (.50*z[j-1]+.55*v)*1.15 : 0), alto = salto.reduce((a, c) => a+c, 0); let y = q.y-alto/2;
    for (const [j, [t, e, , g]] of q.r.entries()) { y += salto[j]; const w = await mide(t, e, z[j]); await p.screenshot({path: `${D}/${i}${j}.png`, omitBackground: true}); O.push({archivo: `${i}${j}.png`, texto: t, estilo: e, y: +y.toFixed(1), tam: +z[j].toFixed(1), ancho: +w.toFixed(1), entra: q.de+g, sale: q.a, frase: i}); }
  }
  await p.setContent(`<style>body{margin:0;background:transparent}img{position:absolute;left:0;top:0;width:827px;height:439px;filter:brightness(0) invert(1)}</style><img src="data:image/svg+xml;base64,${fs.readFileSync(path.join(__dirname, '../../../perfil/fuente/logo.svg')).toString('base64')}">`); await p.waitForTimeout(150); await p.setViewportSize({width: 827, height: 439}); await p.screenshot({path: `${D}/logo.png`, omitBackground: true});
  fs.writeFileSync(`${D}/letras.json`, JSON.stringify(O, null, 1)); console.log(O.map(o => `${o.archivo} y=${o.y} tam=${o.tam} ancho=${o.ancho} entra=${o.entra} ${o.texto}`).join('\n')); await b.close();
})();
