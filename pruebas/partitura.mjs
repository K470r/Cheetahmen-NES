// compara la partitura (notas por canal) de dos ROM desde el mismo estado
import {mk,h} from '../lib.mjs';import fs from 'fs';
const [,,A,B,sa,sb,n,desf]=process.argv;
const notas=(rom,st)=>{const g=mk(rom);if(st!='-')g.load(fs.readFileSync(st,'utf8'));let pc=0;globalThis.TRACE=c=>{pc=c.REG_PC};const p=g.nes.papu,o=p.writeReg.bind(p);const m=g.m;const L=[[],[],[],[]];
 // variables del motor: aviso de nota, no los registros
 const V=st=='-'?{v:0x428,lo:0x438,hi:0x440,a:0x468,s:0x427}:{v:0x3da,lo:0x3ea,hi:0x3f2,a:0x41a,s:0x3d9};
 for(let i=0;i<+n;i++){g.run(1,'');for(let c=0;c<4;c++)L[c].push([m[V.lo+c],m[V.hi+c],m[V.a]>>c&1,m[V.s]>>c&1].join());}return L;};
const x=notas(A,sa),y=notas(B,sb);for(let c=0;c<4;c++){let d=0;for(let i=0;i<x[c].length;i++)if(x[c][i]!=y[c][i])d++;console.log('canal',c,'cuadros distintos',d,'de',x[c].length,'cambios',x[c].filter((v,i)=>i&&v!=x[c][i-1]).length);}
