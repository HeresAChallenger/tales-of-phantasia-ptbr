# monta a imagem de CD (2352) a partir dos arquivos extraídos; vídeo e áudio XA entram vazios
import json,sys,os
B=os.path.dirname(os.path.dirname(os.path.abspath(__file__)))+'/';g=json.load(open(B+'orig/guia.json'))
def disco(saida,troca={},setores=None):
    S=2352;n=setores or g['setores']
    bcd=lambda v:v//10*16+v%10
    def cab(l):
        l+=150;return b'\0'+b'\xff'*10+b'\0'+bytes([bcd(l//4500),bcd(l//75%60),bcd(l%75),2])
    f=open(saida,'wb');f.write(open(B+'orig/inicio-do-cd.bin','rb').read())
    itens=sorted(g['arquivos'],key=lambda a:a['lba'])
    f.truncate(n*S)
    for a in itens:
        p=troca.get(a['nome']) or (B+'orig/'+a['nome']); l=a['lba'];q=-(-a['tamanho']//2048)
        if a['nome']=='DUMMY.BIN': continue
        f.seek(l*S)
        if a['incluido']:
            d=open(p,'rb').read();assert -(-len(d)//2048)<=q or a['nome']=='x'
            for i in range(0,len(d),2048):
                ult=i+2048>=len(d);f.write(cab(l+i//2048)+(b'\0\0\x89\0' if ult else b'\0\0\x08\0')*2+d[i:i+2048].ljust(2048,b'\0')+bytes(280))
        else:
            xa=not a['nome'].endswith('MOVIE.BIN')
            out=[]
            for i in range(q):
                sub=bytes([1,i%8,0x64,1]) if xa else bytes([0,0,0x48,0])
                out.append(cab(l+i)+sub*2+bytes(2328))
            f.write(b''.join(out))
    f.close()
    open(saida[:-4]+'.cue','w').write('FILE "%s" BINARY\n  TRACK 01 MODE2/2352\n    INDEX 01 00:00:00\n'%os.path.basename(saida))
if __name__=='__main__': disco(B+'run/orig.bin')
