"""Monta o DATA.BIN em português: letras, rotinas do motor e textos traduzidos.

Formato dos textos (pt/NN.txt): "endereço texto", um por linha.
  N>  muda quem fala (1 a 6 = personagem com nome editável; outro texto = nome escrito)
  |   nova página (repete quem fala)     /  quebra de linha forçada
  {N} nome do personagem N no meio da fala
As marcas de ritmo, cor e espera do começo e do fim são copiadas do original.
"""
from arq import *
from ent import enc,raw,dec,W
import struct,re,os,glob,json
from keystone import *
from fonte_6x13 import LETRAS
from extrai import todos,msgs,leg
B0=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/'
LETRAS[';']=bytes(list(LETRAS[':'])[:7]+list(LETRAS[','])[7:])
LETRAS['~']=[0,0,0,0,0,0x32,0x4c,0,0,0,0,0,0]
LETRAS['♥']=[0,0,0,0x6c,0xfe,0xfe,0x7c,0x38,0x10,0,0,0,0]
LETRAS['%']=[0,0,0x48,0xa8,0x50,0x10,0x20,0x28,0x54,0x48,0,0,0]
LETRAS['/']=[0,0,8,8,0x10,0x10,0x20,0x20,0x40,0x40,0,0,0]
LETRAS['+']=[0,0,0,0,0x20,0x20,0xf8,0x20,0x20,0,0,0,0]
LETRAS['º']=[0,0x60,0x90,0x90,0x60,0,0xf0,0,0,0,0,0,0]
PT=" ABCDEFGHIJKLMNOPQRSTUVWXYZabcdefghijklmnopqrstuvwxyz0123456789.,!?:;'\"()-ÁÂÃÀÇÉÊÍÓÔÕÚáâãàçéêíóôõú~♥%/+º"
G0=0x57f                       # primeiro glifo das letras portuguesas (trecho de kanji raros)
assert len(PT)<=0x69,len(PT)
FONTE=0x800cfae8;LIVRE=FONTE+0x6b9*28
BUF=LIVRE;LARG=BUF+0x280;DIG=LARG+0x6c;COD=DIG+0x100;FIM=FONTE+0x700*28
def bitmap(c):
    if c==' ':return [0]*14,4
    r=list(LETRAS[c]);r=(r+[0]*13)[:13];o=0
    for v in r:o|=v
    esq=8-o.bit_length();d=8
    while not o>>(8-d)&1:d-=1
    return [0]+[(v<<esq&255)<<7 for v in r],d-esq+1
LG={c:bitmap(c)[1] for c in PT}
# letra pequena (8x8) dos menus: fonte 5x8 'misc-fixed' do X11 (domínio público)
def _bdf():
    r={};b=None
    for l in open(B0+'ferramentas/5x8.bdf'):
        k=l.split()
        if not k:continue
        if k[0]=='ENCODING':e=int(k[1])
        elif k[0]=='BBX':bx=[int(v) for v in k[1:5]]
        elif k[0]=='BITMAP':b=[]
        elif k[0]=='ENDCHAR':r[chr(e)]=[0]*(7-bx[3]-bx[1])+[v>>bx[2] for v in b]+[0]*(1+bx[3]);b=None
        elif b is not None:b.append(int(k[0],16))
    r['♥']=[0,0x50,0xf8,0xf8,0x70,0x20,0,0];return r
BDF=_bdf()
def bitmap8(c):
    if c==' ':return [0]*8,3
    r=BDF[c];o=0
    for v in r:o|=v
    esq=8-o.bit_length();d=8
    while not o>>(8-d)&1:d-=1
    return [v<<esq&255 for v in r],d-esq+1
LP={c:bitmap8(c)[1] for c in PT}
G8=192                         # a letra pequena ocupa o lugar dos kanji de 12x12 dos títulos
ks=Ks(KS_ARCH_MIPS,KS_MODE_MIPS32|KS_MODE_LITTLE_ENDIAN)
def asm(t,a):
    r,_=ks.asm('.set noreorder\n.set noat\n'+t,a);assert r,t;return bytes(r)
