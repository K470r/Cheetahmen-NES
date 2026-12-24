// vida en pantalla: rom, etapa. Cuenta las marcas dibujadas contra la vida y saca una captura
import {mk,h} from './lib.mjs';import fs from 'fs';
const [,,rom,L0,st]=process.argv;const L=+L0;const g=mk(rom);g.load(fs.readFileSync(st||`st_v5_${L}.json`,'utf8'));let m=g.m;m[0x332]=m[0x333]=m[0x335]=m[0x336]=24;
g.nes.mmap.load8kVromBank((L+1)*2,0);
const n=()=>{const s=g.nes.ppu.spriteMem;let o=0;for(let i=0;i<64;i++)if(s[4*i+1]==0xfe&&s[4*i]<0xef)o++;return o;};
g.run(40,'');g.shot(`o/v${L}.ppm`);const ini=[m[0x334],n()];
let tot=0,mal=0,mor=0,quieto=0,uv=-1,mxs=0,raf=0,mraf=0,golpe=0;const sig=[];
for(let i=0;i<20000;i++){const k=['R','R','RB','A','L','RA','R'][(i>>5)*5%7];g.run(1,k);m=g.m;m[0x330]=4;if(m[0x5e]!==2||m[0x673]&16){quieto=0;continue;}
 if(m[0x334]!==uv){if(uv>m[0x334])golpe++;uv=m[0x334];quieto=0;if(golpe==2&&sig.length<1){g.run(6,'');g.shot(`o/w${L}.ppm`);sig.push([m[0x334],n()]);}}
 if(++quieto<8)continue;tot++;const c=n();mxs=Math.max(mxs,c);if(c!==m[0x334]){mal++;raf++;mraf=Math.max(mraf,raf);}else raf=0;}
console.log('etapa',L+1,'al empezar vida/marcas',ini.join('/'),'tras 2 golpes',JSON.stringify(sig),'cuadros jugando',tot,'con menos marcas',mal,(100*mal/tot).toFixed(2)+'%','racha max',mraf,'max marcas',mxs);
