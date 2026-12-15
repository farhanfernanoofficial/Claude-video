const {chromium}=require('playwright');
(async()=>{
 const [out,dpr,qs]=[process.argv[2],process.argv[3]||'1',process.argv[4]||''];
 const b=await chromium.launch({args:['--use-gl=angle','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist']});
 const p=await b.newPage({viewport:{width:540,height:960},deviceScaleFactor:1});
 p.on('console',m=>{if(['error','warning'].includes(m.type()))console.log('console:',m.text().slice(0,300))});
 p.on('pageerror',e=>console.log('pageerror:',e.message));
 const sc=Number(process.argv[5]||0.5); await p.setViewportSize({width:Math.round(1080*sc), height:Math.round(1920*sc)});
 await p.goto('http://localhost:8765/index.html?dpr='+dpr+'&'+qs);
 await p.waitForFunction('window.__done===true',null,{timeout:600000});
 await p.locator('canvas').screenshot({path:out});
 await b.close();})();
