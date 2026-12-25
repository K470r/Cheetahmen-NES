// Explorador: juega una etapa guardando estados por celda nueva, hasta salir por el final.
// Vida infinita, pero caer a un hoyo o quedarse sin tiempo si cuenta como muerte.
import {mk,h} from './lib.mjs';import fs from 'fs';import zlib from 'zlib';
const [,,rom,tag,L0,seg,seed]=process.argv;const L=+L0;const g=mk(rom);g.load(fs.readFileSync(`st_${tag}_${L}.json`,'utf8'));
let r=+seed||3;const rnd=n=>(r=(r*1103515245+12345)&0x7fffffff,(r>>8)%n);
const pat=JSON.parse(fs.readFileSync('pats.json'))[[16,18,20,22,24,26][L]];const EV=[0x6e9,0x6ea,0x6ea,0x6eb,0x6eb,0x6ea][L],ev=pat.evt[0]+2;
let nev=[0,0,0],salto=null,cur=0;
globalThis.TRACE=c=>{const p=c.REG_PC;if(p===ev)nev[c.mem[EV]]++;else if(p===0xffe1)salto=c.REG_ACC>>1;};
const sv=()=>zlib.deflateRawSync(g.save(),{level:1});const ld=b=>g.load(zlib.inflateRawSync(b).toString());
const jefe=()=>{const m=g.m;for(let i=1;i<m[0x490];i++)if(m[0x6c4+i]&128&&(m[0x498+8*i]&7)===1)return m[0x6c4+i]&127;return 99;};
const key=()=>{const m=g.m;return [jefe(),m[0],m[1],m[0x313],m[0x32e],m[0x32f],m[0x315]>>3,m[0x316]>>3,m[0x673]&4].join();};
const A=[],seen=new Map();let orden=[];
const punt=()=>{const m=g.m,q=m[0]+','+m[1]+','+m[0x313];if(!orden.includes(q))orden.push(q);return (99-jefe())*100000+orden.indexOf(q)*10000+(m[0x313]?(255-m[0x32f])*16+(15-(m[0x316]>>4)):m[0x32e]*16+m[0x315]);};
const firme=()=>{const m=g.m,y=m[0x316],c=m[0x32f],h0=m[0x334];for(let i=0;i<10||(m[0x673]&1&&i<60);i++){m[0x334]=4;g.run(1,'');if(salto!==null||m[0x5e]!==2)return false;}return m[0x316]===y&&!m[0x64]||m[0x313]&&!m[0x64];};
const add=(p)=>{const k=key();if(!seen.has(k)&&!g.m[0x64]&&!(g.m[0x673]&4)&&g.m[0x316]<(L==1?218:L==3&&g.m[0]===0x8a?180:226)&&firme()){seen.set(k,1);A.push({s:sv(),k,p:p&&p.k!==undefined?{k:'',n:10,a:p}:p,n:0,v:punt()});return true;}return false;};
g.run(10,'');let _i=0;while((g.m[0x64]||g.m[0x673]&4)&&_i++<200)g.run(1);add([]);let top=[],tn=0,nA=0;if(process.argv[7]){A.length=0;seen.clear();orden=[];for(const z of JSON.parse(fs.readFileSync(process.argv[7]))){g.load(zlib.inflateRawSync(Buffer.from(z,'base64')).toString());seen.set(key(),1);punt();A.push({s:sv(),k:key(),p:[],n:0,v:0});}for(const c of A){ld(c.s);c.v=punt();}}const t0=Date.now();let fr=0,muertes={},fin=null,mapas=new Set();
const AV=['U','U','U','U','U','UA','A','RB','LB','R','L','UR','UL','B','U','RB','LB','U'];const AC=['R','R','R','RB','RB','RB','RA','A','UR','DR','D','U','L','LB','B','UL','DL','LA'];
while(Date.now()-t0<seg*1000&&!fin){
 let c;if(rnd(5)){if(!top.length||++tn%60==0)top=[...A].sort((a,b)=>b.v-a.v).slice(0,150);top.push(...A.slice(nA));nA=A.length;c=top[rnd(top.length)];}else c=A[rnd(A.length)];if(c.n++>60&&rnd(5))continue;ld(c.s);salto=null;let p=c.p;
 for(let i=0;i<8;i++){const k=(g.m[0x313]?AV:jefe()<99&&rnd(2)?['A','A','B','L','R','LB','RB','LA','RA'].concat(AC):AC)[rnd(18)],n=rnd(5)?6+rnd(26):30+rnd(25);let dead=false;p={k,n,a:p};const vid=g.m[0x330];
  for(let f=0;f<n;f++){g.m[0x334]=4;g.run(1,k);fr++;const m=g.m;if(salto!==null){fin='banco '+salto;break;}
   if(m[0x5e]!==2){dead=true;break;}}
  if(fin)break;if(dead){const q=key();muertes[q]=(muertes[q]||0)+1;break;}
  mapas.add(h(g.m[1])+h(g.m[0])+'/'+g.m[0x313]+'/'+(g.m[0x32e]>>4));if(add(p))i=Math.max(0,i-2);}
}
const m=g.m;if(A.length)for(let i=0;i<40;i++)fs.writeFileSync(`v12m/${L}_${process.argv[6]||0}_${i}.z`,A[Math.floor((i+Math.random())*A.length/40)].s);const vive=c=>{ld(c.s);for(let i=0;i<90;i++){g.m[0x334]=4;g.run(1,'');if(salto!==null||g.m[0x5e]!==2)return false;}return !g.m[0x64];};salto=null;const ORD=[...A].sort((a,b)=>b.v-a.v);const ult=fin?A.at(-1):(ORD.slice(0,300).find(vive)||ORD.at(-1));fs.writeFileSync(`av_${tag}_${L}.z`,JSON.stringify(ORD.filter((c,i)=>i<400||i%20===0).filter((c,i)=>i%6===0&&vive(c)).slice(0,60).reverse().map(c=>Buffer.from(c.s).toString('base64'))));salto=null;if(fin)g.shot(`o/exf_${tag}_${L}.ppm`);console.log(tag,'etapa',L+1,'celdas',A.length,'cuadros',fr,'FIN',fin,'golpes/danos',nev.slice(1).join('/'),'mapas',[...mapas].join(' '));
if(!fin)console.log('   ultima',ult.k,'muertes',Object.entries(muertes).sort((a,b)=>b[1]-a[1]).slice(0,4).map(x=>x.join(':')).join(' | '));
// guarda la partida
let s=[];for(let q=fin?p2(ult):ult.p;q&&q.k!==undefined;q=q.a)s.push([q.k,q.n]);function p2(u){return u.p;}
fs.writeFileSync(`ruta_${tag}_${L}.json`,JSON.stringify(s.reverse()));ld(ult.s);g.shot(`o/ex_${tag}_${L}.ppm`);
