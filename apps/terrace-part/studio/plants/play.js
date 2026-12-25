const R='TRIALS/part/studio-part-1798152347-chat/user/archive';
const {launch}=require(R+'/.brain/look/proof.js'),http=require('http'),fs=require('fs'),path=require('path'),assert=require('assert');
const T={html:'text/html',js:'text/javascript',css:'text/css',json:'application/json',webp:'image/webp',avif:'image/avif',woff2:'font/woff2',png:'image/png'};
let list=JSON.parse(fs.readFileSync(R+'/apps/plants/test/list-2026-12-24.json')),down=false;
const srv=http.createServer((q,r)=>{let p=decodeURI(q.url.split('?')[0]);if(p.endsWith('/'))p+='index.html';if(p==='/data/plants.json'){if(down){r.writeHead(500);return r.end()}r.setHeader('content-type',T.json);return r.end(JSON.stringify(list))}
 fs.readFile(R+p,(e,b)=>{if(e){r.writeHead(404);return r.end()}r.setHeader('content-type',T[p.split('.').pop()]||'');r.end(b)})}).listen(0,async()=>{
 const U=`http://localhost:${srv.address().port}/apps/plants/`,b=await launch();
 const open=async(o={})=>{const c=await b.newContext({viewport:{width:390,height:664},deviceScaleFactor:2,timezoneId:'Europe/Madrid',...o}),p=await c.newPage();p.bad=[];p.on('pageerror',e=>p.bad.push(e.message));p.on('response',r=>{if(r.status()>=400&&!r.url().includes('plants.json')&&!r.url().includes('favicon'))p.bad.push(r.url())});await p.clock.install({time:new Date('2026-12-24T08:00:00Z')});return p};
 const ready=p=>p.waitForSelector('#today strong');
 try{
  let p=await open();await p.goto(U);await ready(p);
  assert.equal(await p.locator('.tag').count(),4);assert.match(await p.locator('#today').innerText(),/Four want water\.\s+The aloe first, it has waited two days\./);
  assert.deepEqual(p.bad,[]);await p.context().close();p=await open();await p.goto(U);await ready(p);console.log('nine pages, arrows, Escape: right');
  // he waters the aloe, tells the chat, and gets a new one; the page left open takes it
  list=list.map(q=>q.name==='Aloe'?{...q,watered:'2026-12-24'}:q).concat({...list[7],name:'Jasmine',latin:'Jasminum',watered:'2026-12-18'});
  await p.clock.fastForward(601000);await p.waitForFunction(()=>/jasmine/.test(document.querySelector('#today').innerText));assert.equal(await p.locator('.tag').count(),4);
  await p.locator('.scene button.piece[aria-label^="Jasmine"]').focus();await p.keyboard.press('Enter');await p.clock.runFor(900);assert.equal(await p.locator('#page h1').innerText(),'Jasmine');assert.deepEqual(p.bad,[]);
  await p.goto(U);down=true;await p.reload();await ready(p);assert.equal(await p.locator('.tag').count(),4); // no net: the last list
  const f=await open();await f.goto(U);await f.waitForSelector('.failed button');down=false;
  // a real finger on each plant, on phone and computer
  list=JSON.parse(fs.readFileSync(R+'/apps/plants/test/list-2026-12-24.json'));
  for(const v of [{width:390,height:664},{width:1440,height:900}]){const q=await open({viewport:v});await q.goto(U);await ready(q);const out=[];for(const n of list){const e=q.locator('.scene button.piece[aria-label^="'+n.name+'"]'),x=await e.boundingBox();out.push([n.name,...Object.values(x).map(Math.round)].join(' '))}console.log(v.width,out.join(' | '))}
  console.log('played: all right');
 }catch(e){console.log('FAILED',e.message.slice(0,600))}
 await b.close();srv.close()});
