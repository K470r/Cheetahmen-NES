import {mk,h} from './lib.mjs';import fs from 'fs';
const [,,rom,tag]=process.argv;
for(const L of [0,3,5]){const st=fs.readFileSync(`st_${tag}_${L}.json`,'utf8');let o=[];
 for(const k of ['R','L','U','D','RU','RD','LU','LD','LR','UD','RUA','RLUD']){const g=mk(rom);g.load(st);const a=[g.m[0x315],g.m[0x316],g.m[0x32e]*16+g.m[0x317]%16];let an=0,pf=g.m[0x492];g.run(20,k,g=>{if(g.m[0x492]!==pf){an++;pf=g.m[0x492]}});o.push(k+':'+(g.m[0x315]-a[0])+','+(g.m[0x316]-a[1])+' s'+(g.m[0x32e]*16+g.m[0x317]%16-a[2])+' an'+an);}
 console.log(tag,'etapa',L+1,o.join(' | '));}
