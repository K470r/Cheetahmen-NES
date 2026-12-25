import sys;sys.path.insert(0,'/tmp/w/fin')
from comp import *
O={}
AZ=0x12
def tele():
    e=Esc('i2');C=col(e);SKY=0x22;NE=0x0f;RO=0x16;GR=0x00
    pol(C,[(110,87),(127,88),(148,85),(157,91),(157,96),(151,109),(131,107),(124,109),(122,111),(122,119),(108,119),(108,112),(110,109)],SKY)
    pol(C,[(158,76),(173,76),(173,95),(158,95)],NE,lambda c:c in(GR,SKY))
    pol(C,[(150,84),(157,84),(157,90),(150,84)],NE)
    pol(C,[(80,90),(104,90),(104,107),(80,108)],NE,lambda c:c==GR)
    for x in range(80,104):
        for y in range(94,111):C[y][x]=NE
        if x&1:
            for y in range(104 if x<92 else 103,107 if x<92 else 106):C[y][x]=RO
    for x in range(80,109):
        t=109 if x<96 else 108
        for y in(t,t+1):C[y][x]=RO
        C[t+2][x]=NE
    for y in range(60,109):
        for x in range(105,109):C[y][x]=RO
        if y>86:C[y][109]=NE
    for y in range(96,128):
        for x in range(96,112):
            if C[y][x]==GR:C[y][x]=NE
    # vuelve el pie de Gamemaster delante del marco
    B=col(e)
    for y in range(60,87):
        for x in range(104,122):C[y][x]=B[y][x]
    for y in range(111,120):
        for x in range(80,108):C[y][x]=B[y][x] if B[y][x]!=GR else NE
    return e,C
def fondo2(C,a,b):
    return [[b if c==a else c for c in f] for f in C]
P1=[[0x0f,0x00,0x22,0x37],[0x0f,0x22,0x06,0x16],[0x0f,0x28,0x20,0x38],[0x0f,0x30,0x37,0x22]]
def limpia(C,y0=136):
    for y in range(y0,240):
        for x in range(256):C[y][x]=0x0f
def esc_grupo(n,lin,big=None):
    e=Esc(n)
    for y in range(17,30):
        for x in range(32):e.c[y][x]=bytes(16)
    for y in range(8,15):
        for x in range(16):e.a[y][x]=e.a[9][8]
    for i,t in enumerate(lin):e.txt(18+2*i,t)
    return e
A=[]
s=esc_grupo('q7',["DR. MORBIS IS BEATEN AND","GAME WORLD IS SAFE AGAIN.","THE CHEETAHMEN KEPT","THEIR PROMISE."]);A.append(s)
e,C=tele();limpia(C);s=cod(C,P1,nom='tele')
for i,t in enumerate(["THEY OPENED THE WAY OUT AND","THE ACTION GAMEMASTER FLEW","BACK THROUGH THE TV..."]):s.txt(18+2*i,t,3)
A.append(s)
def tv_sola(sky,suelo=None):
    e,C=tele();limpia(C)
    for y in range(32,130):
        for x in range(16,240):
            if x>=110:C[y][x]=0x22
    for y in range(32,128):       # pantalla del televisor limpia
        for x in range(104,110):
            if C[y][x]!=0x22 and y>52:C[y][x]=C[y][x]
    return fondo2(C,0x22,sky)
C=tv_sola(AZ)
# marco derecho completo
def marco(C,sky):
    for y in range(50,109):
        for x in range(105,109):C[y][x]=0x16
        C[y][109]=0x0f
    for y in range(32,54):
        for x in range(105,112):
            pass
    for y in range(52,103):       # sin nieve
        for x in range(44,105):
            if C[y][x] in(0x16,0x06) and x>42 and y>54 and x<104:C[y][x]=0x0f
marco(C,AZ)
b=col(Esc('i1'))
for y in range(32,112):
    for x in range(16,128):
        c=b[y][x]
        C[y+16][239-(x-16)]=c
for y in range(32,48):
    for x in range(148,240):C[y][x]=AZ
P3=[[0x0f,0x00,0x12,0x37],[0x0f,0x12,0x06,0x16],[0x0f,0x28,0x20,0x38],[0x0f,0x30,0x37,0x12]]
for y in range(126,136):
    for x in range(256):C[y][x]=0x0f
