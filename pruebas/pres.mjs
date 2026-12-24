import {mk} from './lib.mjs';import fs from 'fs';import {TR} from './e6.mjs';
for(const [L,k] of [[1,2],[3,4]]){const g=mk('out/Cheetahmen-3-completo.nes');g.load(fs.readFileSync(`st_go_${L}.json`,'utf8'));g.run(20,'');g.nes.cpu.write(0x2000,0);g.nes.cpu.REG_PC=TR[k][1];g.nes.cpu.F_INTERRUPT=1;for(let i=0;i<4;i++){g.run(100,'');g.shot(`o/pr_${L}${i}.ppm`);}
 const m=g.m;fs.writeFileSync(`nt_${L}.bin`,Uint8Array.from(g.nes.ppu.vramMem.slice(0x2000,0x2400)));}
