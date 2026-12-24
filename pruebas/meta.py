import json,sys
from hdr import Bk
from PIL import Image,ImageDraw
c=open('a52.nes','rb').read()[16+0x180000:]
CH={16:46,18:47,20:48,22:49,24:50,26:51}
def ram(L,tag='orig'):
  return json.load(open(f'st_{tag}_{L}.json'))['cpu']['mem']
def s8(x):return x-256 if x>127 else x
class Lv:
  def __init__(s,L):
    s.L=L;s.p=16+2*L;s.B=Bk(s.p);m=ram(L);s.m=m;z=lambda a:m[a]|m[a+1]<<8
    s.t22=z(0x22);s.m06=z(6);s.m08=z(8);s.pal=z(0x16);s.m00=z(0)
    s.w=s.B.w(0xc004);s.h=s.B.w(0xc006);s.chr=c[CH[s.p]*0x2000:][:0x2000]
  def spr(s,i):
    a=s.B.w(s.t22+2*i)
    if a<0x8000:return None
    n=s.B.r(a);
    if not 0<n<12:return None
    f=[]
    for k in range(n):
      q=s.B.w(a+4+2*k)
      if q<0x8000:return None
      t=s.B.r(q)
      if t>40:return None
      f.append([(s8(s.B.r(q+1+4*j)),s.B.r(q+2+4*j),s.B.r(q+3+4*j),s8(s.B.r(q+4+4*j))) for j in range(t)])
    return dict(id=i,n=n,delay=s.B.r(a+1),b2=s.B.r(a+2),b3=s.B.r(a+3),frames=f,tail=[s.B.r(a+4+2*n+j) for j in range(6)],w=s.B.r(s.w+i),h=s.B.r(s.h+i))
  def pix(s,fr):
    P={}
    for (y,t,at,x) in reversed(fr):
      for r in range(8):
        a=s.chr[t*16+r];b=s.chr[t*16+r+8]
        for q in range(8):
          v=(a>>(7-q)&1)|(b>>(7-q)&1)<<1
          if v:
            X=x+(7-q if at&0x40 else q);Y=y+1+(7-r if at&0x80 else r)
            P[(X,Y)]=(at&3)*4+v+16
    return P
if __name__=='__main__':
  from nespal import PAL
  for L in range(6):
    V=Lv(L);out=[];N=0
    ids=[]
    nmax=(V.B.w(0xc006)-V.B.w(0xc004))
    for i in range(nmax):
      e=V.spr(i)
      if not e:print(L+1,i,'-');continue
      ex=[(min(x for x,y in P),max(x for x,y in P),min(y for x,y in P),max(y for x,y in P)) for P in (V.pix(f) for f in e['frames']) if P]
      print(L+1,'id',i,'cuadros',e['n'],'dl',e['delay'],'b2',e['b2'],e['b3'],'tail',e['tail'],'caja w%d h%d'%(e['w'],e['h']),'dibujo x[%d..%d] y[%d..%d]'%(min(a[0] for a in ex),max(a[1] for a in ex),min(a[2] for a in ex),max(a[3] for a in ex)) if ex else '')
