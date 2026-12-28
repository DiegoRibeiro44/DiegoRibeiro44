"""Refaz a página do perfil em cada idioma: a lista de projetos, os desenhos que dependem dela, a lua e o dado do dia.

A coleta, a lua e o dado saem uma vez só, e as quatro páginas usam o mesmo resultado. O desenho da página está em
traducoes/modelo.md, e os textos, em traducoes/ (i18n.py).
"""
import argparse
import html
import json
import math
import os
import random
import re
import sys
import zlib
from datetime import datetime, timedelta, timezone
from http.client import HTTPException
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import Request, urlopen

import i18n
from curadoria import DESTAQUES, PROJETOS
from i18n import IDIOMAS, PADRAO, grava, recurso, texto

RAIZ = Path(__file__).resolve().parent.parent
USUARIO = "DiegoRibeiro44"
BRASILIA = timezone(timedelta(hours=-3))
LIMITE = 10  # por tema, com desenho; os demais entram só com o nome

# Quem não tem desenho em curadoria.py ganha um destes.
SORTEIO = ["espada", "orbe", "labirinto", "folha", "chapeu", "esse", "violao"]

# O tema sai da linguagem principal. Um tópico no repositório do GitHub (web, dados, estudos) vale mais, e o curadoria.py, mais ainda.
TEMAS = {"Web e aplicações": {"web", "app", "aplicacao"}, "Dados e machine learning": {"dados", "data", "ia"}, "Estudos": {"estudos"},
         "Por diversão": {"diversao", "humor"}}
CHAVE_TEMA = dict(zip(TEMAS, ("web", "dados", "estudos", "diversao")))  # em traducoes/, "temas"

# Marcação e configuração não contam como linguagem do projeto.
FORA = {"HTML", "CSS", "SCSS", "Blade", "Dockerfile", "Shell", "Makefile", "Batchfile"}
JUNTA = {"Jupyter Notebook": "Python"}

FASES = ["nova", "crescente", "cheia", "minguante"]


def instante(k):
    """Momento UTC da fase k (inteiro = nova, +.25 crescente...). Meeus, Astronomical Algorithms, cap. 49, termos principais."""
    T = k / 1236.85
    jde = 2451550.09766 + 29.530588861 * k + 0.00015437 * T * T
    s = lambda g: math.sin(math.radians(g))
    M = 2.5534 + 29.10535670 * k
    m = 201.5643 + 385.81693528 * k
    F = 160.7108 + 390.67050284 * k
    q = round((k % 1) * 4)
    if q in (0, 2):
        a, b = (-0.40720, 0.17241) if q == 0 else (-0.40614, 0.17302)
        c = a * s(m) + b * s(M) + 0.0161 * s(2 * m) + 0.0104 * s(2 * F) + 0.0074 * s(m - M) - 0.0051 * s(m + M)
    else:
        c = (-0.62801 * s(m) + 0.17172 * s(M) - 0.01183 * s(m + M) + 0.00862 * s(2 * m) + 0.00804 * s(2 * F)
             + 0.00454 * s(m - M))
        w = 0.00306 - 0.00038 * math.cos(math.radians(M)) + 0.00026 * math.cos(math.radians(m))
        c += w if q == 1 else -w
    return datetime(2000, 1, 1, 12, tzinfo=timezone.utc) + timedelta(days=jde + c - 2451545.0, seconds=-70)


def fase(agora):
    """Como na folhinha: cada fase vale do seu dia até a véspera da próxima, no horário de Brasília."""
    dia = agora.astimezone(BRASILIA).date()
    k = math.floor((agora - datetime(2000, 1, 6, tzinfo=timezone.utc)).days / 29.530588861 * 4) / 4 + 1
    while instante(k).astimezone(BRASILIA).date() > dia:
        k -= 0.25
    return FASES[round((k % 1) * 4)]


def baixa(caminho, tipo="application/vnd.github+json"):
    cab = {"Accept": tipo, "User-Agent": "perfil-readme"}
    if os.environ.get("GITHUB_TOKEN"):
        cab["Authorization"] = "Bearer " + os.environ["GITHUB_TOKEN"]
    with urlopen(Request("https://api.github.com/" + caminho, headers=cab), timeout=30) as r:
        return r.read().decode("utf-8")


def api(caminho):
    return json.loads(baixa(caminho))


def leia_me(repo):
    try:
        return baixa(f"repos/{USUARIO}/{repo}/readme", "application/vnd.github.raw+json")
    except HTTPError as e:
        if e.code == 404:  # projeto ainda sem README
            return ""
        raise


