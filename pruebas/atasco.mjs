// busca posiciones de las que no se puede salir: rom estado seg [enemigos]
import {mk,h} from './lib.mjs';import fs from 'fs';import zlib from 'zlib';
const [,,rom,st,seg,ene]=process.argv;const g=mk(rom);g.load(fs.readFileSync(st,'utf8'));let m=g.m;const _l=g.load;g.load=s=>{_l(s);m=g.m;};
const viv=()=>{m[0x334]=4;m[0x330]=5;if(!ene){m[0x490]=1;m[0x62]=0;}};const sv=()=>zlib.deflateRawSync(g.save(),{level:1}),ld=b=>g.load(zlib.inflateRawSync(b).toString());
const M=()=>h(m[1])+h(m[0]);const M0=M();const pos=()=>M()+' x'+m[0x315]+' y'+m[0x316]+' c'+m[0x32e]+' s'+m[0x317]+'/'+m[0x318];
const V=new Map(),Q=[sv()],B={},N={};const key=()=>(m[0x32e]>>1)+','+(m[0x315]>>4)+','+(m[0x316]>>3)+','+(m[0x318]>>2)+','+(m[0x64]>>5)+','+(m[0x673]&5);const t0=Date.now();let n=0;
while(Date.now()-t0<seg*1000&&Q.length){const s=Q.splice(Math.random()*Q.length|0,1)[0];for(const k of ['L','R','U','D','B','A','LB','RB','LA','RA','RU','LU','RD','LD']){ld(s);let ok=1;for(let j=0;j<6;j++){viv();g.run(1,k);if(m[0x5e]!==2||M()!==M0){ok=0;break;}}
 if(!ok)continue;const q=key();if(V.has(q))continue;const z=sv();V.set(q,1);Q.push(z);
 // probar: soltar 40 cuadros y luego cada direccion 24 cuadros
 let mueve=0;for(const d of ['L','R','U','D']){ld(z);for(let j=0;j<40;j++){viv();g.run(1,'');}if(m[0x5e]!==2||M()!==M0){mueve=9;break;}const a=pos();for(let j=0;j<24;j++){viv();g.run(1,d);}if(pos()!==a)mueve++;}
 N[mueve]=(N[mueve]||0)+1;if(!mueve){ld(z);for(let j=0;j<40;j++){viv();g.run(1,'');}const p=pos()+` 64=${m[0x64]} 673=${m[0x673].toString(16)} 338=${m[0x338]} 340=${m[0x340]} 493=${m[0x493]} ds${m[0x373]}`;if(!B[p]){B[p]=1;if(n<12)fs.writeFileSync(`o/at${n}.json`,(ld(z),g.save()));n++;console.log('ATASCO',k,p);if(n>25)process.exit();}}}}
console.log(rom,st,'nodos',V.size,'quedan',Q.length,'direcciones que mueven',JSON.stringify(N));
