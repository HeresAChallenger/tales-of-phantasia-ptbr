from tabs import *
TB=[('itens',0x800bca48,400,0),('descitens',0x800bd8bc,400,1),('titulos',0x800c6004,98,0),('desctit',0x800c63b8,98,1),('tecnicas',0x800c7398,112,0),('desctec',0x800c7e10,112,1),('receitas',0x800c2acc,26,0),('descrec',0x800c2bb0,26,1),('efrec',0x800c3168,34,1),('desclocais',0x800c7948,54,1),('ordens',0x800c9010,12,0),('descordens',0x800c90a8,12,1),('nomes',0x800c92e0,182,0),('sistema',0x800c9a46,175,1)]
if __name__=='__main__':
    import glob
    for n,a,k,mo in TB:
        if not a:continue
        b=a-A+2*k;o=struct.unpack_from('<%dH'%k,m,a-A)
        with open('txt/_%s.txt'%n,'w') as f:
            t=0
            for i,x in enumerate(o):
                s,l=le8(m,b+x,mo);t+=l;f.write('%d %s\n'%(i,s))
        print(n,k,t,hex(a+2*k),hex(a+2*k+max(o)))
