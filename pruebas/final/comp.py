import json,sys,os
sys.path.insert(0,os.path.dirname(os.path.dirname(os.path.abspath(__file__))))
from nespal import PAL
from PIL import Image
D=os.path.join(os.path.dirname(os.path.abspath(__file__)),'d','')   # pantallas del juego, sacadas del volcado con vol.mjs y vol2.mjs
class Esc:
    """pantalla NES: 32x30 losas, atributos 16x16, 4 paletas de fondo, sprites"""
    def __init__(s,n=None):
        s.c=[[bytes(16)]*32 for _ in range(30)];s.a=[[0]*16 for _ in range(15)];s.p=[0x0f]*16;s.sp=[0x0f]*16;s.o=[]
        if n:
            d=json.load(open(D+n+'.json'));s.d=d;t=lambda k,b:bytes(d['chr'][b+k*16:b+k*16+16])
            for y in range(30):
                for x in range(32):s.c[y][x]=t(d['nt'][y*32+x],d['base'])
            for y in range(15):
                for x in range(16):s.a[y][x]=d['nt'][960+(y>>1)*8+(x>>1)]>>((y&1)*4+(x&1)*2)&3
            s.p=[d['pal'][i if i&3 else 0]&63 for i in range(16)];s.sp=[d['pal'][16+i]&63 for i in range(16)]
    def pix(s):
        P=[[0]*256 for _ in range(240)]
        for y in range(240):
            for x in range(256):
                b=s.c[y>>3][x>>3];v=(b[y&7]>>7-(x&7)&1)|(b[8+(y&7)]>>7-(x&7)&1)<<1
                P[y][x]=(s.a[y>>4][x>>4],v)
        return P
    def img(s,sprites=True):
        im=Image.new('RGB',(256,240));px=im.load();P=s.pix()
        for y in range(240):
            for x in range(256):
                a,v=P[y][x];px[x,y]=PAL[s.p[a*4+v] if v else s.p[0]]
        if sprites:
            for sy,pat,at,sx in reversed(s.o):
                for y in range(8):
                    for x in range(8):
                        xx=7-x if at&0x40 else x;yy=7-y if at&0x80 else y
                        v=(pat[yy]>>7-xx&1)|(pat[8+yy]>>7-xx&1)<<1
                        if v and 0<=sx+x<256 and 0<=sy+y<240:px[sx+x,sy+y]=PAL[s.sp[(at&3)*4+v]]
        return im
    def rev(s,nom=''):
        n=len({c for f in s.c for c in f});L=[0]*240
        for y,*_ in s.o:
            for k in range(8):
                if y+k<240:L[y+k]+=1
        ok=n<=256 and len(s.o)<=64 and max(L)<=8 and len({s.p[i*4] for i in range(4)})==1
        print(nom,'losas',n,'sprites',len(s.o),'por linea',max(L),'CUMPLE' if ok else 'NO CUMPLE');return ok
    def pon(s,o,x0,y0,w,h,x,y,flip=False):
        """copia losas; las esquinas en multiplos de 2 para arrastrar tambien los atributos"""
        for j in range(h):
            for i in range(w):
                b=o.c[y0+j][x0+i];X=x+(w-1-i if flip else i)
                if flip:b=bytes(int(f'{v:08b}'[::-1],2) for v in b)
                s.c[y+j][X]=b
        for j in range(h):
            for i in range(w):s.a[(y+j)>>1][(x+(w-1-i if flip else i))>>1]=o.a[(y0+j)>>1][(x0+i)>>1]
    def txt(s,y,t,pal=None,x=None):
        if x is None:x=(32-len(t))//2
        assert len(t)<=30,t
        for i,ch in enumerate(t):
            if ch!=' ':s.c[y][x+i]=F[ch]
            if pal is not None:s.a[y>>1][(x+i)>>1]=pal
    def dibuja(s,f):
        """edita por pixel: f(x,y,pal,v)->v"""
        P=s.pix()
        for cy in range(30):
            for cx in range(32):
                a=s.a[cy>>1][cx>>1];b=bytearray(16)
                for y in range(8):
                    for x in range(8):
                        v=f(cx*8+x,cy*8+y,a,P[cy*8+y][cx*8+x][1]);b[y]|=(v&1)<<7-x;b[8+y]|=(v>>1)<<7-x
                s.c[cy][cx]=bytes(b)
