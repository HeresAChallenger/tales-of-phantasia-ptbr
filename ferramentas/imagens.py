"""Letreiros desenhados: menu de combate (994), balões, ícones e elementos (0), créditos da abertura (23), título (4) e lojas do mapa-múndi (35 e 36)."""
import struct
class Tim:
    "TIM de 4 bits: q[y][x] = cor"
    def __init__(s,b):
        s.b=bytearray(b);s.p=8+struct.unpack_from('<I',b,8)[0]+12;s.w,s.h=struct.unpack_from('<HH',b,s.p-4);s.w*=4
        s.q=[[b[s.p+y*(s.w//2)+x//2]>>(x%2*4)&15 for x in range(s.w)] for y in range(s.h)]
    def bytes(s):
        k=s.p
        for l in s.q:
            for x in range(0,s.w,2):s.b[k]=l[x]|l[x+1]<<4;k+=1
        return bytes(s.b)
    def limpa(s,x0,y0,x1,y1,v=0):
        for y in range(y0,y1):s.q[y][x0:x1]=[v]*(x1-x0)
def linhas(M,t,peq):
    "conjunto de pontos acesos e largura de um texto"
    P=set();x=0
    for c in t:
        r,w=M.bitmap8(c) if peq else M.bitmap(c)
        for y,v in enumerate(r):
            for i in range(8):
                if (v>>(7-i) if peq else v>>(14-i))&1:P.add((x+i,y))
        x+=w
    return P,x-1
def escreve(T,M,t,x,y,cor,peq=True,contorno=None,sombra=None):
    P,w=linhas(M,t,peq)
    def poe(a,b,v):
        if 0<=x+a<T.w and 0<=y+b<T.h:T.q[y+b][x+a]=v
    if contorno is not None:
        for a,b in P:
            for i in(-1,0,1):
                for j in(-1,0,1):poe(a+i,b+j,contorno)
    if sombra is not None:
        for a,b in P:poe(a+1,b,sombra);poe(a,b+1,sombra);poe(a+1,b+1,sombra)
    for a,b in P:poe(a,b,cor[min(b,len(cor)-1)])
    return w
# ---- combate
ICO=['Técnicas','Estratégia','Formação','Itens']
def combate(img,tab,M):
    T=Tim(img);T.limpa(0,64,196,78);t=bytearray(tab);n=[]
    for k,s in enumerate(ICO):
        w=linhas(M,s,True)[1];assert w<=47,(s,w);escreve(T,M,s,48*k+(49-w)//2,67,[15,15,15,14,13,12,11,10],contorno=8);n.append((48*k,0x41,48,13));T.limpa(48*k+48,64,48*k+49,78)
    velho=[(0x03,0x41,0x19,13),(0x43,0x41,0x19,13),(0x63,0x41,0x19,13),(0x80,0x43,0x20,11)]
    for v,(u,b,w,h) in zip(velho,n):
        ps=[p for p in range(10,len(t)-8,8) if tuple(t[p:p+4])==v];assert len(ps)==1,(v,ps)
        p=ps[0];t[p:p+6]=bytes([u,b,w,h,232,0xf3])
    return T.bytes(),bytes(t)
# ---- texturas gerais
MIN={'N':'9ddbb99','O':'6999996','V':'5555522','L':'4444447','U':'5555557','T':'7222222','I':'7222227','P':'6555644','A':'2555755','Z':'7112447','-':'0007000',
'E':'7446447','R':'6556555','F':'7446444','G':'3445553','S':'3442117'}
TRES={'N':'5777755','O':'2555552'}
LARG={'N':4,'O':4}
def geral(img,M):
    T=Tim(img);q=T.q
    vazio=[l[192:208] for l in q[64:80]]
    for k,s in((0,'NOV'),(1,'LUT'),(2,'TIP'),(4,'A-Z')):
        for y in range(16):q[64+y][k*16:k*16+16]=vazio[y]
        x=k*16+2+(12-sum(LARG.get(c,3)+1 for c in s)+1)//2
        for c in s:
            w=LARG.get(c,3)
            for y,h in enumerate(MIN[c]):
                for i in range(w):
                    if int(h,16)>>(w-1-i)&1:q[68+y][x+i]=1
            x+=w+1
    # balões de sim e não: tudo o que está longe da borda vira branco
    for x0,x1,s in((0,31,'Sim'),(32,64,'Não')):
        A=[l[:] for l in q]
        fora={(x,y) for y in range(94,130) for x in range(x0-3,x1+3) if not(x0<=x<x1 and 96<=y<128) or A[y][x]==0}
        for y in range(96,128):
            for x in range(x0,x1):
                if A[y][x] and not any((x+i,y+j) in fora for i in range(-3,4) for j in range(-3,4) if i*i+j*j<=10):q[y][x]=15
        P,w=linhas(M,s,False);escreve(T,M,s,(x0+x1-w)//2,104,[8],peq=False)
    # símbolos dos elementos: fundo = o mais escuro entre as bolas do mesmo tom
    for tom,cor in((0,15),(1,7)):
        B=[64+16*k for k in range(tom,8,2)]
        F=[[min(q[y][b+x] for b in B) for x in range(16)] for y in range(32,48)]
        for b,s in zip(B,(('NE','AG','VE','LU'),('TE','FO','RA','TR'))[tom]):
            for y in range(16):q[32+y][b:b+16]=F[y]
            P={(b+4+4*k+i,36+y) for k,c in enumerate(s) for y,h in enumerate(TRES.get(c,MIN[c])) for i in range(3) if int(h,16)>>(2-i)&1}
            for x,y in P:q[y+1][x+1]=(8,1)[tom]
            for x,y in P:q[y][x]=cor
    return T.bytes()
# ---- créditos da abertura
NOMES=['Cress Albane','Mint Adenade','Arche Klein','Klaus F. Lester','Chester Burklight','Suzu Fujibayashi','Dhaos','Morrison e Narração']
VOZES=['Takeshi Kusao','Junko Iwao','Mika Kanai','Kazuhiko Inoue','Kentaro Ito','Taeko Kawata','Kaneto Shiozawa','Unshoh Ishizuka']
LATIM=[('CLESS ALVEIN','CRESS ALBANE'),('MINT ADNADE','MINT ADENADE'),('ARCHE KLAINE','ARCHE KLEIN'),('KLARTH ƒ LESTER','KLAUS  ƒ LESTER'),
('CHESTER BARKLIGHT','CHESTER BURKLIGHT'),('SUZU FUJIBAYASHI','SUZU FUJIBAYASHI'),('DHAOS','DHAOS'),('MORISON &NARRATION','MORRISON&NARRADOR')]
def creditos(a,b,c,M):
    A=Tim(a);B=Tim(b)
    for T,L,cor in((A,NOMES,[3,3,3,4,5,6,7,8,7,6,5,4,3,3]),(B,VOZES,[1,1,2,3,4,5,6,8,7,6,5,4,3,2])):
        T.limpa(0,0,256,196)
        for i,s in enumerate(L):w=escreve(T,M,s,1,24*i+5,cor,peq=False,sombra=9);assert w<180
    C=Tim(c);G={}
    for i,(v,_) in enumerate(LATIM):
        for k,ch in enumerate(v):G.setdefault(ch,[C.q[y][k*12:k*12+12] for y in range(16*i,16*i+16)])
    for i,(_,n) in enumerate(LATIM):
        for k,ch in enumerate(n.ljust(20)):
            if k*12+12<=256:
                for y in range(16):C.q[16*i+y][k*12:k*12+12]=G.get(ch,G[' '])[y] if ch!=' ' else [0]*12
    # ADENADE tem uma letra a mais que o recorte de 6 casas: letras encostadas
    for y in range(16,32):C.q[y][60:156]=[0]*96
    x=60
    for ch in 'ADENADE':
        g=G[ch];c=[k for k in range(12) if any(l[k] for l in g)]
        for y in range(16):
            for k in c:
                if g[y][k] and x+k-c[0]<256:C.q[16+y][x+k-c[0]]=g[y][k]
        x+=c[-1]-c[0]+(-1 if ch=='E' else 0)
    assert x<=133
    return A.bytes(),B.bytes(),C.bytes()
def titulo(img,M):
    "nome do ilustrador, que era em kanji"
    T=Tim(img);T.limpa(21,6,100,26);escreve(T,M,'Kosuke Fujishima',23,9,[14,14,14,14,13,12,11,10,10,10,9,11,11,11],peq=False);return T.bytes()
# ---- lojas do mapa-múndi
LUG={35:(['Vila de Belladam','Cidade de Hamel','Capital de Alvanista','Castelo de Midgards','Navio de linha'],['Vila de Euclid','Cidade de Venezia','Vila Olive','Aldeia dos Elfos','Navio de linha']),
36:(['Cidade de Miguel','Cidade de Venezia','Vila Olive','Arlee, Cidade das Trevas','Vila Ninja','Vendedor ambulante'],['Cidade de Euclid','Capital de Alvanista','Cidade de Freezekeel','Aldeia dos Elfos','Loja do Gies','Minas de Moria'])}
LOJ={35:([(2,'Double K.O.'),(2,'Draw'),(2,'Bispo'),(2,'Olho de Gato'),(1,'Vegit'),(1,'Cajado de Cristal'),(1,'Paciência'),(2,'Bênção do Anjo'),(1,"Espada d'Água"),(1,'See-Through'),(2,'Mar de Málaga'),(1,'Waterfront'),(2,'Marinheiro'),(2,'Marinheiro'),(1,'Lime'),(1,'Lime'),(1,'Calendário'),(1,'Comilança'),(2,'Alho'),(1,'Filé-Mignon')],
[(1,'Contrafilé'),(1,'Yago'),(1,'Mercearia sem nome'),(1,'Farmácia sem nome'),(1,'Armazém sem nome'),(1,'Spirit'),(1,'Spirit'),(1,'Buster'),(1,'Slayer IV'),(1,'Ninja'),(1,'Dokudami')]),
36:([(2,'Garra do Tigre'),(1,'Cavaleiro Sagrado'),(1,'Cavaleiro Sagrado'),(1,"Espada d'Água"),(1,'See-Through'),(1,'Lime'),(2,'Loja do Gies'),(2,'Calada da Noite'),(1,'Waterfront'),(1,'Rei do Sabor'),(1,'Comilança'),(2,'Café Gelado'),(2,'Três da Manhã'),(2,'Alho'),(5,'Kurikinton'),(3,'Pôr do Sol'),(1,'Loja do Gies'),(2,'Abastecimento'),(1,'Calendário'),(1,'Ambulante')],
[(1,'Dokudami'),(2,'Benjamin'),(1,'Lime'),(2,'Herohero Q'),(1,'Freezer'),(1,'Freezer'),(1,'Dorminhoco'),(1,'A-B-C'),(1,'Canto do Silêncio'),(2,'Mar de Málaga'),(1,'Filé-Mignon'),(1,'Contrafilé'),(1,'Yago'),(2,'Lenço na Cabeça'),(1,'Toyama')])}
GR=[15,15,15,14,13,12,11,10]
def lojas(i,a,b,M):
    A=Tim(a);B=Tim(b)
    for c,l in enumerate(LUG[i]):
        A.limpa(128*c,0,128*c+128,12*len(l)+(2 if i==36 else 0))
        for k,s in enumerate(l):w=escreve(A,M,s,128*c,12*k+2,[15,15,14,12,11,10,9,8],sombra=1);assert w<127,s
    for c,l in enumerate(LOJ[i]):
        fim=[]
        for k,(n,s) in enumerate(l):
            x=128*c+(16*n if n<5 else 62)
            for y in range(12*k,min(256,12*k+13)):
                # os ícones das linhas vizinhas invadem 1 ponto; as letras começam à direita deles
                for z in range(x-{1:0,2:1,3:6,5:3}[n],128*c+128):B.q[y][z]=0
            w=escreve(B,M,s,x,12*k+2,[15],sombra=1);assert x+w<128*c+128,s
    return A.bytes(),B.bytes()
def troca(d,L,M):
    "troca blocos compactados no lugar: L = {posição: dados novos}"
    d=bytearray(d)
    for o,n in L.items():
        t=struct.unpack_from('<I',d,o+1)[0]+9;b=M.enc(n);assert len(b)<=t,(o,len(b),t);d[o:o+t]=b.ljust(t,b'\0')
    return bytes(d)
def tudo(i,d,M):
    "entrada inteira (setores) com os letreiros em português; devolve (dados, posições trocadas)"
    g=lambda o:M.dec(d[o:o+9+struct.unpack_from('<I',d,o+1)[0]])
    if i==994:a,b=combate(g(100),g(9356),M);L={100:a,9356:b}
    elif i==0:L={9348:geral(g(9348),M)}
    elif i==23:a,b,c=creditos(g(17816),g(25444),g(21652),M);L={17816:a,25444:b,21652:c}
    elif i==4:L={17816:titulo(g(17816),M)}
    else:
        s=6644 if i==35 else 6860;a,b=lojas(i,g(4176),g(s),M);L={4176:a,s:b}
    return troca(d,L,M),sorted(L)
ENT=(4,23,35,36,994)