def limpa(t):
    t = re.sub(r"!\[[^\]]*\]\([^)]*\)|<[^>]+>", "", t)
    t = re.sub(r"\[([^\]]*)\]\([^)]*\)", r"\1", t)
    return " ".join(re.sub(r"\*\*|__|`|(?<!\w)\*(?=\S)|(?<=\S)\*(?!\w)", "", t).split())


def resume(texto):
    """Primeira frase; se for longa, para na última pausa que couber."""
    t = re.split(r"(?<=[.!?])\s+(?=[A-ZÀ-Ú0-9])", texto, maxsplit=1)[0]
    if len(t) <= 165:
        return t
    for sinais, ate in ((":;", 180), (",", 150)):
        corte = [i for i, c in enumerate(t[:ate]) if c in sinais and i >= 60 and t[:i].count("(") == t[:i].count(")")]
        if corte:
            return t[: corte[-1]] + "."
    return t[:150].rsplit(" ", 1)[0] + "…"


def titulo_e_resumo(repo, md):
    """O texto do curadoria.py; na falta dele, a descrição do GitHub; na falta dela, a primeira frase do README."""
    nosso = PROJETOS.get(repo["name"], {})
    md = re.sub(r"```.*?```|<!--.*?-->", "", md, flags=re.S)
    m = re.search(r"^#\s+(.+)$", md, re.M)
    titulo = limpa(m[1]) if m else ""
    frase = repo.get("description") or ""
    for bloco in re.split(r"\n\s*\n", md[m.end():] if m else md):
        if frase:
            break
        linhas = [l.strip().lstrip("> ") for l in bloco.strip().splitlines() if not l.lstrip().startswith("#")]
        b = limpa(" ".join(linhas))
        if len(b) > 20 and not re.match(r"\||[-*+] |\d+[.)] ", linhas[0]):
            frase = b
    return nosso.get("titulo") or titulo or repo["name"], nosso.get("frase") or resume(limpa(frase)) or texto("lista.sem_descricao")


def linguagens(repo):
    soma = {}
    for l, v in api(f"repos/{USUARIO}/{repo}/languages").items():
        if l not in FORA:
            l = JUNTA.get(l, l)
            soma[l] = soma.get(l, 0) + v
    total = sum(soma.values())
    return [l for l, v in sorted(soma.items(), key=lambda x: -x[1]) if v >= total * .05][:3], total


def lista_repos():
    todos, pag = [], 1
    while True:
        lote = api(f"users/{USUARIO}/repos?per_page=100&type=owner&page={pag}")
        todos += lote
        if len(lote) < 100:
            break
        pag += 1
    repos = [r for r in todos if not (r["fork"] or r["archived"] or r["private"] or r["name"] == USUARIO)]
    # o que já está dentro de uma coleção estudos-* não se repete na lista
    dentro = set()
    for r in repos:
        r["_pastas"] = 0
        if r["name"].startswith("estudos-"):
            pastas = {i["name"] for i in api(f"repos/{USUARIO}/{r['name']}/contents/") if i["type"] == "dir" and i["name"][0] != "."}
            r["_pastas"] = len(pastas)
            dentro |= pastas
    # primeiro a ordem do curadoria.py; depois os que ele não conhece, do mais novo ao mais antigo
    ordem = {n: i for i, n in enumerate(PROJETOS)}
    novos = sorted((r for r in repos if r["name"] not in dentro), key=lambda r: r["created_at"], reverse=True)
    return sorted(novos, key=lambda r: ordem.get(r["name"], len(ordem)))


def sorteia(repos):
    """Desenho por projeto. O sorteio sai do nome, então não muda de um dia para o outro."""
    d, livres = {}, list(SORTEIO)
    for r in sorted(repos, key=lambda r: r["created_at"]):
        n = r["name"]
        nosso = PROJETOS.get(n, {}).get("desenho")
        if nosso and (RAIZ / "rabiscos" / f"{nosso}-claro.svg").exists():
            d[n] = nosso
            continue
        livres = livres or list(SORTEIO)
        d[n] = livres.pop(zlib.crc32(n.encode()) % len(livres))
    return d


def figura(nome, alt="", larg=84, idioma=PADRAO):
    return (f'<picture><source media="(prefers-color-scheme: dark)" srcset="{recurso(f"rabiscos/{nome}-escuro.svg", idioma)}">'
            f'<img src="{recurso(f"rabiscos/{nome}-claro.svg", idioma)}" width="{larg}" align="left" alt="{html.escape(alt)}"></picture>')


