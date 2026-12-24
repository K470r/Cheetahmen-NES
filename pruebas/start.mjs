import {mk,h} from './lib.mjs';import fs from 'fs';
const R=process.argv[2];let n=0;const S=(g,t)=>{g.shot(`o/sk_${String(n).padStart(2,0)}.ppm`);console.log(n++,t,'cuadro',g.fr,'5E',h(g.m[0x5e]),'33d',g.m[0x33d]);};
let g=mk(R);g.run(150,'');S(g,'intro');g.run(8,'T');g.run(120,'');S(g,'toque corto: menu');g.run(200,'');S(g,'sigue en el menu');
g=mk(R);g.run(150,'');g.run(300,'T');S(g,'Start mantenido');g.run(60,'');S(g,'al soltar');
g=mk(R);g.run(400,'T');S(g,'encender con Start puesto');g.run(20,'');g.run(6,'T');g.run(100,'');S(g,'suelta y pulsa');
// menu -> INTRO manteniendo Start
g.tap('S',30);g.tap('S',30);S(g,'cursor');g.run(200,'T');S(g,'INTRO con Start mantenido');g.run(100,'');S(g,'intro sigue');g.run(6,'T');g.run(100,'');S(g,'omitida otra vez');
g.run(40,'T');g.run(60,'');S(g,'presentacion (Start largo en el menu)');g.run(6,'T');g.run(40,'');S(g,'presentacion omitida');g.run(120,'');S(g,'etapa 1');
