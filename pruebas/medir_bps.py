import sys,hashlib;sys.path.insert(0,'/mnt/project-files/cheetahmen/fuente')
from parche import aplicar
a=open(sys.argv[1],'rb').read();p=open(sys.argv[2],'rb').read();N=[];r=aplicar(a,p,N)
assert r==open(sys.argv[3],'rb').read()
print('entrada',hashlib.sha1(a).hexdigest(),'sin cabecera',hashlib.sha1(a[16:]).hexdigest(),'salida',hashlib.sha1(r).hexdigest())
t=sum(len(x) for _,x in N);g=0
for o,x in N:
  c=[0]*len(x)
  for i in range(len(x)-7):
    if x[i:i+8] in a and len(set(x[i:i+8]))>2:
      for k in range(8):c[i+k]=1
  g+=sum(c)
voz=[(o,len(x)) for o,x in N if len(x)>380]
print('bytes nuevos',t,'de',len(r),'| que ya estan en el volcado (8+ seguidos)',g,'| bloques grandes',[(hex(o-16),n) for o,n in voz])
