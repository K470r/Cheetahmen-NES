import sys,os;A=os.path.dirname(os.path.abspath(__file__));sys.path[:0]=[A,os.path.dirname(A)];os.chdir(os.path.dirname(A))   # se corre desde pruebas/
from comp import *
from meta import Lv
from PIL import ImageFont
import math
VV={}
def lv(L):return VV.setdefault(L,Lv(L))
def lienzo(c=0x0f):return Image.new('L',(256,240),c)
def D(im):return ImageDraw.Draw(im)
REG=[]
ACT=[]
TXT=[]
CAN=[]
def cuad(im):
    CAN.append(bytes(im.getdata()))
    p=im.load();return [[p[x,y] for x in range(256)] for y in range(240)]
def actor(s,L,i,k,x,y,slot,flip=False):
    """personaje del juego como sprites; y = pies"""
    ACT.append((len(CAN)-1,L,i,k,x,y,slot,flip))
    fr=lv(L).spr(i)['frames'][k];b=max(q[0] for q in fr)+9
    for (dy,t,at,dx) in fr:
        s.o.append((y-b+dy+1,bytes(lv(L).chr[t*16:t*16+16]),(at&0xc0)^(0x40 if flip else 0)|slot,x+(-dx-8 if flip else dx)))
def fondo(im,L,i,k,x,y,cols,flip=False):
    REG.append((len(CAN),L,i,k,x,y,list(cols),flip));return
    fr=lv(L).spr(i)['frames'][k];b=max(q[0] for q in fr)+9;p=im.load()
    for (X,Y),c in lv(L).pix(fr).items():
        X=-X-1 if flip else X;xx=x+X;yy=y-b+Y
        if 0<=xx<256 and 0<=yy<240:p[xx,yy]=cols[(c&3)-1]
def spal(s,*q):
    s.sp=[];[s.sp.extend([0x0f]+list(c)) for c in list(q)+[[0x0f]*3]*(4-len(q))]
HER=[0x0f,0x20,0x28]
CER=[0x16,0x26,0x08];CUE=[0x01,0x11,0x30];BUI=[0x15,0x26,0x05]
NG=0x0f
def texto(s,L,pal=3,y0=19):
    for i,t in enumerate(L):s.txt(y0+2*i,t,pal)
def ladr(d,x0,y0,x1,y1,c):
    for y in range(y0,y1,8):
        d.line((x0,y,x1-1,y),fill=c)
        for x in range(x0+(8 if (y>>3)&1 else 0),x1,16):d.line((x,y,x,min(y+7,y1-1)),fill=c)
def capsula(d,x,y,m,cl,b,ng=NG,rot=False):
    """capsula de 48x40 con la silueta del cientifico; m metal oscuro, cl claro, b blanco"""
    d.ellipse((x,y+4,x+47,y+39),fill=m,outline=ng);d.ellipse((x+3,y+6,x+44,y+33),fill=cl)
    d.ellipse((x+10,y,x+37,y+25),fill=b,outline=ng)
    d.ellipse((x+19,y+4,x+28,y+13),fill=ng);d.polygon([(x+15,y+24),(x+19,y+14),(x+28,y+14),(x+32,y+24)],fill=ng)  # silueta
    d.line((x+13,y+8,x+15,y+5),fill=cl)
    d.rectangle((x+2,y+25,x+45,y+28),fill=ng)
    for k in range(6,44,8):d.rectangle((x+k,y+31,x+k+2,y+33),fill=ng)
def frasco(d,x,y,v,l,b):
    d.rectangle((x+5,y,x+9,y+5),fill=b);d.polygon([(x+5,y+5),(x+9,y+5),(x+13,y+14),(x+1,y+14)],fill=l,outline=v);d.line((x+4,y+12,x+5,y+9),fill=b)
