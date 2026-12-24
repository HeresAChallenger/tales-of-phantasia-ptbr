"""Nomes sorteados pelo botão Auto da tela de digitar nome (entrada 10): homens, mulheres e nomes japoneses para Suzu."""
import struct
ENT=10
H='Alan Alex Artur Bento Breno Bruno Caio César Dante Davi Diego Edgar Enzo Érico Fábio Felipe Félix Gael Heitor Hugo Igor Ivan João Jorge Kauã Leon Léo Lucas Luís Marco Mateus Miguel Murilo Nando Noel Oscar Otávio Paulo Pedro Rafael Raul Renan Rui Samuel Saulo Téo Tiago Tomás Tristão Ulisses Vicente Vítor Xavier Yan Yuri'.split()
F='Alice Aline Amanda Ana Aurora Beatriz Bela Bianca Bruna Camila Carla Cecília Clara Dália Débora Diana Elena Elisa Emília Ester Eva Flávia Flora Gabi Helena Inês Íris Isabel Isis Jade Joana Júlia Laís Lara Laura Lia Lívia Lorena Lúcia Luna Marina Melissa Nina Olívia Pérola Raquel Rosa Sara Sílvia Sofia Tânia Valéria Vera Vitória Zoé'.split()
J='Akane Akemi Asuka Ayame Azami Chiyo Emi Hana Haru Hikari Kaede Kaori Kasumi Kiku Kiri Kohaku Mai Midori Mika Miki Momiji Nami Natsu Rin Sakura Sayuri Shino Sumire Tsubaki Ume Yui Yuki Yumi'.split()
N,MU=2481,1100          # quantos nomes há; o segundo grupo (mulheres) começa no 1100
def nomes(x,M):
    from tab import T
    x=bytearray(x);t0=struct.unpack_from('<H',x,8)[0];o=struct.unpack_from('<%dH'%N,x,8)
    su=next(k for k in range(2000,N) if 'ぁ'<=T[x[o[k]]-16]<='ん')      # nomes em hiragana: Suzu
    t=bytearray();pos={}
    for s in dict.fromkeys(H+F+J):
        assert len(s)<=7,s
        pos[s]=t0+len(t);t+=M.cod(s)+b'\0'
    for g,a,b in((H,0,MU),(F,MU,su),(J,su,N)):
        for k in range(a,b):struct.pack_into('<H',x,8+2*k,pos[g[(k-a)*37%len(g)]])
    fim=x.index(0,max(o));assert t0+len(t)<=fim
    x[t0:fim]=bytes(t).ljust(fim-t0,b'\0');return bytes(x)
