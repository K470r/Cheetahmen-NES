// cuadros visibles entre la tarjeta y el juego: nivel, modo, brillo ($2001) y paleta
import {mk,h} from './lib.mjs';import {TR} from './e6.mjs';import fs from 'fs';
const [,,rom,tag,k0]=process.argv;const k=+k0;const g=mk(rom);const T=rom.replace('.nes','');g.load(fs.readFileSync(`st_${T}_${k-1}.json`,'utf8'));g.run(3);
g.nes.cpu.REG_PC=TR[k][1];g.nes.cpu.F_INTERRUPT=1;let last='',n=0;const V=()=>[...Array(32)].map((_,i)=>h(g.nes.ppu.vramMem[0x3f00+i])).join(' ');
for(let t=0;t<700&&n<12;t++){g.run(1,(g.m[0x5e]===10&&t%40<3)?'T':'');const f=[g.m[0x5e],h(g.m[0x33c]),V()].join(' | ');const on=g.m[0x33c]&0x18;if(f!==last){console.log(tag,k+1,t,f);last=f;}if(g.m[0x5e]===2&&t>30){n++;}if(g.m[0x5e]<=2&&t>20&&n<8)g.shot(`o/cg_${tag}_${k+1}_${String(t).padStart(3,'0')}.ppm`);}
