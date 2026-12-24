// muere en muchos puntos de una etapa, y compara la memoria al reaparecer con la de empezar la etapa. rom etapa estado0 archivos...
import {mk,h} from './lib.mjs';import fs from 'fs';import zlib from 'zlib';const [,,rom,L,st0,...F]=process.argv;const g=mk(rom);
const matar=()=>{const m=g.m,H=m[0x26]|m[0x27]<<8;m[0x330]=4;m[0x490]=1;m[0x491]=g.nes.mmap.load(H+0x36);m[0x673]=0x10;m[0x492]=m[0x493]=0;m[0x64]=0;};
const resp=()=>{let n=0,i=0;for(;i<1200;i++){g.run(1,'');if(g.m[0x5e]!==2)n=1;else if(n)break;}if(i>=1200)return null;g.run(3,'');return Array.from(g.m.slice(0,0x800));};
g.load(fs.readFileSync(st0,"utf8"));g.run(80,"");matar();const R0=resp();
let mal={},n=0,solo=0,no=0;
for(const f of F){try{g.load(zlib.inflateRawSync(fs.readFileSync(f)).toString());}catch(e){no++;continue;}const era=`338=${g.m[0x338]} 313=${g.m[0x313]} mapa${h(g.m[1])+h(g.m[0])}`;const s38=g.m[0x338];matar();const R=resp();if(!R){console.log(f,era,'no reaparece');continue;}n++;
 for(let a=0;a<0x800;a++)if(R[a]!==R0[a]&&!(a>=0x100&&a<0x300)&&!(a>=0x34&&a<0x64&&a!==0x4c)){const k=h(a,3);mal[k]=mal[k]||{};const v=h(R0[a])+'>'+h(R[a]);mal[k][v]=(mal[k][v]||0)+1;}
 let k=0;for(;k<240;k++){g.run(1,'');if(g.m[0x5e]!==2||g.m[0x673]&0x10)break;}if(k<240){solo++;if(solo<4)console.log('MUERE SOLO',f,era,k);}
 const x=g.m[0x315],y=g.m[0x316],c=g.m[0x32e]*16+(g.m[0x317]&15);let d=0;for(let i=0;i<40;i++)g.run(1,'R');if(g.m[0x315]===x&&g.m[0x32e]*16+(g.m[0x317]&15)===c&&g.m[0x5e]===2)console.log('NO CAMINA',f,era);}
console.log(rom,'etapa',+L+1,'reapariciones',n,'sin cargar',no,'mueren solas',solo);

