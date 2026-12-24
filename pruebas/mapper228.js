import Mapper0 from "./mapper0.js";
class Mapper228 extends Mapper0 {
  constructor(nes){super(nes);}
  write(a,v){
    if(a<0x8000){super.write(a,v);return;}
    globalThis.LATCH&&globalThis.LATCH(a,v);
    let chip=(a>>11)&3; if(chip===3)chip=2;
    let pg=((a>>6)&31)|(chip<<5);
    if(a&0x20){this.loadRomBank(pg,0x8000);this.loadRomBank(pg,0xc000);}
    else {this.loadRomBank(pg&~1,0x8000);this.loadRomBank(pg|1,0xc000);}
    this.load8kVromBank((((a&15)<<2)|(v&3))*2,0);
    this.nes.ppu.setMirroring((a&0x2000)?this.nes.rom.HORIZONTAL_MIRRORING:this.nes.rom.VERTICAL_MIRRORING);
  }
  loadROM(){super.loadROM&&0;this.write(0x8000,0);this.nes.cpu.requestIrq(this.nes.cpu.IRQ_RESET);}
}
export default Mapper228;
