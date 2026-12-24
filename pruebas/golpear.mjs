// pone cada tipo de enemigo delante del jugador, golpea, y mide silencio ($4015=0) y pausa de la musica
import {mk,h} from './lib.mjs';import fs from 'fs';
const [,,rom,tag,L0]=process.argv;const L=+L0;const pat=JSON.parse(fs.readFileSync('pats.json'))[[16,18,20,22,24,26][L]];
const ENE=[[5,6,7,8,9,10],[4,5,6,7,8,9,10,11,12,13,15],[5,6,7,8,9,10,11,12,13,14],[3,4,5,6,7,8,9,10,11,12,14,15],[3,4,5,7,8,9,10,11,12],[2,3,4,5,6,7,8,9,10,11]][L];
const st=fs.readFileSync(`st_${tag}_${L}.json`,'utf8');const EV=[0x6e9,0x6ea,0x6ea,0x6eb,0x6eb,0x6ea][L];const out=[];
for(const modo of ['golpe','contacto'])for(const id of ENE){const g=mk(rom);g.load(st);g.run(40,'');const m=g.m;let last=g.nes.cpu.cycles,max=0,sil=0,off=-1,ev=0;
 globalThis.TRACE=c=>{if(c.REG_PC===pat.tick[0]){max=Math.max(max,(c.cycles-last)/29780.5);last=c.cycles;}else if(c.REG_PC===pat.evt[0]+2)ev=ev||c.mem[EV];};
 const rw=g.nes.mmap.regWrite.bind(g.nes.mmap);g.nes.mmap.regWrite=(a,v)=>{if(a===0x4015){const c=g.nes.cpu.cycles;if(!(v&15)){if(off<0)off=c;}else if(off>=0){sil=Math.max(sil,(c-off)/29780.5);off=-1;}}rw(a,v);};
 if(modo=='golpe')g.set('A');
 for(let f=0;f<70;f++){if(f==4||(f<40&&m[0x490]==1&&f>4)&&!ev){const j=m[0x490];const q=0x491+8*j;m[q]=id;m[q+1]=m[q+2]=0;m[q+3]=m[0x315]+(modo=='golpe'?16:2);m[q+4]=m[0x316]+(L==0?0:4);m[q+5]=m[q+6]=0;m[q+7]=0x29;m[0x6c4+j]=0;m[0x490]=j+1;}
  if(modo=='golpe'&&f%14==10)g.set('');if(modo=='golpe'&&f%14==0)g.set('A');g.run(1);}
 globalThis.TRACE=null;out.push(`${modo[0]}${id}:${ev||'-'} pausa ${max.toFixed(0)} silencio ${sil.toFixed(0)}`);}
console.log(tag,'etapa',L+1,out.join(' | '));
