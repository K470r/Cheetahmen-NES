"""Ensamblador 6502 minimo, sin dependencias. Una instruccion por linea; ';' comenta.
Etiquetas 'nombre:', '.byte a,b', '.word a', expresiones con + - < > y simbolos."""
import re
_T="""adc 69 65 75 - 6d 7d 79 61 71 -|and 29 25 35 - 2d 3d 39 21 31 -|asl - 06 16 - 0e 1e - - - 0a
cmp c9 c5 d5 - cd dd d9 c1 d1 -|cpx e0 e4 - - ec - - - - -|cpy c0 c4 - - cc - - - - -|dec - c6 d6 - ce de - - - -
eor 49 45 55 - 4d 5d 59 41 51 -|inc - e6 f6 - ee fe - - - -|lda a9 a5 b5 - ad bd b9 a1 b1 -|ldx a2 a6 - b6 ae - be - - -
ldy a0 a4 b4 - ac bc - - - -|lsr - 46 56 - 4e 5e - - - 4a|ora 09 05 15 - 0d 1d 19 01 11 -|rol - 26 36 - 2e 3e - - - 2a
ror - 66 76 - 6e 7e - - - 6a|sbc e9 e5 f5 - ed fd f9 e1 f1 -|sta - 85 95 - 8d 9d 99 81 91 -|stx - 86 - 96 8e - - - - -
sty - 84 94 - 8c - - - - -|bit - 24 - - 2c - - - - -|jmp - - - - 4c - - - - -|jsr - - - - 20 - - - - -"""
_M=['imm','zp','zpx','zpy','abs','absx','absy','indx','indy','acc']
OPS={}
for e in re.split(r'[|\n]',_T):
    p=e.split();OPS[p[0]]={m:int(c,16) for m,c in zip(_M,p[1:]) if c!='-'}
IMP=dict(brk=0,clc=0x18,cld=0xd8,cli=0x58,clv=0xb8,dex=0xca,dey=0x88,inx=0xe8,iny=0xc8,nop=0xea,pha=0x48,php=8,pla=0x68,plp=0x28,
 rti=0x40,rts=0x60,sec=0x38,sed=0xf8,sei=0x78,tax=0xaa,tay=0xa8,tsx=0xba,txa=0x8a,txs=0x9a,tya=0x98)
BR=dict(bpl=0x10,bmi=0x30,bvc=0x50,bvs=0x70,bcc=0x90,bcs=0xb0,bne=0xd0,beq=0xf0)
def assemble(src,org,sym=None):
    """Devuelve (bytes, simbolos)."""
    S=dict(sym or {});lines=[]
    for n,l in enumerate(src.split('\n')):
        l=l.split(';')[0].strip()
        while True:
            m=re.match(r'(\w+):\s*',l)
            if not m:break
            lines.append((n,'label',m.group(1)));l=l[m.end():]
        m=re.match(r'(\w+)\s*=\s*(.+)$',l)
        if m:lines.append((n,'set',m.group(1),m.group(2)));continue
        if l:
            p=l.split(None,1);lines.append((n,'op',p[0].lower(),p[1].strip() if len(p)>1 else ''))
    def ev(x,strict,pc):
        x=x.strip()
        if x[:1]=='<':return ev(x[1:],strict,pc)&255
        if x[:1]=='>':return ev(x[1:],strict,pc)>>8&255
        t=0;sg=1
        for tok in re.findall(r'\$[0-9a-fA-F]+|%[01]+|\w+|[+\-*]',x):
            if tok=='+':sg=1;continue
            if tok=='-':sg=-1;continue
            if tok=='*':v=pc
            elif tok[0]=='$':v=int(tok[1:],16)
            elif tok[0]=='%':v=int(tok[1:],2)
            elif tok.isdigit():v=int(tok)
            elif tok in S:v=S[tok]
            elif strict:raise KeyError(tok)
            else:v=0x8000
            t+=sg*v;sg=1
        return t
    size={}
    for ps in range(4):
        strict=ps==3;pc=org;out=bytearray()
        for i,L in enumerate(lines):
            if L[1]=='label':S[L[2]]=pc;continue
            if L[1]=='set':S[L[2]]=ev(L[3],strict,pc);continue
            op,a=L[2],L[3];b=[]
            if op=='.byte':b=[ev(x,strict,pc)&255 for x in a.split(',')]
            elif op=='.word':
                for x in a.split(','):v=ev(x,strict,pc);b+=[v&255,v>>8]
            elif op in IMP and not a:b=[IMP[op]]
            elif op in BR:
                d=ev(a,strict,pc)-pc-2
                if strict and not -128<=d<=127:raise ValueError('salto largo '+a)
                b=[BR[op],d&255]
            else:
                T=OPS[op];x=a.replace(' ','');lo=x.lower()
                if lo in('','a'):b=[T['acc']]
                elif x[0]=='#':b=[T['imm'],ev(x[1:],strict,pc)&255]
                elif op=='jmp' and x[0]=='(':v=ev(x[1:-1],strict,pc);b=[0x6c,v&255,v>>8]
                elif lo.endswith(',x)'):b=[T['indx'],ev(x[1:-3],strict,pc)]
                elif lo.endswith('),y'):b=[T['indy'],ev(x[1:-3],strict,pc)]
                else:
                    ix=''
                    if lo[-2:] in(',x',',y'):ix=lo[-1];x=x[:-2]
                    v=ev(x,strict,pc)
                    if 0<=v<256 and 'zp'+ix in T and size.get(i)!=3:b=[T['zp'+ix],v]
                    else:b=[T['abs'+ix],v&255,v>>8]
            size[i]=max(size.get(i,0),len(b)) if op not in('.byte','.word') else len(b)
            out+=bytes(b);pc+=len(b)
    return bytes(out),S
