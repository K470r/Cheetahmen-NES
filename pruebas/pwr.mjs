import {mk} from './lib.mjs';const rom='out/Cheetahmen-1-separado.nes';let ok=[];
for(const c of [0,2,0x1f,0x0c,0x1e])for(const p of [0,1,5,13,15]){globalThis.RNDPWR=c;globalThis.RNDPRG=p;const g=mk(rom);for(let i=0;i<0x800;i++)g.m[i]=(i*37+p)&255;
 // C000 con pagina par no puede pasar: modo 2 (c&12==8) no se prueba
 g.run(200,'');ok.push([c,p,g.m[0x38e]|0].join('/'));}
console.log(ok.join(' '));
