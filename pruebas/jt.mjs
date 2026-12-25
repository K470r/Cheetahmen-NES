// contacto con el jefe: cuanta vida quita y cada cuanto
import {mk,h} from './lib.mjs';import fs from 'fs';import zlib from 'zlib';
const [,,rom,L,f]=process.argv;const g=mk(rom);g.load(zlib.inflateRawSync(fs.readFileSync(f)).toString());const T=rom;
const jefe=()=>{for(let i=1;i<g.m[0x490];i++)if(g.m[0x6c4+i]&128&&(g.m[0x498+8*i]&7)===1)return i;return 0;};
let t=0;g.run(5,'');while(!jefe()&&t++<600)g.run(1,'R');const j0=jefe();if(!j0){console.log(T,L,'sin jefe');process.exit();}
g.m[0x334]=4;g.m[0x330]=5;const ev=[];let v=4,vi=5,hp=g.m[0x6c4+j0]&127;let j=j0;let fin='';
for(let k=0;k<400;k++){j=jefe();if(!j){fin='jefe desaparece';break;}g.m[0x494+8*j]=g.m[0x315];g.m[0x495+8*j]=g.m[0x316];g.run(1,'');if(g.m[0x334]!==v){ev.push(k+':vida '+v+'>'+g.m[0x334]);v=g.m[0x334];}if(g.m[0x330]!==vi){ev.push(k+':VIDAS '+vi+'>'+g.m[0x330]);break;}const q=g.m[0x6c4+j]&127;if(q!==hp){ev.push(k+':jefe '+hp+'>'+q);hp=q;}}
console.log(T,'etapa',+L+1,'jefe id',g.m[0x491+8*j0],ev.join(' '),fin);
