"""Textos dos menus: nomes, itens, técnicas, descrições e mensagens do sistema."""
import re,struct,sys,os
from tab import T
from dumpt import TB
from tabs import le8
import __main__ as M0
B0=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/'+'pt/_'
def carrega(n):
    f=B0+n+'.txt'
    if not os.path.exists(f):return {}
    L=[l for l in open(f).read().split('\n') if l]
    if n=='itens':
        r=[]
        for l in L:
            m=re.match(r'(.*)\*(\d+)$',l);r+=[m[1]]*int(m[2]) if m else [l]
        return dict(enumerate(r))
    if re.match(r'\d+ ',L[0]):return {int(l.split(' ',1)[0]):l.split(' ',1)[1] for l in L}
    return dict(enumerate(L))
TIPO=[(range(1,15),'espada'),([15,45],'lança'),([16,17,46],'machado'),([18],'alabarda'),(list(range(19,26))+[47],'arco'),(range(26,29),'cajado'),(range(29,35),'livro'),([35,36],'roupa'),(range(37,41),'armadura'),(range(41,44),'elmo'),([44],'chapéu')]
def cod8(s,PT,junta=False):
    "letras portuguesas em modo 2; os outros sinais do jogo saem e voltam com o código 1"
    r=b'\1'
    L=re.findall(r'<\d+:\w+>|.',s)
    if junta:
        P=set(PARES);L=[]
        for t in re.findall(r'<\d+:\w+>|/|(?:(?!<\d+:\w+>|/).)+',s):
            if len(t)>1 and t[0]=='<' and t[-1]=='>' :L.append(t)
            else:L+=guloso(t,P)
    for c in L:
        if len(c)==2 and junta:r+=bytes([0x80+PARES.index(c)]);continue
        if c[0]=='<' and len(c)>1:a,b=c[1:-1].split(':');r+=bytes([int(a)])+int(b,16).to_bytes(2,'little')
        elif c=='/':r+=b'\3'
        elif c in PT:r+=bytes([0x10+PT.index(c)])
        else:
            g=T.index(c)+0x10
            r+=b'\1'+(bytes([g]) if g<256 else b'\2'+g.to_bytes(2,'little')+b'\1\0')+b'\1'
    return r
DESC=lambda n:n.startswith('desc') or n in('sistema','efrec')
PARES=[]
def parte(s,PT):return re.findall('[%s]+'%re.escape(PT.replace('','')),re.sub(r'<\d+:\w+>|/','\1',s))
def pares(PT,quebra):
    "128 pares de letras mais usados nas descrições (cada passo recalcula, pares só de letras simples)"
    if not PARES:
        S=[p for n,*_ in TB if DESC(n) for s in carrega(n).values() for p in parte(s,PT)]
        from collections import Counter
        C=Counter()
        for s in S:C.update(s[i:i+2] for i in range(len(s)-1))
        esc=['he','st']+[p for p,_ in C.most_common(130) if p not in('he','st')][:126]
        for _ in range(12):
            U=Counter();r=set(esc)
            for s in S:
                for j in guloso(s,r):U[j]+=1
            ruins=[p for p in esc if U[p]<25][:10]
            N=Counter()
            for s in S:
                q=guloso(s,r)
                for a,b in zip(q,q[1:]):
                    if len(a)==len(b)==1:N[a+b]+=1
            novos=[p for p,c in N.most_common(40) if p not in r]
            pior=sorted((e for e in esc if e not in('he','st')),key=lambda p:U[p]);troca=0
            for a,b in zip(pior,novos):
                if N[b]>U[a]:esc[esc.index(a)]=b;troca=1
            if not troca:break
        PARES[:]=esc
    return b''.join(bytes(0x10+PT.index(c) for c in p) for p in PARES)
def guloso(s,r):
    n=len(s);best=[0]*(n+2)
    for i in range(n-1,-1,-1):best[i]=1+min(best[i+1],best[i+2] if s[i:i+2] in r and i+1<n else 9999)
    q=[];i=0
    while i<n:
        k=2 if i+1<n and s[i:i+2] in r and best[i]==1+best[i+2] else 1
        q.append(s[i:i+k]);i+=k
    return q
def aplica(m,A,quebra,PT,reserva):
    seg=[];pend=[];m0=bytes(m)
    for n,a,k,mo in TB:
        pt=carrega(n);p=a-A;b=p+2*k;o=list(struct.unpack_from('<%dH'%k,m,p))
        if n=='descitens':
            for r,t in TIPO:
                for i in r:pt[i]='Não identificado. Tipo: '+t
        fim=b
        usados=set()
        for i,x in enumerate(o):
            _,l=le8(m,b+x,mo);fim=max(fim,b+x+l)
        for i,x in enumerate(o):
            l=le8(m,b+x,mo)[1];txt=m[b+x:b+x+l]
            if i in pt:
                s=pt[i]
                if n.startswith('desc') and '/' not in s:
                    L=quebra(s.replace('+','+'));s='/'.join(L)
                    if len(L)>2:print('AVISO 3 linhas',n,i,L)
                pre=b''
                t=re.match(r'<([78]):(\w+)>',s) if n=='sistema' else None
                if t:pre=bytes([int(t[1]),0])+int(t[2],16).to_bytes(2,'little');s=s[t.end():]  # o jogo grava o número do item ou da pessoa aqui
                txt=pre+(b'\1\0' if mo else b'')+cod8(s,PT,DESC(n))+b'\0'
                if n=='nomes' and (i<8 or 122<=i<=125):txt=txt[1:]
            if n=='nomes' and not 122<=i<=125 and not 16<=i<=23:  # guarda a largura do rótulo japonês, para os números não saírem do lugar
                txt=bytes(txt)+bytes([min(255,8*len(re.sub(r'<[^>]*>','',le8(m0,b+x,mo)[0])))])
            pend.append((p+2*i,b,bytes(txt)))
        r=reserva[0]-A
        if b<=r<fim:seg.append([b,r]);seg.append([r+reserva[1],fim])
        else:seg.append([b,fim])
        m[b:fim]=bytes(fim-b)
    # junta trechos vizinhos e distribui: cada texto precisa estar até 64 KB depois da base da sua tabela
    uso={};tot=sum(b-a for a,b in seg);falta=0
    for q,b,t in sorted(pend,key=lambda x:(-x[1],-len(x[2]))):
        ch=(t,)
        if t in uso and 0<=uso[t]-b<65536:struct.pack_into('<H',m,q,uso[t]-b);continue
        al=2 if False else 1
        c=[s for s in seg if s[0]>=b and s[1]-s[0]>=len(t) and s[0]-b<65536]
        if not c:falta+=len(t);continue
        s=c[-1];d=s[0];s[0]+=len(t);m[d:d+len(t)]=t;uso[t]=d;struct.pack_into('<H',m,q,d-b)
    print('menus: espaço',tot,'livre',sum(b-a for a,b in seg),'falta',falta,[(hex(a+A),b-a) for a,b in seg if b-a>20])
