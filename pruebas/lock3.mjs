// bloqueo de camara: se empuja hacia el avance, no hay pared delante y nada se mueve en 24 cuadros
import {mk,h} from './lib.mjs';import fs from 'fs';import zlib from 'zlib';
const [,,rom,L0,N]=process.argv;const L=+L0;const g=mk(rom);const F=fs.readdirSync('v9/m').filter(f=>f.startsWith(L+'_'));let r=9;const rnd=n=>(r=(r*1103515245+12345)&0x7fffffff,(r>>8)%n);
const M=a=>g.nes.cpu.mem[a]??0;const rd=a=>a<0x2000?g.m[a]:g.nes.mmap.load(a);const w=a=>rd(a)|rd(a+1)<<8;
const tile=(tx,ty)=>{const z=w(0),W=rd(z),sc=rd(w(z+6)+(ty>>4)*W+(tx>>4)),q=w(z+0x1c+2*sc);return rd(w(z+0xa)+rd(q+16*(ty&15)+(tx&15)))&0xf3;};
let casos=0,lock={},vistas=0,maps=new Set();
for(let i=0;i<+N;i++){const f=F[rnd(F.length)];g.load(zlib.inflateRawSync(fs.readFileSync('v9/m/'+f)).toString());let quieto=0,pre='';
 for(let k=0;k<700&&g.m[0x5e]===2&&g.m[0x312]===2;){const v=g.m[0x313];const key=v?['U','U','UR','RB','LB','R','L','D'][rnd(8)]:['R','R','RB','RB','R','L','LB','RA'][rnd(8)];const c=8+rnd(30);
  for(let j=0;j<c;j++){g.m[0x334]=4;g.run(1,key);k++;if(g.m[0x5e]!==2||g.m[0x312]!==2)break;const m=g.m;vistas++;
   const av=(key.includes('R')&&!v)||(key[0]=='U'&&v);const s=[m[0x315],m[0x316],m[0x317],m[0x318],m[0x32e],m[0x32f]].join();
   if(av&&s===pre&&!(m[0x673]&0x11)&&!m[0x64])quieto++;else quieto=0;pre=s;
   if(quieto===24){const z=w(0);const hx=rd(w(0xc004)+m[0x491]),hy=rd(w(0xc006)+m[0x491]);let pared=false;casos++;
     if(!v){const tx=((m[0x315]+(m[0x317]&15)+hx+4)>>4)+m[0x32e];for(let y=m[0x316]-hy;y<=m[0x316]+hy;y+=4)if(tile(tx,y>>4)===1)pared=true;}
     else{const tx=(m[0x315]>>4)+m[0x32e];const off=(-(m[0x318]&15))&15;let esc=false;for(let y=m[0x316]-hy-4;y<=m[0x316]+hy;y+=4)if(tile(tx,m[0x32f]+((y+(16-off)%16)>>4))===0x12)esc=true;pared=!esc||m[0x316]<=12;}
     if(!pared){fs.writeFileSync('lk.json',g.save());g.shot('o/lk.ppm');const id=[v?'V':'H',h(m[1])+h(m[0]),'s'+m[0x32e]+'/'+m[0x32f],'x'+m[0x315],'y'+m[0x316],'spr'+m[0x491],'n'+m[0x490],f].join(' ');lock[id.split(' ').slice(0,3).join(' ')]=id;}}}}}
console.log(rom,'etapa',L+1,'cuadros',vistas,'paradas con pared',casos,'bloqueos',Object.keys(lock).length);for(const k of Object.values(lock).slice(0,10))console.log('   ',k);
