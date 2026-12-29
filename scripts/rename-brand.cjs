const fs=require('node:fs');const path=require('node:path');const root=path.join(__dirname,'..','docs');
const [name,flag]=process.argv.slice(2);
if(!name||!/^[A-Za-z0-9][A-Za-z0-9 .-]{0,59}$/.test(name))throw Error('Choose a short plain-text brand name');
for(const file of fs.readdirSync(root).filter(f=>f.endsWith('.html'))){const loc=path.join(root,file);const prior=fs.readFileSync(loc,'utf8');if(!prior.includes('Adtivio'))continue;console.log(file);if(flag==='--apply')fs.writeFileSync(loc,prior.replaceAll('Adtivio',name));}
