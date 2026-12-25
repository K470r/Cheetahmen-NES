// jefe con 1 de vida: tocarlo sin golpear. rom etapa estado
import {mk,h} from '../lib.mjs';import fs from 'fs';import zlib from 'zlib';const [,,rom,f]=process.argv;const g=mk(rom);g.load(zlib.inflateRawSync(fs.readFileSync(f)).toString());
let salto=null;globalThis.TRACE=x=>{if(x.REG_PC===0xffe1||x.REG_PC===0xffe0)salto=x.REG_ACC>>1;};const m0=g.m;let hecho=0,k0=-1;
for(let i=0;i<3000&&salto===null;i++){const m=g.m;m[0x334]=4;let j=-1;for(let k=1;k<m[0x490];k++)if(m[0x6c4+k]&128)j=k;if(j<0){if(hecho){console.log(rom,'jefe desaparecio en',i,'y la etapa no termina');for(let q=0;q<1500&&salto===null;q++){g.m[0x334]=4;g.run(1,q%60<30?'R':'LB');}break;}g.run(1,'');continue;}
 if(!hecho){m[0x6c4+j]=0x81;hecho=1;}const q=0x491+8*j;if(i%25==0){m[0x7c1]=0;m[0x315]=m[0x494]=m[q+3];m[0x316]=m[0x495]=m[q+4];}if(i%100==0||m[0x6c4+j]!==k0){k0=m[0x6c4+j];console.log(i,'hp',h(k0),'jugador',m[0x315],m[0x316],'jefe',m[q+3],m[q+4]);}g.run(1,'');}
console.log(rom,salto===null?'BLOQUEADO':'salta a banco '+salto);
