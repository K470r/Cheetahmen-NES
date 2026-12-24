// prueba la rutina de golpes contra un modelo en JS con posiciones al azar
import {mk} from './lib.mjs';import fs from 'fs';
const rom='out/Cheetahmen-3-completo.nes';const ent=[0x9e72,0x9e17,0x9dbb,0x9ec6,0x9e9e,0x9eab];
const L=+process.argv[2];const g=mk(rom);g.load(fs.readFileSync(`st_go_${L}.json`,'utf8'));const {c,a}=JSON.parse(fs.readFileSync('cajas.json'))[L];
const cpu=g.nes.cpu,m=g.m;g.nes.cpu.write(0x2000,0);let bad=0,hit=0,maxc=0;const R=n=>Math.random()*n|0;
for(let t=0;t<4000;t++){const n=2+R(4);m[0x490]=n;const atq=R(2);m[0x673]=atq;m[0x7c1]=R(3)?0:5;const pl=R(3)>0;m[0x671]=pl?1:2;
 const O=[];const ids=Object.keys(a).map(Number);const nid=c.length;
 for(let j=0;j<n;j++){const o={s:R(nid),x:80+R(100),y:80+R(100),f:R(6)};if(j==0){o.f=0xff;o.s=atq?ids[R(ids.length)]:1;}if(j==1&&!pl)o.f=2;O.push(o);const q=0x491+8*j;m[q]=o.s;m[q+3]=o.x;m[q+4]=o.y;m[q+7]=o.f;}
 const inv=m[0x7c1];const i=m[0x671]-1;const me=O[i];
 const find=(B,mask)=>{for(let j=0;j<n;j++){if(j==i||O[j].f==255||!(mask>>(O[j].f&7)&1))continue;const b=c[O[j].s],dx=O[j].x-me.x,dy=O[j].y-me.y;if(Math.abs(dx)>79||Math.abs(dy)>79)continue;if(dx+b[0]<=B[1]&&dx+b[1]>=B[0]&&dy+b[2]<=B[3]&&dy+b[3]>=B[2])return j+1;}return 0;};
 let e=0,res=0;if(pl){if(atq&&a[me.s]){e=find(a[me.s],2);res=e?1:0;}if(!e)e=find(c[me.s],(inv>1||(inv==1&&0))?0x18:0x1b);}else e=find(c[me.s],2);
 // llamar
 cpu.REG_SP=0xf0;cpu.mem[0x1f1]=0xff;cpu.mem[0x1f2]=0x7f;cpu.REG_PC=ent[L];cpu.F_INTERRUPT=1;const c0=cpu.cycles;let k=0;while(cpu.REG_PC!==0x8000&&k++<5000)cpu.emulate(false);
 maxc=Math.max(maxc,cpu.cycles-c0);const got=cpu.F_CARRY?cpu.REG_ACC:0;if(got!==e||(e&&m[0x7c0]!==res)){bad++;if(bad<4)console.log(L,'mal',{pl,atq,inv,e,got,res,r:m[0x7c0],O});}else if(e)hit++;}
console.log('etapa',L+1,'fallos',bad,'aciertos',hit,'ciclos max',maxc);
