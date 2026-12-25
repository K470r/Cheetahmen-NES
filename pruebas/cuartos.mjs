import {mk,h} from './lib.mjs';import fs from 'fs';
const [,,rom,L0]=process.argv;const L=+L0;const T=rom.replace('.nes','');const g=mk(rom);g.load(fs.readFileSync(`st_${T}_${L}.json`,'utf8'));g.run(20,'');const [EN,PC]={0:[0x9034,0x904b],2:[0xd3d2,0xd482],4:[0xd2c9,0xd372]}[L];let ya=false;
let ev=[],hook=0;let bk=L;globalThis.TRACE=c=>{if(c.REG_PC===0xffe1)bk=c.REG_ACC>>1;if(ya&&c.REG_PC===EN){ya=false;c.REG_PC=PC-0;hook=1;}};
const esp=(t0)=>{let t=0;while(t++<1500&&(g.m[0x5e]!==2||t<20)){g.run(1);if(t%150==0)g.tap('T',4);if(g.m[0x5e]===5&&t%8==0)g.shot(`o/cu_${T}_${L}_tarjeta${t0}.ppm`);}return t;};
g.m[0x330]=4;ya=true;for(let i=0;i<60&&!hook;i++)g.run(1,'R');g.set('');if(!hook)console.log('SIN GANCHO');esp('A');g.run(30);
console.log(T,'etapa',L+1,'cuarto: banco',bk,'nivel',g.m[0x338],'vidas',g.m[0x330],'pos',g.m[0x315],g.m[0x316]);g.shot(`o/cu_${T}_${L}_cuarto.ppm`);
let v=g.m[0x330];const obj=()=>[...Array(g.m[0x490])].map((_,i)=>[g.m[0x491+8*i],g.m[0x494+8*i],g.m[0x495+8*i],h(g.m[0x498+8*i])].join('/')).join(' ');console.log('  objetos',obj());
let f=0;let b0=bk;for(const k of ['R','L','R']){for(let i=0;i<150&&g.m[0x5e]===2&&bk===b0&&g.m[0x338]===8;i++){g.run(1,k);f++;}g.shot(`o/cu_${T}_${L}_c${k}.ppm`);if(bk!==b0||g.m[0x338]!==8)break;}
console.log('  despues de andar',f,'vidas',g.m[0x330],'banco',bk,'nivel',g.m[0x338],'modo',g.m[0x5e]);
g.set('');esp('B');g.run(60);let vi=g.m[0x330];g.shot(`o/cu_${T}_${L}_sale.ppm`);console.log('  sale a banco',bk,'nivel',g.m[0x338],'pos',g.m[0x315],g.m[0x316],'vidas',vi);
let min=vi,mu=0,l=vi;for(let i=0;i<2500;i++){g.run(1);if(g.m[0x330]!==l){if(g.m[0x330]<l)mu++;l=g.m[0x330];}}console.log('  2500 cuadros quieto: muertes',mu,'modo',g.m[0x5e]);
