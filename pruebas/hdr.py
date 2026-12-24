import sys
d=open('a52.nes','rb').read()[16:]
class Bk:
  def __init__(s,p): s.p=p; s.b=d[p*0x4000:(p+2)*0x4000]
  def r(s,a): return s.b[a-0x8000]
  def w(s,a): return s.r(a)|s.r(a+1)<<8
if __name__=='__main__':
 for p in range(16,28,2):
  B=Bk(p);H=B.w(0xc000)
  print('banco',p,'C000:',[hex(B.w(0xc000+2*i)) for i in range(8)],'H=%04x'%H)
  print('  ',' '.join('%02x'%B.r(H+i) for i in range(0x4a)))
  j=B.w(H+8);print('  hdr8 %04x'%B.w(H+8),'0e/0f=%04x'%B.w(H+8))
  for q in (6,8,10):
    pass
  # orden real: 6/7->$12, 8/9->$0e
  c=B.w(H+8);n=B.r(c);m=B.w(c+1);jt=B.w(c+3)
  print('  mandos n=%d'%n,[('%02x'%B.r(m+i),'%04x'%B.w(jt+2*i)) for i in range(n)])
  print('  scroll0312=%d 0313=%d vel=%d A($24)=%04x flags3b=%02x 43=%02x 48=%02x 035b=%02x speed'%(B.r(H+3),B.r(H+4),B.r(H+5),B.w(H+0x2f),B.r(H+0x3b),B.r(H+0x43),B.r(H+0x48),B.r(H+0x1b)))
