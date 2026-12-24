// unrar.mjs FILE.rar DEST
import fs from 'fs';import path from 'path';import{createRequire}from'module';import{HOME}from'./lib.mjs';
const{createExtractorFromData}=createRequire(path.join(HOME,'package.json'))('node-unrar-js');
const [,,src,dst]=process.argv; const b=fs.readFileSync(src);
const ex=await createExtractorFromData({data:Uint8Array.from(b).buffer}); const r=ex.extract(); const root=path.resolve(dst);
for(const f of r.files){const h=f.fileHeader; const p=path.resolve(root,h.name.replace(/\\/g,'/')); if(!p.startsWith(root+'/'))throw 'bad path'; console.log(h.unpSize,h.name,h.flags.encrypted?'ENC':''); if(h.flags.directory)continue; fs.mkdirSync(path.dirname(p),{recursive:true}); if(f.extraction)fs.writeFileSync(p,f.extraction)}