hi=lambda a:(a+0x8000)>>16
lo=lambda a:(a&0xffff)-(0x10000 if a&0x8000 else 0)
COD2=0x800c2100;CAIXA=COD2+0x3f0;RAX=COD2+0x3f4;OPC=COD2+0x380   # segundo bloco de código, no motor
# trechos novos, em ordem; cada um é montado logo depois do anterior
TRECHOS=[
# letra pequena: $a0 = glifo; $at = avanço usado no fim da rotina original
('pequena',f"""
 addiu $v1,$a0,-{G0}
 andi $v1,$v1,0xffff
 sltiu $v0,$v1,{len(PT)}
 beqz $v0,LA
 addiu $at,$zero,8
 lui $v0,{hi(LARG)}
 addu $v0,$v0,$v1
 lbu $at,{lo(LARG)}($v0)
 lui $a2,{hi(LARG)}
 addiu $a2,$a2,{lo(LARG+0x6a)}
 srl $at,$at,4
 j 0x8009a500
 addiu $a3,$v1,{G8}
LA:
 move $a3,$a0
 lui $v0,0x800b
 j 0x8009a4ac
 nop
"""),
# títulos em kanji 12x12: as letras portuguesas usam a letra pequena
('titulo',f"""
 addiu $v1,$a0,-{G0}
 andi $v1,$v1,0xffff
 sltiu $v0,$v1,{len(PT)}
 beqz $v0,LA
 nop
 j 0x8009a4a4
 nop
LA:
 j 0x8009a368
 nop
"""),
# medida da largura do texto: $v1 = letra-3, $s2 = tipo de letra
('medida',f"""
 addiu $v1,$v1,-{G0+0xd}
 sltiu $v0,$v1,{len(PT)}
 beqz $v0,LA
 lui $v0,{hi(LARG)}
 addu $v0,$v0,$v1
 lbu $v0,{lo(LARG)}($v0)
 addiu $v1,$zero,2
 bne $s2,$v1,LB
 srl $v1,$v0,4
 andi $v1,$v0,0xf
LB:
 j 0x80099838
 addu $s0,$s0,$v1
LA:
 lui $v0,0x800b
 addiu $v0,$v0,0x7da4
 j 0x8009991c
 nop
"""),
# largura de cada letra ao desenhar ($at = glifo)
('avanco',f"""
 lui $v1,{hi(CAIXA)}
 lbu $v0,{lo(CAIXA)}($v1)
 nop
 bnez $v0,LA
 addiu $v0,$zero,14
 addiu $v1,$at,-{G0}
 sltiu $v0,$v1,{len(PT)}
 beqz $v0,LA
 addiu $v0,$zero,14
 lui $v0,{hi(LARG)}
 addu $v0,$v0,$v1
 lbu $v0,{lo(LARG)}($v0)
 nop
 andi $v0,$v0,0xf
LA:
 lhu $v1,-0x4108($t1)
 nop
 addu $v0,$v0,$v1
 j 0x8009a34c
 sh $v0,-0x4108($t1)
"""),
# leitor de diálogo: modo 2 = um byte por letra; código 2 = continua em outro endereço
('leitor',f"""
 lui $v0,0x800e
 lhu $v0,-0x407e($v0)
 nop
 slti $v0,$v0,2
 beqz $v0,LA
 lw $v0,-0x40dc($s1)
 nop
 lbu $v1,1($v0)
 j 0x8009b77c
 nop
LA:
 nop
 lbu $a0,0($v0)
 addiu $v0,$v0,1
 addiu $v1,$zero,2
 bne $a0,$v1,LB
 sltiu $v1,$a0,0x10
 lbu $a0,0($v0)
 lb $v1,1($v0)
 addu $v0,$v0,$a0
 sll $v1,$v1,8
 addu $v0,$v0,$v1
 b LA
 nop
LB:
 slti $at,$a0,0x80
 bnez $at,LF
 nop
 sll $a0,$a0,1
 lui $v1,{hi(DIG)}
 addu $v1,$v1,$a0
 lui $at,0x2000
 and $a0,$v0,$at
 bnez $a0,LG
 xor $v0,$v0,$at
 lbu $a0,{lo(DIG)-0x100}($v1)
 addiu $v0,$v0,-1
 b LF
 move $v1,$zero
LG:
 lbu $a0,{lo(DIG)-0xff}($v1)
 move $v1,$zero
LF:
 sw $v0,-0x40dc($s1)
 bnez $v1,LC
 nop
 addiu $a0,$a0,{G0}
LC:
 j 0x8009b7b0
 sh $a0,0x10($sp)
"""),
('liga',"""
 lui $v1,0x800e
 addiu $v0,$zero,2
 sh $v0,-0x407e($v1)
 j 0x8009b8f4
 nop
"""),
# limite de letras por linha: só cresce no modo português
('limite16',"""
 addiu $at,$zero,0x10
 lui $v1,0x800e
 lhu $v1,-0x407e($v1)
 nop
 addiu $v1,$v1,-1
 beqz $v1,LA
 nop
 addiu $at,$zero,0x26
LA:
 jr $ra
 sltu $v0,$v0,$at
"""),
('limite15',"""
 addiu $at,$zero,0xf
 lui $v1,0x800e
 lhu $v1,-0x407e($v1)
 nop
 addiu $v1,$v1,-1
 beqz $v1,LA
 nop
 addiu $at,$zero,0x26
LA:
 jr $ra
 sltu $v0,$v0,$at
"""),
# cabeçalho 0xff nas falas de quebra automática: texto português, sem o recuo japonês
('cabeca',"""
 lui $v0,0x800e
 sh $v1,-0x3f50($v0)
 addiu $v0,$zero,0xff
 bne $v1,$v0,LA
 lui $v0,0x800e
 andi $v1,$s3,0xfb
 sb $v1,-0x40e0($v0)
LA:
 j 0x8009aee0
 nop
"""),
# leitor de menus: modo 2, igual (e, de 0x80 em diante, um byte vale duas letras; o bit 29 do ponteiro marca a segunda)
# igual ao de diálogo ($a1 = estado)
('menu',f"""
 lbu $v0,8($a1)
 nop
 slti $v1,$v0,2
 beqz $v1,LA
 nop
 bnez $v0,LD
 nop
 j {COD2}
 nop
LD:
 j 0x80099f94
 nop
LA:
 lw $v0,($a1)
LE:
 nop
 lbu $v1,0($v0)
 addiu $v0,$v0,1
 addiu $a0,$zero,2
 bne $v1,$a0,LB
 sltiu $a0,$v1,0x10
 lbu $a0,0($v0)
 lb $v1,1($v0)
 addu $v0,$v0,$a0
 sll $v1,$v1,8
 addu $v0,$v0,$v1
 b LE
 nop
LB:
 slti $at,$v1,0x80
 bnez $at,LF
 nop
 sll $v1,$v1,1
 lui $a0,{hi(DIG)}
 addu $a0,$a0,$v1
 lui $at,0x2000
 and $v1,$v0,$at
 bnez $v1,LG
 xor $v0,$v0,$at
 lbu $v1,{lo(DIG)-0x100}($a0)
 addiu $v0,$v0,-1
 b LF
 move $a0,$zero
LG:
 lbu $v1,{lo(DIG)-0xff}($a0)
 move $a0,$zero
LF:
 sw $v0,($a1)
 bnez $a0,LC
 nop
 addiu $v1,$v1,{G0}
LC:
 j 0x80099fd0
 nop
"""),
# código 1 no leitor de menus: em texto de 8 bits liga o português, em 16 bits volta a 8
('menuliga',"""
 lbu $v0,4($a1)
 lbu $v1,8($a1)
 addiu $v0,$v0,-1
 or $a0,$v0,$v1
 bnez $a0,LA
 nop
 addiu $v0,$zero,2
LA:
 j 0x8009a080
 sb $v0,8($a1)
"""),
]
# trechos que moram no motor, no espaço que sobrou das descrições
TRECHOS2=[
# nomes de personagens (na ficha e na tela de digitar) são sempre letras portuguesas, sem prefixo
('nome',lambda E:f"""
 lw $v0,($a1)
 lui $at,0x8008
 ori $at,$at,0x6e00
 subu $at,$v0,$at
 sltiu $at,$at,0x600
 bnez $at,LA
 lui $at,0x800e
 addiu $at,$at,0x1a60
 subu $at,$v0,$at
 sltiu $at,$at,8
 bnez $at,LA
 addiu $v0,$zero,2
 j 0x80099fbc
 move $v0,$zero
LA:
 j {E['menu']}
 sb $v0,8($a1)
"""),
# quadro de letras da tela de nomes: letra pequena, uma a cada 12 pontos ($a0 = código-0x10)
('quadro',lambda E:f"""
 lui $a2,{hi(LARG)}
 addiu $a2,$a2,{lo(LARG+0x6a)}
 addiu $at,$zero,8
 j 0x8009a500
 addiu $a3,$a0,{G8}
"""),
# rótulo seguido de número: o número continua onde ficava em japonês ($s0 = distância, $s1 = rótulo)
('rotulo',lambda E:f"""
 move $v0,$s1
LA:
 lbu $v1,0($v0)
 addiu $v0,$v0,1
 bnez $v1,LA
 nop
 lbu $v1,0($v0)
 lui $a0,0x800e
 lhu $v0,-0x410c($a0)
 addu $v1,$v1,$s0
 addu $v0,$v0,$v1
 jr $ra
 sh $v0,-0x4108($a0)
"""),
# nome sendo digitado: uma letra por caixa de 14 pontos
('caixas',lambda E:f"""
 lui $at,{hi(RAX)}
 sw $ra,{lo(RAX)}($at)
 addiu $v0,$zero,1
 jal 0x80099b2c
 sb $v0,{lo(CAIXA)}($at)
 lui $at,{hi(RAX)}
 lw $ra,{lo(RAX)}($at)
 nop
 jr $ra
 sb $zero,{lo(CAIXA)}($at)
"""),
]
def codigo2(E):
    a=COD2;t=b'';F={}
    for n,s in TRECHOS2:
        F[n]=a;c=asm(s(E),a);t+=c;a+=len(c)
    # combate: rotinas e títulos (ver combate.py)
    import combate as C
    t+=bytes(-len(t)%4);a=COD2+len(t);EST=a;t+=bytes(8);a+=8
    for n,s in C.trechos(sys.modules[__name__],EST):
        F[n]=a;c=asm(s(a),a);t+=c;a+=len(c)
    o,x=C.titulos(sys.modules[__name__],JP10());F['titulos']=(a,o);t+=x
    print('segundo bloco',len(t),0x380)
    assert len(t)<=0x380;return t.ljust(0x400,b'\0'),F
