#!/usr/bin/env python3
"""Genera las ROM de Cheetahmen a partir del volcado propio de Action 52.
Uso: python3 construir.py action52.nes carpeta_salida
Escribe tres ROM con su parche BPS desde el volcado:
 1 separado          solo el juego 52, en MMC1, con la jugabilidad original
 2 diagonal-musica   + camina en diagonal, + la musica no se corta al golpear, + B golpea y A salta
 3 completo          + zonas de golpe nuevas, texto de Apolo, Start omite la introduccion,
                      etapa 1 sin barreras invisibles, vida, vidas y puntaje en pantalla,
                      escrituras a la pantalla en su sitio"""
import sys,os,hashlib,re
sys.path.insert(0,os.path.dirname(os.path.abspath(__file__)))
from asm6502 import assemble
from parche import bps,volcado,aplicar,con_voces,sin_voces,VOZ
from final import final
# banco nuevo de 32 KB -> pagina original de 16 KB (par)
BANCOS=[16,18,20,22,24,26,28]
INTRO=6
# banco CHR nuevo de 8 KB -> original
CHRS=[0,46,47,48,49,50,51,52,53,54,55,56,59]
class Rom:
    def __init__(s,archivo):
        d=volcado(archivo)
        p=d[16:16+0x180000];c=d[16+0x180000:]
        s.b=[bytearray(p[o*0x4000:(o+2)*0x4000]) for o in BANCOS]+[bytearray(b'\xff'*0x8000)]
        s.chr=bytearray(b''.join(c[k*0x2000:(k+1)*0x2000] for k in CHRS)).ljust(0x20000,b'\xff')
        s.usado=[set() for _ in s.b]
    def poner(s,b,dir,datos,viejo=None,parche=True):
        o=dir-0x8000
        if viejo is not None and bytes(s.b[b][o:o+len(viejo)])!=viejo:
            raise SystemExit('banco %d $%04X: se esperaba %s y hay %s'%(b,dir,viejo.hex(),s.b[b][o:o+len(viejo)].hex()))
        z=set(range(o,o+len(datos)))
        if z&s.usado[b]:raise SystemExit('banco %d $%04X: dos parches se pisan'%(b,dir))
        s.usado[b]|=z;s.b[b][o:o+len(datos)]=datos
    def asm(s,b,dir,src,sym=None,viejo=None,max=None):
        c,S=assemble(src,dir,sym)
        if max is not None and len(c)>max:raise SystemExit('banco %d $%04X: %d bytes, caben %d'%(b,dir,len(c),max))
        s.poner(b,dir,c,viejo);return S
    def buscar(s,b,patron,n=1):
        """patron hex con '..' comodin; devuelve la(s) direccion(es)."""
        r=re.compile(b''.join(b'.' if x=='..' else re.escape(bytes.fromhex(x)) for x in patron.split()),re.S)
        f=[m.start()+0x8000 for m in r.finditer(bytes(s.b[b]))]
        if len(f)!=n:raise SystemExit('banco %d: %d coincidencias de %s'%(b,len(f),patron))
        return f if n!=1 else f[0]
    def guardar(s,f):
        h=bytes([0x4e,0x45,0x53,0x1a,16,16,0x11,8])+bytes(8)   # NES 2.0, 256 KB PRG, 128 KB CHR, mapper 1, NTSC
        d=h+b''.join(s.b)+s.chr
        open(f,'wb').write(d);print(f,len(d),hashlib.sha1(d).hexdigest());return d
CHRSET=0xffc0   # misma direccion en todos los bancos (zona sin uso)
IRINTRO=0xffb8
def separar(r):
    for n in range(8):
        # zona comun a todos los bancos: arranque, cambio de banco y vectores
        if n==INTRO or n==7: pass
        r.asm(n,0xffd8,"""
arranque: sei
 ldx #$80
 stx $8000       ; reinicia el MMC1: la ultima pagina queda en $C000
 jmp $c000       ; sigue en el banco 7
cambia: sta $e000 ; A = banco*2 -> 32 KB
 lsr a
 sta $e000
 lsr a
 sta $e000
 lsr a
 sta $e000
 lsr a
 sta $e000
 jmp $801e
""",max=0x22)
        r.poner(n,0xfffa,bytes([6,0x80,0xd8,0xff,6,0x80]))
    CAMBIA=0xffe1
    # pone el banco CHR (A = banco*2) por el puerto serie del MMC1
    for n in range(7):
        r.asm(n,CHRSET,"\n".join(["sta $a000"]+[" lsr a\n sta $a000"]*4+[" rts"]))
        # escrituras del mapper 228 -> llamada
        code=bytes(r.b[n]);pag=BANCOS[n]
        for m in re.finditer(rb'\xa9([\x00-\x03])\x8d(.)([\x84-\x87])',code[:0x4000],re.S):
            a=m.group(2)[0]|m.group(3)[0]<<8
            if (a>>6&31)!=pag:continue
            k=(a&15)*4+m.group(1)[0]
            if k not in CHRS:raise SystemExit('CHR %d no previsto'%k)
            r.poner(n,0x8000+m.start(),bytes([0xa9,CHRS.index(k)*2,0x20,CHRSET&255,CHRSET>>8]))
            print('banco %d $%04X CHR %d -> %d'%(n,0x8000+m.start(),k,CHRS.index(k)))
        for m in re.finditer(rb'\xa9(.)\x85\xfe\xa9(.)\x85\xff\xa9(.)\x4c\x12\x80',code[:0x4000],re.S):
            a=m.group(1)[0]|m.group(2)[0]<<8;p=a>>6&31
            r.asm(n,0x8000+m.start(),"lda #0\n sta $4015\n lda #%d\n jmp $%04x"%(BANCOS.index(p)*2,CAMBIA),max=13)  # sin notas colgadas mientras carga
            print('banco %d $%04X salto a banco %d'%(n,0x8000+m.start(),BANCOS.index(p)))
    # arranque en frio: banco 7, $C000
    ser=lambda v,reg:"\n".join(" lda #%d\n sta $%04x"%(v>>i&1,reg) for i in range(5))+"\n"
    r.asm(7,0xc000,"""
 cld
 ldx #$ff
 txs
 lda #0
 sta $2000
 sta $2001
 sta $4015
 lda #$40
 sta $4017
 lda #0
 tax
limpia: sta $00,x
 sta $0100,x
 sta $0200,x
 sta $0300,x
 sta $0400,x
 sta $0500,x
 sta $0600,x
 sta $0700,x
 inx
 bne limpia
"""+ser(14,0xe000)+ser(2,0x8000)+ser(0,0xa000)+"""
 lda #%d
 jmp $%04x
"""%(INTRO*2,CAMBIA))
    # "MAIN MENU" -> "INTRO": vuelve al principio de este cartucho
    # (los demas bancos traen el mismo menu, sin uso, con el mismo salto)
    for n in range(6):
        r.poner(n,r.buscar(n,'4c e8 ff'),bytes([0x4c,IRINTRO&255,IRINTRO>>8]))
        r.asm(n,IRINTRO,"lda #%d\n jmp $%04x"%(INTRO*2,CAMBIA))
    r.poner(0,0xdb1c,b'INTRO    ',viejo=b'MAIN MENU')
