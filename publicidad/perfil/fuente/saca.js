// Convierte los .svg en .png. uso: node saca.js salida.png entrada.svg [escala]
const {chromium}=require('playwright');const fs=require('fs'),path=require('path');
(async()=>{const A=process.argv.slice(2);const b=await chromium.launch();
for(let i=0;i<A.length;i+=3){const [o,s,e]=[A[i],A[i+1],+(A[i+2]||1)];const t=fs.readFileSync(s,'utf8');const [,w,h]=t.match(/width="(\d+)" height="(\d+)"/);
const p=await b.newPage({viewport:{width:+w,height:+h},deviceScaleFactor:e});const f=fs.readFileSync(path.join(__dirname,'letra.ttf')).toString('base64');
await p.setContent(`<!doctype html><style>@font-face{font-family:Redonda;src:url(data:font/ttf;base64,${f})}html,body{margin:0;background:transparent}svg{display:block}</style>${t}`);await p.evaluate(()=>document.fonts.ready);await p.evaluate(()=>document.fonts.load('40px Redonda'));
await p.screenshot({path:o,omitBackground:true});await p.close();console.log(o,w*e+'x'+h*e)}
await b.close()})();
