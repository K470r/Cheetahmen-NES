import {mk,h} from './lib.mjs';import fs from 'fs';
const [,,rom,st='../st_v8_1.json']=process.argv;const g=mk(rom);const s0=fs.readFileSync(st,'utf8');let n=0,mal=[];
g.load(s0);const base=[];for(let i=0;i<34;i++){g.run(1,'R');if(i>=22)base.push([i,g.save()]);}
for(const [i,s] of base)for(const a of ['L','','R'])for(let j=0;j<=90;j+=3)for(const b of ['R','L']){g.load(s);g.run(j,a);let q=0,last='';let f=0;for(;f<330;f++){g.run(1,b);const m=g.m;if(m[0x313]===0)break;const p=m[0x316]+','+m[0x318]+','+m[0x315];if(p===last)q++;else q=0;last=p;if(q>40)break;}
 n++;if(g.m[0x313]!==0){const m=g.m;mal.push([i,a,j,b,m[0x315],m[0x316],m[0x318],m[0x64]].join(' '));}}
console.log(rom,n,'atascos',mal.length);console.log(mal.slice(0,12).join('\n'));
const S={};for(const x of mal){const p=x.split(' ').slice(-4).join(' ');S[p]=(S[p]||0)+1;}console.log(S);
