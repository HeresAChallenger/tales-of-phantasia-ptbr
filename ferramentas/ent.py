import ctypes,struct,os
B=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/'  # raiz do repositório
L=ctypes.CDLL(B+'ferramentas/liblz.so')
H=open(B+'orig/DAT/HEAD.BIN','rb').read();D=open(B+'orig/DAT/DATA.BIN','rb').read()
W=struct.unpack('<%dI'%(len(H)//4),H)
def raw(i):
    a=W[i]&~0x7ff; tail=W[i]&0x7ff
    b=(W[i+1]&~0x7ff) if i+1<len(W) else len(D)
    if b-a and tail: b=b-2048+tail
    return D[a:b]
def dec(d):
    if len(d)<9: return None
    m,p,u=d[0],*struct.unpack('<II',d[1:9])
    if m not in(0,1,3) or 9+p>len(d) or u>0x800000 or u==0: return None
    if m==0: return d[9:9+u] if p==u else None
    o=ctypes.create_string_buffer(u);n=L.unpack(d[9:9+p],p,int(m==3),o,u)
    return o.raw if n==u else None
def enc(d):
    o=ctypes.create_string_buffer(len(d)*9//8+64);n=L.packb(d,len(d),o)
    r=b'\3'+struct.pack('<II',n,len(d))+o.raw[:n];assert dec(r)==d;return r
