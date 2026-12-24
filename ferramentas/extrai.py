from refs import *
from tab import T
import re
def leg(b):
    r='';i=0;u=struct.unpack('<%dH'%(len(b)//2),b[:len(b)//2*2])
    while i<len(u):
        c=u[i]
        if c==0:break
        elif c==3:r+='/'
        elif c==4:r+='|'
        elif c==0xf:r+='~'
        elif c==10 and i+2<len(u):
            r+='<10:%x>'%(u[i+1]|u[i+2]<<16);i+=2
        elif 5<=c<=14:
            r+='<%d:%x>'%(c,u[i+1] if i+1<len(u) else 0);i+=1
        elif 16<=c<16+len(T):r+=T[c-16]
        else:r+='{%x}'%c
        i+=1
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