COMB=lambda:(lambda b:dec(b[:9+struct.unpack_from('<I',b,1)[0]]))(open(B0+'orig/DAT/DATA.BIN','rb').read()[W[1045]&~0x7ff:W[1046]&~0x7ff])
def JP10():
    "nome da técnica secreta (título 10), que fica como no original"
    d=COMB();a=0x80134ef0-0x800e9308+0x8e;b=a
    while d[b:b+2]!=b'\0\0':b+=2
    return d[a:b]
def letras8(t):
    "desenha a letra pequena na textura (TIM 256x256 de 4 bits), com o degradê e a sombra do jogo"
    t=bytearray(t);p=8+struct.unpack_from('<I',t,8)[0]+12
    def poe(x,y,v):
        q=p+y*128+x//2;t[q]=t[q]&15|v<<4 if x&1 else t[q]&0xf0|v
    for i,c in enumerate(PT):
        g=G8+i;X=g%32*8;Y=128+g//32*8;b=bitmap8(c)[0]
        on=lambda x,y:0<=x<8 and 0<=y<8 and b[y]>>(7-x)&1
        for y in range(8):
            for x in range(8):poe(X+x,Y+y,(15,15,15,14,13,12,11,10)[y] if on(x,y) else 1 if on(x-1,y) or on(x-1,y-1) or on(x,y-1) else 0)
    return bytes(t)
