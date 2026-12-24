// entra directo a cada etapa: ejecuta el salto de banco original
import {mk,h} from './lib.mjs';
export const TR={1:[0,0xac29],2:[1,0xab99],3:[2,0xac38],4:[3,0xac87],5:[4,0xadde]};
export function goLevel(rom,L,skip){ // via intro->menu->1 jugador->saltos
 const g=mk(rom);g.run(skip??3600,'');
 // esperar menu
 let t=0;while(t++<6000&&!(g.m[0x5e]===7+0||g.m[0x5e]===7))g.run(1);
 g.run(60);g.tap('T',400);
 g.tap('T',100);t=0;while(t++<3000&&g.m[0x5e]!==2)g.run(1);
 for(let k=1;k<=L;k++){g.nes.cpu.REG_PC=TR[k][1];g.nes.cpu.F_INTERRUPT=1;g.run(120);t=0;while(t++<4000&&g.m[0x5e]!==2){g.run(1);if(t%200==0)g.tap('T',4);}}
 g.set('');return g;}
if(process.argv[2]&&process.argv[2]!=="-"&&process.argv[1].endsWith("e6.mjs")){let i=0;for(let L=0;L<6;L++){const g=goLevel(process.argv[2],L);g.run(40);console.log(L,'modo',g.m[0x5e],'fr',g.fr,'338',g.m[0x338],'n',g.m[0x490]);g.shot(`o/${process.argv[3]}_${L}0.ppm`);for(let k=1;k<4;k++){g.run(150,'R');g.shot(`o/${process.argv[3]}_${L}${k}.ppm`);}}}
