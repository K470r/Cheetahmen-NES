import {goLevel} from './e6.mjs';import fs from 'fs';
const [,,,,rom,tag,L]=process.argv;const g=goLevel(rom,+L);fs.writeFileSync(`st_${tag}_${L}.json`,g.save());g.shot(`o/st_${tag}_${L}.ppm`);