m=json.load(open(D+'menu.json'));F={chr(i):bytes(m['chr'][m['base']+i*16:m['base']+i*16+16]) for i in range(0x20,0x5b)}
b=F["'"];_f=[b[i:i+8] for i in(0,8)];F[',']=b''.join(bytes(4)+x[1:5] for x in _f)
def _paleta():
    for n in('i1','i2','i5','e1','e2','e3','e5','e6','p2'):
        e=Esc(n);P=e.pix();im=Image.open(D+n+'.ppm').load();N={}
        for y in range(12,228,3):
            for x in range(12,244,3):
                a,v=P[y][x];c=e.p[a*4+v] if v else e.p[0];N.setdefault(c,{}).setdefault(im[x,y],0);N[c][im[x,y]]+=1
        for c,q in N.items():
            k=max(q,key=q.get)
            if q[k]>20 and n[0] in 'ip':PAL[c]=k
_paleta()
def heroe(n):
    """sprites del jugador en una etapa: (dx,dy,patron,at)"""
    d=json.load(open(D+n+'.json'));O=d['oam'];R=[]
    for i in range(64):
        y,t,a,x=O[i*4:i*4+4]
        if y<232 and y>=8 and not(x<56 and y<50) and a&3==0:R.append((y+1,bytes(d['chr'][d['sp']+t*16:d['sp']+t*16+16]),a,x))
    x0=min(r[3] for r in R);y0=min(r[0] for r in R);return [(y-y0,p,a,x-x0) for y,p,a,x in R]
from PIL import ImageDraw
def col(e):
    P=e.pix();return [[e.p[a*4+v] if v else e.p[0] for a,v in f] for f in P]
def cod(C,pals,e=None,nom=''):
    """de colores NES a losas y atributos; avisa si un bloque de 16x16 no cabe en una paleta"""
    e=e or Esc();e.p=[c for q in pals for c in q];mal=0
    for by in range(15):
        for bx in range(16):
            S={C[y][x] for y in range(by*16,by*16+16) for x in range(bx*16,bx*16+16)}
            k=[i for i,q in enumerate(pals) if S<=set(q)]
            if not k:mal+=1;print(nom,'bloque',bx,by,[hex(c) for c in S]);k=[max(range(4),key=lambda i:len(S&set(pals[i])))]
            q=pals[k[0]];e.a[by][bx]=k[0]
            for ty in(0,1):
                for tx in(0,1):
                    b=bytearray(16)
                    for y in range(8):
                        for x in range(8):
                            c=C[by*16+ty*8+y][bx*16+tx*8+x];v=q.index(c) if c in q else 0
                            b[y]|=(v&1)<<7-x;b[8+y]|=(v>>1)<<7-x
                    e.c[by*2+ty][bx*2+tx]=bytes(b)
    return e
def pol(C,pts,c,si=None):
    im=Image.new('1',(256,240));ImageDraw.Draw(im).polygon(pts,fill=1,outline=1);p=im.load()
    for y in range(240):
        for x in range(256):
            if p[x,y] and (si is None or si(C[y][x])):C[y][x]=c
def grande(s,y,t,pal):
    """letras al doble"""
    x=(32-2*len(t))//2;x+=x&1
    for i,ch in enumerate(t):
        g=F[ch]
        for ty in(0,1):
            for tx in(0,1):
                b=bytearray(16)
                for yy in range(8):
                    for xx in range(8):
                        sy=ty*4+yy//2;sx=tx*4+xx//2
                        for p in(0,8):b[p+yy]|=(g[p+sy]>>7-sx&1)<<7-xx
                s.c[y+ty][x+2*i+tx]=bytes(b)
        s.a[y>>1][(x+2*i)>>1]=pal
def heroes(s,L):
    """L: (etapa,x,y,giro)"""
    for n,x,y,g in L:
        for yy,p,a,xx in heroe(n):s.o.append((y+yy,p,(a^0x40 if g else a),x+(16-xx if g else xx)))
    s.sp=Esc('e1').sp
