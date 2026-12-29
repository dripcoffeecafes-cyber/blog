# Blog da Blooming

blog.bloomingclub.com.br, publicado pelo GitHub Pages a partir de `docs/`, no ramo main. O que entra no main vai ao ar.

- `textos/`: um arquivo por artigo; o nome vira o endereço.
- `base/`: estilo, fontes e imagens.
- `gerar.py`: monta `docs/` (o que vai ao ar) e `previa.html` (tudo num arquivo só, para aprovação).

## Artigo novo
1. Criar o arquivo em `textos/` com o cabeçalho igual ao dos outros. `mes: AAAA-MM` define a ordem (o mais novo abre a página inicial), `data: AAAA-MM-DD` é a publicação, `grupo` é o bloco da página inicial (Preparo, Origem e grão, Na xícara) e `foto_pos`, a altura do enquadramento.
2. Pôr em `base/img/` a foto (1200x1375), a miniatura `mini-<foto>` (640 px de largura) e a imagem de link (1200x630).
3. Rodar `python3 gerar.py`, conferir `previa.html` e enviar para aprovação antes do main.

Link entre textos: `{{blog:nome-do-arquivo}}`. Tabela de medidas: `{{medidas}}`.
