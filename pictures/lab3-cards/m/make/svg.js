// model card faces as pictures: node svg.js <look> <ref folder>
const [,, L, dir] = process.argv; const fs=require('fs'); const {launch}=require(L+'/proof.js');
(async()=>{ const b=await launch(); const p=await b.newPage({viewport:{width:760,height:1064}});
 for (const n of ['KD','10S','6H']) { const s=fs.readFileSync(dir+'/'+n+'.svg','utf8');
  await p.setContent('<body style="margin:0;background:#fff"><img style="width:760px;height:1064px" src="data:image/svg+xml;base64,'+Buffer.from(s).toString('base64')+'">'); await p.waitForTimeout(500);
  await p.screenshot({path:dir+'/'+n+'.png'}); } await b.close(); })();
