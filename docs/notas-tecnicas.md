# Notas técnicas

Versão japonesa, SLPS-01770. Imagem de 612.778.320 bytes, SHA-1 `7d182ea8ce547ad3b10229a5fae45fbcd27d950a`.

## Arquivos do disco

| Arquivo | Conteúdo |
|---|---|
| `DAT/HEAD.BIN` | 1.364 palavras de 32 bits: setor e resto de cada entrada de `DATA.BIN` |
| `DAT/DATA.BIN` | Quase tudo: código, mapas, textos, imagens (125 MB) |
| `DAT/MOVIE.BIN` | Vídeos STR |
| `DAT/XAM.BIN`, `DAT/XAS.BIN` | Áudio XA |

Bloco compactado: cabeçalho de 9 bytes (tipo 0, 1 ou 3, tamanho compactado, tamanho final) seguido de LZSS. O tipo 3 também aceita repetições de um byte.

## Mapas e falas

- As entradas 45 a 666 são mapas: quantidade de partes, pares de tipo e posição, e os dados.
- A parte de tipo 8 traz o roteiro e as falas. São 61 roteiros diferentes, com cerca de 4.800 mensagens.
- Cada letra ocupa 16 bits: número do desenho + 0x10. Controles: 0 fim, 3 linha, 4 página, 5 ritmo, 6 cor, 7 nome de personagem, 8 item, 9 técnica, título ou botão, 12 item em variável, 0xf espera.
- As falas em português usam um byte por letra. O código 1 liga esse modo e o código 2 salta para outro ponto do texto, quando a tradução não cabe no lugar da original.

## Motor

- A entrada 0 traz as letras. A entrada 2 é o motor, carregado em 0x8008e970.
- As letras em português ocupam o lugar de kanji das falas originais. Só o mapa de depuração, que o jogo não mostra, continua em japonês.
- Nas falas de um byte por letra, os códigos 13 e 14 com conta embutida também ocupam um byte: o 00 que vem depois deles no original precisa sair, senão o jogo trava.
- Os números dentro das falas usam os algarismos estreitos da fonte portuguesa.
- As descrições dos menus usam bytes a partir de 0x80 para pares de letras.

## Combate

- Entrada 1045, tipo 3, carregada em 0x800e9308. O resto indicado no `HEAD.BIN` não vale para ela: é preciso ler os setores inteiros.
- A escrita de letras é própria, em 0x8013329c e 0x801335d4. O `combate.py` troca as chamadas, os rótulos e os títulos.
- Os rótulos dos quatro ícones do menu são imagens. Os nomes dos monstros têm 12 bytes, dentro dos dados de cada um.

## Aplicador

O aplicador guarda só o texto e o código novos, mais as instruções para remontar cada bloco com o jogo de quem aplica. Ele refaz a compactação e corrige EDC e ECC dos setores alterados.

## Testes

Feitos com To-Recomp/ps2recomp no modo interpretado, com uma imagem sem vídeos e sem músicas. A lista do que falta testar está no [README](../README.md).

## Monstros, livros e letreiros (beta 3)

- **Nomes nas lutas:** entradas 754 a 993, um bloco compactado cada, com o nome em Shift-JIS nos 20 primeiros bytes. O nome vira `01` + códigos portugueses + `00` (até 18 letras) e o bloco é recompactado no mesmo lugar. O conversor de Shift-JIS do combate (0x80132ee0) virou uma cópia simples.
- **Livro dos Monstros:** entrada 17, sem compactação, base 0x801ede00. Tabela de nomes em 0x5aa0, nomes em 0x5ca0, rótulos em 0x5930 e 0x5960 (320 bytes no máximo). `pt/_monstros.txt` guarda um resumo sha1 do nome original e o nome em português.
- **Mapa-múndi:** programa na entrada 18; as listas são texturas nas entradas 35 (passado) e 36 (futuro), em linhas de 128 x 12 pontos.
- **Letreiros do combate:** textura da entrada 994 (bloco em 100) e tabela de recortes no bloco em 9356 (u, v, largura, altura, dx, dy). Cada letreiro usa 48 x 13 pontos.
- **Outros desenhos:** entrada 0 (bloco em 9348: botões de itens, balões, elementos), entrada 23 (créditos) e entrada 4 (título). Tudo em `ferramentas/imagens.py`.
- **Tipo do equipamento:** no original vem em uma linha com barra larga; duas linhas cobriam a descrição, por isso usa hífen.
- **Botão Auto da tela de nomes:** entrada 10, tabela de 2.481 endereços em 8 e nomes a partir de 0x136d (homens até 1099, mulheres, e em hiragana os de Suzu). `ferramentas/sorteio.py` troca por nomes nossos.
