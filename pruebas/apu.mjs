// Mezclador 2A03 desde las escrituras: ciclos absolutos. Devuelve mezcla y canales a 48 kHz.
const LEN=[10,254,20,2,40,4,80,6,160,8,60,10,14,12,26,14,12,16,24,18,48,20,96,22,192,24,72,26,16,28,32,30];
const DUTY=[[0,1,0,0,0,0,0,0],[0,1,1,0,0,0,0,0],[0,1,1,1,1,0,0,0],[1,0,0,1,1,1,1,1]];
const NP=[4,8,16,32,64,96,128,160,202,254,380,508,762,1016,2034,4068],DR=[428,380,340,320,286,254,226,214,190,160,142,128,106,84,72,54];
export const FS=48000,CPU=1789773;
export function render(ev,mem,ciclos){ // ev: [ciclo,dir,valor], mem(dir)
 const P=[0,1].map(()=>({t:0,c:0,s:0,vol:0,cv:0,hlt:0,duty:0,len:0,en:0,sw:0,swc:0,swr:0,env:15,es:0,ed:0}));const T={t:0,c:0,s:0,lin:0,rl:0,ctl:0,rf:0,len:0,en:0};const N={t:0,c:0,sh:1,m:0,vol:0,cv:0,hlt:0,len:0,en:0,env:15,es:0,ed:0};
 const D={l:0,r:428,c:428,bits:0,sh:0,sil:1,buf:-1,ad:0,ln:0,A:0xc000,L:1,lp:0,en:0};
 const n=Math.floor(ciclos*FS/CPU);const out={mix:new Float32Array(n),p:new Float32Array(n),t:new Float32Array(n),n:new Float32Array(n),d:new Float32Array(n)};
 let k=0,ac=[0,0,0,0,0],cn=0,o=0,fs=0,fc=0,m5=0;
 const W=(a,v)=>{const r=a&3;if(a<0x4008){const p=P[a>>2&1];if(r==0){p.duty=v>>6;p.hlt=v>>5&1;p.cv=v>>4&1;p.vol=v&15;}else if(r==1){p.sw=v;p.swr=1;}else if(r==2)p.t=p.t&0x700|v;else{p.t=p.t&255|(v&7)<<8;p.s=0;p.es=1;if(p.en)p.len=LEN[v>>3];}}
  else if(a<0x400c){if(r==0){T.ctl=v>>7;T.rl=v&127;}else if(r==2)T.t=T.t&0x700|v;else if(r==3){T.t=T.t&255|(v&7)<<8;T.rf=1;if(T.en)T.len=LEN[v>>3];}}
  else if(a<0x4010){if(r==0){N.hlt=v>>5&1;N.cv=v>>4&1;N.vol=v&15;}else if(r==2){N.t=NP[v&15];N.m=v>>7;}else if(r==3){N.es=1;if(N.en)N.len=LEN[v>>3];}}
  else if(a==0x4010){D.r=DR[v&15];D.lp=v>>6&1;}else if(a==0x4011)D.l=v&127;else if(a==0x4012)D.A=0xc000+v*64;else if(a==0x4013)D.L=v*16+1;
  else if(a==0x4015){P[0].en=v&1;P[1].en=v>>1&1;T.en=v>>2&1;N.en=v>>3&1;if(!P[0].en)P[0].len=0;if(!P[1].en)P[1].len=0;if(!T.en)T.len=0;if(!N.en)N.len=0;if(v&16){if(D.ln==0){D.ad=D.A;D.ln=D.L;}}else D.ln=0;}
  else if(a==0x4017){m5=v>>7;fc=0;fs=0;if(m5){Q();H();}}};
 const env=e=>{if(e.es){e.es=0;e.env=15;e.ed=e.vol;}else if(e.ed==0){e.ed=e.vol;if(e.env)e.env--;else if(e.hlt)e.env=15;}else e.ed--;};
 const Q=()=>{env(P[0]);env(P[1]);env(N);if(T.rf)T.lin=T.rl;else if(T.lin)T.lin--;if(!T.ctl)T.rf=0;};
 const tgt=(p,i)=>{const d=p.t>>(p.sw&7);return p.sw&8?p.t-d-(i?0:1):p.t+d;};
 const H=()=>{P.forEach((p,i)=>{if(p.len&&!p.hlt)p.len--;const x=tgt(p,i);if(p.swc==0&&p.sw&0x80&&p.sw&7&&p.t>=8&&x<2048)p.t=x;if(p.swc==0||p.swr){p.swc=p.sw>>4&7;p.swr=0;}else p.swc--;});if(T.len&&!T.ctl)T.len--;if(N.len&&!N.hlt)N.len--;};
 for(let c=0;c<ciclos;c++){while(k<ev.length&&ev[k][0]<=c){W(ev[k][1],ev[k][2]);k++;}
  if(++fc>=7457){fc=0;fs++;if(m5){if(fs!=4)Q();if(fs==2||fs==5)H();if(fs>=5)fs=0;}else{Q();if(fs==2||fs==4)H();if(fs>=4)fs=0;}}
  if(c&1){for(const p of P){if(p.c==0){p.c=p.t;p.s=p.s+1&7;}else p.c--;}}
  if(T.c==0){T.c=T.t;if(T.lin&&T.len&&T.t>1)T.s=T.s+1&31;}else T.c--;
  if(N.c<=0){N.c=N.t-1;const f=(N.sh^(N.sh>>(N.m?6:1)))&1;N.sh=N.sh>>1|f<<14;}else N.c--;
  if(--D.c<=0){D.c=D.r;if(!D.sil){if(D.sh&1){if(D.l<=125)D.l+=2;}else if(D.l>=2)D.l-=2;D.sh>>=1;}if(D.bits>0)D.bits--;if(D.bits==0){D.bits=8;if(D.buf>=0){D.sh=D.buf;D.buf=-1;D.sil=0;}else D.sil=1;}}
  if(D.buf<0&&D.ln){D.buf=mem(D.ad);D.ad=D.ad==0xffff?0x8000:D.ad+1;D.ln--;}
  let p=0;for(let i=0;i<2;i++){const q=P[i];if(q.len&&q.t>=8&&(q.sw&8||tgt(q,i)<2048)&&DUTY[q.duty][q.s])p+=q.cv?q.vol:q.env;}
  const t=T.s<16?15-T.s:T.s-16,z=N.len&&!(N.sh&1)?(N.cv?N.vol:N.env):0;
  const po=p?95.88/(8128/p+100):0,q=t/8227+z/12241+D.l/22638,to=q?159.79/(1/q+100):0;const f=x=>x?159.79/(1/x+100):0;
  ac[0]+=po+to;ac[1]+=po;ac[2]+=to-f(q-t/8227);ac[3]+=to-f(q-z/12241);ac[4]+=f(D.l/22638);cn++;o+=FS;
  if(o>=CPU){o-=CPU;const i=Math.floor((c+1)*FS/CPU)-1;if(i<n){out.mix[i]=ac[0]/cn;out.p[i]=ac[1]/cn;out.t[i]=ac[2]/cn;out.n[i]=ac[3]/cn;out.d[i]=ac[4]/cn;}ac=[0,0,0,0,0];cn=0;}}
 return out;}
