# Traduções

O perfil existe em português, inglês, espanhol e chinês simplificado. As quatro páginas saem do mesmo [`modelo.md`](modelo.md), da mesma coleta e do mesmo sorteio do dia. Só o texto muda.

| Arquivo | O que tem |
|---|---|
| [`modelo.md`](modelo.md) | A página, com `{{chaves}}` no lugar dos textos |
| `pt-BR.json` | O original de todos os textos fixos |
| `en.json`, `es.json`, `zh-CN.json` | As traduções revisadas: textos fixos e, em `projetos`, as descrições |
| `revisao.json` | Qual versão do original cada tradução revisada acompanha |
| `automaticas.json` | O que o tradutor offline fez |
| `pendentes.json` | O que falta. É refeito a cada execução |
| [`../scripts/i18n.py`](../scripts/i18n.py) | Escolhe o texto de cada idioma e confere os arquivos |
| [`../scripts/traduz.py`](../scripts/traduz.py) | O tradutor offline |

`README.md` e `idiomas/` são gerados: o que for escrito direto neles se perde na próxima execução. As descrições dos projetos em português continuam em [`curadoria.py`](../scripts/curadoria.py).

## Qual texto aparece

Nas descrições dos projetos, o primeiro que existir:

1. a tradução revisada, se acompanha o original atual;
2. a tradução automática do texto atual;
3. a revisada que ficou para trás, ou a automática anterior, se só a pontuação ou as maiúsculas mudaram;
4. o texto original.

Texto fixo nunca vai para o tradutor: vale a tradução revisada e, sem ela, o português.

## Editar uma tradução

Mude o texto em `en.json`, por exemplo, e rode `atualiza.py`. Se quem mudou foi o português, a tradução antiga fica no ar e aparece como `revisar`. Depois de acertá-la, avise:

```bash
python scripts/i18n.py revisado en perfil.trabalho   # ou "tudo", para o idioma inteiro
python scripts/i18n.py confere                       # o que falta, o que envelheceu, o que é automático
```

## Um projeto novo

Entra sozinho nas quatro páginas. A descrição do GitHub é traduzida na mesma execução em que aparece. Para escrever a sua no lugar da automática, inclua em cada idioma e marque como revisada:

```json
"projetos": { "nome-do-repositorio": { "frase": "...", "detalhe": "...", "nota": "..." } }
```

```bash
python scripts/i18n.py revisado en projetos.nome-do-repositorio.frase
```

O idioma da descrição é detectado por palavras comuns. Se errar, ponha `"idioma": "en"` no projeto, em `curadoria.py`. Títulos e tecnologias são nomes e não se traduzem.

## Cache e pendências

Cada item de `automaticas.json` guarda projeto, campo, idioma de destino, idioma de origem, texto de origem, a versão dele (um resumo SHA-256) e a tradução. Só se traduz de novo quando a versão muda. O arquivo fica no Git, sem datas, e não depende do cache do GitHub Actions.

Para refazer uma tradução automática:

```bash
python scripts/i18n.py invalida nome-do-repositorio      # todos os idiomas
python scripts/i18n.py invalida nome-do-repositorio en   # só um
```

Em `pendentes.json`, o `motivo` diz o que fazer:

- `traduzir`: está na fila do tradutor. Se ficar aí, o modelo não baixou ou não há modelo para aquele par.
- `recusada`: o tradutor perdeu um nome técnico ou um número, ou não traduziu. Ele não insiste; escreva à mão ou invalide.
- `revisar`: o original mudou depois da tradução revisada.
- `escrever`: falta um texto fixo.

## Uma resposta nova para o d20

São 20, uma por face, em `dado.respostas`. Troque o texto na mesma posição nos quatro arquivos e marque com `revisado <idioma> dado.respostas.N`, em que N é a face menos um.

## Um idioma novo

