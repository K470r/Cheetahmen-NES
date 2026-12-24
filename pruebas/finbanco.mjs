import {goLevel} from './e6.mjs';import {mk,h} from './lib.mjs';import fs from 'fs';
const g=mk(process.argv[2]);g.load(fs.readFileSync(`st_${process.argv[3]}_5.json`,'utf8'));g.run(20,'');
globalThis.LATCH=(a,v)=>{if(process.argv[3]=='orig')console.log(g.fr,h(a,4),v)};
g.nes.cpu.write(0x2000,0);g.nes.cpu.REG_PC=0xabda;g.nes.cpu.F_INTERRUPT=1;let i=0;
for(let k=0;k<18;k++){g.run(60,'');g.shot(`o/fi_${process.argv[3]}_${String(k).padStart(2,'0')}.ppm`);console.log(g.fr,'5e',g.m[0x5e],'5f',g.m[0x5f],'338',g.m[0x338]);if(k==12)g.tap('T',10);}
