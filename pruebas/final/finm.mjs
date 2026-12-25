// notas del final (canales) y lo que dura cada interrupcion
import {mk,h} from '../lib.mjs';import fs from 'fs';const [,,rom,st]=process.argv;const g=mk(rom);g.load(fs.readFileSync(st,'utf8'));g.run(5);
g.nes.cpu.write(0x2000,0);g.nes.cpu.REG_PC=0xabda;
const R=new Uint8Array(24),ev=[];let f=0;const o=g.nes.papu.writeReg.bind(g.nes.papu);g.nes.papu.writeReg=(a,v)=>{const r=a-0x4000;if(r>=0&&r<24)R[r]=v;return o(a,v);};
const nm=['C','C#','D','D#','E','F','F#','G','G#','A','A#','B'];const nota=(p,t)=>{const m=Math.round(69+12*Math.log2(1789773/((t?32:16)*(p+1))/440));return nm[m%12]+(Math.floor(m/12)-1);};
let last=['','','',''],C=[[],[],[],[]],t8=null;
for(f=0;f<8200;f++){g.run(1,'');if(g.m[0x10]===7&&t8===null&&g.m[0x1a]&&g.m[0x1b]){t8=f;console.log('triunfal desde',f);}
 for(let c=0;c<4;c++){const vol=(R[21]>>c&1)?(c===2?(R[8]&127):R[c*4]&15):0,p=R[c*4+2]|(R[c*4+3]&7)<<8;const s=vol&&(c===3||p>8)?(c===3?'n'+h(R[14]&15,1):nota(p,c===2)):'-';if(s!==last[c]){C[c].push([f,s]);last[c]=s;}}}
for(let c=0;c<4;c++){const a=C[c].filter(x=>x[1]!=='-');console.log('canal',c,'antes',a.filter(x=>x[0]<t8).length,'|',a.filter(x=>x[0]>=t8).slice(0,40).map(x=>(x[0]-t8)+':'+x[1]).join(' '));
 const H={};for(const x of a)if(x[0]>=t8){const k=x[1].replace(/\d/,'');H[k]=(H[k]||0)+1;}console.log('   ',JSON.stringify(H));}
