// peleas al azar con cada jefe: nunca debe quedar la etapa sin salida ni un jefe con vida 0
import {mk,h} from './lib.mjs';import fs from 'fs';import zlib from 'zlib';
const [,,rom,L0,N]=process.argv;const L=+L0;const g=mk(rom);let sal=null;globalThis.TRACE=c=>{if(c.REG_PC===0xffe1)sal=c.REG_ACC>>1;};
const F=fs.readdirSync('v9/m').filter(f=>f.startsWith(L+'_')).concat(fs.readdirSync('v12m').filter(f=>f.startsWith(L+'_')).map(f=>'../../v12m/'+f));
const jefe=()=>{for(let i=1;i<g.m[0x490];i++)if(g.m[0x6c4+i]&128&&(g.m[0x498+8*i]&7)===1)return i;return 0;};
const con=[];for(const f of F){const b=fs.readFileSync('v9/m/'+f);g.load(zlib.inflateRawSync(b).toString());g.run(1,'');if(g.m[0x5e]===2&&jefe())con.push(b);}
let r=13;const rnd=n=>(r=(r*1103515245+12345)&0x7fffffff,(r>>8)%n);let gana=0,blo=0,cero=0,muere=0,tiempo=0,toque=0;if(!con.length){console.log(rom,L+1,'sin partidas con jefe');process.exit();}
for(let i=0;i<+N;i++){g.load(zlib.inflateRawSync(con[rnd(con.length)]).toString());sal=null;const ini=[h(g.m[1])+h(g.m[0]),g.m[0x312],g.m[0x32e],g.m[0x491+8*jefe()],g.m[0x6c4+jefe()]&127].join('/');let f=0,sin=0,c0=0,fin='';const estilo=rnd(4);
 while(f<3000&&!fin){const j=jefe();const m=g.m;const d=j?m[0x494+8*j]-m[0x315]:0;let k=d<0?'L':'R';if(estilo===0)k=['R','L','','RA','LA','A','B','RB','LB','AB'][rnd(10)];else if(estilo===1)k=rnd(2)?k:'A';else if(estilo===2)k=rnd(3)?k:(rnd(2)?'B'+k:'A');else k=k+(rnd(2)?'B':'')+(rnd(2)?'A':'');
  const c=2+rnd(10);for(let q=0;q<c;q++){g.m[0x334]=4;g.run(1,k);f++;if(sal!==null){fin='gana';break;}if(g.m[0x5e]!==2){fin='muere';break;}const jj=jefe();if(!jj){if(++sin>400){fin='bloqueo';console.log('  BLOQ map',h(g.m[1])+h(g.m[0]),'v',g.m[0x313],'312',g.m[0x312],'s',g.m[0x32e],g.m[0x32f],'x',g.m[0x315],g.m[0x316],'n',g.m[0x490],'estilo',estilo,'ini',ini);g.shot('o/blq'+blo+'.ppm');break;}}else{sin=0;if((g.m[0x6c4+jj]&127)===0){if(++c0>120){fin='cero';break;}}else c0=0;}}}
 if(fin==='gana')gana++;else if(fin==='muere')muere++;else if(fin==='bloqueo')blo++;else if(fin==='cero')cero++;else tiempo++;}
console.log(rom,'etapa',L+1,'partidas con jefe',con.length,'peleas',N,'| gana',gana,'muere en hoyo',muere,'sin terminar aun',tiempo,'BLOQUEO',blo,'JEFE A 0',cero);
