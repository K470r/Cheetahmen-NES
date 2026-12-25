// la ROM de un programa BPS comun (voces en ceros) contra la completa, con los mismos botones: rom muda, partida
import {mk,h} from './lib.mjs';import fs from 'fs';const [,,A,B,tag,N=9000]=process.argv;
for(let L=0;L<6;L++){const G=[A,B].map(r=>{const g=mk(r);const z=JSON.parse(fs.readFileSync(`st_${tag}_${L}.json`,'utf8'));g.load(JSON.stringify(z));return g;});let r=11+L;const rnd=n=>(r=(r*1103515245+12345)&0x7fffffff,(r>>8)%n);
 const reg=[[],[]],dac=[new Set(),new Set()];let voz=0;G.forEach((g,i)=>{const p=g.nes.papu,o=p.writeReg.bind(p);p.writeReg=(a,v)=>{if(a<0x4010)reg[i].push(a<<8|v);if(a===0x4015&&v&16&&!i)voz++;return o(a,v);};});
 let q='',dif=0,apu=0,sil=0,prev=0;for(let f=0;f<+N;f++){if(f%14===0)q=['A','R','RA','L','LA','B','RB','U','D','','UR','DL'][rnd(12)];for(const g of G){if(rnd.x)0;g.m[0x334]=4;g.run(1,q);}
  if(!Buffer.from(G[0].m.slice(0,0x800)).equals(Buffer.from(G[1].m.slice(0,0x800))))dif++;G.forEach((g,i)=>dac[i].add(g.nes.papu.dmc.outputLevel));}
 apu=reg[0].length===reg[1].length&&reg[0].every((v,i)=>v===reg[1][i]);console.log('etapa',L+1,'golpes con voz',voz,'cuadros con memoria distinta',dif,'musica igual',apu,'niveles del canal de voz: muda',[...dac[0]].join(),'completa',dac[1].size);}