G=[]
# 1 ---------------------------------------------------------------- derrumbe
im=lienzo();d=D(im);M=0x03
d.rectangle((16,16,239,143),fill=NG);ladr(d,16,16,240,128,0x03)
for x0,x1 in((16,64),(192,240)):d.rectangle((x0,32,x1-1,127),fill=NG)
d.polygon([(64,16),(191,16),(184,28),(168,24),(158,40),(146,30),(128,48),(116,30),(100,38),(90,24),(72,30)],fill=NG)
for a in([(72,30),(90,24),(100,38),(116,30),(128,48),(146,30),(158,40),(168,24),(184,28)],[(128,48),(124,62),(132,72),(126,88)],[(100,38),(92,52),(96,62)],[(158,40),(166,56),(160,70)]):d.line(a,fill=0x23)
for x in(24,200):                                     # tanques de suero
    d.rectangle((x,48,x+31,63),fill=0x00,outline=NG);d.rectangle((x+4,50,x+27,53),fill=0x10);d.rectangle((x+12,40,x+19,47),fill=0x00)
    d.rectangle((x+2,64,x+29,111),fill=0x1a);d.rectangle((x+5,64,x+7,111),fill=0x2a)
    for bx,by in((14,100),(20,90),(12,82),(22,74),(16,70)):d.ellipse((x+bx,by,x+bx+3,by+3),fill=0x2a)
    d.rectangle((x,112,x+31,127),fill=0x00,outline=NG);d.rectangle((x+4,115,x+27,117),fill=0x10)
