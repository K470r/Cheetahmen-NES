"""Zonas de golpe: se calculan midiendo los dibujos de cada sprite, no a ojo.
Caja = (x0,x1,y0,y1) en pixeles respecto al punto del objeto. Se usan solo para golpes;
las tablas originales ($C004/$C006) siguen sirviendo para chocar con paredes y suelo."""
def s8(x):return x-256 if x>127 else x
# por etapa: ids del jugador, id de pie para medir el cuerpo, golpe {id:(lado)}, disparos propios
JUG=[dict(cuerpo=[0,1,2,3,4],pie=1,golpe={3:1,4:-1},tiro=[12]),
     dict(cuerpo=[0,1,2,3,14],pie=1,golpe={3:1,14:-1},tiro=[16]),
     dict(cuerpo=[0,1,2,3,4,17],pie=1,golpe={2:1,3:-1},tiro=[15]),
     dict(cuerpo=[0,1,2,13,16],pie=1,golpe={2:1,16:-1},tiro=[17]),
     dict(cuerpo=[0,1,2,13,14,18],pie=1,golpe={2:1,13:-1},tiro=[15,16,17]),
     dict(cuerpo=[0,1,12,13,18],pie=1,golpe={18:1,12:-1},tiro=[14,15,16])]
class Dibujos:
    def __init__(s,b,chr8):
        s.b=b;s.c=chr8;H=s.w(0xc000);s.t=s.w(H+0x2a);s.tw=s.w(0xc004);s.th=s.w(0xc006);s.n=s.th-s.tw
    def r(s,a):return s.b[a-0x8000]
    def w(s,a):return s.r(a)|s.r(a+1)<<8
    def cuadros(s,i):
        a=s.w(s.t+2*i)
        if a<0x8000 or not 0<s.r(a)<12:return []
        o=[]
        for k in range(s.r(a)):
            q=s.w(a+4+2*k)
            if q<0x8000 or s.r(q)>40:return []
            P=set()
            for j in range(s.r(q)):
                y,t,at,x=(s.r(q+1+4*j+z) for z in range(4));y=s8(y);x=s8(x)
                for r in range(8):
                    m=s.c[t*16+r]|s.c[t*16+r+8]
                    for c in range(8):
                        if m>>(7-c)&1:P.add((x+(7-c if at&0x40 else c),y+1+(7-r if at&0x80 else r)))
            o.append(P)
        return o
    def original(s,i):w,h=s.r(s.tw+i),s.r(s.th+i);return(-w,w,-h,h)
def recorte(P,f=.3):
    """caja del dibujo sin filas/columnas casi vacias (patas, colas, puntas)"""
    r=[]
    for e in(0,1):
        c={}
        for p in P:c[p[e]]=c.get(p[e],0)+1
        m=max(c.values());v=[k for k in c if c[k]>=f*m];r+=[min(v),max(v)]
    return r
def cajas(b,chr8,L):
    D=Dibujos(b,chr8);J=JUG[L];cuerpo=[];ataque={}
    pie=D.cuadros(J['pie']);y0=min(y for P in pie for x,y in P);y1=max(y for P in pie for x,y in P)
    cu=(-7,7,y0+7,y1-2)
    for i in range(D.n):
        F=[P for P in D.cuadros(i) if P]
        if i in J['cuerpo']:c=cu
        elif not F:c=D.original(i)
        elif i in J['tiro']:
            X=[x for P in F for x,y in P];Y=[y for P in F for x,y in P];c=(min(X)-2,max(X)+2,min(Y)-2,max(Y)+2)
        else:
            R=[recorte(P) for P in F];c=[round(sum(q[k] for q in R)/len(R)) for k in range(4)]
            if c[1]-c[0]>=10:c[0]+=1;c[1]-=1
            if c[3]-c[2]>=10:c[2]+=1;c[3]-=1
            c=tuple(c)
        cuerpo.append(c)
        if i in J['golpe']:
            X=[x for P in F for x,y in P]
            ataque[i]=(0,max(X),y0,y1) if J['golpe'][i]>0 else (min(X),0,y0,y1)
    return cuerpo,ataque
