// recorre x bajo cada roca durante la bajada: soltando el mando, ¿sigue bajando?
import {mk,h} from './lib.mjs';import fs from 'fs';const [,,rom,st]=process.argv;const g=mk(rom);g.load(fs.readFileSync(st,'utf8'));
g.run(30,'R');const S=[];for(let i=0;i<60;i++)g.run(1,'');g.run(28,'L');g.run(14,'');let mal={},n=0;
const base=g.save();for(let w=0;w<150;w+=2){g.load(base);g.run(w,'');if(g.m[0x313]!==1)break;for(let r=2;r<60;r+=2){const s=g.save();g.run(r,'R');if(g.m[0x313]===1){let q=0,l=-1;for(let i=0;i<30;i++){g.run(1,'');if(g.m[0x313]!==1)break;if(g.m[0x318]===l)q++;else q=0;l=g.m[0x318];}n++;if(q>12){const k=`x${g.m[0x315]} s${g.m[0x318]} y${g.m[0x316]}`;mal[k]=(mal[k]||0)+1;}}g.load(s);}}
console.log(rom,'pruebas',n,'colgados',Object.keys(mal).length,Object.keys(mal).join(' | ').slice(0,900));