# ---------------------------------------------------------------- etapa 2
# RAM libre que usan los parches
RAM="""
d_pad=$07e0
d_y=$07e1
d_f=$07e2
d_t=$07e3
d_mov=$07e4
d_p1=$07e5
d_p2=$07e6
d_a1=$07e7
d_a2=$07e8
d_n=$07e9
d_ptr=$3e
"""
CONTADOR=[0x6e9,0x6ea,0x6ea,0x6eb,0x6eb,0x6ea]   # aviso de voz de cada banco
DIAG=0xfeba
def diagonal(r):
    """El original se queda con la primera direccion que coincide; aqui se atienden todas
    (sin opuestas a la vez) y la animacion avanza una sola vez por paso."""
    for n in range(6):
        S=r.asm(n,DIAG,RAM+"""
 sta d_pad
 ldy #$43
 lda ($26),y
 and #$08
 bne sigue
 lda $0673       ; atacando: no camina
 and #$01
 beq sigue
 rts
sigue: lda #0
 sta d_y
 sta d_mov
otra: ldy #1
 lda ($0e),y
 sta $3e
 iny
 lda ($0e),y
 sta $3f
 ldy d_y
 lda ($3e),y     ; mascara de esta direccion
 tax
 and d_pad
 beq prox
 cpx #4          ; quita tambien la opuesta
 lda #$f3
 bcs vert
 lda #$fc
vert: and d_pad
 sta d_pad
 sty $06db
 tya
 asl a
 pha
 ldy #3
 lda ($0e),y
 sta $3e
 iny
 lda ($0e),y
 sta $3f
 pla
 tay
 lda ($3e),y
 sta $0a
 iny
 lda ($3e),y
 sta $0b
 lda $0492
 sta d_f
 lda $0493
 sta d_t
 jsr salta
 lda d_mov
 beq mira
 lda d_f         ; ya se animo en este paso
 sta $0492
 lda d_t
 sta $0493
 jmp prox
mira: lda $0493
 cmp d_t
 beq prox
 inc d_mov
prox: inc d_y
 ldy #0
 lda ($0e),y
 cmp d_y
 bne otra
fin: rts
salta: jmp ($000a)
""",max=IRINTRO-DIAG)
        for puerto in (0x40,0x42):
            a=r.buscar(n,'ad %02x 03 8d db 06 a0 00 b1 0e'%puerto)
            r.poner(n,a,bytes([0xad,puerto,3,0x4c,DIAG&255,DIAG>>8]))