1. Acrescente uma linha em `IDIOMAS`, no `i18n.py`.
2. Copie `en.json` com o código do idioma e traduza.
3. Rode `python scripts/i18n.py revisado <idioma> tudo`.
4. Rode [`recorta.py`](../oficina/recorta.py), para tirar da fonte as letras do nome, e depois `gravar.py`, para desenhar a placa.
5. Se houver modelo, inclua o par em `MODELOS`, no `traduz.py`. Sem ele, as descrições novas esperam em `pendentes.json`.
6. Rode `atualiza.py`.

## As placas

A função `placa`, em [`desenhos.py`](../oficina/desenhos.py), usa a mesma caneta dos outros rabiscos. São quatro arquivos por idioma: normal e ativo, claro e escuro. No ativo, o traço engrossa, a hachura fecha e o nome ganha um sublinhado. As letras vão em contorno, sem fonte dentro do SVG, a partir de `oficina/fonte/letreiro.json`.

Só o gráfico de linguagens tem palavras no desenho, então só ele tem um arquivo por idioma. O resto é compartilhado.

## Rodar na sua máquina

```bash
pip install -r oficina/requirements.txt
python scripts/atualiza.py
python -m unittest scripts/teste_atualiza.py scripts/teste_i18n.py
```

O tradutor é opcional e pede mais duas bibliotecas. Com `--modelos`, os modelos ficam guardados na pasta; use uma fora do repositório.

```bash
pip install -r scripts/requirements-traducao.txt
python scripts/traduz.py --modelos ../modelos
python scripts/atualiza.py
```

## No GitHub Actions

O workflow coleta uma vez e gera as páginas. Só se `traduz.py --falta` responder `sim` ele instala o tradutor, baixa os modelos necessários, traduz e refaz as páginas com a coleta guardada. Se essa parte falhar, as páginas já geradas seguem para o commit, e a próxima execução tenta de novo. Os modelos não ficam em cache nem em artifact: projeto novo é raro.

## Dependências e licenças

| O quê | Para quê | Licença |
|---|---|---|
| [Shapely](https://github.com/shapely/shapely) | desenhos | BSD 3-Clause |
| [CTranslate2](https://github.com/OpenNMT/CTranslate2) | rodar os modelos em CPU | MIT |
| [SentencePiece](https://github.com/google/sentencepiece) | dividir o texto para os modelos | Apache 2.0 |
| [Pacotes do Argos Translate](https://github.com/argosopentech/argospm-index) | modelos de tradução | índice em MIT ou CC0; ver abaixo |
| [Patrick Hand](../oficina/fonte/OFL.txt) | letras latinas | SIL OFL 1.1 |
| [LXGW WenKai](../oficina/fonte/OFL-lxgw-wenkai.txt) | ideogramas das placas e do gráfico | SIL OFL 1.1 |
| fontTools e Brotli | só no `recorta.py` | MIT |

Os pacotes pt→en, en→pt e en→zh derivam do [OPUS-MT](https://github.com/Helsinki-NLP/Opus-MT), de Jörg Tiedemann e Santhosh Thottingal, sob CC BY 4.0. Os pacotes en→es e pt→es não trazem licença própria: vale a declarada no índice do Argos. Nenhum modelo é redistribuído aqui.

A biblioteca `argostranslate` ficou de fora porque instala Stanza, spaCy e PyTorch para dividir frases, o que não faz falta em descrições curtas.

## Limites

- O README do GitHub não roda JavaScript nem sabe o idioma de quem visita. A troca é pelas placas.
- As placas de inglês, espanhol e chinês abrem o arquivo no repositório, porque o perfil só mostra o `README.md`.
- Tradução automática erra, sobretudo em chinês, que passa pelo inglês. A trava pega nome e número perdidos, não erro de sentido. Vale ler o que o `confere` aponta como automático.

## Custo zero

Não há API de tradução, chave, cartão nem servidor. O que roda é Python em runner padrão, gratuito para repositório público, com o `GITHUB_TOKEN` do próprio Actions. A rede só é usada para consultar a API do GitHub e, quando há texto novo, baixar bibliotecas e modelos gratuitos. Se o endereço dos modelos sair do ar, o perfil continua funcionando com o que está nesta pasta.
