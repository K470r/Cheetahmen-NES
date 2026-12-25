import {mk,h} from '../lib.mjs';import fs from 'fs';
const V=(g,n)=>{const p=g.nes.ppu,v=p.vramMem;const base=p.f_bgPatternTable?0x1000:0;fs.writeFileSync(`d/${n}.json`,JSON.stringify({nt:Array.from(v.slice(0x2000,0x2400)),pal:Array.from(v.slice(0x3f00,0x3f20)),chr:Array.from(v.slice(0,0x2000)),base,sp:p.f_spPatternTable?0x1000:0,oam:Array.from(p.spriteMem)}));g.shot(`d/${n}.ppm`);console.log(n,base,Array.from(v.slice(0x3f00,0x3f20)).map(x=>h(x)).join(' '));};
fs.mkdirSync('d',{recursive:true});
let g=mk('../v9.nes');const T=[290,690,1090,1550,2030,2390];let f=0; T.forEach((t,i)=>{g.run(t-f,'');f=t;V(g,'i'+(i+1));});
let t=0;while(t++<6000&&g.m[0x5e]!==6&&g.m[0x5e]!==7)g.run(1);g.run(60);V(g,'menu');g.tap('T',200);V(g,'p1');
for(const [L,k,a] of [[1,2,0xab96],[3,4,0xac84]]){g=mk('../v9.nes');g.load(fs.readFileSync(`../st_v9_${L}.json`,'utf8'));g.run(20,'');g.nes.cpu.write(0x2000,0);g.nes.cpu.REG_PC=a;g.nes.cpu.F_INTERRUPT=1;g.run(400,'');V(g,'p'+(L+3>>1));}
for(let L=0;L<6;L++){g=mk('../v9.nes');g.load(fs.readFileSync(`../st_v9_${L}.json`,'utf8'));g.run(12,'');V(g,'e'+(L+1));}