def musica(r):
    """La voz del golpe la tocaba la CPU en un bucle y la musica esperaba. Ahora la toca el canal DMC."""
    from voz import voz_dmc,VOZ_AJUSTE
    for n in range(6):
        dat=voz_dmc(r.b[n],n);V=VOZ[n];assert V%64==0
        ini=r.buscar(n,'a9 0a 85 d8 a9 f0 85 d9',{0:1,1:1}.get(n,2));ini=ini if isinstance(ini,int) else ini[0]
        r.poner(n,V,dat)
        ev=CONTADOR[n];bucle=r.buscar(n,'f0 e3 48 a9 00 8d')      # BEQ bucle / PHA
        lazo=bucle+2-0x1d
        S=r.asm(n,ini,RAM+"""
voz: ldx #%d         ; rapida: golpeas
 cmp #1
 beq v1
 ldx #%d         ; lenta: te golpean
v1: stx $4010
 lda #0
 sta $%04x
 sta $4011
 lda #$%02x
 sta $4012
 lda #$%02x
 sta $4013
 lda #$0f
 sta $4015
 lda #$1f
 sta $4015
 jmp $%04x
; --- lectura de mandos a prueba del canal DMC (en consola real roba bits) ---
crudo: ldx #1
 stx $4016
 dex
 stx $4016
 ldx #8
cr1: lda $4016
 and #3
 cmp #1
 rol d_p1
 lda $4017
 and #3
 cmp #1
 rol d_p2
 dex
 bne cr1
 rts
mandos: txa
 pha
 lda #4
 sta d_n
 jsr crudo
man1: lda d_p1
 sta d_a1
 lda d_p2
 sta d_a2
 jsr crudo
 lda d_p1
 cmp d_a1
 bne man2
 lda d_p2
 cmp d_a2
 beq man3
man2: dec d_n
 bne man1
man3: ldy $0340
 sty $0341
 ldx d_p1
 jsr botones
 sta $0340
 cmp $0341
 bne man4
 lda #1
 sta $0348
man4: ldy $0342
 sty $0343
 ldx d_p2
 jsr botones
 sta $0342
 cmp $0343
 bne man5
 lda #1
 sta $0349
man5: pla
 tax
 rts
; B golpea y A salta: se cambian los bits 7 y 6
botones: txa
 and #$c0
 beq bot1
 cmp #$c0
 beq bot1
 txa
 eor #$c0
 rts
bot1: txa
 rts
"""%(VOZ_AJUSTE[n][2],VOZ_AJUSTE[n][3],ev,(V-0xc000)//64,(len(dat)-1)//16,lazo),max=0xd3)
        r.poner(n,bucle+2,bytes([0x4c,S['voz']&255,S['voz']>>8]))
        r.poner(n,r.buscar(n,'a0 01 8c 16 40 88 8c 16 40'),bytes([0x4c,S['mandos']&255,S['mandos']>>8]))
        # $4015=$1F repetiria la voz al quitar la pausa
        c=bytes(r.b[n][:0x4000]);k=0
        for m in re.finditer(rb'\xa9\x1f\x8d\x15\x40',c):
            if m.start()+0x8000>bucle+40 or m.start()+0x8000<bucle:r.poner(n,0x8000+m.start(),b'\xa9\x0f');k+=1
        print('banco %d voz %d bytes en $%04X, bucle $%04X, 4015 x%d'%(n,len(dat),V,lazo,k))
# ---------------------------------------------------------------- etapa 3
def mover_dibujo(r,n,sprite,dx):
    """Corre en X todos los cuadros de un sprite (dibujo mal alineado con el cuerpo)."""
    b=r.b[n];w=lambda a:b[a-0x8000]|b[a-0x7fff]<<8
    a=w(w(w(0xc000)+0x2a)+2*sprite)
    for q in sorted({w(a+4+2*k) for k in range(b[a-0x8000])}):
        for j in range(b[q-0x8000]):
            o=q+4+4*j;r.poner(n,o,bytes([(b[o-0x8000]+dx)&255]))
def golpes(r):
    from golpes import cajas
    mover_dibujo(r,3,16,-16)    # Hercules, etapa 4, punetazo a la izquierda
    mover_dibujo(r,4,13,-12)    # Apolo, etapa 5, disparo a la izquierda
    for n in range(6):
        cuerpo,ataque=cajas(r.b[n],r.chr[(n+1)*0x2000:(n+2)*0x2000],n)
        T="".join("C%d: .byte %s\n"%(k,",".join(str(c[k]) if c[k]>=0 else "$%02x"%(c[k]&255) for c in cuerpo)) for k in range(4))
        T+="AT: .byte "+",".join(",".join("$%02x"%(v&255) for v in (i,)+a) for i,a in ataque.items())+"\n"
        d=r.buscar(n,'ad 71 06 8d 01 03 38 e9 01')
        S=r.asm(n,d,"""
g_res=$07c0
g_inv=$07c1
g_i=$07c2
g_mas=$07c3
g_x0=$07c4
g_x1=$07c5
g_y0=$07c6
g_y1=$07c7
g_x=$07c8
g_y=$07c9
g_d=$07ca
g_t=$07cb
g_n=$07cc
 ldx $0671
 dex
 txa
 asl a
 asl a
 asl a
 tax
 stx g_i
 lda $0494,x
 sta g_x
 lda $0495,x
 sta g_y
 lda #0
 sta g_res
 ldy $0491,x
 lda $0498,x
 cmp #$ff
 bne tiro
 lda g_inv
 beq g1
 dec g_inv
g1: lda $0673
 and #$01
 beq cuerpo
 tya             ; atacando: primero el arma
 ldx #%d
g2: cmp AT,x
 beq g3
 dex
 dex
 dex
 dex
 dex
 bpl g2
 bmi cuerpo
g3: lda AT+1,x
 sta g_x0
 lda AT+2,x
 sta g_x1
 lda AT+3,x
 sta g_y0
 lda AT+4,x
 sta g_y1
 lda #%%00000010  ; solo enemigos
 jsr busca
 bcc g4
 inc g_res
 rts
g4: ldx g_i
 ldy $0491,x
cuerpo: lda #%%00011011  ; disparo enemigo, enemigo, premios
 ldx g_inv
 beq g5
 lda #%%00011000  ; recien golpeado: solo premios
g5: jsr caja
 bcc g6
 pha             ; X = objeto tocado
 lda $0498,x
 and #7
 cmp #2
 bcs g7
 lda #20
 sta g_inv
g7: pla
 sec
g6: rts
tiro: lda #%%00000010
caja: pha
 lda C0,y
 sta g_x0
 lda C1,y
 sta g_x1
 lda C2,y
 sta g_y0
 lda C3,y
 sta g_y1
 pla
busca: sta g_mas
 ldx #0
 stx g_n
b1: inc g_n
 cpx g_i
 beq no
 lda $0498,x
 cmp #$ff
 beq no
 and #7
 tay
 lda BIT,y
 and g_mas
 beq no
 ldy $0491,x
 lda $0494,x
 sec
 sbc g_x
 jsr lejos
 bcs no
 clc
 adc C0,y
 sta g_t
 lda g_x1
 jsr menos
 bmi no
 lda g_d
 clc
 adc C1,y
 sec
 sbc g_x0
 bvc b2
 eor #$80
b2: bmi no
 lda $0495,x
 sec
 sbc g_y
 jsr lejos
 bcs no
 clc
 adc C2,y
 sta g_t
 lda g_y1
 jsr menos
 bmi no
 lda g_d
 clc
 adc C3,y
 sec
 sbc g_y0
 bvc b3
 eor #$80
b3: bmi no
 lda g_n
 sec
 rts
no: txa
 clc
 adc #8
 tax
 lda g_n
 cmp $0490
 bcs b4
 jmp b1
b4: lda #0
 clc
 rts
; A = distancia con signo; C=1 si pasa de 80
lejos: sta g_d
 bcs l1
 cmp #176
 lda #0
 rol a
 eor #1
 bcc l2
l1: cmp #80
 lda #0
 rol a
l2: lsr a
 lda g_d
 rts
menos: sec
 sbc g_t
 bvc m1
 eor #$80
m1: ora #0
 rts
BIT: .byte 1,2,4,8,16,32,64,128
"""%(5*len(ataque)-5)+T,max=456)
        k=r.buscar(n,'68 a8 ad 73 06 29 01 f0 0d ad 71 06 c9 01 d0 09 ad 55 03 4c')
        w=lambda a:r.b[n][a-0x8000]|r.b[n][a-0x7fff]<<8
        dano,mata=w(k+23),w(k+44)
        assert r.b[n][k+43-0x8000]==0x4c
        r.asm(n,k+2,"lda $07c0\n beq h1\n jmp $%04x\nh1: jmp $%04x"%(mata,dano),max=20)
def texto_apolo(r):
    """A los graficos de la presentacion de Apolo les falta el alfabeto; se copia del de Hercules."""
    o=CHRS.index(52)*0x2000;d=CHRS.index(53)*0x2000
    for mitad in(0,0x1000):
        for t in range(0xe0,0x100):
            k=mitad+t*16;assert not any(r.chr[d+k:d+k+16])
            r.chr[d+k:d+k+16]=r.chr[o+k:o+k+16]
# ---------------------------------------------------------------- etapa 4
LIBRE=0xff53         # detras de la rutina diagonal, en las seis etapas
def saltar(r):
    """Start omite la introduccion y tambien el texto que presenta a cada Cheetahman."""
    a=r.buscar(INTRO,'4c 03 82 18 82 ae 82')
    r.asm(INTRO,0xf000,"""
visto=$06f0         ; 1 cuando Start ya se vio suelto
 jsr start
 bne puls
 lda #1
 sta visto
sigue: jmp $8203
puls: lda visto
 beq sigue
 lda #0
 sta $2001
 sta $4015
suelta: jsr start   ; espera a que lo suelten, para no elegir de una vez en el menu
 bne suelta
 ldx #0
s1: dex
 bne s1
 jsr start
 bne suelta
 jmp $83a6          ; final normal de la introduccion
start: ldx #1
 stx $4016
 dex
 stx $4016
 ldx #4
s2: lda $4017
 sta visto+1
 lda $4016
 ora visto+1
 and #3
 dex
 bne s2
 tax
 rts
""".replace('visto+1','$06f1'),max=0x80)
    r.poner(INTRO,a,bytes([0x4c,0,0xf0]))
    for n in (0,2,4):
        a=r.buscar(n,'8d 17 03 8d 18 03 20 .. .. 60')+6
        v=r.b[n][a-0x7fff]|r.b[n][a-0x7ffe]<<8
        m=r.buscar(n,'a9 00 8d 48 03 20 .. .. ad 48 03',2)[0]+5
        lee=r.b[n][m-0x7fff]|r.b[n][m-0x7ffe]<<8
        r.asm(n,LIBRE,"""
 lda #0
 sta $0348
 jsr $%04x
 lda $0341
 eor #$ff
 and $0340
 and #$10        ; Start recien pulsado
 bne p1
 jmp $%04x
p1: lda #3          ; lo mismo que hace el juego al pulsarlo con el texto completo
 sta $5e
 lda #0
 sta $5f
 sta $033d
 rts
"""%(lee,v),max=IRINTRO-LIBRE)
        r.poner(n,a,bytes([0x20,LIBRE&255,LIBRE>>8]))
CUBO=0x4b
def arena(r):
    """Etapa 1: Aries se paraba antes de llegar al borde dibujado de la arena, bajo el muro y bajo el cielo.
    Tres causas: la franja de arena pegada al borde era maciza; en el tramo de la escalera los choques
    no contaban la fraccion del desplazamiento vertical ($06E2 siempre 0), y Aries se metia en el muro y quedaba preso; y la primera
    pantalla de la tercera parte tiene los datos una fila mas arriba de como se dibuja."""
    for t in (0x2c,0x2d):r.poner(0,0xd00e+t,b'\x06',viejo=b'\x05')
    r.poner(0,0xd00e+0x4a,b'\x09',viejo=b'\x08')  # la linea del horizonte cierra el paso; antes lo hacia la franja
    S=r.asm(0,0xf3a0,"""
resto: lda $0313
 beq r1
 lda $0318
 sec
 sbc #1
 and #$0f
 clc
 adc #1
r1: sta $06e2
 rts
""")
    r.poner(0,0x8da0,bytes([0x20,S['resto']&255,S['resto']>>8,0xea,0xea]),viejo=b'\xa9\x00\x8d\xe2\x06')
    p=r.b[0][0xc996-0x8000:0xca96-0x8000]
    r.poner(0,0xf600,bytes(p[:16]+p[:240]))
    t=0xc067+0x1c+2*r.b[0][r.b[0][0xc06d-0x8000]+256*r.b[0][0xc06e-0x8000]-0x8000]
    r.poner(0,t,b'\x00\xf6',viejo=b'\x96\xc9')
MARCA=0xfe           # losa de sprite vacia y sin uso en las seis etapas
CORAZON=(".KK.KK..","KYYKYYK.","KYBYYYK.","KYYYYYK.",".KYYYK..","..KYK...","...K....","........")
def vida(r):
    """El juego ya pone una marca por cada punto de vida arriba a la izquierda, pero con la losa $F4, que esta
    vacia (en la etapa 4 es un trozo de caballo). Se le da un dibujo, los colores del jugador, que son iguales
    en las seis etapas, y un sitio mas metido en la pantalla."""
    v={'.':0,'K':1,'B':2,'Y':3}
    a=bytes(sum((v[f[x]]&1)<<7-x for x in range(8)) for f in CORAZON)
    b=bytes(sum((v[f[x]]>>1)<<7-x for x in range(8)) for f in CORAZON)
    for L in range(6):
        o=(L+1)*0x2000+MARCA*16;assert not any(r.chr[o:o+16])
        r.chr[o:o+16]=a+b
        d1,d2=r.buscar(L,'a9 f4 c8 91 44 a9 .. c8 91 44',2)
        for d,pal in((d1,2),(d2,3)):
            r.poner(L,d+1,bytes([MARCA]),viejo=b'\xf4');r.poner(L,d+6,b'\x00',viejo=bytes([pal]))
        H=r.b[L][0x4000]|r.b[L][0x4001]<<8
        r.poner(L,H+0x1d,bytes([24,24]),viejo=b'\x14\x14');r.poner(L,H+0x20,bytes([24,24]),viejo=b'\x14\x14')
def losa(r,L,t,filas):
    """filas de 8 caracteres: . nada, K negro, B blanco, Y amarillo (paleta 0 de sprites, la del jugador)."""
    v={'.':0,'K':1,'B':2,'Y':3};o=(L+1)*0x2000+t*16;assert not any(r.chr[o:o+16]),'losa ocupada'
    r.chr[o:o+16]=bytes(sum((v[f[x]]>>k&1)<<7-x for x in range(8)) for k in(0,1) for f in filas)
CIFRAS=("0110 1001 1001 1001 1001 0110","0100 1100 0100 0100 0100 1110","1110 0001 0110 1000 1000 1111",
        "1110 0001 0110 0001 0001 1110","1001 1001 1111 0001 0001 0001","1111 1000 1110 0001 0001 1110",
        "0110 1000 1110 1001 1001 0110","1111 0001 0010 0010 0100 0100","0110 1001 0110 1001 1001 0110",
        "0110 1001 1001 0111 0001 0110")
def cifra(n):
    """trazo blanco de 4x6 con borde negro alrededor."""
    P={(x+1,y+1) for y,f in enumerate(CIFRAS[n].split()) for x in range(4) if f[x]=='1'}
    return [''.join('B' if (x,y) in P else 'K' if any((x+a,y+b) in P for a in(-1,0,1) for b in(-1,0,1)) else '.' for x in range(8)) for y in range(8)]
CARA=("KK...KK.","KYK.KYK.","KYYKYYK.","KYYYYYK.","KYKYKYK.","KYYYYYK.",".KYBYK..","..KKK...")
def sitio_etapa4(r):
    """En la etapa 4 casi todas las losas de sprite estan en uso. Siete llevan solo de 1 a 9 puntos: se sustituyen por
    otra losa cuyos puntos sobrantes quedan detras del propio dibujo, asi que en pantalla sale lo mismo."""
    b=r.b[3];q8=lambda a:b[a-0x8000];q16=lambda a:q8(a)|q8(a+1)<<8;t=q16(q16(0xc000)+0x2a);n=q16(0xc006)-q16(0xc004)
    #  losa vieja: nueva, cambio de giro, dx, dy
    C={0x16:(0x17,0x40,7,0),0x65:(0x0d,0x40,-7,0),0x51:(0x41,0,4,0),0x9d:(0x9c,0x40,-7,0),0xa5:(0x8a,0xc0,-5,-1),
       0x27:(0x07,0,5,-4),0x84:(0x83,0,1,0)}
    listas=set()
    for i in range(n):
        a=q16(t+2*i)
        if a<0x8000 or not 0<q8(a)<12:continue
        listas|={q16(a+4+2*k) for k in range(q8(a))}
    for q in sorted(x for x in listas if x>=0x8000 and q8(x)<=40):
        E=[bytes(q8(q+1+4*j+z) for z in range(4)) for j in range(q8(q))];A=[];Z=[]
        for y,l,at,x in E:
            if l in C:
                nl,g,dx,dy=C[l]
                if at&0x40 and l in(0x16,0x65):dx=-dx
                Z.append(bytes([(y+dy)&255,nl,at^g,(x+dx)&255]))
            else:A.append(bytes([y,l,at,x]))
        if Z:
            r.usado[3]-=set(range(q+1-0x8000,q+1-0x8000+4*len(E)))   # golpes() ya corrigio aqui la posicion de uno
            r.poner(3,q+1,b''.join(A+Z),viejo=b''.join(E))
    for l in list(C)+[0x9b]:r.chr[4*0x2000+l*16:4*0x2000+l*16+16]=bytes(16)
def marcador(r):
    """Vidas y puntaje del jugador que juega, junto a los corazones. El juego tenia una rutina para el puntaje, apagada y
    con las cifras vacias; en su lugar va esta, que usa el mismo reparto de parpadeo que el resto. Tres renglones, corazones, vidas y
    puntaje, para no pasar de 8 sprites por linea cuando ademas hay un enemigo o el jugador a esa altura."""
    sitio_etapa4(r)
    for L in range(6):
        N=[0x9b,0xfc,0xfd,0xff,0x16,0x51,0x65,0x9d,0xa5,0x27] if L==3 else list(range(0xf4,0xfe))
        I=0x84 if L==3 else 0xf3
        for n in range(10):losa(r,L,N[n],cifra(n))
        losa(r,L,I,CARA)
        a=r.buscar(L,'ad 2b 03 d0 03 4c');z=r.buscar(L,'ad 73 06 29 10 f0 03 4c .. .. ad 2c 03 f0 08 ad 52 03')
        f=r.buscar(L,'a5 44 18 69 04 90 03 4c',4)[0]+8;w=lambda d:r.b[L][d-0x8000]|r.b[L][d-0x7fff]<<8
        k=r.buscar(L,'a4 44 20 .. .. d0 24',2)[0]+3
        r.asm(L,a,"""
losa=$0302
px=$0303
py=$0304
cual=$0305
 lda #33
 sta py
 lda #24
 sta px
 lda #$%02x
 jsr pon
 bcs lleno
 ldx $032c
 lda $0330,x
 cmp #10
 bcc v1
 lda #9
v1: tax
 lda cifras,x
 jsr pon
 bcs lleno
 lda #42
 sta py
 lda #24
 sta px
 lda $032c
 asl
 asl
 asl
 adc #1
 sta cual
otra: ldx cual
 lda $031a,x
 bne dib
 ldy px
 cpy #24
 bne dib
 txa
 and #7
 cmp #6
 bne salta
 lda #0
dib: tax
 lda cifras,x
 jsr pon
 bcs lleno
salta: inc cual
 lda cual
 and #7
 cmp #7
 bne otra
 jmp $%04x
lleno: jmp $%04x
pon: sta losa
 lda py
 ldy $44
 jsr $%04x
 bne oculta
 lda py
 bne p1
oculta: lda #$f8
p1: ldy #0
 sta ($44),y
 iny
 lda losa
 sta ($44),y
 iny
 lda #0
 sta ($44),y
 iny
 lda px
 sta ($44),y
 clc
 adc #8
 sta px
 lda $44
 clc
 adc #4
 sta $44
 rts
cifras: .byte %s
"""%(I,z,w(f),w(k),','.join('$%02x'%x for x in N)),max=z-a)
    # los tres cuartos secretos (etapas 1, 3 y 5) usan otro banco de dibujos, con esas losas vacias
    o=0x2000+0xf3*16;d=CHRS.index(59)*0x2000+0xf3*16;assert not any(r.chr[d:d+192]);r.chr[d:d+192]=r.chr[o:o+192]
HUECO=[0xf700,0xf500,0xf300,0xf300,0xf300,0xf010]   # sitio que dejo la voz original en cada banco
NMI=0xff78
def cuadro(r):
    """Escrituras a la pantalla en su sitio. El juego terminaba a veces la rutina de cuadro con el siguiente intervalo
    vertical ya empezado: al reactivar la NMI entraba en el acto, tarde, y encendia la pantalla a media imagen. Ademas
    volvia a escribir el desplazamiento despues de calcularlo, con la imagen ya saliendo. Ahora el desplazamiento se
    escribe una vez, al principio, y un intervalo ya empezado se deja pasar."""
    for L in range(6):
        S=r.asm(L,NMI,"""
nt=$07eb
ini: sta $033b
 sta $2000
 and #3
 sta nt
 rts
pon: lda $033b
 sta $2000
 and #3
 sta nt
 lda $0317
 sta $2005
 lda $0318
 sta $2005
 rts
fin: lda $033b
 ora #$80
 sta $033b
 ldx $5e
 cpx #2
 bne f1
 and #$fc
 ora nt
f1: bit $2002
 sta $2000
 rts
""",max=IRINTRO-NMI)
        def va(a,n,viejo,n0=0):r.poner(L,a,bytes([0x20,S[n]&255,S[n]>>8])+b'\xea'*(len(bytes.fromhex(viejo))-3),viejo=bytes.fromhex(viejo))
        a=r.buscar(L,'ad 02 20 ad 3b 03 29 7f 8d 3b 03 8d 00 20');va(a+8,'ini','8d3b038d0020')
        a=r.buscar(L,'ad 3b 03 09 80 8d 3b 03 8d 00 20 68 a8');va(a,'fin','ad3b0309808d3b038d0020')
        d='ad17038d0520ad18038d0520'
        a=r.buscar(L,'ad 3b 03 8d 00 20 ad 17 03 8d 05 20 ad 18 03 8d 05 20');r.poner(L,a,bytes([0x4c,(a+18)&255,(a+18)>>8]),viejo=b'\xad\x3b\x03')
        r.poner(L,a+3,b'\xea'*15,viejo=bytes.fromhex('8d0020'+d))
        z=r.buscar(L,'a9 02 8d 14 40 ad 17 03 8d 05 20 ad 18 03 8d 05 20 ad 11 03 d0 10 ee 11 03 ad 73 06')+5;va(z,'pon',d)
        a=r.buscar(L,'49 01 8d 3b 03 8d 00 20')+5;r.poner(L,a,b'\xea'*3,viejo=b'\x8d\x00\x20')
        a=r.buscar(L,'ad 17 03 8d 05 20 ad 18 03 8d 05 20 ad 17 03 29 0f');r.poner(L,a,bytes([0x4c,(a+12)&255,(a+12)>>8])+b'\xea'*9,viejo=bytes.fromhex(d))
        if L in(0,1,3,5):
            a=r.buscar(L,'ad 17 03 8d 05 20 ad 18 03 8d 05 20 29 0f');r.poner(L,a,b'\xea'*9+b'\xad\x18\x03',viejo=bytes.fromhex(d))
def bajada(r):
    """Etapa 2, tramo de caida: con una sola pantalla de memoria la fila que asoma por abajo es la misma que sale por
    arriba, y el juego no dibujaba la fila 15. Se veia una franja con colores cambiados que parecia un piso.
    Ahora la primera pantalla se carga en la pagina 1, se cae hacia la 0 con el espejo horizontal del MMC1 y al
    llegar abajo se vuelve al vertical; la fila 15 se dibuja antes de empezar a bajar."""
    ini=r.buscar(1,'8d 3b 03 8d 00 20 29 03 8d eb 07 60')
    av=r.buscar(1,'ad 73 06 29 10 d0 03 20 a6 ab')+7;fila=r.buscar(1,'ad 2f 03 18 69 0f 8d 8f 03')
    a=r.buscar(1,'ad 02 20 ad 3b 03 29 7f 20 .. .. ea ea ea')+8
    S=r.asm(1,0xf400,"""
hecho=$07ec
cae=$07ed
ini: and #$fd
 ldx $5e
 cpx #1
 beq carga
 cpx #2
 beq juega
 cpx #3
 beq sigue
 cpx #4
 beq sigue
 ldx #0
 stx cae
normal: ldx #2
 bne pone
carga: ldx #0
 stx hecho
 stx cae
 ldx $0313
 beq normal
 ldx #1
 bne pone
juega: ldx $0313
 stx cae
sigue: ldx cae
 beq normal
 ora #2
 ldx #3
pone: jsr $%04x
 txa
 sta $8000
 lsr
 sta $8000
 lsr
 sta $8000
 lsr
 sta $8000
 lsr
 sta $8000
 rts
avance: lda $0313
 beq a1
 lda hecho
 ora $0318
 ora $032f
 bne a1
 inc hecho
 jmp $%04x
a1: jmp $aba6
techo: lda $0313
 beq t1
 lda #0
 sta $0372
 rts
t1: jmp $8cc5
borde: lda $0313
 beq o1
 lda $0315
 cmp #240
 bcc o2
 lda $06e5
 sta $0315
 sta $0494
o2: lda $0313
o1: rts
"""%(ini,fila))
    r.usado[1]-=set(range(a-0x8000,a-0x8000+3))
    r.poner(1,a,bytes([0x20,S['ini']&255,S['ini']>>8]));r.poner(1,av,bytes([0x20,S['avance']&255,S['avance']>>8]),viejo=b'\x20\xa6\xab')
    # antes de mover el fondo el juego miraba si habia roca encima, como si se subiera: al bajar por debajo de una
    # roca la pantalla se detenia y el jugador quedaba andando en el aire
    r.poner(1,0xabbd,bytes([0x20,S['techo']&255,S['techo']>>8,0xea,0xea,0xea]),viejo=bytes.fromhex('ad130320c58c'))
    # y en el borde derecho de la pantalla el jugador pisaba losas de la pantalla siguiente, que no se ven
    for a in(0x917a,0xb5fb):r.poner(1,a,bytes([0x20,S['borde']&255,S['borde']>>8]),viejo=b'\xad\x13\x03')
def encender(r):
    """Al cargar un nivel o su tarjeta la pantalla se encendia a media imagen: ahora espera al intervalo vertical."""
    for L in range(6):
        z=r.buscar(L,'4c .. .. ea ea ea ea ea ea ea ea ea ea ea ea ea ea ea')+3
        r.usado[L]-=set(range(z-0x8000,z-0x8000+15))
        S=r.asm(L,HUECO[L]+0xa0,"""
 pha
w: bit $2002
 bpl w
 lda $5e         ; mientras se carga la pantalla (estado 1) queda apagada: se veia a medio dibujar y con otros colores
 cmp #1
 beq w1
 pla
 sta $2001
 rts
w1: pla
 and #$e7
 sta $2001
 rts""")
        r.asm(L,z,"jmp $%04x"%(HUECO[L]+0xa0),max=15)
        import re as _re
        B=bytes(r.b[L]);c=bytes([0x20,z&255,z>>8])
        a=_re.search(b'\x20..\xad\x3c\x03\x09\x18(\x8d\x01\x20)\x8d\x3c\x03\xad\x17\x03',B,_re.S).start(1);r.poner(L,a+0x8000,c)
        a=B.index(bytes.fromhex('ad3c0309188d3c038d0120ad3b0329fc'))+8;r.poner(L,a+0x8000,c)
def reaparecer(r):
    """Etapas 1 y 4: quien moria en el tramo vertical reaparecia al comienzo con la etapa aun en vertical ($0313=1), caia
    en el hoyo de la salida y perdia todas las vidas seguidas. En la 2 y la 6 el juego ya lo pone en su sitio al
    cargar; aqui se hace igual, en lugar de una escritura repetida de $0373."""
    for L in(0,3):
        a=r.buscar(L,'a9 00 8d 17 03 8d 18 03 8d 73 03 8d')+8
        assert re.search(rb'\x8d\x73\x03',bytes(r.b[L][a-0x8000-60:a-0x8000]))
        r.poner(L,a,b'\x8d\x13\x03',viejo=b'\x8d\x73\x03')
def rematar(r):
    """Rematar a un jefe tocandolo: el juego comparaba la vida del jefe con 0 sin quitarle la marca de jefe (bit 7), que si
    quita cuando el golpe es del arma. El jefe desaparecia como un enemigo cualquiera y la etapa no terminaba nunca."""
    for L in range(6):
        if L in(2,4):
            a=r.buscar(L,'b9 c4 06 38 e9 01 48 d0 0c a0 3b b1 26 29 80 f0 04 68 4c .. .. 68 99 c4 06')
            v=bytes(r.b[L][a-0x8000:a-0x8000+25]);n=bytes.fromhex('c901d00ba03bb1262980f00b4c')+v[19:21]+bytes.fromhex('b9c406e90199c406eaea')
        else:
            a=r.buscar(L,'b9 c4 06 38 e9 01 48 d0 04 68 4c .. .. 68 99 c4 06')
            v=bytes(r.b[L][a-0x8000:a-0x8000+17]);n=bytes.fromhex('c901d0034c')+v[11:13]+bytes.fromhex('b9c406e90199c406eaea')
        assert len(n)==len(v);r.poner(L,a,n,viejo=v)
def salto_en_el_aire(r):
    """Etapas 2 y 3: mientras dura un golpe el juego no hace caer al jugador y pone $64 (caida) en 0, y con $64 en 0 deja
    saltar. Golpeando y saltando a la vez se subia sin fin, hasta salir por arriba y aparecer abajo. La etapa 4 ya lo
    evitaba. Ahora, si hay un golpe en marcha, se mira que de verdad haya piso debajo."""
    for L in(1,2):
        a=r.buscar(L,'ad 73 06 29 04 f0 03 4c .. .. a5 64 f0 03 4c')+10
        k=r.buscar(L,'a9 01 85 63 a9 03 20 .. .. d0',2)[1]+7;choca=r.b[L][k-0x8000]|r.b[L][k-0x7fff]<<8
        S=r.asm(L,HUECO[L],"""
cual=$07ee
suelo: lda $64
 bne no
 lda $0673
 and #$01
 beq si
 lda $0491
 pha
 lda $06dc       ; se mide con el dibujo de antes del golpe
 sta $0491
 lda #3
 sta cual
s1: ldx cual
 lda pisos,x
 sta $63
 lda #3
 jsr $%04x
 bne s2
 dec cual
 bpl s1
 lda #0
 sta $63
 pla
 sta $0491
no: pla             ; sin piso no hay salto
 pla
 rts
s2: lda #0
 sta $63
 pla
 sta $0491
si: rts
pisos: .byte 0,1,2,$12
"""%choca)
        r.poner(L,a,bytes([0x20,S['suelo']&255,S['suelo']>>8])+b'\xea'*4,viejo=bytes(r.b[L][a-0x8000:a-0x8000+7]))
def numero_de_nivel(r):
    """Los bancos de las etapas 1 a 3 ponen su numero de nivel ($0338/$0339) al arrancar; los de la 4, 5 y 6 seguian con el
    que traian. Desde el cuarto secreto de la etapa 3 la 4 decia "LEVEL 3" (y las siguientes 4 y 5), y desde el de la 5 el
    numero 9 no existe en la tabla de la 6: cargaba datos cualquiera y se caia al vacio hasta perder todas las vidas."""
    for L in(3,4,5):
        a=r.buscar(L,'a0 00 b1 26 8d 3a 03 c8 c8 c8 b1 26 8d 12 03')
        S=r.asm(L,HUECO[L]+0x80,"""
nivel: lda #%d
 sta $0338
 sta $0339
 ldy #0
 lda ($26),y
 sta $033a
 rts
"""%L)
        r.poner(L,a,bytes([0x20,S['nivel']&255,S['nivel']>>8])+b'\xea'*4,viejo=bytes.fromhex('a000b1268d3a03'))
def colores(r):
    """Etapas 3, 4 y 5: el contador de la animacion de colores ($06E9) no se pone a cero al empezar y solo vuelve a 0 si pasa justo
    por su tope. Si empezaba mas arriba, daba toda la vuelta leyendo colores de cualquier sitio: en la 4 la pantalla
    pasaba por azul, rosa y gris unos segundos. (La pared amarilla que parpadea en la primera sala es del juego.) Ahora vuelve a 0 desde cualquier valor mayor."""
    for L,t in((2,0x46),(3,0x0c),(4,0x0c)):
        a=r.buscar(L,'c9 %02x d0 05 a9 00 8d e9 06'%t);r.poner(L,a+2,b'\x90',viejo=b'\xd0')
def guarda_parche(orig,d,f):
    """el .bps deja mudas las voces de golpe; parche.py y aplicar.html las sacan del volcado"""
    p=bps(orig,sin_voces(orig,d));assert con_voces(orig,aplicar(orig,p))==d;open(f,'wb').write(p)
def main():
    if len(sys.argv)!=3:raise SystemExit('Uso: python construir.py action52.nes carpeta_salida')
    vol,sal=sys.argv[1:];orig=volcado(vol);os.makedirs(sal,exist_ok=True)
    r=Rom(vol);separar(r)
    d=r.guardar(os.path.join(sal,'Cheetahmen-1-separado.nes'))
    guarda_parche(orig,d,os.path.join(sal,'Cheetahmen-1-separado.bps'))
    r=Rom(vol);separar(r);diagonal(r);musica(r)
    d=r.guardar(os.path.join(sal,'Cheetahmen-2-diagonal-musica.nes'))
    guarda_parche(orig,d,os.path.join(sal,'Cheetahmen-2-diagonal-musica.bps'))
    r=Rom(vol);separar(r);diagonal(r);musica(r);golpes(r);texto_apolo(r);saltar(r);arena(r);vida(r);marcador(r);cuadro(r);bajada(r);encender(r);reaparecer(r);rematar(r)
    salto_en_el_aire(r);numero_de_nivel(r);colores(r);final(r)
    d=r.guardar(os.path.join(sal,'Cheetahmen-3-completo.nes'))
    guarda_parche(orig,d,os.path.join(sal,'Cheetahmen-3-completo.bps'))
if __name__=='__main__':main()
