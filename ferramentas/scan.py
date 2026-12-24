import sys,re,os
from ent import *
def scan(d):
    r=[];o=0;n=len(d)
    while o<n-9:
        if d[o] in(1,3):
            p,u=struct.unpack_from('<II',d,o+1)
            if 16<=p<=u+u//8+16 and 16<=u<0x400000 and o+9+p<=n:
                x=dec(d[o:o+9+p])
                if x: r.append((o,p,x));o+=9+p;continue
        o+=1
    return r
def E(i):
    "conteúdo da entrada i do HEAD.BIN"
    return raw(i)
