// notas colgadas: canales sonando sin que nadie escriba en el APU, durante muerte, cambio de etapa y cuarto secreto
import {mk,h} from './lib.mjs';import {TR} from './e6.mjs';import fs from 'fs';
const [,,rom]=process.argv;const T=rom.replace('.nes','');
const prueba=(L,que)=>{const g=mk(rom);g.load(fs.readFileSync(`st_${T}_${L}.json`,'utf8'));const R=new Uint8Array(24);let w=0;const o=g.nes.papu.writeReg.bind(g.nes.papu);g.nes.papu.writeReg=(a,v)=>{if(a>=0x4000&&a<0x4018){R[a-0x4000]=v;if(a!==0x4014&&a!==0x4016&&a!==0x4017)w++;}return o(a,v);};
 let max=0,q=0,donde='',cortes=0,mudo=0,maxm=0,dm='';g.run(200,'');let ev=0;const paso=(e)=>{w=0;g.run(1);const en=R[0x15];const P=g.nes.papu;const suena=[P.square1.lengthCounter>0&&(R[0]&15)&&((R[2]|(R[3]&7)<<8)>8),P.square2.lengthCounter>0&&(R[4]&15)&&((R[6]|(R[7]&7)<<8)>8),P.triangle.lengthCounter>0&&P.triangle.linearCounter>0&&((R[10]|(R[11]&7)<<8)>2),P.noise.lengthCounter>0&&(R[12]&15)];
  const s=suena.some(x=>x);if(s&&!w)q++;else q=0;if(q>max){max=q;donde=e+' modo'+g.m[0x5e]+' canales '+suena.map(x=>x?1:0).join('');}if(!s)mudo++;else mudo=0;if(mudo>maxm){maxm=mudo;dm=e+' modo'+g.m[0x5e];}};
 for(let i=0;i<120;i++)paso('juego');
 if(que==='muerte'){g.m[0x330]=5;g.m[0x334]=1;const q0=0x499;g.m[0x490]=2;g.m[q0]=5;g.m[q0+3]=g.m[0x315];g.m[q0+4]=g.m[0x316];g.m[q0+7]=1;g.m[0x6c5]=0;g.m[0x7c1]=0;for(let i=0;i<700;i++)paso('muerte');}
 else{g.nes.cpu.REG_PC=TR[L+1][1];g.nes.cpu.F_INTERRUPT=1;for(let i=0;i<700;i++){if(i%200==199)g.tap('T',2);paso('cambio');}}
 console.log(T,'etapa',L+1,que,'| nota fija mas larga',max,donde,'| silencio mas largo',maxm,dm,'| modo final',g.m[0x5e]);};
for(let L=0;L<6;L++)prueba(L,'muerte');for(let L=0;L<5;L++)prueba(L,'cambio');
