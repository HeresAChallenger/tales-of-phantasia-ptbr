from refs import *
from tab import T
import re
def leg(b):
    "bytes originais -> texto legível; o código 13 (título de alguém) leva até 11 bytes de parâmetro; <99:hex> guarda tudo cru"
    r='';i=0;n=len(b)//2*2 if len(b)<13 else len(b);u=lambda i:b[i]|b[i+1]<<8 if i+1<len(b) else 0
    while i+1<n:
        c=u(i);i+=2
        if c==0:break
        elif c==3:r+='/'
        elif c==4:r+='|'
        elif c==0xf:r+='~'
        elif c==10:r+='<10:%x>'%(u(i)|u(i+2)<<16);i+=4
        elif c==13 or c==14 and tam(b+bytes(12),i-2) in(7,9):
            t=tam(b+bytes(12),i-2)-2;r+='<99:%02x00%s>'%(c,b[i:i+t].hex());i+=t
        elif 5<=c<=14:r+='<%d:%x>'%(c,u(i));i+=2
        elif 16<=c<16+len(T):r+=T[c-16]
        else:r+='{%x}'%c
    return r
def todos():
    U={}
    for i in range(45,667):
        try:m=mapa(i)
        except Exception:continue
        for t,x in m:
            if t==8:U.setdefault(x,[]).append(i)
    return sorted(U.items(),key=lambda k:k[1][0])
if __name__=='__main__':
    C=collections.Counter();mx=0;LL=collections.Counter()
    for n,(x,l) in enumerate(todos()):
        o=struct.unpack_from('<I',x,4)[0];M=msgs(x,o);s=[]
        for a,b in M:
            t=leg(x[o+a:o+b])
            for k in re.findall(r'<(\w+):',t):C[k]+=1
            for k in re.findall(r'\{\w+\}',t):C[k]+=1
            for p in re.split(r'[|~]',t):LL[p.count('/')+1]+=1
            s.append('%04x %d %s'%(a,b-a,t))
        open('txt/%02d.txt'%n,'w').write('\n'.join(s)+'\n')
        0 and print(n,l[0],len(l),len(M),sum(len(leg(x[o+a:o+b])) for a,b in M),leg(x[o:o+M[0][1]])[:40])
