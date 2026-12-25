// muestra el final: entra por el mismo salto que usa la etapa 6 al vencer al ultimo jefe
import {mk,h} from '../lib.mjs';import fs from 'fs';const [,,rom,st]=process.argv;const g=mk(rom);g.load(fs.readFileSync(st,'utf8'));g.run(5);

g.nes.cpu.write(0x2000,0);g.nes.cpu.REG_PC=0xabda;let e=-1,f=0;const t0=g.fr;
for(;f<6000;f++){g.run(1,'');if(g.m[0x10]!==e&&g.m[0x15]&&g.m[0x14]===4){e=g.m[0x10];g.run(12,'');f+=12;g.shot('o/fin'+(e+1)+'.ppm');console.log('escena',e+1,'cuadro',f);if(e===7)break;}}
for(let i=0;i<600;i++)g.run(1,'');console.log('sigue en',g.m[0x10],'nivel',g.m[0x14]);g.run(3,'T');g.run(60,'');let ult='';for(let i=0;i<400;i++)g.run(1,'');g.shot('o/finz.ppm');console.log('despues de Start, estado',g.m[0x5e]);
