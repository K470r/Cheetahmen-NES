import sys
from meta import *
from nespal import PAL
Z=3
def dib(V,e,k,box=[],W=72,Hh=88,cx=32,cy=42):
  im=Image.new('RGB',(W,Hh),(70,70,90));px=im.load();pal=[V.B.r(V.pal+i)&63 for i in range(32)]
  for (x,y),c in V.pix(e['frames'][k]).items():
    if 0<=x+cx<W and 0<=y+cy<Hh:px[x+cx,y+cy]=PAL[pal[c]]
  im=im.resize((W*Z,Hh*Z),0);d=ImageDraw.Draw(im)
  for (x0,x1,y0,y1),c in box:d.rectangle([(x0+cx)*Z,(y0+cy)*Z,(x1+cx+1)*Z-1,(y1+cy+1)*Z-1],outline=c,width=2)
  d.line([(cx*Z-4,cy*Z),(cx*Z+4,cy*Z)],fill=(255,255,255));d.line([(cx*Z,cy*Z-4),(cx*Z,cy*Z+4)],fill=(255,255,255))
  return im
if __name__=='__main__':
  L=int(sys.argv[1]);V=Lv(L);T=[]
  for i in range(V.B.w(0xc006)-V.B.w(0xc004)):
    e=V.spr(i)
    if not e:continue
    for k in range(min(e['n'],6)):
      im=dib(V,e,k,[((-e['w'],e['w'],-e['h'],e['h']),(255,40,40))]);ImageDraw.Draw(im).text((3,3),f'{i}.{k}',fill=(255,255,0));T.append(im)
  n=10;o=Image.new('RGB',(n*72*Z//2,((len(T)+n-1)//n)*88*Z//2))
  for j,im in enumerate(T):o.paste(im.resize((72*Z//2,88*Z//2),1),((j%n)*72*Z//2,(j//n)*88*Z//2))
  o.save(f'at{L}.png');print(L,o.size)