def codigo():
    a=COD;t=b'';E={}
    for n,s in TRECHOS:
        E[n]=a;c=asm(s,a);c+=bytes(-len(c)%4);t+=c;a+=len(c)
    assert a<=FIM,(hex(a),hex(FIM))
    return t,E
def fonte(f):
    f=bytearray(f);larg=bytearray();f[0x6b9*28:0x700*28]=bytes(71*28)
    for i,c in enumerate(PT):
        l,w=bitmap(c);larg.append(w|LP[c]<<4);f[(G0+i)*28:(G0+i+1)*28]=struct.pack('<14H',*l)
    t=codigo()[0];print('livre no fim da fonte',FIM-COD-len(t));o=LARG-FONTE;f[o:o+len(larg)]=larg;import menus;d=menus.pares(PT,quebra);f[DIG-FONTE:DIG-FONTE+len(d)]=d;o=COD-FONTE;f[o:o+len(t)]=t
    return bytes(f)
A=0x8008e970
NOMES=[('Cress','クレス'),('Mint','ミント'),('Arche','アーチェ'),('Klaus','クラース'),('Chester','チェスター'),('Suzu','すず')]
def motor(m):
    m=bytearray(m);_,E=codigo()
    def por(a,t,antigo):
        b=asm(t,a);assert m[a-A:a-A+4]==asm(antigo,a)[:4],(hex(a),m[a-A:a-A+4].hex());m[a-A:a-A+len(b)]=b
    por(0x8009a0bc,'move $at,$a0','nop')
    def salto(a,n,antigo,op='j'):
        por(a,f'{op} {E[n]}\nnop',antigo)
    salto(0x8009a33c,'avanco','lhu $v0,-0x4108($t1)')
    salto(0x8009b770,'leitor','lw $v0,-0x40dc($s1)')
    salto(0x8009b2d8,'limite16','nop','jal');salto(0x8009b338,'limite15','nop','jal')
    salto(0x8009aed8,'cabeca','lui $v0,0x800e')
    salto(0x80099f84,'menu','lbu $v0,8($a1)');salto(0x8009a000,'menuliga','lbu $v0,4($a1)')
    struct.pack_into('<I',m,0x8008ea58-A+4,E['liga'])
    salto(0x8009a4a4,'pequena','addu $a3,$a0,$zero');por(0x8009a6a0,'addu $v0,$v0,$at','addiu $v0,$v0,8')
    assert struct.unpack_from('<2I',m,0x800b7d94-A)==(0x8009a4a4,0x8009a368);struct.pack_into('<I',m,0x800b7d98-A,E['titulo'])
    salto(0x80099914,'medida','lui $v0,0x800b')
    por(0x800a4660,'sh $a0,0($v1)','sh $a0,0x22($v1)')  # mensagem 107: o item vem no começo
    b=lo(BUF);assert hi(BUF)==0x800e
    def imm(a,velho,novo):
        w=struct.unpack_from('<I',m,a-A)[0];assert w&0xffff==velho&0xffff,(hex(a),hex(w));struct.pack_into('<I',m,a-A,w&0xffff0000|novo&0xffff)
    for a in(0x8009ae80,0x8009b02c,0x8009b0b4,0x8009b17c,0x8009b558,0x8009b5f0,0x8009bca0,0x8009c1e0,0x8009c3ac,0x8009c470,0x8009c794):imm(a,-0x4068,b)
    def sa(a,v,n):
        w=struct.unpack_from('<I',m,a-A)[0];assert w>>26==0 and w&63==0 and w>>6&31==v,(hex(a),hex(w));struct.pack_into('<I',m,a-A,w&~(31<<6)|n<<6)
    for x,y in((0x8009ae84,0x8009ae8c),(0x8009b0c4,0x8009b0cc),(0x8009b278,0x8009b280),(0x8009b3d0,0x8009b3d8),(0x8009b420,0x8009b42c),(0x8009b560,0x8009b568),(0x8009b5f4,0x8009b5fc)):sa(x,4,2);sa(y,2,5)
    for a in(0x8009b030,0x8009c1e4,0x8009c798):imm(a,0xcc,0x1e0)
    for a in(0x8009b058,0x8009c214,0x8009c7dc):imm(a,-0x44,-0xa0)
    imm(0x8009bcd4,0x44,0xa0);imm(0x8009c478,0x44,0xa0);imm(0x8009c4a0,0x104,0x270);imm(0x8009c4f8,0x104,0x270);imm(0x8009c55c,-0x3f9c,b+0x1e0)
    import menus;menus.aplica(m,A,quebra,PT,(COD2,0x400))
    t2,F=codigo2(E);m[COD2-A:COD2-A+len(t2)]=t2
    # nomes de até 7 letras
    por(0x8009ba00,'addiu $a1,$zero,2','addu $a1,$zero,$zero')
    por(0x800abad0,f'jal {F["quadro"]}','jal 0x8009a4a4');por(0x800abc54,f'jal {F["caixas"]}','jal 0x80099b2c')
    for a,v,n in((0x80098730,6,7),(0x800ab788,6,7),(0x800ab810,6,7),(0x800ab808,6,7),(0x800ab81c,6,7),(0x800ab8a4,6,7),(0x800abc78,6,7),(0x800ab4a8,5,6),(0x800abbd4,0x7c,0x88)):imm(a,v,n)
    por(0x800b17b8,f'nop\nnop\njal {F["rotulo"]}\nnop','sll $s0,$s0,0x10')
    # lista de itens em duas colunas: nome mais largo, segunda coluna 12 pontos à esquerda
    imm(0x800a59c0,0x40,0x58);imm(0x800a56d8,0xca,0xbe);d=0x800caffc-A;assert m[d]==0x28 and m[d+4]==0x94;m[d+4]=0x88
    imm(0x800a3ecc,0x74,0x9c)  # lista de itens: quantidade mais à direita
    # números dentro das falas: algarismos estreitos, da fonte portuguesa
    d=0x8008ea54-A;assert m[d:d+4]==bytes(4);m[d:d+4]=b'\1%d\0';imm(0x8009bae4,0xea50,0xea54)
    por(0x8009baf4,'addiu $s1,$s1,1','lui $v0,0x800b');por(0x8009baf8,'addiu $v1,$zero,0x15','addiu $v1,$v0,0x785c');por(0x8009bb08,'nop','lbu $v0,0($v0)')
    # menu principal: as dez opções viram texto (no japonês, parte era imagem)
    op='Técnicas,Equipar,Itens,Estratégia,Formação,Títulos,Cozinhar,Estado,Ajustes,Salvar'.split(',')
    tb=b'';tx=b''
    for n in op:tb+=struct.pack('<H',len(tx));tx+=b'\1'+cod(n)+b'\0'
    d=OPC-A;m[d:d+20+len(tx)]=tb+tx;assert 20+len(tx)<=0x80
    for a in(0x800a0f5c,0x800a1020):imm(a,0x800d,hi(OPC))
    imm(0x800a0f64,-0x65d8,lo(OPC));imm(0x800a103c,-0x65cc,lo(OPC+20))
    por(0x800a1000,'addiu $a0,$zero,0x13','addiu $a0,$zero,0x1c');por(0x800a1018,'move $a2,$zero','addiu $a2,$zero,1')
    d=0x800cadf8-A;assert m[d:d+4]==bytes([0,1,0x80,2]);m[d:d+10]=bytes(range(10))
    d=0x800cb330-A;assert m[d+2]==6 and m[d+6]==6,m[d:d+8].hex();m[d+2]=m[d+6]=7
    return bytes(m)