s=cod(C,P3,nom='cuarto');heroes(s,[('e1',62,54,0)])
for i,t in enumerate(["HE WAS HOME AGAIN.","WAS IT ALL A DREAM?","THEN WHO WAS STILL THERE,","LOOKING OUT OF THE TV?"]):s.txt(18+2*i,t,3)
A.append(s)
s=esc_grupo('i5',[]);grande(s,18,"THE END",s.a[9][8]);s.txt(22,"YOUR SCORE 012300");s.txt(25,"PRESS START");A.append(s)
O['1']=A
# 2 desfile
B=[]
for n,l in(('p1',["ARIES PUT AWAY HIS CLUBS.","THE FOREST IS QUIET AGAIN,","AND SO IS HE."]),('p2',["HERCULES WENT HOME TO REST.","HE IS STILL THE LARGEST","OF THE THREE."]),('p3',["APOLLO GOT DR. MORBIS.","HE KEEPS ONE ARROW READY,","JUST IN CASE..."])):
    e=esc_grupo(n,[]);[e.txt(18+2*i,t) for i,t in enumerate(l)];B.append(e)
e=Esc('e1');print('paleta 3 en uso',sum(a==3 for f in e.a for a in f),[hex(x) for x in e.p])
for y in range(0,12):
    for x in range(32):e.c[y][x]=bytes(16);e.a[y>>1][x>>1]=3
e.p[12:16]=[0x0f,0x16,0x28,0x20];grande(e,3,"THE END",3);e.txt(7,"YOUR SCORE 012300",3);e.txt(9,"THANK YOU FOR PLAYING",3)
heroes(e,[('e1',24,124,0),('e3',164,118,0),('e5',104,177,0)]);B.append(e)
O['2']=B
# 3 continuara
D=[]
e=Esc('fin')
for y in range(0,12):
    for x in range(32):e.c[y][x]=bytes(16)
for y in range(0,6):
    for x in range(16):e.a[y][x]=3
print('pal fin',[hex(x) for x in e.p]);e.p[12:16]=[0x0f,0x16,0x28,0x20]
for i,t in enumerate(["THE LAST BEAST IS DOWN,","BUT WHERE IS DR. MORBIS?","HE GOT AWAY!"]):e.txt(3+2*i,t,3)
heroes(e,[('e5',124,80,0),('e1',44,136,0),('e3',184,136,1)])
D.append(e)
C=tv_sola(0x01);marco(C,0x01)
for y in range(126,136):
    for x in range(256):C[y][x]=0x0f
for cx in(66,84):
    for y in range(-4,5):
        for x in range(-6,7):
            if abs(x)+2*abs(y)<=7:C[72+y+(x//3 if cx<75 else -(x//3))][cx+x]=0x16
P4=[[0x0f,0x00,0x10,0x30],[0x0f,0x01,0x06,0x16],[0x0f,0x28,0x20,0x38],[0x0f,0x16,0x28,0x20]]
s=cod(C,P4,nom='ojos')
for i,t in enumerate(["THAT NIGHT, FAR AWAY,","A TV TURNED ON BY ITSELF..."]):s.txt(18+2*i,t,3)
D.append(s)
s=esc_grupo('i5',["THE CHEETAHMEN RAN OFF","AFTER HIM...","TO BE"]);grande(s,24,"CONTINUED",s.a[9][8]);D.append(s)
O['3']=D
ok=True
for k,L in O.items():
    for i,s in enumerate(L):ok&=s.rev(f'{k}.{i+1}');s.img().save(f'/tmp/w/fin/f{k}_{i+1}.png')
print('todo',ok)
from PIL import ImageFont
def fu(t):return ImageFont.truetype('/usr/share/fonts/truetype/dejavu/DejaVuSans%s.ttf'%('-Bold' if t>30 else ''),t)
CAP={'1':('Final 1: De vuelta a casa',["El Dr. Morbis cayó y el mundo del\njuego está a salvo.","Le abren la salida y sale volando\npor el televisor.","¿Fue un sueño? Entonces, ¿quién\nmira desde el televisor?","Fin, con tu puntaje."]),
'2':('Final 2: Desfile de los tres',["Aries guarda sus mazos y el\nbosque queda en calma.","Hércules se va a descansar.","Apolo atrapó al Dr. Morbis y\nguarda una flecha, por si acaso.","Los tres juntos en la etapa 1,\ncon tu puntaje."]),
'3':('Final 3: Continuará',["Cayó la última bestia, pero el\nDr. Morbis escapó.","Esa noche, un televisor se\nenciende solo...","Los tres salen tras él.\nContinuará."])}
for k,(tit,cs) in CAP.items():
    n=len(O[k]);W=Image.new('RGB',(2*512+48,90+((n+1)//2)*(480+84)),(28,28,34));d=ImageDraw.Draw(W);d.text((16,22),tit,font=fu(38),fill=(255,255,255))
    for i,s in enumerate(O[k]):
        x=16+(i%2)*528;y=90+(i//2)*564;W.paste(s.img().resize((512,480),0),(x,y));d.multiline_text((x+4,y+488),f'{i+1}. '+cs[i],font=fu(22),fill=(225,225,230),spacing=4)
    W.save(f'/tmp/w/fin/final-{k}.png')
