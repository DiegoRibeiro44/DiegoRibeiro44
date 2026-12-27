"""Refaz no README a lista de projetos, os desenhos que dependem dela, a lua e o dado do dia."""
import html
import json
import math
import os
import random
import re
import sys
import zlib
from datetime import datetime, timedelta, timezone
from pathlib import Path
from urllib.error import HTTPError
from urllib.request import Request, urlopen

RAIZ = Path(__file__).resolve().parent.parent
USUARIO = "DiegoRibeiro44"
BRASILIA = timezone(timedelta(hours=-3))
LIMITE = 10  # por tema, com desenho; os demais entram só com o nome
MESES = "jan fev mar abr mai jun jul ago set out nov dez".split()

# Desenho de cada projeto. Quem não está aqui ganha um do sorteio.
DESENHO = {
    "Zeeway": "podio",
    "brazilian-ecommerce-data-mining": "caixa",
    "cifar10-cnn-classifier": "navio",
    "digits-knn-classifier": "pixels",
    "enade-engenharia-florestal-report-dashboard": "arvore",
    "estudos-python-ml": "cobra",
    "estudos-r": "livros",
    "hardwork-routine-simulator": "caneca",
    "iris-model-comparison-final-project": "iris",
    "polynomial-regression-bias-variance": "lagartixa",
    "rio-hospedagem-custo-beneficio": "bondinho",
    "sp500-stock-returns-analysis": "montanhas",
    "ticketflow": "bilhete",
}
SORTEIO = ["espada", "orbe", "labirinto", "folha", "chapeu", "esse", "violao"]

# O tema sai da linguagem principal. Um tópico no repositório do GitHub (web, dados, estudos) vale mais.
TEMAS = {"Web e aplicações": {"web", "app", "aplicacao"}, "Dados e IA": {"dados", "data", "ia"}, "Estudos": {"estudos"}}

# Marcação e configuração não contam como linguagem do projeto.
FORA = {"HTML", "CSS", "SCSS", "Blade", "Dockerfile", "Shell", "Makefile", "Batchfile"}
JUNTA = {"Jupyter Notebook": "Python"}

FASES = ["nova", "crescente", "cheia", "minguante"]
DEPLOY = {
    "nova": "<b>Ainda não.</b> Lua nova é de planejar.",
    "crescente": "<b>Pode.</b> Lua crescente é boa para feature nova.",
    "cheia": "<b>Pode.</b> Lua cheia, está no ponto.",
    "minguante": "<b>Só se for para apagar código.</b> Lua minguante é de podar.",
}
D20 = [
    "Falha crítica. Era o ponto e vírgula.",
    "O erro só acontece em produção.",
    "Funciona na minha máquina.",
    "O cache lembrou do que não devia.",
    "Conflito no package-lock.",
    "A documentação era de outra versão.",
    "O teste passou, mas testava outra coisa.",
    "Fuso horário. É sempre o fuso horário.",
    "Reiniciar resolveu. Ninguém sabe por quê.",
    "Empate com o linter.",
    "Aprovado, com três comentários no review.",
    "O log dizia exatamente o que era.",
    "Achou o bug procurando outro.",
    "Compilou sem nenhum aviso.",
    "O rollback nem foi preciso.",
    "Um índice, e a consulta voou.",
    "Passou no code review de primeira.",
    "Apagou mais código do que escreveu.",
    "O deploy terminou antes do café.",
    "Acerto crítico. Funcionou de primeira.",
]
SEXTA = "<b>Não.</b> É sexta-feira, e não há lua que ajude."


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
    """Nome e primeira frase do README do projeto. A descrição do GitHub, se houver, vale mais."""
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
    return titulo or repo["name"], resume(limpa(frase))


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
    return sorted((r for r in repos if r["name"] not in dentro), key=lambda r: r["pushed_at"], reverse=True)


def sorteia(repos):
    """Desenho por projeto. O sorteio sai do nome, então não muda de um dia para o outro."""
    d, livres = {}, list(SORTEIO)
    for r in sorted(repos, key=lambda r: r["created_at"]):
        n = r["name"]
        if n in DESENHO:
            d[n] = DESENHO[n]
            continue
        livres = livres or list(SORTEIO)
        d[n] = livres.pop(zlib.crc32(n.encode()) % len(livres))
    return d


def figura(nome):
    return (f'<picture><source media="(prefers-color-scheme: dark)" srcset="rabiscos/{nome}-escuro.svg">'
            f'<img src="rabiscos/{nome}-claro.svg" width="84" align="left" alt=""></picture>')


def dia(d, hoje):
    return f"{d.day} {MESES[d.month - 1]}" + (f" {d.year}" if d.year != hoje.year else "")


def hora(t):
    return datetime.fromisoformat(t.replace("Z", "+00:00")).astimezone(BRASILIA)


def tema(repo, ling):
    for nome, topicos in TEMAS.items():
        if topicos & set(repo.get("topics") or []):
            return nome
    if repo["name"].startswith("estudos-"):
        return "Estudos"
    return "Dados e IA" if ling and ling[0] in ("Python", "R") else "Web e aplicações"