def seletor(idioma):
    """Uma placa por idioma, cada uma com o seu link. O nome fica sempre na própria língua."""
    placas = []
    for i, dados in IDIOMAS.items():
        nome = f"idioma-{dados.curto}" + "-ativo" * (i == idioma)
        alt = texto("seletor.atual", idioma, nome=dados.nome) if i == idioma else dados.nome
        placas.append(f'<a href="{dados.url}"><picture><source media="(prefers-color-scheme: dark)" srcset="{recurso(f"rabiscos/{nome}-escuro.svg", idioma)}">'
                      f'<img src="{recurso(f"rabiscos/{nome}-claro.svg", idioma)}" height="34" alt="{html.escape(alt)}"></picture></a>')
    return "<p>\n" + "&nbsp;\n".join(placas) + "\n</p>"


def tema(repo, ling):
    nosso = PROJETOS.get(repo["name"], {}).get("tema")
    if nosso in TEMAS:
        return nosso
    for nome, topicos in TEMAS.items():
        if topicos & set(repo.get("topics") or []):
            return nome
    if repo["name"].startswith("estudos-"):
        return "Estudos"
    return "Dados e machine learning" if ling and ling[0] in ("Python", "R") else "Web e aplicações"


def coleta():
    repos = lista_repos()
    if not repos:
        raise ValueError("a API não devolveu nenhum projeto")
    desenho = sorteia(repos)
    for r in repos:
        md = leia_me(r["name"])
        r["_titulo"], r["_frase"] = titulo_e_resumo(r, md)
        r["_ling"], r["_bytes"] = linguagens(r["name"])
        r["_vazio"] = not (md or r["_ling"])
        r["_tema"], r["_desenho"] = tema(r, r["_ling"]), desenho[r["name"]]
    return [r for r in repos if not r["_vazio"]]  # recém-criado e sem nada ainda não entra


def textos_do(r):
    """O que há para traduzir em um projeto: (campo, texto, idioma de origem). Os textos do curadoria.py são sempre em português."""
    nosso = PROJETOS.get(r["name"], {})
    out = [(c, nosso[c], PADRAO) for c in i18n.CAMPOS if nosso.get(c)]
    if not nosso.get("frase") and r["_frase"] != texto("lista.sem_descricao"):
        out.append(("frase", r["_frase"], nosso.get("idioma") or i18n.detecta(r["_frase"])))
    return out


def no_idioma(r, idioma):
    """{campo: texto} do projeto já no idioma da página."""
    t = {c: i18n.do_projeto(r["name"], c, original, origem, idioma) for c, original, origem in textos_do(r)}
    return {"frase": texto("lista.sem_descricao", idioma)} | t


def pe(r, idioma=PADRAO):
    partes = [", ".join(PROJETOS.get(r["name"], {}).get("tecnologias") or r["_ling"]), no_idioma(r, idioma).get("nota")]
    return html.escape(" · ".join(filter(None, partes)), quote=False)


def entrada(r, idioma=PADRAO):
    url, titulo = html.escape(r["html_url"]), html.escape(r["_titulo"], quote=False)
    desenho = figura(r["_desenho"], texto("lista.desenho", idioma, titulo=r["_titulo"]), idioma=idioma)
    return (f'<p><a href="{url}">{desenho}</a>\n<b><a href="{url}">{titulo}</a></b> <sub>&nbsp;{pe(r, idioma)}</sub><br>\n'
            f'{html.escape(no_idioma(r, idioma)["frase"], quote=False)}<br clear="left"></p>')


def destaque(r, idioma=PADRAO):
    """Como a entrada comum, com título de verdade, desenho maior e o detalhe."""
    url, titulo, t = html.escape(r["html_url"]), html.escape(r["_titulo"], quote=False), no_idioma(r, idioma)
    corpo = "<br>\n".join(html.escape(t[c], quote=False) for c in ("frase", "detalhe") if t.get(c))
    desenho = figura(r["_desenho"], texto("lista.desenho", idioma, titulo=r["_titulo"]), 132, idioma)
    return (f'<h4><a href="{url}">{titulo}</a></h4>\n\n'
            f'<p><a href="{url}">{desenho}</a>\n<sub>{pe(r, idioma)}</sub><br>\n{corpo}<br clear="left"></p>')


def separa(repos):
    """Destaques na ordem do curadoria.py e todos os outros. Destaque que sumiu ou mudou de nome é só pulado."""
    por_nome = {r["name"]: r for r in repos}
    for n in DESTAQUES:
        if n not in por_nome:
            print("destaque não encontrado:", n, file=sys.stderr)
    nomes = [n for n in dict.fromkeys(DESTAQUES) if n in por_nome]
    return [por_nome[n] for n in nomes], [r for r in repos if r["name"] not in nomes]