MAXPX=218;MAXC=38
_L=lambda n:open(B0+'pt/_%s.txt'%n).read().split('\n')
def nomeref(m):
    "nome que <8:id> (item) ou <9:id> (técnica, título) mostra na tela, para medir a linha"
    k,i=int(m[1]),int(m[2],16);i=i&0xfff
    if k==8:l=_L('itens');j=i-32
    elif i>=0x200:return 'MM'  # ícone de botão
    elif i<0x180:l=_L('tecnicas');j=i-129
    else:l=_L('titulos');j=i-384
    return re.sub('[©×]','M',l[j]) if 0<=j<len(l) and l[j].strip() else 'M'*10
def px(s):
    # nome editável conta como o maior nome padrão
    s=re.sub(r'<99:0d0001\w+>(\{\w{4}\})+','M',s);s=re.sub(r'<99:\w+>|<11:\w+>\{\w{4}\}','M'*10,s);s=re.sub(r'<12:\w+>\{\w{4}\}','M'*10,s);s=re.sub(r'<14:\w+>(\{\w{4}\})+','00',s);s=re.sub(r'\{\w{4}\}','',s);s=re.sub(r'\{\d\}','Chester',re.sub(r'<[^>]*>','',re.sub(r'<([89]):(\w+)>',nomeref,s)));return sum(LG[c] for c in s),len(s)
