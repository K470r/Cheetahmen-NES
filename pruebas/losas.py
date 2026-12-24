import sys
b=open(sys.argv[1],'rb').read()[16:][:0x8000]
r=lambda a:b[a-0x8000]
w=lambda a:r(a)|r(a+1)<<8
import json
m=json.load(open('/tmp/w/st_orig_0.json'))['cpu']['mem'];pr=m[6]|m[7]<<8;print('prop',hex(pr))
for S in (0xc014,0xc045,0xc067):
  W=r(S);H=r(S+1);sc=w(S+6);print(hex(S),W,H,[hex(w(S+0x1c+2*r(sc+i))) for i in range(W*H)],[hex(r(S+i)) for i in range(28)])
  rng=range(W) if W<3 else (0,1,W-1)
  for y in range(H*16):
    print('%3d '%y,'  '.join(' '.join('%02x%s'%(t,'.' if (p:=r(pr+t)&0xf3)==0 else '#' if p==1 else '?') for x in range(16) for t in [r(w(S+0x1c+2*r(sc+(y>>4)*W+q))+(y&15)*16+x)]) for q in rng))
