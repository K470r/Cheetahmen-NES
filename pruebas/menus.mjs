import {mk} from './lib.mjs';import fs from 'fs';
for(let L=0;L<6;L++){const g=mk(process.argv[2]);g.load(fs.readFileSync(`st_${process.argv[3]}_${L}.json`,'utf8'));g.run(20,'');g.tap('T',20);g.tap('S',200);g.shot(`o/me_${process.argv[3]}_${L}a.ppm`);
 g.tap('T',400);g.shot(`o/me_${process.argv[3]}_${L}b.ppm`);
 g.load(fs.readFileSync(`st_${process.argv[3]}_${L}.json`,'utf8'));g.run(20,'');g.tap('T',20);g.tap('S',200);g.tap('S',30);g.tap('S',30);g.tap('T',300);g.shot(`o/me_${process.argv[3]}_${L}c.ppm`);}