def quebra(s):
    L=[]
    for par in s.split('/'):
        a=''
        for p in par.split(' '):
            t=a+' '+p if a or (p=='' ) else p
            w,n=px(t)
            if a.strip() and (w>MAXPX or n>MAXC):L.append(a);a=p
            else:a=t
        L.append(a)
    return L
def cod(s):
    r=b''
    for c in re.findall(r'<\w+:\w+>|\{\w+\}|.',s,re.S):
        if c[0]=='<':
            a,b=c[1:-1].split(':');a=int(a);r+=bytes.fromhex(b[:2]+b[4:] if b[:4] in('0d00','0e00') else b) if a==99 else bytes([a])+int(b,16).to_bytes(4 if a==10 else 2,'little')
        elif c[0]=='{':
            r+=bytes([7,int(c[1:-1],16),0]) if len(c)==3 else int(c[1:-1],16).to_bytes(2,'little')
        else:r+=bytes([{'|':4,'\n':3,'^':15}[c]]) if c in'|\n^' else bytes([0x10+PT.index(c)])
    return r
def fala(pt,jp):
    "texto traduzido (formato de pt/*.txt) + original legível -> bytes"
    m=re.match(r'(?:\{(\w{4})\})?((?:<[56]:\w+>)*)',jp);auto=m[1] in('4e01','1a01','4f01','1501')
    ini,fim=m[2],''
    e=re.search(r'((?:~|<[56]:\w+>)*)\|?$',jp)
    if e:fim=''.join(re.findall(r'~|<6:0>|<5:ffff>',e[1])).replace('~','^')
    quem='';P=[]
    for pg in re.split(r'(?<!\\)\|',pt):
        k=re.match(r'([^>/|<]*)>',pg)
        if k:quem=k[1];pg=pg[k.end():]
        nome='{%s}'%quem if quem in list('123456') else quem
        if not k and re.match('<5:0>|<6:2>',pg) and '<6:0>' not in pg:nome=''  # perguntas do sistema não têm dono
        L=quebra(pg);cap=3 if nome else 4
        for i in range(0,len(L),cap):P.append('\n'.join(([nome] if nome else [])+L[i:i+cap]))
    lim=[p for p in P if sum(px(l)[1] for l in p.split('\n'))>124]
    if lim:print('AVISO página longa',lim)
    if jp.endswith('|'):fim+='|' 
    c=cod(ini+'|'.join(P)+fim)
    return (b'\xff\0' if auto else b'')+b'\1\0'+c+b'\0'
