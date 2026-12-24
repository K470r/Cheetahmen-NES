import fs from 'fs'; import {NES} from './js/package/src/index.js';
// CAMBIA=1: la ROM golpea con B y salta con A; las pruebas siguen diciendo A=golpe, B=salto
export const B={A:process.env.CAMBIA?1:0,B:process.env.CAMBIA?0:1,S:2,T:3,U:4,D:5,L:6,R:7};
export function mk(rom,o={}){let fb;const nes=new NES({onFrame:f=>fb=f,emulateSound:!!o.sound,onAudioSample:o.onAudio||(()=>{}),sampleRate:44100});
 nes.loadROM(fs.readFileSync(rom).toString('latin1'));
 const g={nes,m:nes.cpu.mem,fr:0,cur:'',pc:0,
  set(k){for(const b in B){const on=k.includes(b);if(on!==g.cur.includes(b))on?nes.buttonDown(1,B[b]):nes.buttonUp(1,B[b]);}g.cur=k;},
  run(n,k,cb){if(k!==undefined)g.set(k);while(n-->0){nes.frame();g.fr++;cb&&cb(g);}},
  tap(k,after=0){g.run(6,k);g.run(after,'');},
  shot(f){const p=Buffer.alloc(256*240*3);for(let i=0;i<61440;i++){p[i*3]=fb[i]&255;p[i*3+1]=fb[i]>>8&255;p[i*3+2]=fb[i]>>16&255;}fs.writeFileSync(f,Buffer.concat([Buffer.from('P6 256 240 255\n'),p]));},
  save(){return JSON.stringify(nes.toJSON())},load(s){nes.fromJSON(JSON.parse(s));g.m=nes.cpu.mem;for(const b in B)nes.buttonUp(1,B[b]);const c=g.cur;g.cur='';g.set(c);}};
 return g;}
export const h=(x,n=2)=>x.toString(16).padStart(n,'0');
