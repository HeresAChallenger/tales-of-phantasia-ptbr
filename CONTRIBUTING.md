# Como contribuir

## Relatar um erro ou dar opinião

Use um dos [formulários](../../issues/new/choose). Um erro por relato facilita a correção.

**Não envie a imagem do jogo, links para ela nem o texto japonês extraído**, em relatos ou em pull requests. Capturas de tela podem.

## Corrigir um texto

Os textos ficam na pasta `pt/`:

- `00.txt` a `51.txt`: falas, uma mensagem por linha, com o endereço dela no começo.
- `_itens.txt`, `_tecnicas.txt`, `_titulos.txt` e os outros arquivos com `_`: nomes e descrições dos menus.

Nas falas, `|` abre uma página nova, `/` força a quebra de linha, `Nome>` muda quem fala e `{1}` a `{6}` são os nomes dos heróis. Não mude o endereço nem as marcas entre `< >`.

## Gerar o aplicador

É preciso Python 3 com o pacote `keystone-engine`, o gcc e a imagem japonesa original.

1. Abra `ferramentas/extrator.html` no navegador, escolha o `.bin` e descompacte o resultado na pasta `orig/`.
2. Rode:

```sh
cd ferramentas
gcc -O2 -shared -fPIC -o liblz.so lz.c
python3 monta.py
python3 patch.py
```

O `monta.py` cria em `run/` uma imagem de teste sem vídeos nem músicas. O `patch.py` grava o aplicador em `aplicador/`. Os detalhes estão em [docs/notas-tecnicas.md](docs/notas-tecnicas.md).
