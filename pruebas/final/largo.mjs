// THE END durante diez minutos: sigue la musica y no se cuelga
import {mk} from '../lib.mjs';import fs from 'fs';const g=mk('v13.nes');g.load(fs.readFileSync('st_v12_5.json','utf8'));g.run(5);g.nes.cpu.write(0x2000,0);g.nes.cpu.REG_PC=0xabda;let w=0;const o=g.nes.papu.writeReg.bind(g.nes.papu);g.nes.papu.writeReg=(a,v)=>{if(a===0x4006)w++;return o(a,v);};
let v=[];for(let i=0;i<40;i++){w=0;g.run(1000,'');v.push(w);}console.log(g.m[0x10],g.m[0x14],v.join(' '));g.run(5,'T');g.run(200,'');console.log('estado',g.m[0x5e]);
