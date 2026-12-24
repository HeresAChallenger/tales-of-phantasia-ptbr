"""Gera a página aplicadora: receita (cópias do CD do jogador + textos, letras e rotinas nossas) sem conteúdo do jogo."""
from ent import *
import os,struct,json,base64,zlib,hashlib,re
B=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/'
N=open(B+'run/DATA.BIN','rb').read();NH=open(B+'run/HEAD.BIN','rb').read()
def delta(o,n,K=8):
    "instruções [origem,tamanho] (cópia) ou texto base64 (nosso)"
    ix={}
    for i in range(len(o)-K+1):ix.setdefault(o[i:i+K],[]).append(i)
    r=[];lit=bytearray();i=0
    def solta():
        if lit:r.append(base64.b64encode(bytes(lit)).decode());lit.clear()
    while i<len(n):
        melhor=(0,0);c=ix.get(n[i:i+K],[])
        cand=([i] if n[i:i+K]==o[i:i+K] and len(n[i:i+K])==K else [])+c[:24]
        for p in cand:
            l=K
            while i+l<len(n) and p+l<len(o) and n[i+l]==o[p+l]:l+=1
            if l>melhor[0]:melhor=(l,p)
        if melhor[0]:
            solta();r.append([melhor[1],melhor[0]]);i+=melhor[0]
        else:lit.append(n[i]);i+=1
    solta();return r
def aplica(o,d):return b''.join(o[x[0]:x[0]+x[1]] if isinstance(x,list) else base64.b64decode(x) for x in d)
BL={};LB=[]     # blocos recompactados: [endereço no DATA.BIN original, instruções ou null]
def bloco(src,nv):
    k=(D[src:src+9+struct.unpack_from('<I',D,src+1)[0]],nv)
    if k not in BL:
        o=dec(k[0]);n=dec(nv);assert enc(n)==nv
        dl=None if o==n else delta(o,n)
        if dl is not None:assert aplica(o,dl)==n
        BL[k]=len(LB);LB.append([src,dl])
    return BL[k]
def lit(b):return ['l',base64.b64encode(b).decode()]
def entrada(i):
    a=W[i]&~0x7ff;f=W[i+1]&~0x7ff;o=D[a:f];n=N[a:f]
    P=[];pos=0
    def tam(b,p):return struct.unpack_from('<I',b,p+1)[0]+9
    def z(ate):
        nonlocal pos
        assert ate>=pos and not any(n[pos:ate]),(i,hex(pos),hex(ate),n[pos:ate][:40].hex())
        if ate>pos:P.append(['z',ate-pos]);pos=ate
    def b(src,p):
        nonlocal pos
        t=tam(n,p);P.append(['b',bloco(a+src,n[p:p+t])]);pos=p+t
    def c(src,t):
        nonlocal pos
        assert o[src:src+t]==n[pos:pos+t];P.append(['c',a+src,t]);pos+=t
    if i in(2,1045):b(0,0)
    elif i in(10,17):
        for p in delta(o,n):
            if isinstance(p,list):P.append(['c',a+p[0],p[1]])
            else:P.append(['l',p])
        pos=len(n)
    elif 754<=i<994:
        import monstros as Z
        q,t,_=Z.bloco(o,dec);c(0,q);b(q,q);z(q+t);c(q+t,len(o)-q-t)
    elif i in(4,23,35,36,994):
        # letreiros: blocos trocados no mesmo lugar, completados com zeros
        for q in {4:(17816,),23:(17816,21652,25444),35:(4176,6644),36:(4176,6860),994:(100,9356)}[i]:
            c(pos,q-pos);b(q,q);z(q+tam(o,q))
        c(pos,len(o)-pos)
    elif i==0:
        c(0,0x24);b(0x24,0x24);z(0x2484);b(0x2484,0x2484);z(0x2484+tam(o,0x2484));c(pos,0x5bb8-pos);b(0x5bb8,0x5bb8);z(0x5bb8+tam(o,0x5bb8));c(pos,len(raw(0))-pos)
    else:
        k=struct.unpack_from('<I',o)[0];h=4+8*k;To=[struct.unpack_from('<II',o,4+8*q) for q in range(k)];Tn=[struct.unpack_from('<II',n,4+8*q) for q in range(k)]
        P.append(lit(n[:h]));pos=h;fim=(W[i]&0x7ff);feito=set()
        fo=sorted({t[1] for t in To});nomeo=len(raw(i))-h
        for q in sorted(range(k),key=lambda q:Tn[q][1]):
            so,sn=To[q][1]+h,Tn[q][1]+h
            if sn in feito:continue
            feito.add(sn)
            pr=min([t+h for t in fo if t+h>so]+[h+nomeo]);t=pr-so
            z(sn) if sn>pos else None
            assert sn==pos,(i,q,sn,pos)
            if o[so:so+t]==n[sn:sn+t]:c(so,t)
            else:b(so,sn)
    z(len(n));return [a,P]
def main():
    E=[entrada(i) for i in range(len(W)-1) if D[W[i]&~0x7ff:W[i+1]&~0x7ff]!=N[W[i]&~0x7ff:W[i+1]&~0x7ff]]
    h=[[i,struct.unpack_from('<I',NH,4*i)[0]-struct.unpack_from('<I',H,4*i)[0]] for i in range(len(W)) if NH[4*i:4*i+4]!=H[4*i:4*i+4]]
    sha=lambda b:hashlib.sha1(b).hexdigest()
    R=dict(entradas=E,blocos=LB,cab=h,antes=[sha(D),sha(H)],depois=[sha(N),sha(NH)])
    j=json.dumps(R,separators=(',',':')).encode();t=base64.b64encode(zlib.compress(j,9)).decode()
    ns=sum(len(base64.b64decode(x)) for _,d in LB if d for x in d if isinstance(x,str))
    print('entradas',len(E),'blocos',len(LB),'conteúdo nosso',ns,'receita',len(t))
    # nenhum trecho longo do jogo pode ter escapado como "nosso"
    jp=0
    for s,d in LB:
        if d:
            o=dec(D[s:s+9+struct.unpack_from('<I',D,s+1)[0]])
            jp+=sum(1 for x in d if isinstance(x,str) for b in [base64.b64decode(x)] for q in range(0,len(b)-8) if b[q:q+8] in o and any(b[q:q+8]))
    print('trechos de 8 bytes iguais ao original dentro do nosso conteúdo:',jp)
    p=open(B+'ferramentas/aplicador.html').read();open(B+'aplicador/tales-ptbr-aplicador.html','w').write(p.replace('@@RECEITA@@',t))
if __name__=='__main__':main()