def projetos(repos, idioma=PADRAO):
    """Os que não são destaque, em uma gaveta por tema. Tema sem projeto não aparece."""
    out = []
    for nome in TEMAS:
        do_tema = [r for r in repos if r["_tema"] == nome]
        if not do_tema:
            continue
        n = len(do_tema)
        conta = texto("lista.projetos" if n > 1 else "lista.projeto", idioma, n=n)
        out.append(f'<details>\n<summary><b>{texto("temas." + CHAVE_TEMA[nome], idioma)}</b> · {conta}</summary>\n<br>')
        out += [entrada(r, idioma) for r in do_tema[:LIMITE]]
        if do_tema[LIMITE:]:
            out.append("<p>" + texto("lista.mais", idioma) + " · ".join(f'<a href="{html.escape(r["html_url"])}">{html.escape(r["_titulo"], quote=False)}</a>' for r in do_tema[LIMITE:]) + "</p>")
        out.append("</details>")
    return "\n\n".join(out)


def conta_linguagens(repos):
    """(linguagem, projetos, exercícios). Exercício é cada pasta de uma coleção estudos-*, na linguagem principal dela."""
    c = {}
    for r in repos:
        for l in r["_ling"][:1] if r["_pastas"] else r["_ling"]:
            p, e = c.get(l, (0, 0))
            c[l] = (p, e + r["_pastas"]) if r["_pastas"] else (p + 1, e)
    return sorted(((l, p, e) for l, (p, e) in c.items()), key=lambda x: (-x[1] - x[2], x[0]))[:6]


def desenha(repos, idiomas):
    """Gráfico e estante. Precisa do shapely; sem ele, ficam os desenhos anteriores. Diz se desenhou."""
    sys.path.insert(0, str(RAIZ / "oficina"))
    sys.dont_write_bytecode = True
    try:
        import vivos
    except ImportError as e:
        print("desenhos não atualizados:", e, file=sys.stderr)
        return False
    conta = conta_linguagens(repos)
    livros = [(r["_titulo"], (r["_ling"] or [""])[0], r["_bytes"]) for r in sorted(repos, key=lambda r: r["created_at"])]
    prontos = {}  # grava só depois que todos saíram, para não misturar desenho novo com velho
    for t in ("claro", "escuro"):
        graficos = [(arquivo_grafico(i), vivos.linguagens(conta, (texto("grafico.projetos", i), texto("grafico.exercicios", i))), 3) for i in idiomas]
        for nome, f, dur in (*graficos, ("estante", vivos.estante(livros, 840), 6), ("estante-estreita", vivos.estante(livros, 340), 6)):
            prontos[f"{nome}-{t}.svg"] = f.svg(t, dur=dur)
    for nome, svg in prontos.items():
        grava(RAIZ / "rabiscos" / nome, svg)
    return True


def arquivo_grafico(idioma):
    """Só o gráfico tem palavras dentro do desenho, então só ele tem um arquivo por idioma."""
    return "linguagens" + ("" if idioma == PADRAO else "-" + IDIOMAS[idioma].curto)


def grafico(repos, idioma=PADRAO):
    partes = []
    for l, p, e in conta_linguagens(repos):
        soma = [texto("lista.projetos" if p > 1 else "lista.projeto", idioma, n=p)] * (p > 0)
        soma += [texto("grafico.exercicios_n" if e > 1 else "grafico.exercicio_n", idioma, n=e)] * (e > 0)
        partes.append(texto("grafico.linguagem", idioma, nome=l, conta=texto("grafico.e", idioma).join(soma)))
    alt, nome = texto("grafico.alt", idioma, lista=texto("grafico.entre", idioma).join(partes)), arquivo_grafico(idioma)
    return (f'<picture><source media="(prefers-color-scheme: dark)" srcset="{recurso(f"rabiscos/{nome}-escuro.svg", idioma)}">'
            f'<img src="{recurso(f"rabiscos/{nome}-claro.svg", idioma)}" alt="{html.escape(alt)}"></picture>')


def sorte(agora):
    """A lua, se é sexta e o número do dado: o que o dia decide, igual para todos os idiomas."""
    hoje = agora.astimezone(BRASILIA)
    return fase(agora), hoje.weekday() == 4, random.Random(hoje.strftime("%Y-%m-%d")).randint(1, 20)


