#!/usr/bin/env node
// build.mjs PROJECT : bake the dance, repair broken chains, add eye contact, run PROJ/after_bake.py if present, report. Re-run after changing shots, motion or section.
import{serve,open,need,dims}from'./lib.mjs';import fs from'fs';import path from'path';import{execFileSync}from'child_process';import{fileURLToPath}from'url';
const D=path.dirname(fileURLToPath(import.meta.url)),P=path.resolve(process.argv[2]),py=(s,...a)=>execFileSync('python3',[path.join(D,s),P,...a],{stdio:'inherit'}),C=JSON.parse(fs.readFileSync(P+'/config.json'));
need(C,'beat','run sync.py first');const s=await serve(P);const bake=async look=>{const{b,g}=await open(s.url+'/bake.html');await g.waitForFunction('window.run',{timeout:60000});const r=await g.evaluate(o=>run(o),{look});await b.close();console.log(look?'re-baked with eye contact':'baked',`${r[0]} frames, ${r[1]} bones, physics ${r[2]}`)};
const[pw,ph]=dims(C,108),tall=ph>pw,low=tall?.80:.90;// phone apps cover the bottom ~20% of a vertical video; other shapes need less room
const page=async f=>{const{b,g}=await open(s.url+`/main.html?w=${pw}&h=${ph}`);await g.waitForFunction('window.ready',{timeout:180000});const r=await g.evaluate(f);await b.close();return r};
await bake(false);py('physics_fix.py');fs.writeFileSync(P+'/data/cams.json',JSON.stringify(await page('campos()')));
if((C.eye_contact??.92)>0){py('gaze.py');await bake(true);py('physics_fix.py');py('gaze.py','report')}
// the project's own step, if any: PROJ/after_bake.py may rewrite data/bake.bin (own physics, poses, placement)
if(fs.existsSync(P+'/after_bake.py')){execFileSync('python3',[P+'/after_bake.py',P],{stdio:'inherit'});console.log('ran PROJ/after_bake.py')}
const fr=await page('framing()');const by={};for(const r of fr){const o=by[r.shot+' @'+C.shots.find(q=>q.n===r.shot)?.b]??={n:0,head:1,chin:0,feet:0,side:0};o.n++;o.head=Math.min(o.head,r.top[1]);o.chin=Math.max(o.chin,r.chin[1]);if(r.full)o.feet=Math.max(o.feet,r.fl[1],r.fr[1]);o.side=Math.max(o.side,Math.abs(r.top[0]-.5))}
console.log(`framing ${C.ratio??'9:16'} (0 = top of screen, 1 = bottom; keep head top > .08, chin < ${low.toFixed(2)}, feet < ${low.toFixed(2)}, side < .30)`);for(const k in by){const o=by[k],w=[];if(o.head<.08)w.push('HEAD HIGH');if(o.chin>low)w.push('FACE LOW');if(o.feet>low)w.push('FEET LOW');if(o.side>.3)w.push('OFF CENTRE');console.log(' ',k.padEnd(22),'head',o.head.toFixed(2),'chin',o.chin.toFixed(2),'feet',o.feet?o.feet.toFixed(2):'-','side',o.side.toFixed(2),w.join(', '))}
py('moves.py','blocked');
// nudge: the built-in look is a fallback, not a design
if(C.look!=='given'){const n=[];if(!fs.existsSync(P+'/web/stage.js'))n.push('the stage is still the built-in one: design your own in PROJ/web/stage.js (references/stage.md)');const f=P+'/data/auto_shots.json';if(fs.existsSync(f)&&JSON.stringify(JSON.parse(fs.readFileSync(f)))===JSON.stringify(C.shots))n.push('the shots are still the automatic ones: plan them from moves.py');if(!C.concept)n.push('no "concept" in config.json: write the one-line idea first');for(const x of n)console.log('TO DO  '+x);if(n.length)console.log('(if the person chose this look themselves, set "look": "given")')}
s.close();process.exit(0);
