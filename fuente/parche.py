#!/usr/bin/env python3
"""Parches BPS. Uso: python3 parche.py action52.nes Cheetahmen.bps Cheetahmen.nes
El parche copia del volcado todo lo que ya existe en el; solo lleva los bytes nuevos.
Las voces de golpe no van en el parche: su sitio queda en ceros (silencio), y aqui se convierten desde el volcado."""
import sys,os,zlib,hashlib
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from voz import voz_dmc
VOZ=[0xf000]*5+[0xfb80]           # donde va la voz convertida en los bancos 0 a 5
PAGINAS=[16,18,20,22,24,26]       # paginas de 16 KB del volcado con esos bancos
CUERPO='1ab28d69739bdd50da544554c7da43dde5939777'   # sha1 del volcado sin los 16 bytes de cabecera
CABECERA=bytes.fromhex('4e45531a604040e80000000000000001')
def volcado(f):
    """Lee el volcado de Action 52 y comprueba que es el correcto. Da igual la cabecera que traiga, o que no traiga."""
    d=open(f,'rb').read();c=d[16:] if d[:4]==b'NES\x1a' else d;h=hashlib.sha1(c).hexdigest()
    if h!=CUERPO:
        raise SystemExit('Este volcado no sirve.\n  archivo:  %s (%d bytes)\n  sha1 sin cabecera:  %s\n  se necesita:        %s'%(f,len(d),h,CUERPO))
    return CABECERA+c
def voces(a):
    """(posicion en la ROM, bytes) de la voz de cada banco, convertida desde el volcado"""
    return [(16+n*0x8000+VOZ[n]-0x8000,voz_dmc(a[16+q*0x4000:16+(q+2)*0x4000],n)) for n,q in enumerate(PAGINAS)]
def con_voces(a,r):
    """pone las voces donde el parche dejo ceros; una ROM sin ese sitio queda igual"""
    r=bytearray(r)
    for o,d in voces(a):
        if not any(r[o:o+len(d)]):r[o:o+len(d)]=d
    return bytes(r)
def sin_voces(a,r):
    r=bytearray(r)
    for o,d in voces(a):
        if r[o:o+len(d)]==d:r[o:o+len(d)]=bytes(len(d))
    return bytes(r)
def _num(out,n):
    while True:
        x=n&0x7f;n>>=7
        if n==0:out.append(0x80|x);return
        out.append(x);n-=1
def bps(a,b,K=8,CORTO=4):
    out=bytearray(b'BPS1');_num(out,len(a));_num(out,len(b));_num(out,0)
    ia={}
    for i in range(len(a)-K,-1,-1):ia[a[i:i+K]]=i
    ic={}
    for i in range(len(a)-CORTO,-1,-1):ic[a[i:i+CORTO]]=i
    iz={a[i:i+16]:i for i in range(len(a)-16,15,-16)}       # losas: si una esta en el volcado se copia hasta el final
    ib={};pos=0;ini=0;sa=0;sb=0;hechos=0
    def largo(s,q,p):
        n=0;m=len(b)-p;t=len(s)
        while n<m and q+n<t and s[q+n]==b[p+n]:n+=1
        return n
    def lit():
        if pos>ini:_num(out,(pos-ini-1)<<2|1);out.extend(b[ini:pos])
    while pos<len(b):
        while hechos+K<=pos:ib.setdefault(b[hechos:hechos+K],hechos);hechos+=1
        # seguir con el mismo desplazamiento tras un hueco corto
        q=sa+(pos-ini);n=largo(a,q,pos) if q<len(a) else 0;mejor=(n,2,q) if n>=CORTO else (0,)
        k=b[pos:pos+K]
        if k in ia:
            n=largo(a,ia[k],pos)
            if n>mejor[0]+K//2:mejor=(n,2,ia[k])
        if k in ib:
            n=largo(b,ib[k],pos)
            if n>mejor[0]+K//2:mejor=(n,3,ib[k])
        if not mejor[0] and b[pos:pos+CORTO] in ic:
            q=ic[b[pos:pos+CORTO]];n=largo(a,q,pos);mejor=(n,2,q) if n>=CORTO else mejor
        if not mejor[0]:
            z=(pos-16)%16;q=iz.get(b[pos-z:pos-z+16])
            if q is not None and z:mejor=(largo(a,q+z,pos),2,q+z)
        if not mejor[0]:pos+=1;continue
        n,t,q=mejor;s=a if t==2 else b
        while pos>ini and q>0 and s[q-1]==b[pos-1]:pos-=1;q-=1;n+=1
        lit();_num(out,(n-1)<<2|t);d=q-(sa if t==2 else sb);_num(out,abs(d)<<1|(d<0))
        if t==2:sa=q+n
        else:sb=q+n
        pos+=n;ini=pos
    lit()
    for x in(a,b):out+=zlib.crc32(x).to_bytes(4,'little')
    out+=zlib.crc32(bytes(out)).to_bytes(4,'little');return bytes(out)
def aplicar(a,p,nuevos=None):
    if p[:4]!=b'BPS1' or zlib.crc32(p[:-4])!=int.from_bytes(p[-4:],'little'):raise SystemExit('Parche danado.')
    if zlib.crc32(a)!=int.from_bytes(p[-12:-8],'little'):raise SystemExit('El volcado no es el que espera el parche.')
    i=4
    def num():
        nonlocal i
        d=0;s=1
        while True:
            x=p[i];i+=1;d+=(x&0x7f)*s
            if x&0x80:return d
            s<<=7;d+=s
    num();num();m=num();i+=m;o=bytearray();sa=sb=0
    while i<len(p)-12:
        v=num();t=v&3;n=(v>>2)+1
        if t==0:o+=a[len(o):len(o)+n]
        elif t==1:
            if nuevos is not None:nuevos.append((len(o),p[i:i+n]))
            o+=p[i:i+n];i+=n
        else:
            d=num();d=-(d>>1) if d&1 else d>>1
            if t==2:sa+=d;o+=a[sa:sa+n];sa+=n
            else:
                sb+=d
                for _ in range(n):o.append(o[sb]);sb+=1
    if zlib.crc32(o)!=int.from_bytes(p[-8:-4],'little'):raise SystemExit('Resultado incorrecto.')
    return bytes(o)
if __name__=='__main__':
    if len(sys.argv)!=4:raise SystemExit('Uso: python parche.py action52.nes Cheetahmen-NES.bps Cheetahmen.nes')
    a,p,s=sys.argv[1:];v=volcado(a);r=con_voces(v,aplicar(v,open(p,'rb').read()));open(s,'wb').write(r)
    print('Listo: %s, %d bytes, sha1 %s'%(s,len(r),hashlib.sha1(r).hexdigest()))