def ultimo_commit(repos, hoje):
    """O commit mais novo, sem contar merge e robô. Basta olhar os três repositórios mexidos por último."""
    achados = []
    for r in repos[:3]:
        try:
            commits = api(f"repos/{USUARIO}/{r['name']}/commits?per_page=10")
        except HTTPError as e:
            if e.code == 409:  # repositório sem nenhum commit
                continue
            raise
        for c in commits:
            if len(c["parents"]) < 2 and "[bot]" not in c["commit"]["author"]["name"]:
                achados.append((hora(c["commit"]["committer"]["date"]), c["html_url"], c["commit"]["message"].splitlines()[0], r["_titulo"]))
                break
    if not achados:
        return ""
    d, url, msg, titulo = max(achados)
    msg = msg if len(msg) <= 80 else msg[:80].rsplit(" ", 1)[0] + "…"
    return (f'<p><sub>Último commit: <a href="{html.escape(url)}">{html.escape(msg)}</a> em {html.escape(titulo)}, '
            f'{dia(d, hoje).replace(" ", "&nbsp;")}</sub></p>')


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


def entrada(r, hoje):
    pe = " · ".join(filter(None, [", ".join(r["_ling"]), dia(hora(r["pushed_at"]), hoje)])).replace(" ", "&nbsp;")
    url = html.escape(r["html_url"])
    return (f'<p><a href="{url}">{figura(r["_desenho"])}</a>\n<b><a href="{url}">{html.escape(r["_titulo"])}</a></b> <sub>&nbsp;{pe}</sub><br>\n'
            f'{html.escape(r["_frase"], quote=False)}<br clear="left"></p>')


def projetos(repos, hoje):
    out = [ultimo_commit(repos, hoje)]
    for nome in TEMAS:
        do_tema = [r for r in repos if r["_tema"] == nome]
        if do_tema:
            out.append(f"#### {nome}")
            out += [entrada(r, hoje) for r in do_tema[:LIMITE]]
        if do_tema[LIMITE:]:
            out.append("<p>Mais: " + " · ".join(f'<a href="{html.escape(r["html_url"])}">{html.escape(r["_titulo"])}</a>' for r in do_tema[LIMITE:]) + "</p>")
    return "\n\n".join(filter(None, out))


def conta_linguagens(repos):
    """Em quantos projetos cada linguagem aparece. Numa coleção, cada pasta é um projeto."""
    c = {}
    for r in repos:
        for l in r["_ling"][:1] if r["_pastas"] else r["_ling"]:
            c[l] = c.get(l, 0) + max(1, r["_pastas"])
    return sorted(c.items(), key=lambda x: (-x[1], x[0]))[:6]


def desenha(repos):
    """Gráfico e estante. Precisa do shapely; sem ele, ficam os desenhos anteriores."""
    sys.path.insert(0, str(RAIZ / "oficina"))
    sys.dont_write_bytecode = True
    try:
        import vivos
    except ImportError as e:
        print("desenhos não atualizados:", e, file=sys.stderr)
        return
    conta = conta_linguagens(repos)
    livros = [(r["_titulo"], (r["_ling"] or [""])[0], r["_bytes"]) for r in sorted(repos, key=lambda r: r["created_at"])]
    for t in ("claro", "escuro"):
        for nome, f, dur in (("linguagens", vivos.linguagens(conta), 3), ("estante", vivos.estante(livros, 840), 6),
                             ("estante-estreita", vivos.estante(livros, 340), 6)):
            (RAIZ / "rabiscos" / f"{nome}-{t}.svg").write_text(f.svg(t, dur=dur), encoding="utf-8")


def grafico(repos):
    alt = "Projetos por linguagem: " + ", ".join(f"{l} {v}" for l, v in conta_linguagens(repos))
    return ('<picture><source media="(prefers-color-scheme: dark)" srcset="rabiscos/linguagens-escuro.svg">'
            f'<img src="rabiscos/linguagens-claro.svg" alt="{html.escape(alt)}"></picture>')


def deploy(agora):
    hoje = agora.astimezone(BRASILIA)
    nome, n = fase(agora), random.Random(hoje.strftime("%Y-%m-%d")).randint(1, 20)
    texto = SEXTA if hoje.weekday() == 4 else DEPLOY[nome]
    return (f'<p>{figura("lua-" + nome)}<br>\n{texto}<br clear="left"></p>\n\n'
            f'<p>{figura(f"d20-{n}")}<br>\n<b>d20 do dia: {n}.</b> {D20[n - 1]}<br clear="left"></p>')


def troca(texto, marca, novo):
    return re.sub(rf"(<!-- {marca} -->).*?(<!-- /{marca} -->)", lambda m: f"{m[1]}\n\n{novo}\n\n{m[2]}", texto, flags=re.S)


def main():
    p = RAIZ / "README.md"
    agora = datetime.now(timezone.utc)
    t = troca(p.read_text(encoding="utf-8"), "deploy", deploy(agora))
    try:
        repos = coleta()
        novo = troca(t, "projetos", projetos(repos, agora.astimezone(BRASILIA)))
        t = troca(novo, "linguagens", grafico(repos))
        desenha(repos)
    except (OSError, ValueError, KeyError) as e:  # sem API, tudo o que depende dela fica como está
        print("projetos não atualizados:", repr(e), file=sys.stderr)
    p.write_text(t, encoding="utf-8")


if __name__ == "__main__":
    main()
