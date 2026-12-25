import sys,os;A=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[os.path.join(A,'..','fuente'),A]
from golpes import *;from atlas import *
for L in range(6):
  V=Lv(L);c,a=cajas(V.B.b,V.chr,L);T=[]
  for i in range(len(c)):
    e=V.spr(i)
    if not e:continue
    for k in range(min(e['n'],4)):
      bx=[(c[i],(60,255,60))]+([(a[i],(255,230,0))] if i in a else [])
      im=dib(V,e,k,bx);ImageDraw.Draw(im).text((3,3),f'{i}.{k}',fill=(255,255,0));T.append(im)
  n=12;W,Hh=72*2,88*2;o=Image.new('RGB',(n*W,((len(T)+n-1)//n)*Hh))
  for j,im in enumerate(T):o.paste(im.resize((W,Hh),1),((j%n)*W,(j//n)*Hh))
  o.save(f'nu{L}.png');print(L+1,a,c)
