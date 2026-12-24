"""Combate (entrada 1045 do DATA.BIN, carregada em 0x800e9308): escreve com rotina própria de letra 8x8.
Aqui ela passa a entender o modo português (código 1 liga/desliga, código 2 salta, nomes dos heróis sem prefixo)."""
import struct
BASE=0x800e9308;ENT=1045
ROT={18:'Mão',19:'Corte',20:'Estoc.',21:'Defesa',22:'Agil.',23:'Acerto',24:'Esquiva',25:'Sorte',27:'Peso',28:'Força',29:'Crítico',30:'Atord.',31:'Elem.',35:'Domínio',36:'Voltar'}
IGUAL=(26,32,33,37)                 # LV, HP, TP e PAUSE ficam com a letra original
TIT=['Técnicas','Estratégia','Formação','Itens',' dominada!','Os feitiços estão selados!','Erro ao iniciar','O grupo caiu','Fuga!','Os feitiços se dissiparam!',None,'']
def trechos(M,E):
    "duas rotinas novas, que moram no segundo bloco de código do motor"
    hi,lo,LARG=M.hi,M.lo,M.LARG
    return [('procura',lambda a:f"""
 lui $t0,{hi(E)}
 lw $t1,{lo(E)}($t0)
 lui $t4,0x8000
LI:
 addiu $t2,$s3,-1
 subu $t3,$t1,$t2
 beqz $t3,LJ
 nop
 beq $t3,$t4,LP
 lui $t3,0x8008
 ori $t3,$t3,0x6e00
 subu $t3,$t2,$t3
 sltiu $t3,$t3,0x600
 bnez $t3,LP
 nop
LJ:
 addiu $t5,$zero,1
 beq $a1,$t5,LT
 xor $t3,$s3,$t4
 sw $s3,{lo(E)}($t0)
 addiu $t5,$zero,8
 j 0x80132f48
 sw $t5,{lo(E+4)}($t0)
LP:
 sltiu $t5,$a1,0x10
 beqz $t5,LL
 addiu $t5,$zero,2
 beq $a1,$t5,LS
 move $t3,$s3
LT:
 sw $t3,{lo(E)}($t0)
 sw $zero,{lo(E+4)}($t0)
 jr $ra
 addiu $v0,$zero,-1
LS:
 lbu $t5,0($s3)
 lb $t3,1($s3)
 addu $s3,$s3,$t5
 sll $t3,$t3,8
 addu $s3,$s3,$t3
 lbu $a1,0($s3)
 addiu $s3,$s3,1
 b LP
 nop
LL:
 xor $t3,$s3,$t4
 sw $t3,{lo(E)}($t0)
 addiu $a1,$a1,-0x10
 lui $t3,{hi(LARG)}
 addu $t3,$t3,$a1
 lbu $t3,{lo(LARG)}($t3)
 sll $v0,$a1,3
 srl $t3,$t3,4
 sw $t3,{lo(E+4)}($t0)
 sb $v0,0($a0)
 srl $v0,$a1,5
 sll $v0,$v0,3
 addiu $v0,$v0,{128+M.G8//32*8}
 sb $v0,1($a0)
 jr $ra
 move $v0,$zero
"""),('anda',lambda a:f"""
 lui $v1,{hi(E+4)}
 lw $v1,{lo(E+4)}($v1)
 jr $ra
 addu $v0,$v0,$v1
""")]
def titulos(M,jp10):
    "títulos em 2 bytes por letra; devolve (deslocamentos, texto) a partir do endereço da tabela nova"
    t=b'\0\0';o=[]
    for s in TIT:
        o.append(len(t))
        t+=(jp10 if s is None else b''.join(struct.pack('<H',M.G0+0x10+M.PT.index(c)) for c in s))+b'\0\0'
    return o,t
def aplica(d,M,F,TT,o):
    d=bytearray(d)
    def por(a,t,antigo):
        n=M.asm(antigo,a);p=a-BASE;assert d[p:p+len(n)]==n,(hex(a),d[p:p+len(n)].hex());b=M.asm(t,a);d[p:p+len(b)]=b
    for a in(0x801332f4,0x80133634):por(a,f"jal {F['procura']}",'jal 0x80132f48')
    for a in(0x801333e8,0x80133728):por(a,f"jal {F['anda']}\nlhu $v0,0x10($sp)\nsh $v0,0x10($sp)\nnop",'lhu $v0,0x10($sp)\nnop\naddiu $v0,$v0,8\nsh $v0,0x10($sp)')
    # nomes dos monstros já vêm prontos: só copia (antes convertia de Shift-JIS)
    por(0x80132ee0,'CN:\nlbu $v0,0($a1)\naddiu $a1,$a1,1\nsb $v0,0($a0)\nbnez $v0,CN\naddiu $a0,$a0,1\njr $ra\nnop','lbu $v0,0($a1)')
    por(0x800f0c58,'addiu $v0,$v0,0x56','addiu $v0,$v0,0x40')   # quantidade dos itens mais à direita
    p=0x80133600-BASE;assert d[p:p+4]==bytes.fromhex('53004014'),d[p:p+4].hex();d[p:p+4]=bytes(4)   # nomes que eram em kanji de 12x12 usam a letra pequena
    por(0x80132944,f'lui $v0,{M.hi(TT)}\naddiu $v0,$v0,{M.lo(TT)}','lui $v0,0x8013\naddiu $v0,$v0,0x4ef0')
    struct.pack_into('<12H',d,0x80134ed8-BASE,*o)
    T,S,fim=0x80134dc0-BASE,0x80134e0c-BASE,0x80134ed8-BASE
    vel=struct.unpack_from('<38H',d,T);t=b'\0';n=[0]*38
    for i in range(18,38):
        a=S+vel[i];b=bytes(d[a:d.index(0,a)])
        if i in ROT:b=b'\1'+M.cod(ROT[i])
        elif i==34:b=b'\1'+M.cod('Gasto ')+b'\1'+b[-2:]
        else:assert i in IGUAL
        n[i]=len(t);t+=b+b'\0'
    assert len(t)<=fim-S,(len(t),fim-S);d[S:fim]=t.ljust(fim-S,b'\0');struct.pack_into('<38H',d,T,*n)
    return bytes(d)
