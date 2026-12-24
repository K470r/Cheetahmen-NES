// graba.mjs rom estado cuadros salida [abeja cada N]  -> salida.mix.f32 ... y estadisticas
import {mk,h} from '../lib.mjs';import fs from 'fs';import {render,CPU} from './apu.mjs';
const [,,rom,st,n,sal,abeja]=process.argv;const g=mk(rom);if(st!='-')g.load(fs.readFileSync(st,'utf8'));const m=g.m;
const p=g.nes.papu,o=p.writeReg.bind(p);let ev=[];const cpu=g.nes.cpu;let base=0;p.writeReg=(a,v)=>{ev.push([cpu.cycles,a,v]);o(a,v);};globalThis.TRACE=c=>{};
const s0=st!='-'?p.toJSON():null;
g.run(1,'');const c0=cpu.cycles;ev.forEach(e=>e[0]=c0);
// estado inicial: activar canales
ev=[[c0,0x4017,0xc0],[c0,0x4015,0x0f],[c0,0x4001,8],[c0,0x4005,8],[c0,0x4003,8],[c0,0x4007,8],[c0,0x400f,8]];
for(let f=0;f<+n;f++){if(abeja&&f%+abeja==20){const q=0x499;m[q]=10;m[q+1]=m[q+2]=0;m[q+3]=m[0x315]+16;m[q+4]=m[0x316];m[q+5]=m[q+6]=0;m[q+7]=0x29;m[0x6c5]=0;m[0x490]=2;}
 g.run(1,abeja&&f%+abeja>=12&&f%+abeja<18?'A':'');}
const N=cpu.cycles-c0;for(const e of ev)e[0]-=c0;const r=render(ev,a=>m[a],N);
const rms=(x)=>{let s=0;const a=new Float64Array(x.length);let y=0,px=0;for(let i=0;i<x.length;i++){y=.995*(y+x[i]-px);px=x[i];a[i]=y;s+=y*y;}let pk=0;for(const v of a)pk=Math.max(pk,Math.abs(v));return [20*Math.log10(Math.sqrt(s/x.length)+1e-9),20*Math.log10(pk+1e-9)].map(v=>v.toFixed(1)).join('/');};
console.log(sal,(N/CPU).toFixed(1)+'s rms/pico dB: mezcla',rms(r.mix),'pulsos',rms(r.p),'tri',rms(r.t),'ruido',rms(r.n),'dmc',rms(r.d));
fs.writeFileSync('vol/'+sal+'.f32',Buffer.from(r.mix.buffer));fs.writeFileSync('vol/'+sal+'.d.f32',Buffer.from(r.d.buffer));
