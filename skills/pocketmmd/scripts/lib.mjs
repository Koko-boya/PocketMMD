// project files + this skill's web files, and headless Chrome
import fs from 'fs';import path from 'path';import os from 'os';import{createRequire}from'module';import{execSync}from'child_process';import{fileURLToPath}from'url';
export const HOME=process.env.POCKETMMD_HOME||path.join(os.homedir(),'.pocketmmd'),WEB=path.join(path.dirname(fileURLToPath(import.meta.url)),'web');
const T={'.html':'text/html','.js':'text/javascript','.mjs':'text/javascript','.wasm':'application/wasm','.png':'image/png','.jpg':'image/jpeg','.json':'application/json'};
const inside=(r,u)=>{const p=path.resolve(r,'.'+u);return p===r||p.startsWith(r+path.sep)?p:null};
// Pages get their files straight from this process through DevTools, so no local port is opened and the browser never visits localhost
// (managed browsers often block it). ORIGIN is a made-up name that never reaches the network.
const ORIGIN='https://pocketmmd.invalid';let PROJ;
const find=u=>(u.startsWith('/node_modules/')?[inside(HOME,u)]:[inside(path.join(PROJ,'web'),u),inside(WEB,u),inside(PROJ,u)]).find(x=>x&&fs.existsSync(x)&&fs.statSync(x).isFile());
const answer=async q=>{const l=new URL(q.url());if(l.origin!==ORIGIN)return q.continue();const p=find(decodeURIComponent(l.pathname));
 return p?q.respond({status:200,contentType:T[path.extname(p).toLowerCase()]||'application/octet-stream',body:fs.readFileSync(p)}):q.respond({status:404,body:''})};
const save=(u,b64)=>{const p=u.startsWith('/data/')&&inside(PROJ,u);if(!p)throw Error('pages may only write to /data/');fs.writeFileSync(p,Buffer.from(b64,'base64'))};
export const serve=async proj=>{PROJ=path.resolve(proj);return{url:ORIGIN,close(){}}};
export const open=async url=>{const pp=createRequire(path.join(HOME,'package.json'))('puppeteer-core');const exe=process.env.CHROME||execSync('command -v google-chrome||command -v chromium||command -v chromium-browser').toString().trim();
 const b=await(pp.default||pp).launch({executablePath:exe,headless:true,protocolTimeout:1800000,args:['--no-sandbox','--use-angle=swiftshader','--enable-unsafe-swiftshader','--ignore-gpu-blocklist','--no-proxy-server']});
 const g=await b.newPage();g.on('console',m=>{const t=m.text();if(!/404|GPU stall/.test(t))console.log('[page]',t.slice(0,500))});g.on('pageerror',e=>{console.error('[page error]',e.message);b.close().finally(()=>process.exit(1))});await g.exposeFunction('save',save);await g.setRequestInterception(true);g.on('request',q=>answer(q).catch(e=>console.error('[request]',q.url().slice(0,200),e.message)));await g.goto(url);return{b,g}};
// output shape: config.json "ratio" as "W:H" ("9:16" when absent). The short side gets `short` pixels; both sides are kept even for yuv420p.
export const ratio=C=>{const m=String(C.ratio??'9:16').match(/^\s*(\d+(?:\.\d+)?)\s*[:x/]\s*(\d+(?:\.\d+)?)\s*$/);if(!m||!(+m[1])||!(+m[2])){console.error(`config.json "ratio" must look like "9:16", "16:9", "1:1" or "4:5", not ${JSON.stringify(C.ratio)}`);process.exit(1)}return[+m[1],+m[2]]};
export const dims=(C,short)=>{const[a,b]=ratio(C),e=x=>Math.max(2,Math.round(x/2)*2);return a<=b?[e(short),e(short*b/a)]:[e(short*a/b),e(short)]};
export const need=(C,k,how)=>{if(C[k]===undefined){console.error(`config.json has no "${k}": ${how}`);process.exit(1)}};
