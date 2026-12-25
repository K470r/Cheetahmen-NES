import {mk,h} from './lib.mjs';import {TR,goLevel} from './e6.mjs';
const [,,rom,tag]=process.argv;
for(const via of ['normal','atajo']){const g=goLevel(rom,2);g.run(20);const m=g.m;m[0x338]=via=='normal'?2:1;g.nes.cpu.REG_PC=TR[3][1];g.nes.cpu.F_INTERRUPT=1;let t=0;const pal=()=>[...g.nes.ppu.vramMem.slice(0x3f00,0x3f10)].map(x=>h(x)).join(' ');
let last='',c=0;while(t<900){g.run(1);t++;const p=pal();if(m[0x5e]===2&&p!==last&&c<40){console.log(tag,via,t,'338',m[0x338],'5e',m[0x5e],'pal',p);last=p;c++;}if([40,60,75,90,110,140,200,400].includes(t))g.shot(`o/n4_${tag}_${via}_${String(t).padStart(3,'0')}.ppm`);if(t==200)g.set('R');}}