d.line([(220,64),(212,78),(218,86),(210,111)],fill=NG);d.polygon([(212,78),(206,92),(212,96),(218,86)],fill=NG)
d.rectangle((16,128,239,143),fill=0x00)
for x in range(16,240,16):d.rectangle((x,128,x+14,141),fill=0x10);d.rectangle((x+2,131,x+14,141),fill=0x00)
for x,y,r in((84,64,6),(108,92,8),(140,104,6),(164,84,7),(120,70,4)):d.polygon([(x-r,y),(x-r//2,y-r),(x+r,y-r//2),(x+r-1,y+r//2),(x,y+r)],fill=0x13,outline=0x23)
s=cod(cuad(im),[[NG,3,0x13,0x23],[NG,0,0x10,0x30],[NG,0x0a,0x1a,0x2a],[NG,NG,0x20,0x28]],nom='1');spal(s,HER,[0x16,0x27,0x30])
actor(s,5,17,2,206,104,0);actor(s,5,17,1,128,120,0)
texto(s,["THE LAST MUTANT FELL, AND","THE LAB OF DR. MORBIS","BEGAN TO COLLAPSE UNDER","ITS OWN MACHINES."]);G.append((s,'El último mutante cayó y el laboratorio del Dr. Morbis\nempezó a hundirse bajo sus propias máquinas.'))
# 2 ---------------------------------------------------------------- la capsula
im=lienzo();d=D(im)
for x in range(16,240,32):d.rectangle((x,16,x+31,127),fill=NG,outline=0x01);d.line((x+3,19,x+3,124),fill=0x11)
d.rectangle((16,16,111,143),fill=NG)
for i,(x,y) in enumerate(((16,72),(48,104),(80,136))):d.rectangle((x,y,x+31,143),fill=0x01);d.rectangle((x,y,x+31,y+2),fill=0x21)
d.rectangle((112,128,239,143),fill=0x01);d.line((112,128,239,128),fill=0x21)
d.rectangle((144,48,223,127),fill=NG);d.rectangle((144,112,223,127),fill=0x00);d.rectangle((144,112,223,114),fill=0x10)
for x in(152,206):d.rectangle((x,98,x+9,111),fill=0x00);d.line((x+2,98,x+2,111),fill=0x30)
capsula(d,160,60,0x00,0x10,0x30)
d.polygon([(168,100),(176,111),(192,111),(200,100)],fill=0x00)
d.rectangle((224,96,239,111),fill=NG);d.rectangle((224,112,239,127),fill=0x01);frasco(d,225,96,0x0a,0x1a,0x2a)
d.rectangle((128,112,143,127),fill=NG);frasco(d,129,112,0x0a,0x1a,0x2a)
s=cod(cuad(im),[[NG,1,0x11,0x21],[NG,0,0x10,0x30],[NG,0x0a,0x1a,0x2a],[NG,NG,0x20,0x28]],nom='2');spal(s,HER)
actor(s,2,1,0,36,72,0);actor(s,4,1,0,66,104,0);actor(s,0,2,0,98,136,0)
texto(s,["DR. MORBIS RAN TO HIS POD","WITH THE LAST OF THE SERUM.","BUT HE WAS NOT ALONE..."]);G.append((s,'El Dr. Morbis corrió a su cápsula con lo último\ndel suero. Pero no estaba solo...'))
# 3 ---------------------------------------------------------------- los tres actuan
im=lienzo();d=D(im)
d.rectangle((16,64,79,65),fill=0x20)
for x in range(16,80,4):d.line((x,67,x+1,67),fill=0x28);d.line((x+2,69,x+3,69),fill=0x28)
d.rectangle((16,128,239,143),fill=0x01);d.rectangle((16,128,239,129),fill=0x21)
d.polygon([(136,81),(239,88),(239,94),(136,87)],fill=0x10,outline=0x00)           # plataforma que cede
capsula(d,170,36,0x00,0x10,0x30)
for x,y in((82,84),(88,98),(82,112)):d.rectangle((x+(y&7),y,x+(y&7)+14,y+11),fill=0x10,outline=0x00);d.line((x+(y&7)+3,y+2,x+(y&7)+3,y+9),fill=0x30)
for x,y in((108,96),(110,114),(106,120)):d.rectangle((x,y,x+3,y+3),fill=0x10)
d.rectangle((192,96,223,127),fill=0x00,outline=0x10);d.rectangle((196,100,219,109),fill=NG);d.line([(198,107),(204,102),(208,108),(216,101)],fill=0x30)
for x in range(197,220,6):d.rectangle((x,114,x+3,117),fill=0x30)
for a in((0,-1),(1,-1),(1,0),(1,1),(-1,-1)):pass
d.rectangle((84,44,147,45),fill=0x28);d.rectangle((84,43,147,43),fill=0x20)              # flecha de energia
d.polygon([(148,39),(159,44),(148,49)],fill=0x28)
for x in(92,108,124):d.line((x,38,x+4,41),fill=0x20);d.line((x,50,x+4,47),fill=0x20)
for a in((164,40),(166,56),(222,44),(220,60)):d.line((a[0],a[1],a[0]+4,a[1]+3),fill=0x30)
fondo(im,2,2,0,48,128,HER)
s=cod(cuad(im),[[NG,1,0x11,0x21],[NG,0,0x10,0x30],[NG,0x0a,0x1a,0x2a],[NG,NG,0x20,0x28]],nom='3');spal(s,HER)
actor(s,4,2,0,46,64,0);actor(s,0,3,0,158,128,0);actor(s,5,17,1,206,108,0)
texto(s,["HERCULES BROKE THE PILLARS,","ARIES THE CONTROLS, AND","APOLLO STOPPED THE POD","WITHOUT HURTING MORBIS."]);G.append((s,'Hercules rompió los pilares, Aries los controles, y\nApollo detuvo la cápsula sin herir a Morbis.'))
# 4 ---------------------------------------------------------------- la consola
im=lienzo();d=D(im)
d.rectangle((16,16,239,143),fill=0x00);d.rectangle((16,16,239,18),fill=0x10)
for x0,x1 in((32,80),(96,160),(176,224)):d.rectangle((x0-3,29,x1+2,98),fill=0x10);d.rectangle((x0,32,x1-1,95),fill=NG)
d.polygon([(104,72),(110,56),(122,48),(132,44),(144,50),(152,62),(150,74),(138,84),(120,86),(110,82)],fill=0x0a,outline=0x2a)
d.polygon([(122,60),(130,50),(138,62)],fill=0x1a)
for x,y in((114,66),(120,78),(130,70),(142,62),(140,76),(128,54)):d.rectangle((x,y,x+2,y+2),fill=0x2a)
d.rectangle((16,112,239,143),fill=NG);d.rectangle((16,112,239,127),fill=0x10);d.rectangle((16,112,239,113),fill=0x30)
for x in range(24,232,16):d.rectangle((x+2,117,x+9,122),fill=0x00 if (x>>4)&1 else 0x30)
for x in range(32,224,32):d.rectangle((x+4,132,x+11,139),fill=0x16);d.rectangle((x+5,133,x+7,134),fill=0x26);d.rectangle((x+20,132,x+27,139),fill=0x06)
s=cod(cuad(im),[[NG,6,0x16,0x26],[NG,0,0x10,0x30],[NG,0x0a,0x1a,0x2a],[NG,NG,0x20,0x28]],nom='4');spal(s,CER,CUE,BUI,[0x0f,0x2a,0x30])
def collar(s,x,y,slot,on=1):
    f=["11111111","12111121","11111111"] if on else ["11....11","1......1","11....11"]
    t=[f[i] if i<3 else '........' for i in range(8)];b=bytearray(16)
    for r in range(8):
        for q in range(8):
            v=0 if t[r][q]=='.' else int(t[r][q]);b[r]|=(v&1)<<7-q;b[8+r]|=(v>>1)<<7-q
    s.o.insert(0,(y,bytes(b),slot,x));s.o.insert(0,(y,bytes(b),slot|0x40,x+8))
actor(s,1,10,0,56,94,0);actor(s,3,9,0,200,95,1);collar(s,50,59,3);collar(s,192,49,3)
texto(s,["THEN THEY FOUND IT. ONE","CONSOLE RULED THE COLLARS","OF EVERY MUTANT","ON THE ISLAND."]);G.append((s,'Entonces la encontraron. Una consola controlaba\nlos collares de cada mutante de la isla.'))
# 5 ---------------------------------------------------------------- Aries libera
im=lienzo();d=D(im)
for r in(100,84,68,52):d.arc((128-r,56-r,128+r,56+r),0,360,fill=0x1a if r in(100,68) else 0x2a)
d.rectangle((0,0,255,15),fill=NG);d.rectangle((0,16,15,143),fill=NG);d.rectangle((240,16,255,143),fill=NG);d.rectangle((0,144,255,239),fill=NG)
for y in range(128,144):d.line((0,y,255,y),fill=NG)
d.rectangle((64,64,111,127),fill=NG);d.rectangle((96,16,159,127),fill=NG)
d.rectangle((96,16,159,31),fill=0x00,outline=0x10);d.rectangle((99,19,156,28),fill=NG)
d.line([(100,24)]+[(x,24+(4 if (x>>2)&1 else -4)) for x in range(104,156,4)],fill=0x30)
d.rectangle((112,80,143,127),fill=0x00);d.rectangle((112,80,143,82),fill=0x30);d.rectangle((112,96,143,97),fill=0x10);d.rectangle((112,112,143,113),fill=0x10)
d.rectangle((16,128,239,143),fill=0x00);d.line((16,128,239,128),fill=0x10)
fondo(im,3,9,0,84,128,CUE)
for x in(38,104,150,196):d.arc((x,132,x+12,138),200,520,fill=NG);d.rectangle((x+5,137,x+7,138),fill=0x30)
s=cod(cuad(im),[[NG,1,0x11,0x30],[NG,0,0x10,0x30],[NG,0x0a,0x1a,0x2a],[NG,NG,0x20,0x28]],nom='5');spal(s,HER,CER,BUI)
actor(s,0,0,0,128,80,0);actor(s,1,10,0,42,128,1);actor(s,5,8,0,192,128,2)
texto(s,["ARIES DID NOT DESTROY IT.","HE REVERSED THE SIGNAL,","AND EVERY MUTANT","WAS FREE."]);G.append((s,'Aries no la destruyó. Invirtió la señal,\ny todos los mutantes quedaron libres.'))
# 6 ---------------------------------------------------------------- Morbis entregado
im=lienzo();d=D(im);CI=0x21
d.rectangle((16,16,239,143),fill=CI)
for x,y in((40,30),(200,40),(28,84)):d.ellipse((x,y,x+22,y+7),fill=0x30);d.ellipse((x+6,y-4,x+16,y+5),fill=0x30)
d.rectangle((16,120,239,143),fill=0x11)
for y in range(123,143,5):
    for x in range(18+(y*7)%13,238,22):d.line((x,y,x+8,y),fill=CI)
d.rectangle((160,96,239,119),fill=CI);d.polygon([(168,119),(176,106),(186,100),(196,104),(206,96),(220,102),(232,110),(239,119)],fill=0x1a);d.polygon([(186,100),(190,108),(196,104)],fill=NG)
x,y=96,32                                               # helicoptero
d.rectangle((80,30,159,31),fill=NG);d.rectangle((116,32,119,37),fill=NG)
d.ellipse((96,37,140,60),fill=0x00,outline=NG);d.pieslice((99,39,124,58),90,270,fill=0x10,outline=NG)
d.polygon([(136,42),(172,45),(172,48),(136,52)],fill=0x00,outline=NG);d.polygon([(166,34),(172,34),(174,52),(168,50)],fill=0x00,outline=NG)
d.line((100,64,138,64),fill=NG);d.line((108,59,106,64),fill=NG);d.line((130,59,132,64),fill=NG)
d.line((119,64,119,72),fill=NG)
capsula(d,95,71,0x00,0x10,0x10)
d.line((101,80,108,88),fill=NG);d.line((108,88,104,96),fill=NG)
s=cod(cuad(im),[[NG,CI,0x30,0x11],[NG,CI,0x00,0x10],[NG,CI,0x1a,0x11],[NG,NG,0x20,0x28]],nom='6')
texto(s,["MORBIS WAS HANDED OVER TO","THE AUTHORITIES, LOCKED IN","HIS OWN BROKEN POD."]);G.append((s,'Morbis fue entregado a las autoridades,\nencerrado en su propia cápsula averiada.'))
# 7 ---------------------------------------------------------------- santuario
im=lienzo();d=D(im)
d.rectangle((16,16,239,143),fill=CI)
def arco(x,h):
    d.rectangle((x,h,x+63,111),fill=0x10);d.rectangle((x+16,h+32,x+47,111),fill=CI);d.pieslice((x+16,h+16,x+47,h+47),180,360,fill=CI)
    d.arc((x+16,h+16,x+47,h+47),180,360,fill=0x00)
    for yy in range(h+8,111,8):
        for a,b in((x,x+15),(x+48,x+63)):d.line((a,yy,b,yy),fill=0x00)
    d.line((x,h,x+63,h),fill=0x00);d.line((x+8,h,x+8,h+8),fill=0x00);d.line((x+56,h,x+56,h+8),fill=0x00)
arco(32,64);arco(160,48);d.polygon([(208,48),(224,48),(224,72),(216,62)],fill=CI)
d.rectangle((16,112,239,143),fill=0x1a)
for x in range(16,240,8):d.line((x+2,112,x+3,115),fill=0x29);d.line((x+5,126+(x&15)//2,x+6,130),fill=0x29)
for x,y in((104,40),(128,56)):                                    # arboles
    d.ellipse((x-8,y-8,x+31,y+30),fill=0x1a);d.ellipse((x,y-4,x+14,y+8),fill=0x29)
    d.rectangle((x+9,y+30,x+14,111),fill=NG)
s=cod(cuad(im),[[NG,CI,0x10,0x00],[NG,CI,0x1a,0x29],[NG,0x08,0x1a,0x29],[NG,NG,0x20,0x28]],nom='7');spal(s,HER,CER,CUE,BUI)
actor(s,2,1,0,100,136,0);actor(s,3,9,0,182,136,2,True);actor(s,5,8,0,62,65,3,True)
texto(s,["THE RUINS BECAME A HIDDEN","SANCTUARY, WHERE MUTANTS","COULD LIVE IN PEACE."]);G.append((s,'Las ruinas se volvieron un santuario oculto,\ndonde los mutantes podían vivir en paz.'))
# 8 ---------------------------------------------------------------- amanecer
U=0x27;im=lienzo(U);d=D(im)
for y0,y1,c in((0,15,0x04),(16,31,0x14),(32,47,0x16)):d.rectangle((0,y0,255,y1),fill=c)
for y,a,b in((14,0x04,0x14),(16,0x14,0x04),(30,0x14,0x16),(32,0x16,0x14),(44,0x16,U)):
    for x in range(0,256,4):d.line((x,y,x+1,y),fill=b);d.line((x+2,y+1,x+3,y+1),fill=b)
d.ellipse((26,66,85,125),fill=0x28);d.ellipse((32,72,79,119),fill=0x20)
d.rectangle((0,96,255,143),fill=0x12)
for y in range(98,143,4):
    for x in range((y*11)%17,150,24):d.line((x,y,x+9,y),fill=0x22)
for y in range(98,128,4):d.line((56-(y-96)//2,y,56+(y-96)//2,y),fill=U)
d.polygon([(112,143),(116,128),(124,112),(255,112),(255,143)],fill=NG);d.rectangle((96,112,111,143),fill=0x12)
d.rectangle((112,112,255,239),fill=NG);d.rectangle((0,144,255,239),fill=NG)
for a in([(118,118),(124,130),(120,142)],[(150,116),(146,128),(152,140)],[(190,116),(196,130),(188,142)],[(226,118),(222,134),(230,142)]):d.line(a,fill=0x17)
d.rectangle((112,48,223,95),fill=U);d.rectangle((112,96,255,111),fill=U)
d.rectangle((224,96,255,111),fill=U)
for L,x in((0,136),(2,168),(4,200)):fondo(im,L,0,0,x,112,HER)
d.polygon([(212,98),(216,96),(222,109),(218,111)],fill=0x17,outline=NG)
d.arc((225,96,238,108),180,360,fill=NG);d.line((231,97,231,111),fill=0x17);d.line((232,97,232,111),fill=NG);d.line((225,103,238,103),fill=NG)
P=[[U,0x04,0x14,0x16],[U,NG,0x12,0x22],[U,NG,0x17,0x07],[U,NG,0x20,0x28]]
s=cod(cuad(im),P,nom='8')
F0=dict(F)
def neg(g):return bytes(g[i]|(~(g[i]|g[i+8])&255) for i in range(8))+g[8:]
for k in F:F[k]=neg(F[k])
def txt8(y,t):
    x=(32-len(t))//2
    for i,ch in enumerate(t):
        s.c[y][x+i]=F[ch];s.a[y>>1][x+i>>1]=3
for i,t in enumerate(["IF DANGER EVER RETURNS,","THE CHEETAHMEN WILL","BE READY."]):txt8(19+2*i,t)
grande(s,26,"THE END",3)
F.update(F0);G.append((s,'Si el peligro regresa, los Cheetahmen\nestarán listos. Fin.'))

import zlib,base64,re,json
fuente=open('final/guion.py').read()
textos=[re.findall(r'"([^"]*)"',m) for m in re.findall(r'^texto\(s,\[(.*?)\]\)',fuente,re.M)]+[["IF DANGER EVER RETURNS,","THE CHEETAHMEN WILL","BE READY."]]
pals=[]
OUT=[]
for n in range(8):
    s=G[n][0];q=[s.p[i*4:i*4+4] for i in range(4)]
    OUT.append(dict(texto=textos[n],fondo=q,sprites=[int(c) for c in s.sp],dibujo=base64.b64encode(zlib.compress(CAN[n],9)).decode(),
      en_fondo=[r[1:] for r in REG if r[0]==n],actores=[a[1:] for a in ACT if a[0]==n]))
json.dump(OUT,open('../fuente/escenas.json','w'),indent=0)
print([len(o['dibujo']) for o in OUT],[len(o['en_fondo']) for o in OUT],[len(o['actores']) for o in OUT],textos[0])
