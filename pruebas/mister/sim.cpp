#include "Vtop.h"
#include "verilated.h"
#include <cstdio>
#include <cstdlib>
#include <vector>
#include <string>
#include <cstring>
double sc_time_stamp(){return 0;}
int main(int c,char**v){
 // sim rom salida cuadros relleno [teclas cuadro:mascara:dur,...] [capturas cada n]
 std::string out=v[2]; int nf=atoi(v[3]); std::string fill=v[4]; const char*keys=c>5?v[5]:""; int cada=c>6?atoi(v[6]):30; const char*antes=c>7?v[7]:"";
 Verilated::randReset(0); // la FPGA enciende con los registros en 0: al azar deja un sprite falso
  Verilated::randSeed(7);
 Vtop*t=new Vtop; t->clk=0;t->downloading=0;t->loader_reset=0;t->file_input=0;t->loader_clk=0;t->arm_reset=0;t->cpu_din=0;t->ppu_din=0;t->joypad1_data=0;t->ppu_rst_behavior=0; std::vector<unsigned char> m(1<<25);
 srand(1); for(auto&x:m) x= fill=="ff"?255: fill=="azar"?rand()>>7:0;
 struct K{int f,m,d;}; std::vector<K> ks; {const char*p=keys; int f,mm,d,n; while(sscanf(p,"%d:%d:%d%n",&f,&mm,&d,&n)==3){ks.push_back({f,mm,d});p+=n;if(*p==',')p++;else break;}}
 unsigned char*fb=new unsigned char[256*240](); int frame=0; bool carg=false; unsigned char shift=0; int lastStrobe=0,lastClk=0; int pc=0;
 FILE*au=fopen((out+".pcm").c_str(),"wb"); long ck=0;
 auto step=[&](){
  static bool ocr=0,ocw=0; static long nt=0; static int lim=getenv("TR")?atoi(getenv("TR")):0; bool cr=t->cpu_read,cw=t->cpu_write,pr=t->ppu_read,pw=t->ppu_write,lw=t->loader_write; unsigned ca=t->cpu_addr,pa=t->ppu_addr,la=t->loader_addr; unsigned char cd=t->cpu_dout,pd=t->ppu_dout,ld=t->loader_write_data;
  t->clk=1;t->eval(); if(lim&&!t->cold&&nt<lim){ if(cr&&!ocr){printf("R %06x %02x\n",ca,m[ca]);nt++;} if(cw&&!ocw){printf("W %06x %02x\n",ca,cd);nt++;} } ocr=cr;ocw=cw;
  if(lw)m[la]=ld; if(cw)m[ca]=cd; if(pw)m[pa]=pd; t->clk=0; if(cr)t->cpu_din=m[ca]; if(pr)t->ppu_din=m[pa]; t->eval();
 };
 auto load=[&](const char*fn){ FILE*f=fopen(fn,"rb"); std::vector<unsigned char> d; int ch; while((ch=fgetc(f))!=EOF)d.push_back(ch); fclose(f);
  t->loader_reset=1; for(int i=0;i<50;i++)step(); t->loader_reset=0; t->downloading=1; for(int i=0;i<50;i++)step();
  for(auto b:d){ t->file_input=b; t->loader_clk=1; t->eval(); step(); t->loader_clk=0; step(); step(); step(); }
  t->downloading=0; for(int i=0;i<200;i++)step(); 
  printf("%s: bytes=%zu done=%d fail=%d aviso_sin_nes20=%d flags=%016lx mapper=%d prg_mask=%x chr_mask=%x\n",fn,d.size(),t->loader_done,t->loader_fail,t->info_req,(unsigned long)t->mapper_flags,(int)(t->mapper_flags&255),t->prg_mask,t->chr_mask); };
 for(int i=0;i<100;i++)step();
 int ls=0,lc=-1; bool guardar=true;
 auto corre=[&](int n,bool g){ frame=0; while(frame<n){ step(); ck++;
   int s=t->scanline,cy=t->cycle; if(s<240&&cy>=1&&cy<=256)fb[s*256+cy-1]=t->color;
   if(g&&ck%487==0){short x=(short)((int)t->sample-32768);fwrite(&x,2,1,au);}
   int st=t->joypad_out&1; int k=0; for(auto&q:ks) if(g&&frame>=q.f&&frame<q.f+q.d)k|=q.m;
   if(st)shift=k; if(lastClk&&!(t->joypad_clock&1)&&!st)shift=(shift>>1)|0x80; lastClk=t->joypad_clock&1; t->joypad1_data=shift&1;
   if(s==241&&ls!=241){frame++; if(g&&(frame%cada==0)){char b[300];snprintf(b,300,"%s_%05d.idx",out.c_str(),frame);FILE*f=fopen(b,"wb");fwrite(fb,1,61440,f);fclose(f);} if(g&&frame%30==0){ printf("cuadro %d  $5E=%02x etapa... ram0-7:",frame,m[0x380000+0x5e]); for(int i=0;i<8;i++)printf(" %02x",m[0x380000+i]); printf("\n"); fflush(stdout);} }
   ls=s; if(ck>800000000L)break; } };
 if(*antes){ load(antes); corre(60,false); printf("juego anterior corrido\n"); }
 load(v[1]); if(t->loader_fail){ long a=0; for(int i=0;i<1000000;i++){step(); a+=t->cold;} printf("en reinicio %ld de 1000000 ciclos\n",a); return 0; }
 corre(nf,true); fclose(au); return 0; }
