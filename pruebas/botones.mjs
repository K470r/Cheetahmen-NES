import {mk,h} from './lib.mjs';import fs from 'fs';
for(let L=0;L<6;L++)for(const j of ['1','2']){const o=[];for(const k of 'AB'){const g=mk(process.argv[2]);g.load(fs.readFileSync(`st_v4_${L}.json`,'utf8'));let m=g.m;for(let i=0;i<90;i++){m[0x334]=4;m[0x490]=1;g.run(1,'');}
 if(j=='2')continue;let y0=m[0x316],my=y0,at=0,sa=0,t=0;const real=k;for(let i=0;i<50;i++){m[0x490]=Math.max(1,m[0x490]);g.run(1,i<8?k:'');my=Math.min(my,m[0x316]);at|=m[0x673]&1;sa|=m[0x673]&4;t=Math.max(t,m[0x490]);}o.push(`${process.env.CAMBIA?(k=='A'?'B':'A'):k} real: ataca ${at} salta ${sa?1:0} sube ${y0-my} objetos ${t}`);}
 if(j=='1')console.log('etapa',L+1,o.join(' | '));}
