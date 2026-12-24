// vidas, vida y puntaje en pantalla contra la memoria del juego: rom, etapa, cuadros
import {mk,h} from './lib.mjs';import fs from 'fs';
const [,,rom,L0,st]=process.argv;const L=+L0;const g=mk(rom);g.load(fs.readFileSync(st||`st_v8_${L}.json`,'utf8'));let m=g.m;m[0x332]=m[0x333]=m[0x335]=m[0x336]=24;
g.nes.mmap.load8kVromBank((L+1)*2,0);const N=L==3?[0x9b,0xfc,0xfd,0xff,0x16,0x51,0x65,0x9d,0xa5,0x27]:[...Array(10)].map((_,i)=>0xf4+i),I=L==3?0x84:0xf3;
const lee=()=>{const s=g.nes.ppu.spriteMem;const r={v:0,l:'',p:'',i:0,n:0};for(let i=0;i<64;i++){const [y,t,a,x]=s.slice(4*i,4*i+4);if(y>=0xef)continue;r.n++;if(t==0xfe)r.v++;if(t==I&&y==33)r.i++;const d=N.indexOf(t);if(d>=0&&y==33&&x==32)r.l+=d;if(d>=0&&y==42)r.p+=d;}return r;};
const pun=()=>String(+[1,2,3,4,5,6].map(i=>m[0x31a+i]).join(''));
m[0x330]=4;g.run(30,'');g.shot(`o/x${L}.ppm`);console.log('etapa',L+1,JSON.stringify(lee()),'memoria',m[0x334],m[0x330],pun());
let tot=0,mv=0,ml=0,mp=0,mxn=0,q=0,cl='',ganados=0,pa=pun(),lin=0,rmax=0,ra=0,lag=0,vmin=9;
for(let i=0;i<15000;i++){const k=['R','R','RA','R','B','L','RA','R'][(i>>4)*5%8];g.run(1,k);m=g.m;if(m[0x5e]!==2||m[0x673]&16){q=0;continue;}if(m[0x330]<2)m[0x330]=4;vmin=Math.min(vmin,m[0x330]);
 const c=m[0x334]+'/'+m[0x330]+'/'+pun();if(c!==cl){q=0;cl=c;if(pun()!==pa){ganados++;pa=pun();}}if(++q<8)continue;tot++;const r=lee();mxn=Math.max(mxn,r.n);const a=r.v!==m[0x334],b=r.l!==String(m[0x330])||r.i!==1,d=r.p!==pun();mv+=a;ml+=b;mp+=d;if(a||b||d){ra++;rmax=Math.max(rmax,ra);}else ra=0;
 if(ganados==3&&!lin){lin=1;g.shot(`o/y${L}.ppm`);}}
console.log('  cuadros',tot,'faltan vida',mv,'vidas',ml,'puntaje',mp,'racha',rmax,'max sprites',mxn,'cambios de puntaje',ganados,'final',pun());
