from ent import *;from tab import T
import struct
m=dec(raw(2));A=0x8008e970
def le8(m,p,modo=0):
    "texto do motor legível e bytes usados; ⁰/¹ marcam troca de modo"
    r='';q=p
    while 1:
        if modo:c=m[q]|m[q+1]<<8;q+=2
        else:c=m[q];q+=1
        if c==0:break
        if c in(1,2):modo=c-1;r+='⁰¹'[modo]
        elif c==3:r+='/'
        elif c==4:r+='|'
        elif 5<=c<=9 or c==13 or c==14:r+='<%d:%x>'%(c,m[q]|m[q+1]<<8);q+=2
        elif c>=16 and c-16<len(T):r+=T[c-16]
        else:r+='{%x}'%c
        if q-p>800:break
    return r,q-p
def tabela(a,modo=0):
    p=a-A;o=[];q=p
    # a tabela termina onde começam os textos: primeiro deslocamento 0 = início
    n=None;u=lambda k:struct.unpack_from('<H',m,p+2*k)[0]
    k=1
    while u(k)>=u(k-1) :k+=1
    return k,[u(i) for i in range(k)]
if __name__=='__main__':
    for a in(0x800bca46,0x800bd8ba,0x800c6002,0x800c7396,0x800c77d6,0x800c7946,0x800c900e,0x800c90a6,0x800c92e0,0x800c9a46):
        k,o=tabela(a);print(hex(a),k,o[:6],o[-4:],hex(a+2*k))
        for n in range(k-2,k+2):
            b=a-A+2*n
            print('  ',n,[le8(m,b+x)[0][:16] for x in o[1:7]])
