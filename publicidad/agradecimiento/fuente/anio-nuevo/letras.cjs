// Dibuja cada renglón del video, y el logo, como imagen de letras blancas (al doble de tamaño). Para cambiar una frase, edita FRASES y corre: node letras.cjs
const {chromium} = require('playwright'), fs = require('fs'), path = require('path');
// negra en que entra, negra en que se va, altura del centro, renglones: [texto, estilo, tamaño máximo, golpe]
const FRASES = [
  {de: 0, a: 6, y: 690, r: [['Gracias', 'oro', 206, -1], ['por hacer de 2026', 'marfil', 88, .66], ['un año extraordinario.', 'marfil', 88, 1.66]]},
  {de: 6, a: 12, y: 700, r: [['Gracias a quienes', 'marfil', 92, 0], ['confiaron en nosotros', 'marfil', 92, 1], ['por primera vez.', 'oro', 108, 2]]},
  {de: 12, a: 18, y: 700, r: [['Y a quienes volvieron', 'marfil', 92, 0], ['y nos recomendaron', 'marfil', 92, 1], ['con tanto cariño.', 'oro', 108, 2]]},
  {de: 18, a: 24, y: 700, r: [['Si hoy seguimos', 'marfil', 92, 0], ['haciendo lo que amamos,', 'marfil', 92, 1], ['es gracias a ustedes.', 'oro', 108, 2]]},
  {de: 24, a: 31.5, y: 700, r: [['Que 2027 les devuelva', 'marfil', 92, 0], ['todo el cariño', 'oro', 128, 1], ['que nos dieron.', 'marfil', 92, 2]]},
  {de: 32, a: 99, y: 668, r: [['¡Feliz', 'oro', 178, 0], ['Año Nuevo!', 'oro', 178, .5]]},
  {de: 34.66, a: 99, y: 925, r: [['Con cariño,', 'marfil', 66, 0]]}];
const ANCHO = 920;
(async () => {
  const b = await chromium.launch(), p = await b.newPage({viewport: {width: 1080, height: 520}, deviceScaleFactor: 2}), D = path.join(__dirname, 'letras'), f = s => 'data:font/woff2;base64,'+fs.readFileSync(`${D}/libre-caslon-text-latin-400-${s}.woff2`).toString('base64');
  await p.setContent(`<style>@font-face{font-family:C;src:url(${f('normal')})}@font-face{font-family:C;font-style:italic;src:url(${f('italic')})}body{margin:0;background:transparent;color:#fff;font-family:C;font-kerning:normal;}#t{position:absolute;left:0;top:130px;width:1080px;text-align:center;white-space:nowrap;line-height:1}#t span{display:inline-block}</style><div id=t><span id=s></span></div>`);
  await p.evaluate(() => Promise.all([document.fonts.load('100px C', 'aá¡'), document.fonts.load('italic 100px C', 'aá¡')])); const O = [];
  for (const [i, q] of FRASES.entries()) {
    const mide = (t, e, z) => p.evaluate(([t, e, z]) => { const s = document.getElementById('s'); s.style.fontStyle = e == 'oro' ? 'italic' : 'normal'; s.style.fontVariantLigatures = e == 'oro' ? 'none' : 'normal'; s.style.fontSize = z+'px'; s.textContent = t; return s.getBoundingClientRect().width; }, [t, e, z]);
    let k = 1; for (const [t, e, z] of q.r) k = Math.min(k, ANCHO/await mide(t, e, z)*(z > 100 ? 1.02 : 1));               // un mismo ajuste para toda la frase
    const z = q.r.map(([t, e, m]) => q.r.length == 2 || m > 200 ? Math.min(m, m*Math.max(k, .9)) : m*k), salto = z.map((v, j) => j ? Math.max(v, .62*z[j-1]+.45*v)*1.17 : 0), alto = salto.reduce((a, c) => a+c, 0); let y = q.y-alto/2;
    for (const [j, [t, e, , g]] of q.r.entries()) { y += salto[j]; const w = await mide(t, e, z[j]); await p.screenshot({path: `${D}/${i}${j}.png`, omitBackground: true}); O.push({archivo: `${i}${j}.png`, texto: t, estilo: e, y: +y.toFixed(1), tam: +z[j].toFixed(1), ancho: +w.toFixed(1), entra: q.de+g, sale: q.a, frase: i}); }
  }
  await p.setContent(`<style>body{margin:0;background:transparent}img{position:absolute;left:0;top:0;width:827px;height:439px;filter:brightness(0) invert(1)}</style><img src="data:image/svg+xml;base64,${fs.readFileSync(path.join(__dirname, '../../../perfil/fuente/logo.svg')).toString('base64')}">`); await p.waitForTimeout(150); await p.setViewportSize({width: 827, height: 439}); await p.screenshot({path: `${D}/logo.png`, omitBackground: true});
  fs.writeFileSync(`${D}/letras.json`, JSON.stringify(O, null, 1)); console.log(O.map(o => `${o.archivo} y=${o.y} tam=${o.tam} ancho=${o.ancho} entra=${o.entra} ${o.texto}`).join('\n')); await b.close();
})();
