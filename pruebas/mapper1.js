import Mapper0 from "./mapper0.js";
// MMC1 estricto para pruebas (SLROM 256K+128K)
class Mapper1 extends Mapper0 {
  constructor(nes){super(nes);this.sh=0;this.n=0;this.c=0x0c|(globalThis.RNDPWR??0);this.r=[0,(globalThis.RNDPWR??0),0,globalThis.RNDPRG??0];this.last=-9;}
  toJSON(){return {...super.toJSON(),m1:[this.sh,this.n,this.c,this.r]};}
  fromJSON(s){super.fromJSON(s);[this.sh,this.n,this.c,this.r]=structuredClone(s.m1);this.sync();}
  write(a,v){
    if(a<0x8000){super.write(a,v);return;}
    globalThis.LATCH&&globalThis.LATCH(a,v,this);
    const cy=this.nes.cpu.cycles;const consec=cy-this.last<2;this.last=cy;if(consec)return;
    if(v&0x80){this.sh=0;this.n=0;this.c|=0x0c;this.sync();return;}
    this.sh|=(v&1)<<this.n;if(++this.n===5){const k=a>>13&3;if(k===0)this.c=this.sh;else this.r[k]=this.sh;this.sh=0;this.n=0;this.sync();}
  }
  sync(){
    const P=this.nes.rom.romCount,p=this.r[3]&15;
    if(!(this.c&8)){this.loadRomBank((p&~1)%P,0x8000);this.loadRomBank((p|1)%P,0xc000);}
    else if(this.c&4){this.loadRomBank(p%P,0x8000);this.loadRomBank(P-1,0xc000);}
    else{this.loadRomBank(0,0x8000);this.loadRomBank(p%P,0xc000);}
    if(this.c&16){this.loadVromBank(this.r[1],0);this.loadVromBank(this.r[2],0x1000);}
    else this.load8kVromBank(this.r[1]&~1,0);
    const R=this.nes.rom;this.nes.ppu.setMirroring([R.SINGLESCREEN_MIRRORING,R.SINGLESCREEN_MIRRORING2??R.SINGLESCREEN_MIRRORING,R.VERTICAL_MIRRORING,R.HORIZONTAL_MIRRORING][this.c&3]);
  }
  loadROM(){this.sync();this.nes.cpu.requestIrq(this.nes.cpu.IRQ_RESET);}
}
export default Mapper1;
