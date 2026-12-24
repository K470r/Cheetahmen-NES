// foto del tope de arriba en varias x: rom estado prefijo seg [x...]
import {mk,h} from './lib.mjs';import fs from 'fs';import zlib from 'zlib';
const [,,rom,st,pre,seg]=process.argv;const g=mk(rom);g.load(fs.readFileSync(st,"utf8"));let m=g.m;const _l=g.load;g.load=s=>{_l(s);m=g.m;};const M=h(m[1])+h(m[0]);
const viv=()=>{m[0x334]=4;m[0x330]=5;m[0x490]=1;m[0x62]=0;};
const sv=()=>zlib.deflateRawSync(g.save(),{level:1}),ld=b=>g.load(zlib.inflateRawSync(b).toString());
const X=()=>m[0x32e]*16+(m[0x317]&15)+m[0x315],Y=()=>m[0x32f]*16+m[0x316];
for(let i=0;i<30;i++){viv();g.run(1,'');}
const V=new Map(),Q=[sv()],T={};const key=()=>(X()>>2)+','+(Y()>>2);const t0=Date.now();
const mira=()=>{const c=X()>>6;if(!T[c]||Y()<T[c].y)T[c]={y:Y(),x:X(),s:sv()};};mira();
while(Q.length&&Date.now()-t0<seg*1000){const s=Q.pop();for(const k of 'LDRU'){ld(s);const x=X(),y=Y();let j=0;for(;j<16;j++){viv();g.run(1,k);if(h(m[1])+h(m[0])!==M||m[0x5e]!==2)break;}
 if(h(m[1])+h(m[0])!==M||m[0x5e]!==2)continue;if(X()==x&&Y()==y)continue;const q=key();if(!V.has(q)){V.set(q,1);Q.push(sv());mira();}}}
for(const c in T){ld(T[c].s);viv();let F;g.run(2,'');const fb=g.nes.ppu.buffer;const o=Buffer.alloc(256*240*3);for(let i=0;i<256*240;i++){o[i*3]=fb[i]&255;o[i*3+1]=fb[i]>>8&255;o[i*3+2]=fb[i]>>16&255;}fs.writeFileSync(`${pre}${String(c).padStart(2,'0')}.ppm`,Buffer.concat([Buffer.from('P6 256 240 255\n'),o]));console.log(c,'x',X(),'y',Y(),'316',m[0x316],'32f',m[0x32f],'318',m[0x318],'313',m[0x313],'0312',m[0x312]);}
