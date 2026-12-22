// Collects the few line icons used (lucide, ISC licence) into assets/icons.json
const fs=require('fs'),D='C:/Users/varsa/Varsan-WebDev/node_modules/lucide-react/dist/esm/icons/';
const N=['crown','flower-2','trophy','swords','palette','monitor','microscope','book-open','languages','dices','trees','presentation','check','plus','arrow-right','map-pin','graduation-cap','shapes','sprout'];
const o={};for(const n of N){const a=eval(fs.readFileSync(D+n+'.js','utf8').match(/createLucideIcon\([^,]+, ([\s\S]*?)\);\s*\n\s*export/)[1]);
o[n]=a.map(([t,p])=>`<${t} ${Object.entries(p).filter(([k])=>k!=='key').map(([k,v])=>`${k}="${v}"`).join(' ')}/>`).join('')}
fs.writeFileSync('assets/icons.json',JSON.stringify(o,null,1));console.log(Object.keys(o).length,'of',N.length);
