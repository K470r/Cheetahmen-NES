import {mk} from './lib.mjs';import fs from 'fs';
// pausa, seguir, y pausa+select en cada etapa
for(let L=0;L<6;L++){const g=mk(process.argv[2]);g.load(fs.readFileSync(`st_${process.argv[3]}_${L}.json`,'utf8'));const m=g.m;g.run(20,'');g.tap('T',20);const a=m[0x5e];g.tap('T',20);const b=m[0x5e];g.tap('T',20);g.tap('S',200);const c=m[0x5e];g.run(300,'');console.log(process.argv[3],L+1,'pausa',a,'sigue',b,'select',c,m[0x5e]);}
