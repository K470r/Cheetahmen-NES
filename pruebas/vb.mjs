// momento de cada escritura a la PPU: rom...
import {mk,h} from './lib.mjs';import fs from 'fs';
const [,,...R]=process.argv;const LL=(process.env.E||'0 1 2 3 4 5').split(' ');
for(const L of LL)for(const r of R){const g=mk(r);g.load(fs.readFileSync(`st_v5_${L}.json`,'utf8'));const p=g.nes.ppu;let on=0;const E={},ej={};let ult=0,mx=0,fr=0,nmiL=0;
const w=g.nes.mmap.regWrite.bind(g.nes.mmap);let pc=0;globalThis.TRACE=c=>{pc=c.REG_PC;};
g.nes.mmap.regWrite=(a,v)=>{const sl=p.scanline;const vis=sl>=20&&sl<=260;if(a===0x2001){const n=v&0x18;if(n&&!on&&vis){const k='enciende tarde';E[k]=(E[k]||0)+1;mx=Math.max(mx,sl);}if(!n&&on&&vis)E['apaga visible']=(E['apaga visible']||0)+1;on=n;}
 else if(vis&&on&&(a===0x2006||a===0x2007||a===0x2005||a===0x4014||a===0x2000||a==0x2003||a==0x2004)){const k=h(a,4)+' visible';E[k]=(E[k]||0)+1;(ej[k]??={})[h(pc,4)+(a==0x2000?'='+h(v):'')]=1+((ej[k]??={})[h(pc,4)+(a==0x2000?'='+h(v):'')]||0);}w(a,v);};
let n=0;for(let i=0;i<6000;i++){const m=g.m;m[0x334]=4;if(m[0x330]<2)m[0x330]=4;const k=['R','R','RA','R','B','L','RA','R'][(i>>4)*5%8];g.run(1,k);if(g.m[0x5e]==2)n++;}
console.log('etapa',+L+1,r,'cuadros',n,JSON.stringify(E),'linea max',mx,JSON.stringify(ej));}
