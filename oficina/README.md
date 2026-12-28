# Oficina

Aqui são feitos os desenhos do [meu perfil](https://github.com/DiegoRibeiro44). Nenhum saiu de um editor gráfico: cada um é uma função em Python que devolve um SVG.

| Arquivo | O que faz |
|---|---|
| [`caneta.py`](caneta.py) | A caneta: traço trêmulo, hachura, sobreposição e exportação para SVG |
| [`desenhos.py`](desenhos.py) | Os desenhos fixos, um por função, mais o d20 e a lua |
| [`vivos.py`](vivos.py) | Os que mudam com os projetos: a estante e o gráfico de linguagens |
| [`gravar.py`](gravar.py) | Grava os desenhos fixos em `rabiscos/`, inclusive as placas de idioma |
| [`recorta.py`](recorta.py) | Tira das fontes as letras das placas, só quando muda um idioma |
| [`../scripts/curadoria.py`](../scripts/curadoria.py) | As escolhas editoriais: destaques, descrições, temas |
| [`../scripts/atualiza.py`](../scripts/atualiza.py) | Consulta a API do GitHub e refaz as páginas do perfil |
| [`../traducoes/`](../traducoes/README.md) | Os textos em cada idioma, e como traduzir |

## A caneta

Uma `Folha` tem 200 × 200 unidades e uma semente aleatória própria. Com a mesma semente, o desenho sai sempre igual, e o Git só vê mudança quando ela existe.

- `traco` desenha uma linha e soma três senoides a ela. É esse o tremor da mão, e `amp` diz o quanto.
- `solido` desenha uma forma fechada e apaga o que estava atrás. Assim o SVG só tem linhas: não há preenchimento cobrindo nada, e o desenho funciona em qualquer cor de fundo.
- `hachura` risca uma área com linhas paralelas de espaçamento irregular.
- `curva` e `elipse` devolvem listas de pontos para as outras três.
- `tom=1` usa a tinta mais fraca.

A geometria (recortes, diferenças, comprimento) é do [Shapely](https://shapely.readthedocs.io), a única dependência. As letras usam a Patrick Hand, embutida no SVG porque o GitHub não carrega fontes externas em imagens.

Cada desenho sai em dois arquivos, `-claro` e `-escuro`, e o `<picture>` do README escolhe pelo tema de quem visita. A animação do traço respeita `prefers-reduced-motion`.

## Um desenho novo

1. Escreva a função em `desenhos.py`:

   ```python
   def balao():
       f = Folha(semente=127)
       f.solido(elipse(100, 80, 46, 56))
       f.hachura(elipse(116, 86, 24, 40), 60, 7)
       f.traco(curva([(100, 136), (94, 156), (106, 172), (98, 190)]), 2.4)
       return f
   ```

2. Inclua `balao=balao` no dicionário `TODOS`, no fim do arquivo.
3. Rode `python oficina/gravar.py`.
4. Use o nome em `curadoria.py`, no campo `desenho` do projeto.

Projeto sem desenho escolhido ganha um da lista `SORTEIO`, em `atualiza.py`. O sorteio sai do nome do repositório, então não muda de um dia para o outro.

## Destaques e descrições

Tudo fica em [`curadoria.py`](../scripts/curadoria.py):

```python
DESTAQUES = ["Zeeway", "outro-repositorio"]  # a ordem da lista é a ordem na página

PROJETOS = {
    "outro-repositorio": {
        "desenho": "balao",
        "frase": "Que problema ele resolve, e como.",
        "detalhe": "O que há de interessante por dentro. Só aparece nos destaques.",
        "tecnologias": ["Python", "FastAPI"],
        "nota": "em construção",
        "tema": "Web e aplicações",
    },
}
```

Todos os campos são opcionais. A chave é o nome exato do repositório.

- **Descrição:** vale a `frase`; sem ela, a descrição do GitHub; sem ela, a primeira frase do README do projeto.
- **Tema:** vale o `tema`; sem ele, um tópico do repositório (`web`, `dados`, `estudos`, `humor`); sem ele, a linguagem principal. Python e R vão para dados, as outras para web.
- **Ordem:** a de `PROJETOS`, e depois os repositórios que não estão lá, do mais novo ao mais antigo. A data do último push não conta.
- **Destaque renomeado ou apagado:** é pulado, com um aviso no log.

Para tirar um projeto dos destaques, basta apagá-lo da lista: ele volta sozinho para a gaveta do tema.

## A estante

Um livro por projeto, na ordem de criação. A largura cresce com o logaritmo do tamanho do código, a altura sai do título e a textura é a da linguagem principal. Quando a prateleira enche, começa outra. Se sobra espaço na última, entram o vaso, a galinha e o chapéu. São duas versões, de 840 e de 340 unidades, e a segunda aparece em telas de até 600 px.

## O gráfico de linguagens

Conta repositórios, não linhas de código. Uma linguagem entra se tiver pelo menos 5% do código do projeto, até três por projeto. HTML, CSS e afins ficam de fora, e notebook conta como Python.

Os repositórios `estudos-*` são coleções em que cada pasta é um exercício independente. Contar a coleção como um projeto só esconderia o estudo; somar as pastas aos projetos faria exercício parecer aplicação. Por isso a barra é dividida: a parte com textura são projetos, e a parte vazia, exercícios.

## A lua e o dado

A fase é calculada com os termos principais do capítulo 49 do *Astronomical Algorithms*, de Jean Meeus, no horário de Brasília. O d20 usa a data como semente: o resultado é o mesmo o dia inteiro.

## A atualização

O [workflow](../.github/workflows/atualiza.yml) roda a cada três horas e só faz commit quando algo mudou. Também dá para disparar na aba Actions.

A página é montada a partir de [`traducoes/modelo.md`](../traducoes/modelo.md), uma vez por idioma. As partes vivas ficam entre pares de marcas, como `<!-- projetos -->` e `<!-- /projetos -->`, e os outros textos vêm de `traducoes/`. Se a API falhar, as partes que dependem dela ficam como estavam, e a lua e o dado são atualizados do mesmo jeito.

## Rodar na sua máquina

Python 3.13, a versão do workflow.

```bash
pip install -r oficina/requirements.txt
python scripts/atualiza.py                      # páginas, estante e gráfico
python oficina/gravar.py                        # desenhos fixos
python -m unittest scripts/teste_atualiza.py scripts/teste_i18n.py    # regras, sem rede
```

O `GITHUB_TOKEN` é opcional. Sem ele a API aceita 60 consultas por hora, e cada execução gasta umas duas por projeto. Quem usa o GitHub CLI pode definir a variável só para a sessão:

```bash
export GITHUB_TOKEN=$(gh auth token)       # bash
$env:GITHUB_TOKEN = gh auth token          # PowerShell
```

Os ícones de tecnologia são do [Devicon](https://devicon.dev), sob [licença MIT](../icones/LICENSE-devicon). As fontes Patrick Hand e LXGW WenKai usam a SIL Open Font License ([uma](fonte/OFL.txt), [outra](fonte/OFL-lxgw-wenkai.txt)).
