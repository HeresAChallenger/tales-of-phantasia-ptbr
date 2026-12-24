from arq import *;import struct,collections
def tam(x,b):
    "tamanho, em bytes, do código de controle em b (13 e 14 podem levar uma conta de tamanho ímpar)"
    c=x[b]
    if c==13:return 7 if x[b+2]==0x80 and x[b+8]==0xc0 else 13
    if c==14 and x[b+4]==0x10 and x[b+5]!=0xc0 and x[b+8]==0xc0:return 7
    if c==14 and x[b+6]==0xc0 and x[b+7]==0x10 and x[b+10]==0xc0:return 9
    return 6 if c==10 else 4
def msgs(x,o):
    "limites das mensagens; algumas começam em endereço ímpar"
    a=o;L=[]
    def ok(p,k=4):
        for q in range(p,min(p+2*k,len(x)-1),2):
            if x[q]|x[q+1]==0:return True
            if x[q+1]>7 :return False
        return True
    while a<len(x)-1:
        if not ok(a) and not ok(a+2) and (ok(a+1) or ok(a+3)):a+=1
        b=a
        while b<len(x)-1 and x[b:b+2]!=b'\0\0':
            b+=tam(x,b) if x[b+1]==0 and 5<=x[b]<=14 else 2
        L.append((a-o,b+2-o));a=b+2
    return L
if __name__=='__main__':
    U={}
    for i in range(45,667):
        try:m=mapa(i)
        except Exception:continue
        for t,x in m:
            if t==8:U.setdefault(x,[]).append(i)
    C=collections.Counter();tot=0;sem=0
    for x,l in U.items():
        o=struct.unpack_from('<I',x,4)[0];M=msgs(x,o);st={a for a,b in M if b-a>2};ach=set()
        for p in range(8,o-1):
            v=struct.unpack_from('<H',x,p)[0]
            if v in st:C[x[p-2:p].hex()]+=1
        for p in range(8,o-1):
            pass
        tot+=len(st)
    print(tot);print(C.most_common(40))
    x=[x for x,l in U.items() if 68 in l][0];o=0x1584
    print(x[0x1130:0x11d0].hex(' ',2)); print(o,len(x)-o)