def deploy(dia, idioma=PADRAO):
    nome, sexta, n = dia
    chave = "deploy." + ("sexta" if sexta else nome)
    decisao = texto("deploy.linha", idioma, resposta=texto(chave + ".resposta", idioma), porque=texto(chave + ".porque", idioma))
    dado = texto("dado.linha", idioma, n=n, resposta=texto(f"dado.respostas.{n - 1}", idioma))
    return (f'<p>{figura("lua-" + nome, texto("lua." + nome, idioma), idioma=idioma)}<br>\n{decisao}<br clear="left"></p>\n\n'
            f'<p>{figura(f"d20-{n}", texto("dado.alt", idioma, n=n), idioma=idioma)}<br>\n{dado}<br clear="left"></p>')


def bloco(pagina, marca):
    m = re.search(rf"<!-- {marca} -->\n(.*?)\n<!-- /{marca} -->", pagina, re.S)
    return m[1].strip() if m else ""


def troca(pagina, marca, novo):
    return re.sub(rf"(<!-- {marca} -->).*?(<!-- /{marca} -->)", lambda m: f"{m[1]}\n\n{novo}\n\n{m[2]}", pagina, flags=re.S)


def monta(modelo, idioma, blocos):
    """O modelo com os textos do idioma e as partes vivas no lugar."""
    fixos = {"raiz": recurso("", idioma), "seletor": seletor(idioma)}
    t = re.sub(r"\{\{([\w.]+)\}\}", lambda m: fixos[m[1]] if m[1] in fixos else texto(m[1], idioma), modelo)
    for marca, novo in blocos.items():
        t = troca(t, marca, novo)
    return t


def vivos_do(repos, desenhou, dia, idioma, antes):
    """As partes vivas. Sem a API, ou sem o gráfico novo, vale o que a página já mostrava."""
    b = {m: bloco(antes, m) for m in ("destaques", "projetos", "linguagens")} | {"deploy": deploy(dia, idioma)}
    if repos:
        principais, outros = separa(repos)
        b |= {"destaques": "\n\n".join(destaque(r, idioma) for r in principais), "projetos": projetos(outros, idioma)}
        if desenhou:  # a legenda do gráfico só muda junto com ele
            b["linguagens"] = grafico(repos, idioma)
    return b


def main(args=()):
    ap = argparse.ArgumentParser()
    ap.add_argument("--guarda", type=Path, help="grava aqui a coleta, para refazer as páginas depois da tradução")
    ap.add_argument("--usa", type=Path, help="refaz as páginas com uma coleta guardada, sem consultar a API")
    a = ap.parse_args(args)
    idiomas, repos, desenhou = i18n.legiveis(), None, False
    if a.usa:
        salvo = json.loads(a.usa.read_text(encoding="utf-8"))
        agora, repos = datetime.fromisoformat(salvo["agora"]), salvo["repos"]
    else:
        agora = datetime.now(timezone.utc)
        try:
            repos = coleta()
        except (OSError, HTTPException, ValueError, KeyError) as e:  # sem API, tudo o que depende dela fica como está
            print("projetos não atualizados:", repr(e), file=sys.stderr)
    if a.guarda:
        a.guarda.write_text(json.dumps({"agora": agora.isoformat(), "repos": repos}), encoding="utf-8")
    if repos:
        desenhou = desenha(repos, idiomas)
        i18n.grava_json("pendentes.json", i18n.pendencias([(r["name"], *x) for r in repos for x in textos_do(r)], idiomas))
    dia, modelo = sorte(agora), (i18n.PASTA / "modelo.md").read_text(encoding="utf-8")
    for idioma in idiomas:
        dados = IDIOMAS[idioma]
        p = RAIZ / dados.pagina
        antes = p.read_text(encoding="utf-8") if p.exists() else ""
        try:
            blocos = vivos_do(repos, desenhou, dia, idioma, antes)
            pagina = monta(modelo, idioma, blocos)
        except (KeyError, ValueError, IndexError) as e:  # texto com defeito em um idioma não derruba os outros
            print(f"{dados.pagina} não atualizado:", repr(e), file=sys.stderr)
            continue
        # página pela metade não vai ao ar; com a coleta em mãos, lista vazia é só uma lista vazia
        faltam = [m for m, v in blocos.items() if not v and not (repos and m in ("destaques", "projetos"))]
        if faltam:
            print(f"{dados.pagina} não atualizado: faltam", faltam, file=sys.stderr)
        else:
            grava(p, pagina)


if __name__ == "__main__":
    main(sys.argv[1:])
