"""Mide que bytes escribe un parche y si alguno es del juego. Uso: python3 medir_bps.py action52.nes Cheetahmen-NES.bps"""
import sys,os,hashlib
sys.path.insert(0,os.path.join(os.path.dirname(os.path.abspath(__file__)),'..','fuente'))
from parche import volcado,aplicar,voces,con_voces
a=volcado(sys.argv[1]);N=[];r=aplicar(a,open(sys.argv[2],'rb').read(),N);V=voces(a)
print('bytes nuevos',sum(len(x) for _,x in N),'de',len(r))
L=b'\0\0'.join(x for _,x in N)
for o,d in V:print('voz en',hex(o-16),len(d),'bytes; en el parche',sum(d[i:i+8] in L and len(set(d[i:i+8]))>2 for i in range(len(d)-7)),'; en silencio',not any(r[o:o+len(d)]))
print('ROM con voces',hashlib.sha1(con_voces(a,r)).hexdigest(),'sin voces',hashlib.sha1(r).hexdigest())
T={a[i:i+16] for i in range(16+0x180000,len(a),16)};E={k for o,x in N for k in range(o,o+len(x))}
print('bytes de dibujos del volcado escritos en el parche',sum(k in E for i in range(16+0x40000,len(r),16) if r[i:i+16] in T and len(set(r[i:i+16]))>1 for k in range(i,i+16)))
print('tramos de 8 o mas bytes iguales al volcado',sum(len(set(x[i:i+8]))>2 and x[i:i+8] in a for _,x in N for i in range(len(x)-7)))
