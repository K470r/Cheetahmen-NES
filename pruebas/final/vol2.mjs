import {mk,h} from '../lib.mjs';import fs from 'fs';import zlib from 'zlib';
const V=(g,n)=>{const p=g.nes.ppu,v=p.vramMem;const base=p.f_bgPatternTable?0x1000:0;fs.writeFileSync(`d/${n}.json`,JSON.stringify({nt:Array.from(v.slice(0x2000,0x2400)),nt2:Array.from(v.slice(0x2400,0x2800)),pal:Array.from(v.slice(0x3f00,0x3f20)),chr:Array.from(v.slice(0,0x2000)),base,sp:p.f_spPatternTable?0x1000:0,oam:Array.from(p.spriteMem),s:[g.m[0x317],g.m[0x33b],g.m[0x7eb]]}));g.shot(`d/${n}.ppm`);};
let g=mk('../v9.nes');for(let i=0;i<8;i++){g.run(i?40:1300,'');V(g,'q'+i);}
g=mk('../v9.nes');g.load(zlib.inflateRawSync(fs.readFileSync('../av_v9s217_5.z')).toString());g.run(20,'');V(g,'fin');console.log(g.m[0x317],g.m[0x33b]);
