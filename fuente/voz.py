"""Convierte la voz original ($F000, tocada por CPU) a DMC de 1 bit."""
from math import tanh,floor
def pcm(b):
    r=lambda a:b[a-0x8000]
    n=r(0xf000)|r(0xf001)<<8;t=r(0xf002);lv=r(0xf004);D=[r(0xf00a+i) for i in range(n)]
    if t==9:return [x&127 for x in D],155.0          # 7 bits directos; ciclos por muestra
    d=(-18,-3,3,18);o=[]
    for x in D:
        for _ in range(4):lv=(lv+d[x&3])&127;o.append(lv);x>>=2
    return o,158.0
# por etapa: ciclos por bit, ganancia, valor de $4010 al golpear y al recibir
VOZ_AJUSTE=[(54,2.5,15,12)]*2+[(54,1.3,15,12)]*2+[(72,1.7,14,11)]*2
CENTRO=44;TOPE=50     # el DAC rinde mas cerca de 0; el limite suave evita recortes
def voz_dmc(b,n):
    ciclos,gan,_,_=VOZ_AJUSTE[n]
    s,c=pcm(b);med=sum(s)/len(s);m=int(len(s)*c/ciclos);x=[]
    for i in range(m):
        t=i*ciclos/c;k=int(t);f=t-k;a=s[min(k,len(s)-1)];z=s[min(k+1,len(s)-1)]
        v=min(127,max(0,tanh((a+(z-a)*f-med)*gan/TOPE)*TOPE+CENTRO))
        x.append(floor(v*1048576+.5)/1048576)          # redondeado: tanh varia en el ultimo digito entre programas, y aplicar.html debe dar lo mismo
    x+=[max(0,CENTRO-2*i) for i in range(24)]          # termina en 0: ruido y triangulo no quedan atenuados
    x+=[0]*((-(len(x)-8))%128)                         # largo 16n+1 bytes
    # busqueda por haz corta: minimiza el error suavizado
    H=[(0.0,0,0.0,None)]
    for v in x:
        N={}
        for e,l,g,h in H:
            for q in(1,0):
                l2=l+2 if q else l-2
                if not 0<=l2<=127:l2=l
                g2=g*.6+(l2-v)*.4;e2=e+g2*g2+.05*(l2-v)**2
                k=(l2,round(g2))
                if k not in N or N[k][0]>e2:N[k]=(e2,l2,g2,(q,h))
        H=sorted(N.values(),key=lambda z:z[0])[:12]
    h=H[0][3];bits=[]
    while h:bits.append(h[0]);h=h[1]
    bits.reverse();out=bytearray()
    for i in range(0,len(bits),8):out.append(sum(q<<k for k,q in enumerate(bits[i:i+8])))
    assert len(out)%16==1 and len(out)<=4081,len(out)
    return bytes(out)
