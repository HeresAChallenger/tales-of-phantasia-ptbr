"""Nomes dos monstros nas lutas (dados de cada um, entradas 754 a 993) e o Livro dos Monstros (entrada 17)."""
import struct,unicodedata,hashlib
from tab import T
LUTA=range(754,994);LIVRO=17
TAB,NOM,NN=0x5aa0,0x5ca0,256          # tabela e nomes do livro
RT,RS,RF=0x5930,0x5960,0x5aa0         # tabela, início e fim dos rótulos do livro
ROT={0:'Livro dos Monstros',1:'Grande Livro',2:'Enciclopédia',3:'Manual',4:'Grande Atlas',5:'Obra Completa',6:'Obra Suprema',
7:'Bíblia Divina',8:'Livro de Coleção',9:'Itens que deixa',10:'????',11:'Defesa',12:'Nada',13:'Itens a roubar',14:'Anula',15:'Fraco',16:'Forte',17:'Absorve',18:'Ataque',19:'Dificuldade',20:'Normal',21:'Difícil',22:'Mania'}
def nk(s):return unicodedata.normalize('NFKC',s.strip('　')).replace('?','？')
class Nomes(dict):
    "a lista guarda só um resumo (sha1) de cada nome original, para não levar texto do jogo"
    r=staticmethod(lambda s:hashlib.sha1(s.encode()).hexdigest()[:8])
    def __getitem__(s,k):return dict.__getitem__(s,s.r(k))
    def __contains__(s,k):return dict.__contains__(s,s.r(k))
def nomes(B0):return Nomes(l.rstrip('\n').split('=',1) for l in open(B0+'pt/_monstros.txt'))
def bloco(d,dec):
    "acha o bloco compactado com os dados do monstro: (posição, dados)"
    for o in range(len(d)-9):
        if d[o] in(1,3):
            a,b=struct.unpack_from('<II',d,o+1)
            if 16<=a<=b*9//8+16 and 64<=b<0x40000 and o+9+a<=len(d):
                y=dec(d[o:o+9+a])
                if y and y[20:22]==b'\0\0':
                    try:
                        if len(y[:20].decode('cp932'))==10:return o,9+a,y
                    except UnicodeDecodeError:pass
def luta(d,M,P):
    "entrada de monstro (setores inteiros) com o nome em português; o que vem depois fica no mesmo lugar"
    o,t,y=bloco(d,M.dec);n=P[nk(y[:20].decode('cp932'))];s=b'\1'+M.cod(n)+b'\0';assert len(s)<=20
    b=M.enc(s.ljust(22,b'\0')+y[22:]);assert len(b)<=t,n
    return d[:o]+b.ljust(t,b'\0')+d[o+t:]
def livro(x,M,P):
    x=bytearray(x)
    tb=struct.unpack_from('<%dH'%NN,x,TAB);t=b'\0';n=[];ja={}
    for v in tb:
        s=x[NOM+v:x.index(0,NOM+v)];s=''.join(T[c-16] for c in s).rstrip('　')
        r=b'\1'+M.cod(P[s]) if s in P else b''      # os que sobram na lista são vazios
        if r not in ja:ja[r]=len(t);t+=r+b'\0'
        n.append(ja[r])
    fim=NOM+max(tb)+11;assert NOM+len(t)<=fim,(len(t),fim-NOM);x[NOM:fim]=t.ljust(fim-NOM,b'\0');struct.pack_into('<%dH'%NN,x,TAB,*n)
    k=[];t=b'\0\0'
    for i in range(23):
        k.append(len(t));t+=b'\1\0\1'+M.cod(ROT[i])+b'\0'
        t+=bytes(len(t)%2)
    assert RS+len(t)<=RF,(len(t),RF-RS);x[RS:RF]=t.ljust(RF-RS,b'\0');struct.pack_into('<23H',x,RT,*k)
    return bytes(x)
