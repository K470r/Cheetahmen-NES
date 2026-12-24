// Explorador: juega una etapa guardando estados por celda nueva, hasta salir por el final.
// Vida infinita, pero caer a un hoyo o quedarse sin tiempo si cuenta como muerte.
import {mk,h} from './lib.mjs';import fs from 'fs';import zlib from 'zlib';
const [,,rom,tag,L0,seg,seed]=process.argv;const L=+L0;const g=mk(rom);g.load(fs.readFileSync(`st_${tag}_${L}.json`,'utf8'));
let r=+seed||3;const rnd=n=>(r=(r*1103515245+12345)&0x7fffffff,(r>>8)%n);
const pat=JSON.parse(fs.readFileSync('pats.json'))[[16,18,20,22,24,26][L]];const EV=[0x6e9,0x6ea,0x6ea,0x6eb,0x6eb,0x6ea][L],ev=pat.evt[0]+2;
let nev=[0,0,0],salto=null,cur=0;
globalThis.TRACE=c=>{const p=c.REG_PC;if(p===ev)nev[c.mem[EV]]++;else if(p===0xffe1)salto=c.REG_ACC>>1;};
const sv=()=>zlib.deflateRawSync(g.save(),{level:1});const ld=b=>g.load(zlib.inflateRawSync(b).toString());
const key=()=>{const m=g.m;return [m[0],m[1],m[0x313],m[0x32e],m[0x32f],m[0x315]>>4,m[0x316]>>4].join();};
const A=[],seen=new Map();const add=(p)=>{const k=key();if(!seen.has(k)){seen.set(k,1);A.push({s:sv(),k,p,n:0,f:g.fr});return true;}return false;};
g.run(10,'');add([]);const t0=Date.now();let fr=0,muertes={},fin=null,mapas=new Set();
const AC=['R','R','R','RB','RB','RB','RA','A','UR','DR','D','U','L','LB','B','UL','DL','LA'];
while(Date.now()-t0<seg*1000&&!fin){
 const c=rnd(3)?A[A.length-1-rnd(Math.min(40,A.length))]:A[rnd(A.length)];if(c.n++>40&&rnd(4))continue;ld(c.s);salto=null;let p=c.p;
 for(let i=0;i<10;i++){const k=AC[rnd(AC.length)],n=6+rnd(26);let dead=false;p={k,n,a:p};const vid=g.m[0x330];
  for(let f=0;f<n;f++){g.m[0x334]=4;g.run(1,k);fr++;const m=g.m;if(salto!==null){fin='banco '+salto;break;}
   if(m[0x5e]!==2){dead=true;break;}}
  if(fin)break;if(dead){const q=key();muertes[q]=(muertes[q]||0)+1;break;}
  mapas.add(h(g.m[1])+h(g.m[0])+'/'+g.m[0x313]+'/'+(g.m[0x32e]>>4));if(add(p))i=Math.max(0,i-2);}
}
const m=g.m;const ult=A.at(-1);console.log(tag,'etapa',L+1,'celdas',A.length,'cuadros',fr,'FIN',fin,'golpes/danos',nev.slice(1).join('/'),'mapas',[...mapas].join(' '));
if(!fin)console.log('   ultima',ult.k,'muertes',Object.entries(muertes).sort((a,b)=>b[1]-a[1]).slice(0,4).map(x=>x.join(':')).join(' | '));
// guarda la partida
let s=[];for(let q=fin?p2(ult):ult.p;q&&q.k!==undefined;q=q.a)s.push([q.k,q.n]);function p2(u){return u.p;}
fs.writeFileSync(`ruta_${tag}_${L}.json`,JSON.stringify(s.reverse()));ld(ult.s);g.shot(`o/ex_${tag}_${L}.ppm`);
