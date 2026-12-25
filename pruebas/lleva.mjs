// vidas, vida y puntaje al pasar de etapa
import {mk,h} from './lib.mjs';import {TR} from './e6.mjs';import fs from 'fs';
const [,,rom]=process.argv;const T=rom.replace('.nes','');
for(let L=0;L<5;L++)for(const dos of [0,1]){const g=mk(rom);g.load(fs.readFileSync(`st_${T}_${L}.json`,'utf8'));g.run(100,'');const m=()=>g.m;m()[0x330]=7;m()[0x331]=3;m()[0x334]=2;[0x31b,0x31c,0x31d,0x31e,0x31f,0x320].forEach((a,i)=>m()[a]=[0,1,2,3,0,0][i]);if(dos){m()[0x32d]=2;}
 const lee=()=>['vidas',m()[0x330],m()[0x331],'corazones',m()[0x334],'puntos',[0x31b,0x31c,0x31d,0x31e,0x31f,0x320].map(a=>m()[a]).join(''),'jug',m()[0x32c],m()[0x32d],'nivel',m()[0x338],m()[0x339]].join(' ');
 const a=lee();g.nes.cpu.REG_PC=TR[L+1][1];g.nes.cpu.F_INTERRUPT=1;let t=0;while(t++<2500&&(g.m[0x5e]!==2||t<40)){g.run(1);if(t%200==0&&g.m[0x5e]!==2)g.tap('T',4);}g.run(20);console.log(T,L+1,'->',L+2,dos?'2 jug':'1 jug',a,'=>',lee());}
