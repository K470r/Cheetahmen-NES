import {mk,h} from './lib.mjs';import fs from 'fs';
const [,,rom,L,N]=process.argv;const g=mk(rom);g.load(fs.readFileSync(`st_v12_${L}.json`,'utf8'));g.run(1);
const R=new Uint8Array(24);const ev=[];let f=0;const o=g.nes.papu.writeReg.bind(g.nes.papu);g.nes.papu.writeReg=(a,v)=>{const r=a-0x4000;if(r>=0&&r<16){R[r]=v;if(r===3||r===7||r===11||r===15)ev.push([f,r>>2]);}return o(a,v);};
const nm=['C','C#','D','D#','E','F','F#','G','G#','A','A#','B'];const nota=(p,tri)=>{if(p<8)return '-';const fr=1789773/((tri?32:16)*(p+1));const m=Math.round(69+12*Math.log2(fr/440));return nm[m%12]+(Math.floor(m/12)-1);};
const C=[[],[],[],[]];let last=['','','',''];
for(f=0;f<+N;f++){g.m[0x334]=4;g.m[0x490]=1;const n0=ev.length;g.run(1,'');for(let c=0;c<4;c++){const hit=ev.slice(n0).some(e=>e[1]===c);const vol=c===2?(R[8]&127):R[c*4]&15;const p=R[c*4+2]|(R[c*4+3]&7)<<8;const s=(vol&&(c==3||p>8))?(c===3?'n'+h(R[14]&15,1)+'v'+vol:nota(p,c===2)):'-';if(s!==last[c]&&!(c===3&&s!=='-'&&last[c]!=='-')){C[c].push([f,s,vol,R[c*4]>>6]);last[c]=s;}}}
fs.writeFileSync('cancion.json',JSON.stringify(C));for(let c=0;c<4;c++)console.log('canal',c,C[c].length,C[c].slice(0,130).map(x=>x[0]+':'+x[1]).join(' '));