def roteiro(x,pt):
    "troca as mensagens traduzidas; o que não cabe no lugar vai para as sobras ou para o fim"
    o=struct.unpack_from('<I',x,4)[0];M=dict(msgs(x,o));y=bytearray(x[o:]);sob=[];fila=[]
    for a,s in pt.items():
        j=leg(x[o+a:o+M[a]]);t=fala(s,j);n=M[a]-a
        if len(t)<=n:
            y[a:a+n]=t.ljust(n,b'\0');sob.append([a+len(t),a+n])
        else:
            cab=t[:t.index(b'\1\0')+2];assert n>=len(cab)+3,(hex(a),j,s)
            fila.append((a,cab,t[len(cab):]));sob.append([a+len(cab)+3,a+n])
    for a,cab,t in sorted(fila,key=lambda f:-len(f[2])):
        cand=[g for g in sob if g[1]-g[0]>=len(t)]
        if cand:
            g=min(cand,key=lambda g:g[1]-g[0]);d=g[0];g[0]+=len(t)
        else:d=len(y);y+=bytes(len(t))
        y[d:d+len(t)]=t;p=a+len(cab)+1;assert -0x8000<=d-p<0x8000,(hex(a),d-p)
        y[a:p-1]=cab;y[p-1]=2;y[p:p+2]=struct.pack('<h',d-p)
    y+=bytes(-len(y)%4);assert len(y)<0x10000
    return x[:o]+bytes(y)
def le(n):
    f=B0+'pt/%02d.txt'%n
    if not os.path.exists(f):return {}
    return {int(l.split(' ',1)[0],16):l.rstrip('\n').split(' ',1)[1] for l in open(f) if l.strip() and l[0]!='#'}
