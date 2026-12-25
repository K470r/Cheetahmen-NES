"""Final del juego: ocho escenas fijas con texto, en el banco 7, que en la version anterior solo tenia el arranque.
escenas.json lleva mis dibujos (laboratorio, capsula, isla...) y los textos. Los personajes, las letras y la musica no estan
aqui: se copian del volcado al construir la ROM."""
import json,os,zlib,base64
from asm6502 import assemble
AQUI=os.path.dirname(os.path.abspath(__file__))
s8=lambda x:x-256 if x>127 else x
class Etapa:
    """dibujos de personaje de una etapa"""
    def __init__(s,r,L):
        s.b=r.b[L];s.chr=r.chr[(L+1)*0x2000:(L+2)*0x2000];s.t=s.w(s.w(0xc000)+0x2a)
    def r(s,a):return s.b[a-0x8000]
    def w(s,a):return s.r(a)|s.r(a+1)<<8
    def cuadro(s,i,k):
        q=s.w(s.w(s.t+2*i)+4+2*k)
        return [(s8(s.r(q+1+4*j)),s.r(q+2+4*j),s.r(q+3+4*j),s8(s.r(q+4+4*j))) for j in range(s.r(q))]
class Escena:
    def __init__(s):s.c=[[bytes(16)]*32 for _ in range(30)];s.a=[[0]*16 for _ in range(15)];s.o=[]
def codificar(C,pals,forza={}):
    """de colores de la NES a losas y atributos: cada bloque de 16x16 tiene que caber en una paleta"""
    e=Escena()
    for by in range(15):
        for bx in range(16):
            S={C[(by*16+j)*256+bx*16+i] for j in range(16) for i in range(16)}
            k=[i for i,q in enumerate(pals) if S<=set(q) and forza.get((bx,by),i)==i]
            if not k:raise SystemExit('final: el bloque %d,%d no cabe en una paleta'%(bx,by))
            q=pals[k[0]];e.a[by][bx]=k[0]
            for ty in(0,1):
                for tx in(0,1):
                    b=bytearray(16)
                    for y in range(8):
                        for x in range(8):
                            v=q.index(C[(by*16+ty*8+y)*256+bx*16+tx*8+x]);b[y]|=(v&1)<<7-x;b[8+y]|=(v>>1)<<7-x
                    e.c[by*2+ty][bx*2+tx]=bytes(b)
    return e
def letras(r):
    """la fuente del menu del juego, sin tocar; la coma es mia"""
    F={chr(i):bytes(r.chr[i*16:i*16+16]) for i in range(0x20,0x5b)}
    F[',']=bytes(8)+bytes([0,0,0,0,0x18,0x18,0x30,0]);return F
# letras propias para la ultima escena, donde el negro es otro numero de color; filas de 5 puntos
MIAS=dict(I='11111 00100 00100 00100 00100 00100 11111',F='11111 10000 10000 11110 10000 10000 10000',D='11110 10001 10001 10001 10001 10001 11110',
 A='01110 10001 10001 11111 10001 10001 10001',N='10001 11001 11101 10111 10011 10001 10001',G='01111 10000 10000 10011 10001 10001 01111',
 E='11111 10000 10000 11110 10000 10000 11111',R='11110 10001 10001 11110 10100 10010 10001',V='10001 10001 10001 10001 10001 01010 00100',
 T='11111 00100 00100 00100 00100 00100 00100',U='10001 10001 10001 10001 10001 10001 01110',S='01111 10000 10000 01110 00001 00001 11110',
 H='10001 10001 10001 11111 10001 10001 10001',C='01110 10001 10000 10000 10000 10001 01110',M='10001 11011 10101 10101 10001 10001 10001',
 W='10001 10001 10001 10101 10101 11011 10001',L='10000 10000 10000 10000 10000 10000 11111',B='11110 10001 10001 11110 10001 10001 11110',
 Y='10001 10001 01010 00100 00100 00100 00100')
