// salto infinito: machaca golpe y salto a la vez desde muchos sitios y mide el tiempo sin tocar piso y la altura
import {mk,h} from './lib.mjs';import fs from 'fs';
const [,,rom,L0,N]=process.argv;const L=+L0;const g=mk(rom);const T=rom.replace('.nes','');g.load(fs.readFileSync(`st_${T}_${L}.json`,'utf8'));let m=g.m;let r=7;const rnd=n=>(r=(r*1103515245+12345)&0x7fffffff,(r>>8)%n);
g.run(60,'');let i=0;while((m[0x64]||m[0x313])&&i++<900){m[0x334]=4;g.run(1,m[0x313]?(i>>5&1?'R':'L'):'');}
let base=g.save();let maxA=0,minY=255,saltosAire=0,vueltas=0,muertes=0;const v0=m[0x330];
for(let t=0;t<+N;t++){g.load(base);m=g.m;m[0x330]=5;let aire=0,y0=m[0x316],subidas=0,prev=0;
 const p=2+rnd(6),q=1+rnd(6),des=rnd(5),lado=['','R','L'][rnd(3)];
 for(let f=0;f<400;f++){m[0x334]=4;const a=(f%(p+q))<p,b=((f+des)%(p+q))<p;const y1=m[0x316];g.run(1,(a?'A':'')+(b?'B':'')+(rnd(3)?lado:''));if(m[0x5e]!==2){muertes++;break;}
  const y=m[0x316];if(Math.abs(y-y1)>100)vueltas++;const enaire=(m[0x673]&4)||m[0x64]||y<y0-2;if((m[0x673]&4)&&!prev&&y1<y0-6)subidas++;prev=m[0x673]&4;if(y===y1&&!(m[0x673]&4)&&!m[0x64]&&!(m[0x673]&1))aire=0;else aire++;maxA=Math.max(maxA,aire);minY=Math.min(minY,y);}
 saltosAire=Math.max(saltosAire,subidas);}
console.log(rom,'etapa',L+1,'y inicial',(g.load(base),m[0x316],g.m[0x316]),'y minima',minY,'saltos desde el aire',saltosAire,'cuadros seguidos sin apoyarse',maxA,'vueltas por el borde',vueltas,'muertes',muertes);