REC={}
def monta(saida):
    D0=open(B0+'orig/DAT/DATA.BIN','rb').read();D=bytearray(D0)
    tam={}
    def grava(i,novo):
        a=W[i]&~0x7ff;fim=W[i+1]&~0x7ff;assert len(novo)<=fim-a,(i,len(novo),fim-a);D[a:a+len(novo)]=novo;D[a+len(novo):fim]=bytes(fim-a-len(novo))
    e=raw(0);o=struct.unpack_from('<I',e,0x5bb9)[0]+9;f=enc(fonte(dec(bytes(e[0x5bb8:]))));assert len(f)<=o;e=e[:0x5bb8]+f.ljust(o,b'\0')+e[0x5bb8+o:];f=enc(letras8(dec(bytes(e[0x24:]))));print('letra pequena',len(f),0x2460);assert len(f)<=0x2460;grava(0,e[:0x24]+f.ljust(0x2460,b'\0')+e[0x2484:])
    f=enc(motor(dec(raw(2))));print('motor',len(f),len(raw(2)));grava(2,f)
    import combate as C
    _,E_=codigo();_,F_=codigo2(E_);f=enc(C.aplica(COMB(),sys.modules[__name__],F_,*F_['titulos']));print('combate',len(f));grava(1045,f)
    import monstros as Z
    P=Z.nomes(B0);grava(Z.LIVRO,Z.livro(raw(Z.LIVRO),sys.modules[__name__],P))
    import sorteio as A
    grava(A.ENT,A.nomes(raw(A.ENT),sys.modules[__name__]))
    import imagens as I
    grava(0,I.tudo(0,bytes(D[W[0]&~0x7ff:W[1]&~0x7ff]),sys.modules[__name__])[0])
    for i in I.ENT:grava(i,I.tudo(i,D0[W[i]&~0x7ff:W[i+1]&~0x7ff],sys.modules[__name__])[0])
    for i in Z.LUTA:grava(i,Z.luta(D0[W[i]&~0x7ff:W[i+1]&~0x7ff],sys.modules[__name__],P))
    for n,(x,l) in enumerate(todos()):
        pt=le(n)
        if not pt:continue
        o=struct.unpack_from('<I',x,4)[0];M=[a for a,b in msgs(x,o) if b-a>4];ru=[a for a in pt if a not in M];assert not ru,(n,[hex(a) for a in ru])
        y=roteiro(x,pt);b=enc(y);ap=None
        for i in l:
            d=raw(i);k=struct.unpack_from('<I',d)[0];tb=[list(struct.unpack_from('<II',d,4+8*q)) for q in range(k)];base=4+8*k
            q=[q for q in range(k) if tb[q][0]==8][0];p=tb[q][1];z=struct.unpack_from('<I',d,base+p+1)[0]+9
            fimb=min([t[1] for t in tb if t[1]>p]+[len(d)-base]);nv=b.ljust(max(fimb-p,(len(b)+3)&~3),b'\0');dl=len(nv)-(fimb-p)
            for t in tb:
                if t[1]>p:t[1]+=dl
            corpo=d[base:base+p]+nv+d[base+fimb:]
            cabe=(W[i+1]&~0x7ff)-(W[i]&~0x7ff)
            # se passou do espaço no disco, recompacta melhor as outras partes do mesmo mapa
            for t in sorted(tb,key=lambda t:-t[1]):
                if base+len(corpo)<=cabe:break
                pt_=t[1];nx=min([u[1] for u in tb if u[1]>pt_]+[len(corpo)]);bl=corpo[pt_:nx]
                if pt_==p or bl[0] not in(1,3):continue
                zz=struct.unpack_from('<I',bl,1)[0]+9
                if bl not in REC:REC[bl]=enc(dec(bl[:zz]))
                r=REC[bl];r=r.ljust((len(r)+3)&~3,b'\0')
                if len(r)>=len(bl):continue
                corpo=corpo[:pt_]+r+corpo[nx:]
                for u in tb:
                    if u[1]>pt_:u[1]-=len(bl)-len(r)
            novo=struct.pack('<I',k)+b''.join(struct.pack('<II',*t) for t in tb)+corpo
            fol=((W[i+1]&~0x7ff)-(W[i]&~0x7ff))-len(novo);ap=fol if ap is None else min(ap,fol);grava(i,novo)
            tam[i]=len(novo)
        falta=[a for a in M if a not in pt]
        print('roteiro %02d: %d de %d falas, memória %+d, compactado %d (era %d), folga no disco %d'%(n,len(pt),len(M),len(y)-len(x),len(b),z,ap))
    open(saida,'wb').write(D)
    H=bytearray(open(B0+'orig/DAT/HEAD.BIN','rb').read())
    for i,n in tam.items():
        if W[i]&0x7ff:
            n=max(n,((W[i+1]>>11)-(W[i]>>11)-1)*2048+1);struct.pack_into('<I',H,4*i,W[i]&~0x7ff|n%2048)
    open(B0+'run/HEAD.BIN','wb').write(H)
if __name__=='__main__':
    from disco import disco
    os.makedirs(B0+'run',exist_ok=True)
    monta(B0+'run/DATA.BIN');disco(B0+'run/pt.bin',{'DAT/DATA.BIN':B0+'run/DATA.BIN','DAT/HEAD.BIN':B0+'run/HEAD.BIN'})
