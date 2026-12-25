// recibir un golpe en el aire: se compara la trayectoria con y sin golpe, y se busca quedar dentro de roca
import {mk,h} from './lib.mjs';import fs from 'fs';import zlib from 'zlib';
const [,,rom,L0,N]=process.argv;const L=+L0;const g=mk(rom);const F=fs.readdirSync('v9/m').filter(f=>f.startsWith(L+'_'));let r=11;const rnd=n=>(r=(r*1103515245+12345)&0x7fffffff,(r>>8)%n);
let casos=0,dif=0,ej='';const tray=(f,golpe,k0,fr,key)=>{g.load(zlib.inflateRawSync(fs.readFileSync('v9/m/'+f)).toString());g.run(2,'');const o=[];let dano=0;
 for(let t=0;t<fr;t++){g.m[0x334]=4;
  // sin enemigos salvo el que se pone a proposito
  g.m[0x490]=1;if(golpe&&t===k0){const q=0x499;g.m[0x490]=2;for(let j=0;j<8;j++)g.m[q+j]=0;g.m[q]=golpe.id;g.m[q+3]=g.m[0x315];g.m[q+4]=g.m[0x316];g.m[q+7]=1;g.m[0x6c5]=0;g.m[0x7c1]=0;}
  g.run(1,key(t));if(g.m[0x334]<4)dano++;if(g.m[0x5e]!==2)return {o,dano,mal:1};o.push([g.m[0x315],g.m[0x316],g.m[0x317],g.m[0x318],g.m[0x64]].join('/'));}return {o,dano};};
for(let i=0;i<+N;i++){const f=F[rnd(F.length)];const d=['R','L',''][rnd(3)];const key=t=>t<10?d:t<16?'B'+d:d;const k0=12+rnd(20);const id=4+rnd(4);const a=tray(f,null,0,70,key),b=tray(f,{id},k0,70,key);if(a.mal||b.mal||!b.dano)continue;casos++;const p=a.o.findIndex((x,j)=>x!==b.o[j]);if(p>=0){dif++;ej=ej||f+' cuadro '+p+' golpe '+k0+' '+a.o[p]+' vs '+b.o[p];}}
console.log(rom,'etapa',L+1,'golpes en el aire',casos,'trayectoria distinta',dif,ej);
