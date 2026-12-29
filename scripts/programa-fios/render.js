// node render.js <quadrado|vertical|transparente> <pasta_frames> [frames,separados,por,virgula]
const {chromium}=require('playwright'),fs=require('fs'),path=require('path');
const [fmt,out,only]=process.argv.slice(2);
const F={quadrado:{W:1080,H:1080,D:880},vertical:{W:1080,H:1920,D:940},transparente:{W:1080,H:1080,D:880,ALPHA:true}}[fmt];
const K=F.D/1003,o={W:F.W,H:F.H,K,OX:F.W/2-501.5*K,OY:F.H/2-502*K,ALPHA:!!F.ALPHA,trajeto:JSON.parse(fs.readFileSync(path.join(__dirname,'trajeto.json')))};
(async()=>{fs.mkdirSync(out,{recursive:true});const b=await chromium.launch();const n=only?1:4;let total;
 await Promise.all([...Array(n).keys()].map(async w=>{const p=await b.newPage();p.on('pageerror',e=>{console.error(e);process.exit(1)});await p.goto('file://'+path.join(__dirname,'cena.html'));
  const r=await p.evaluate(o=>init(o),o);total=r.TOTAL;if(!w)console.log(r);
  const L=only?only.split(',').map(Number):[...Array(total).keys()].filter(f=>f%n==w); // cada pagina borda em ordem
  const ty=o.ALPHA?'image/png':'image/jpeg',ex=o.ALPHA?'png':'jpg';
  for(const f of L)fs.writeFileSync(`${out}/${String(f).padStart(5,'0')}.${ex}`,Buffer.from(await p.evaluate(([f,t])=>grab(f,t,.96),[f,ty]),'base64'))}));
 await b.close()})();
