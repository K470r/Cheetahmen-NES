// mide cuantos cuadros deja de avanzar la musica tras cada golpe
import {mk,h} from './lib.mjs';import fs from 'fs';
const [,,rom,tag,L,F]=process.argv;const P=[16,18,20,22,24,26][L];const pat=JSON.parse(fs.readFileSync('pats.json'))[P];
const g=mk(rom);g.load(fs.readFileSync(`st_${tag}_${L}.json`,'utf8'));
const tick=pat.tick[0],ev=pat.evt[0]+2,EV=[0x6e9,0x6ea,0x6ea,0x6eb,0x6eb,0x6ea][L];let ticks=0,last=0,evs=[],maxgap=0,tot=0,pend=null,hist={},silent=0;
const cic=()=>g.nes.cpu.cycles;
let lastC=cic();
globalThis.TRACE=c=>{if(c.REG_PC===tick){const n=cic(),gap=(n-lastC)/29780.5;lastC=n;ticks++;const k=Math.round(gap);hist[k]=(hist[k]||0)+1;if(pend){evs.push([pend.f,pend.a,gap.toFixed(1)]);pend=null;}}
 else if(c.REG_PC===ev&&c.mem[EV]){pend={f:g.fr,a:c.REG_ACC};}};
let r=5;const rnd=n=>(r=(r*1103515245+12345)&0x7fffffff,(r>>8)%n);
let f0=g.fr;while(g.fr-f0<+(F||4000)){const n=6+rnd(18);if(L>=0){g.m[0x330]=5;if(g.m[0x334]<2)g.m[0x334]=4;}g.run(n,['R','RB','A','RA','','D','A','R','L','A'][rnd(10)]);if(g.m[0x5e]!==2){g.tap('T',30);}}
console.log('etapa',+L+1,'cuadros',g.fr-f0,'pasos de musica',ticks,'separacion(cuadros):',JSON.stringify(hist));console.log('  golpes [cuadro,tipo,pausa]:',evs.slice(0,14).map(x=>x.slice(1).join(':')).join(' '),'total',evs.length);
