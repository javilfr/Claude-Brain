// how much memory the app's tab takes, before and after going in and out of pages
const src=require('fs').readFileSync('/tmp/plants/play.js','utf8');const {execSync}=require('child_process');
const rss=()=>execSync("ps -eo rss,args | grep -- '--type=renderer' | grep -v grep | sort -n | tail -1 | awk '{print int($1/1024)}'").toString().trim();
const head=src.slice(0,src.indexOf(' try{'));
eval(head.replace("const {launch}","var {launch}")+`
 try{for(const m of ['reduce','no-preference']){const p=await open({reducedMotion:m});await p.goto(U);await ready(p);await p.waitForTimeout(1500);const o=[rss()];
  for(let k=0;k<6;k++){await p.evaluate(h=>{location.hash=h},k%2?'#/':'#/lemon-tree');await p.waitForTimeout(700);o.push(rss())}
  console.log(m,o.join(' '),'MB, elements',await p.evaluate(()=>document.querySelectorAll('*').length));await p.context().close()}}catch(e){console.log('FAILED',e.message.slice(0,200))}
 await b.close();srv.close()});`);
