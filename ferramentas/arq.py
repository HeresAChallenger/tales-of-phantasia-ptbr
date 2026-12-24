from scan import *
def mapa(i):
    "arquivo de mapa: [(tipo, bytes descomprimidos)]"
    d=E(i)
    if len(d)<12: return None
    n=struct.unpack_from('<I',d)[0]
    if not 1<n<40 or len(d)<4+8*n: return None
    t=[struct.unpack_from('<II',d,4+8*k) for k in range(n)]
    b=4+8*n;fim=[o for _,o in t[1:]]+[len(d)-b]
    if t[0][1] or any(a[1]>c for a,c in zip(t,fim)): return None
    r=[]
    for (ty,o),f in zip(t,fim):
        x=d[b+o:b+f];r.append((ty,dec(x) or x))
    return r