MIAS[' ']=' '.join(['00000']*7);MIAS['.']=' '.join(['00000']*5+['01100']*2);MIAS[',']=' '.join(['00000']*4+['01100','01100','01000'])
def propia(ch,z=1):
    """letra de 8x8 por z: cuerpo de 7 puntos, blanco (2) con sombra amarilla (3) sobre negro (1)"""
    f=MIAS[ch].split();n=8*z
    d=lambda x,y:0<=y<7 and 0<=x<7 and f[y][min(4,x*5//7)]=='1' if z==1 else 0<=y//2<7 and 0<=x//3<5 and f[y//2][x//3]=='1'
    v=[[2 if d(x,y) else 3 if d(x-1,y) or (z>1 and (d(x-1,y-1) or d(x,y-1))) else 1 for x in range(n)] for y in range(n)]
    o=[]
    for ty in range(z):
        for tx in range(z):
            b=bytearray(16)
            for y in range(8):
                for x in range(8):
                    q=v[ty*8+y][tx*8+x];b[y]|=(q&1)<<7-x;b[8+y]|=(q>>1)<<7-x
            o.append(bytes(b))
    return o
def grande(e,y,t,pal):
    x=(32-2*len(t))//2
    for i,ch in enumerate(t):
        for j,b in enumerate(propia(ch,2)):e.c[y+j//2][x+2*i+j%2]=b
        e.a[y>>1][(x+2*i)>>1]=e.a[y>>1][(x+2*i+1)>>1]=pal
def collar():
    t=["11111111","12111121","11111111"]+["00000000"]*5
    return bytes(sum((int(f[x])>>p&1)<<7-x for x in range(8)) for p in(0,1) for f in t)
def componer(r):
    D=json.load(open(os.path.join(AQUI,'escenas.json')));E={L:Etapa(r,L) for L in range(6)};R=[]
    for n,d in enumerate(D):
        C=bytearray(zlib.decompress(base64.b64decode(d['dibujo'])))
        # personajes que van en el fondo (ahi no caben como sprites): se ponen en la cuadricula de 8x8 con el orden de
        # colores de su paleta, y asi cada losa es la del volcado, sin retocar
        pon={};forza={}
        for L,i,k,x,y,col,gira in d['en_fondo']:
            fr=E[L].cuadro(i,k);b=max(q[0] for q in fr)+9;pal=[q[1:] for q in d['fondo']].index(col)
            X0=x+min(q[3] for q in fr);mueve=-(X0%8) if X0%8<=4 else 8-X0%8
            for dy,t,at,dx in reversed(fr):
                X=x+mueve+dx;Y=y-b+dy+1;assert X%8==0 and Y%8==0 and not at&0xc0,'el personaje no cae en la cuadricula'
                pon[Y//8,X//8]=bytes(E[L].chr[t*16:t*16+16]);forza[X//16,Y//16]=pal
                for f in range(8):C[(Y+f)*256+X:(Y+f)*256+X+8]=bytes([d['fondo'][0][0]])*8
        e=codificar(C,d['fondo'],forza);F=letras(r)
        for (f,c),t in pon.items():e.c[f][c]=t
        e.p=sum(d['fondo'],[]);e.sp=d['sprites']
        for L,i,k,x,y,pal,gira in d['actores']:
            fr=E[L].cuadro(i,k);b=max(q[0] for q in fr)+9
            for dy,t,at,dx in fr:e.o.append((y-b+dy+1,bytes(E[L].chr[t*16:t*16+16]),(at&0xc0)^(0x40 if gira else 0)|pal,x+(-dx-8 if gira else dx)))
        if n==3:
            for x,y in((50,59),(192,49)):
                for q in(0,1):e.o.insert(0,(y,collar(),3|0x40*q,x+8*q))
        T=d['texto'];ult=n==len(D)-1
        if ult:F={k:propia(k)[0] for k in MIAS}
        for i,t in enumerate(T):
            x0=(32-len(t))//2
            for j,ch in enumerate(t):
                if ch!=' ' or ult:e.c[19+2*i][x0+j]=F[ch]
                e.a[(19+2*i)>>1][(x0+j)>>1]=3
        if ult:grande(e,26,'THE END',3)
        L=[0]*248
        for y,_,_,_ in e.o:
            for k in range(8):L[y+k]+=1
        assert len(e.o)<=64 and max(L)<=8,'demasiados sprites en la escena %d'%(n+1)
        R.append(e)
    return R
def empacar(R,paginas):
    """reparte las losas en paginas de 4 KB: el fondo de cada escena en una y sus sprites en una"""
    J=[]
    for n,e in enumerate(R):
        J.append((n,'f',frozenset(c for f in e.c for c in f)));J.append((n,'s',frozenset(p for _,p,_,_ in e.o)))
    J=[j for j in J if j[2]];J.sort(key=lambda j:-len(j[2]));mejor=[None]
    P=[set() for _ in range(paginas)];sitio={}
    def prueba(i):
        if i==len(J):return True
        n,q,S=J[i];vistos=set()
        for k in sorted(range(paginas),key=lambda k:len(S-P[k])):
            if len(P[k]|S)>256 or (not P[k] and 'v' in vistos):continue
            if not P[k]:vistos.add('v')
            nuevo=S-P[k];P[k]|=nuevo;sitio[n,q]=k
            if prueba(i+1):return True
            P[k]-=nuevo
        return False
    if not prueba(0):raise SystemExit('final: las losas no caben en %d paginas'%paginas)
    return [sorted(p) for p in P],sitio
# ---------------------------------------------------------------- programa del final, en el banco 7
MAPAS=0x8400;OAMS=0xa400
MOTOR=(0xb7a0,0xbec6);CANCION=(0xdfb0,0xe84f)   # reproductor y cancion, tal como estan en el banco de la etapa 2
MAYOR=0xbf00;HUECO5=0xf010
ESPERA=480
def final(r):
    B=7;R=componer(r);P,sitio=empacar(R,6);G0=26   # paginas de 4 KB libres de los bancos 13 a 15
    for k,p in enumerate(P):
        o=(G0+k)*0x1000;assert all(v==0xff for v in r.chr[o:o+0x1000]);d=b''.join(p);r.chr[o:o+len(d)]=d
    oam=b'';po=[];cu=[];pal=b''
    for n,e in enumerate(R):
        k=sitio[n,'f'];T={t:i for i,t in enumerate(P[k])}
        m=bytes(T[c] for f in e.c for c in f)
        m+=bytes(sum((e.a[y*2+q//2][x*2+q%2] if y*2+q//2<15 else 0)<<2*q for q in range(4)) for y in range(8) for x in range(8))
        r.poner(B,MAPAS+n*1024,m)
        po.append(OAMS+len(oam));cu.append(len(e.o)*4&255)
        if e.o:
            U={t:i for i,t in enumerate(P[sitio[n,'s']])}
            oam+=b''.join(bytes([y-1,U[t],at,x&255]) for y,t,at,x in e.o)
        u=e.p[0];pal+=bytes(u if i%4==0 else v for i,v in enumerate(e.p))+bytes(u if i%4==0 else v for i,v in enumerate(e.sp))
    r.poner(B,OAMS,oam);PAL=OAMS+len(oam);r.poner(B,PAL,pal)
    # musica: el motor y la cancion del juego se copian enteros
    et2=bytes(r.b[1])
    a,b=MOTOR;r.poner(B,a,et2[a-0x8000:b-0x8000]);a,b=CANCION;r.poner(B,a,et2[a-0x8000:b-0x8000])
    # version triunfal: la misma cancion en fa mayor. Cambia solo la tabla de notas: la b -> la, re b -> re, mi b -> mi, sol b -> sol
    cab=b''.join(bytes([v&255,v>>8]) for v in [MAYOR+16,MAYOR+16,MAYOR+40,MAYOR+40]*2);t=b''
    for i in range(72):
        n=(9+i)%12;n=i+(1 if n in(8,1,3,6) else 0);v=round(1789773/(16*55*2**(n/12)))-1;t+=bytes([v&255,v>>8])
    r.poner(B,MAYOR,cab+t)
    nota=lambda s:round(1789773/(32*440*2**((s-69)/12)))-1
    bajo=[nota(s) for s in(41,41,45,48,41,45,48,41)]
    by=lambda v:'.byte '+','.join(str(x&255) for x in v)
    g=lambda n,q:G0+sitio.get((n,q),5)
    S=r.asm(B,0x8100,"""
e_n=$10
e_f=$11
e_t=$12
e_niv=$14
e_act=$15
e_pad=$16
e_ant=$17
e_p=$18
e_mus=$1a
e_may=$1b
e_paso=$1c
e_d=$1d
e_x=$1e
e_nue=$1f
pal=$0700
inicio: sei
 cld
 ldx #$ff
 txs
 lda #0
 sta $2000
 sta $2001
 sta $4015
 sta $4010
 tax
borra: sta $00,x
 sta $0100,x
 sta $0200,x
 sta $0300,x
 sta $0400,x
 sta $0500,x
 sta $0600,x
 sta $0700,x
 inx
 bne borra
 lda #$12        ; graficos en dos paginas de 4 KB
 ldx #0
 jsr mapa
 bit $2002
v1: bit $2002
 bpl v1
v2: bit $2002
 bpl v2
 jsr cancion
 inc e_mus
 lda #$88
 sta $2000
escena: ldy e_n
 lda gfondo,y
 ldx #1
 jsr mapa
 ldy e_n
 lda gspr,y
 ldx #2
 jsr mapa
 lda e_n
 asl a
 asl a
 clc
 adc #>MAPAS
 sta e_p+1
 ldy #0
 sty e_p
 lda $2002
 lda #$20
 sta $2006
 sty $2006
 ldx #4
copia: lda (e_p),y
 sta $2007
 iny
 bne copia
 inc e_p+1
 dex
 bne copia
 lda #$f8        ; sprites
limpia: sta $0200,y
 iny
 bne limpia
 ldx e_n
 lda oambajo,x
 sta e_p
 lda oamalto,x
 sta e_p+1
 lda oamn,x
 sta e_x
 lda hay,x
 beq colores
sprites: lda (e_p),y
 sta $0200,y
 iny
 cpy e_x
 bne sprites
colores: lda e_n
 asl a
 asl a
 asl a
 asl a
 asl a
 tay
 ldx #0
cpal: lda PAL,y
 sta pal,x
 iny
 inx
 cpx #32
 bne cpal
 lda e_n
 cmp #7
 bne aparece
 jsr triunfal
aparece: lda #1
 sta e_act
sube: ldx #5
 jsr cuadros
 inc e_niv
 lda e_niv
 cmp #4
 bne sube
 lda #<ESPERA
 sta e_t
 lda #>ESPERA
 sta e_t+1
 ldx #40          ; que un boton apretado de antes no se salte la escena
 jsr cuadros
espera: ldx #1
 jsr cuadros
 lda e_n
 cmp #7
 beq ultima
 lda e_nue
 and #$d0         ; A, B o Start
 bne sigue
 lda e_t
 bne baja1
 dec e_t+1
 bmi sigue
baja1: dec e_t
 jmp espera
ultima: lda e_nue
 and #$10         ; THE END se queda hasta Start
 beq espera
sigue: ldx #5
 jsr cuadros
 dec e_niv
 bne sigue
 ldx #5
 jsr cuadros
 lda #0
 sta e_act
 ldx #2
 jsr cuadros
 inc e_n
 lda e_n
 cmp #8
 beq salir
 jmp escena
salir: lda #0
 sta $2000
 sta $2001
 sta $4015
 lda #2           ; graficos de 8 KB, como en el resto del juego
 ldx #0
 jsr mapa
 lda #0
 jmp $ffe1
; espera X cuadros y lee los dos mandos
cuadros: lda e_f
cq: cmp e_f
 beq cq
 dex
 bne cuadros
 lda e_pad
 sta e_ant
 lda #1
 sta $4016
 lda #0
 sta $4016
 ldx #8
lee: lda $4016
 and #3
 cmp #1
 rol e_pad
 lda $4017
 and #3
 cmp #1
 rol e_x
 dex
 bne lee
 lda e_pad
 ora e_x
 sta e_pad
 lda e_ant
 eor #$ff
 and e_pad
 sta e_nue
 rts
; registro X del MMC1 = A
mapa: ldy #5
m1: cpx #1
 beq m2
 bcs m3
 sta $8000
 jmp m4
m2: sta $a000
 jmp m4
m3: sta $c000
m4: lsr a
 dey
 bne m1
 rts
cancion: ldx #<tabla
 ldy #>tabla
 lda #7
 jsr $b7b5
 ldx #<tabla
 ldy #>tabla
 lda #7
 jsr $b7ae
 lda #0
 jmp $b7a0
; empieza la cancion de nuevo en mayor y la adelanta en silencio hasta la melodia
triunfal: lda #0
 sta e_mus
 inc e_may
 jsr cancion
 lda #0
 sta $4015
 ldx #3           ; 3 x 255 pasos: la melodia entra en el 768
ad1: stx e_x
 lda #255
 sta e_t
 jsr adelanta
 ldx e_x
 dex
 bne ad1
 lda #$ff         ; la primera nota otra vez, ya con sonido
 sta $0484
 sta $0485
 sta $0486
 lda #$0f
 sta $4015
 inc e_mus
 rts
adelanta: lda #1
 sta $0390
 jsr $bcb9
 dec e_t
 bne adelanta
 rts
; notas: tabla del juego o la mayor
tono: lda e_may
 bne tmay
 lda $be15,x
 sta $2e
 lda $be16,x
 sta $2f
 rts
tmay: lda MAYOR,x
 sta $2e
 lda MAYOR+1,x
 sta $2f
 rts
nmi: pha
 txa
 pha
 tya
 pha
 lda e_act
 beq apagada
 lda $2002
 lda #0
 sta $2003
 lda #2
 sta $4014
 lda #$3f
 sta $2006
 ldx #0
 stx $2006
 ldy e_niv
npal: lda pal,x
 sec
 sbc resta,y
 bcs nc
 lda #$0f
nc: sta $2007
 inx
 cpx #32
 bne npal
 lda #0
 sta $2006
 sta $2006
 sta $2005
 sta $2005
 lda #$88
 sta $2000
 lda #$1e
 sta $2001
 bne musica
apagada: sta $2001
musica: lda e_mus
 beq nfin
 lda #1
 sta $0390
 jsr $bcb9
 lda e_may
 beq nfin
 lda e_paso       ; bajo de triangulo mientras la cancion no usa ese canal
 cmp #96
 bcs nfin
 and #7
 tax
 lda bajob,x
 sta $400a
 lda bajoa,x
 sta $400b
 lda #$ff
 ldy e_d
 cpy #20
 bcc nt
 lda #$80
nt: sta $4008
 iny
 cpy #24
 bcc nd
 ldy #0
 inc e_paso
nd: sty e_d
nfin: inc e_f
 pla
 tay
 pla
 tax
 pla
 rti
resta: .byte $40,$30,$20,$10,0
tabla: .word CANCION
"""+"bajob: "+by(bajo)+"\nbajoa: "+by([v>>8 for v in bajo])+"\ngfondo: "+by([g(n,'f') for n in range(8)])+"\ngspr: "+by([g(n,'s') for n in range(8)])
     +"\noambajo: "+by(po)+"\noamalto: "+by([v>>8 for v in po])+"\noamn: "+by(cu)+"\nhay: "+by([len(e.o)>0 for e in R])+"\n",
     sym=dict(MAPAS=MAPAS,PAL=PAL,MAYOR=MAYOR,CANCION=CANCION[0],ESPERA=ESPERA),max=0x300)
    r.asm(B,0x8006,"jmp $%04x"%S['nmi']);r.asm(B,0x801e,"jmp $%04x"%S['inicio']);r.asm(B,0x80c4,"rts")
    r.b[B][0xba7b-0x8000:0xba85-0x8000]=bytes([0x20,S['tono']&255,S['tono']>>8])+b'\xea'*7
    # al vencer al ultimo jefe la etapa 6 pasaba al menu; ahora pasa aqui, y de aqui al menu
    X=r.asm(5,HUECO5,"""
 lda #0
 sta $2000
 sta $2001
 sta $4015
 lda #%d
 jmp $ffe1
"""%(B*2));r.poner(5,0xabda,bytes([0x4c,HUECO5&255,HUECO5>>8]),viejo=bytes([0x4c,0x42,0xa9]))
