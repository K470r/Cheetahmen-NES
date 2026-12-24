import {mk} from './lib.mjs';import fs from 'fs';
const [,,rom,tag,modo]=process.argv;let buf=[];const g=mk(rom,{sound:true,onAudio:(l,r)=>buf.push((l+(r??l))/2)});g.load(fs.readFileSync(`st_${tag}_0.json`,'utf8'));
const m=g.m;g.run(60,'');buf=[];const pat=JSON.parse(fs.readFileSync('pats.json'))[16];let nmi=[],ticks=[],log=0,mus=[];
globalThis.TRACE=c=>{if(c.REG_PC===0x8006)nmi.push(c.cycles);if(c.REG_PC===pat.tick[0])ticks.push(c.cycles);if(c.REG_PC===0x9201)log++;};
const c0=g.nes.cpu.cycles;let marca=0;const frames=[];
for(let f=0;f<180;f++){if(f==60&&modo!='sin'){const q=0x499;m[q]=10;m[q+1]=m[q+2]=0;m[q+3]=m[0x315]+16;m[q+4]=m[0x316];m[q+5]=m[q+6]=0;m[q+7]=0x29;m[0x6c5]=0;m[0x490]=2;}
 const l0=log,t0=ticks.length;g.run(1,f>=52&&f<58&&modo!='sin'?'A':'');frames.push([log-l0,ticks.length-t0]);if([59,62,66,74].includes(f))g.shot(`o/ab_${tag}_${f}.ppm`);}
console.log(tag,modo,'cuadros 60-110 pasos de juego',frames.slice(60,110).reduce((a,x)=>a+x[0],0),'pasos de musica',frames.slice(60,110).reduce((a,x)=>a+x[1],0),'muestras',buf.length);
fs.writeFileSync(`ab_${tag}_${modo}.f32`,Buffer.from(Float32Array.from(buf).buffer));
