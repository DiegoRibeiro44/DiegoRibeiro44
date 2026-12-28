"""Os textos do perfil em cada idioma: de onde vêm, qual vale e o que falta traduzir. Só biblioteca padrão.

traducoes/<idioma>.json    textos escritos ou revisados por gente
traducoes/revisao.json     a versão do original em português que cada um deles traduziu
traducoes/automaticas.json o que o tradutor offline fez (traduz.py)
traducoes/pendentes.json   o que falta, refeito a cada execução do atualiza.py

    python scripts/i18n.py confere                  o que está faltando ou envelheceu
    python scripts/i18n.py revisado en perfil.frase a tradução já acompanha o original (ou "tudo")
    python scripts/i18n.py invalida repositorio en  esquece a tradução automática (sem idioma, todas)
"""
import hashlib
import json
import re
import sys
from collections import namedtuple
from functools import lru_cache
from pathlib import Path

from curadoria import PROJETOS

RAIZ = Path(__file__).resolve().parent.parent
PASTA = RAIZ / "traducoes"
REPO = "https://github.com/DiegoRibeiro44/DiegoRibeiro44"

Idioma = namedtuple("Idioma", "nome curto pagina url")
PADRAO = "pt-BR"
# A ordem é a das placas. O português abre no perfil; os outros, no arquivo dentro do repositório.
IDIOMAS = {
    "pt-BR": Idioma("Português", "pt", "README.md", "https://github.com/DiegoRibeiro44"),
    "en": Idioma("English", "en", "idiomas/README.en.md", f"{REPO}/blob/main/idiomas/README.en.md"),
    "es": Idioma("Español", "es", "idiomas/README.es.md", f"{REPO}/blob/main/idiomas/README.es.md"),
    "zh-CN": Idioma("简体中文", "zh", "idiomas/README.zh-CN.md", f"{REPO}/blob/main/idiomas/README.zh-CN.md"),
}
CAMPOS = ("frase", "detalhe", "nota")  # o que se traduz em um projeto; título e tecnologias são nomes


def grava(p, texto):
    """Só encosta no arquivo se o conteúdo mudou."""
    if not p.exists() or p.read_text(encoding="utf-8") != texto:
        p.parent.mkdir(exist_ok=True)
        p.write_text(texto, encoding="utf-8")


def grava_json(nome, dados):
    grava(PASTA / nome, json.dumps(dados, ensure_ascii=False, indent=2, sort_keys=True) + "\n")


def le_json(nome):
    p = PASTA / nome
    return json.loads(p.read_text(encoding="utf-8")) if p.exists() else {}


def le_ou_vazio(nome):
    """Para o que é só apoio: arquivo estragado não derruba a página, e ninguém grava por cima dele aqui."""
    try:
        return le_json(nome)
    except ValueError as e:
        print(f"{nome} ilegível, ignorado:", e, file=sys.stderr)
        return {}


def achata(d, antes=""):
    """{"a": {"b": "x"}, "c": ["y"]} vira {"a.b": "x", "c.0": "y"}."""
    out = {}
    for k, v in d.items() if isinstance(d, dict) else enumerate(d):
        out |= achata(v, f"{antes}{k}.") if isinstance(v, (dict, list)) else {f"{antes}{k}": v}
    return out


@lru_cache
def textos(idioma):
    t = achata(le_json(f"{idioma}.json"))
    if not t:
        raise ValueError(f"{idioma}.json vazio ou ausente")
    return t


def legiveis():
    """Os idiomas com arquivo em ordem. Um estragado fica com a página que já tinha; sem o português não há o que fazer."""
    out = []
    for i in IDIOMAS:
        try:
            textos(i)
            out.append(i)
        except ValueError as e:
            if i == PADRAO:
                raise
            print(f"{i} fora desta vez:", e, file=sys.stderr)
    return out


@lru_cache
def apoio(nome):
    return le_ou_vazio(nome)


def esquece():
    """Depois de gravar, ou nos testes: lê tudo de novo."""
    textos.cache_clear()
    apoio.cache_clear()


def versao(texto):
    return hashlib.sha256(texto.encode()).hexdigest()[:12]


def texto(chave, idioma=PADRAO, **campos):
    """Um texto fixo da página. O que falta em um idioma sai em português, nunca com o nome da chave."""
    t = textos(idioma).get(chave) or textos(PADRAO)[chave]
    return t.format(**campos) if campos else t


def recurso(caminho, idioma):
    """Caminho de um arquivo do repositório visto de dentro da página do idioma."""
    return "../" * IDIOMAS[idioma].pagina.count("/") + caminho


# --- projetos: a descrição pode vir de curadoria.py ou do GitHub, em português ou não ---

PALAVRAS = {
    "pt-BR": set("o os um uma de do da dos das em no na nos nas com para por que não e é ao são seu sua mais projeto feito feita usando".split()),
    "en": set("the a an of in on with for to and is are that this from by using built it its your project written made simple".split()),
    "es": set("el la los las un una de del en con para por que no y es al son su más proyecto hecho hecha usando".split()),
}


def detecta(t):
    """Idioma provável de uma descrição curta. Na dúvida, português. O campo "idioma" do curadoria.py vale mais."""
    if re.search(r"[\u4e00-\u9fff]", t):
        return "zh-CN"
    p = re.findall(r"[^\W\d_]+", t.lower())
    pontos = {i: sum(x in s for x in p) for i, s in PALAVRAS.items()}
    pontos["pt-BR"] += 2 * len(re.findall(r"[ãõç]|lh|nh", t.lower()))
    pontos["es"] += 2 * len(re.findall(r"[ñ¿¡]|ción", t.lower()))
    return max(pontos, key=pontos.get)  # empate fica com o primeiro


def editorial(projeto, campo, original, idioma):
    """(texto, se ainda acompanha o original)."""
    chave = f"projetos.{projeto}.{campo}"
    return textos(idioma).get(chave), apoio("revisao.json").get(idioma, {}).get(chave) == versao(original)


def automatica(projeto, campo, original, idioma):
    """Tradução automática deste texto exato. Procura em todos: repositório renomeado continua com a sua."""
    tudo, v = apoio("automaticas.json"), versao(original)
    for nome in [projeto, *sorted(tudo)]:
        r = tudo.get(nome, {}).get(campo, {}).get(idioma, {})
        if r.get("texto") and r.get("versao") == v:
            return r["texto"]


def anterior(projeto, campo, original, idioma):
    """Tradução do texto antigo, se a mudança foi só de pontuação ou maiúscula. Mais que isso pode ter mudado o sentido."""
    r = apoio("automaticas.json").get(projeto, {}).get(campo, {}).get(idioma, {})
    if r.get("texto") and _essencia(r.get("fonte", "")) == _essencia(original):
        return r["texto"]


def _essencia(t):
    # o ponto e a vírgula entre números ficam: 1.5 não é 15
    return " ".join(re.sub(r"(?<!\d)[.,;:!?\"'()–—-]|[.,;:!?\"'()–—-](?!\d)", " ", t.casefold()).split())


def do_projeto(projeto, campo, original, origem, idioma):
    """Revisada e em dia; automática do texto atual; a que havia; o original."""
    if idioma == origem:
        return original
    revisada, em_dia = editorial(projeto, campo, original, idioma)
    if revisada and em_dia:
        return revisada
    return automatica(projeto, campo, original, idioma) or revisada or anterior(projeto, campo, original, idioma) or original


def pendencias(itens, idiomas):
    """O que falta para todos os idiomas estarem completos. itens: (projeto, campo, original, idioma de origem)."""
    out = []
    for i in idiomas:
        out += [{"idioma": i, "chave": c, "motivo": m, "texto": textos(PADRAO)[c]} for c, m in fixos(i)]
        for projeto, campo, original, origem in itens:
            if i == origem:
                continue
            p = {"idioma": i, "projeto": projeto, "campo": campo, "origem": origem, "texto": original}
            revisada, em_dia = editorial(projeto, campo, original, i)
            if revisada and em_dia:
                continue
            if revisada:
                out.append(p | {"motivo": "revisar"})
            if not automatica(projeto, campo, original, i):
                r = apoio("automaticas.json").get(projeto, {}).get(campo, {}).get(i, {})
                out.append(p | {"motivo": "recusada" if r.get("recusada") == versao(original) else "traduzir"})
    return out


def fixos(idioma):
    """Textos fixos que faltam no idioma ou ficaram para trás: (chave, motivo). Estes nunca vão para o tradutor."""
    if idioma == PADRAO:
        return []
    t, r = textos(idioma), apoio("revisao.json").get(idioma, {})
    return [(c, "revisar" if t.get(c) else "escrever") for c, o in textos(PADRAO).items() if not t.get(c) or r.get(c) != versao(o)]


# --- linha de comando ---

def originais():
    """Tudo o que tem original em português escrito por gente."""
    return textos(PADRAO) | {f"projetos.{n}.{c}": p[c] for n, p in PROJETOS.items() for c in CAMPOS if p.get(c)}


def confere():
    """Problemas nos textos revisados, em linhas para ler."""
    out, orig = [], originais()
    vaos = lambda t: sorted(re.findall(r"\{\w+\}", t))
    for i in IDIOMAS:
        if i == PADRAO:
            continue
        t, r = textos(i), apoio("revisao.json").get(i, {})
        for c, o in orig.items():
            if not (t.get(c) or "").strip():
                out.append(f"{i}: falta {c}")
            elif r.get(c) != versao(o):
                out.append(f"{i}: revisar {c} (o português mudou)")
            elif vaos(t[c]) != vaos(o):
                out.append(f"{i}: {c} não tem os mesmos campos entre chaves")
        out += [f"{i}: {c} não existe em português" for c in t if c not in orig and not c.startswith("projetos.")]
    return out


def revisado(idioma, chave, original=None):
    """Anota que a tradução acompanha o original. O de um projeto fora do curadoria.py vem do pendentes.json."""
    orig = originais()
    for p in le_json("pendentes.json") or []:
        if "projeto" in p:
            orig.setdefault(f"projetos.{p['projeto']}.{p['campo']}", p["texto"])
    r, t = le_json("revisao.json"), textos(idioma)
    chaves = [c for c in orig if t.get(c)] if chave == "tudo" else [chave]
    for c in chaves:
        if not t.get(c) or c not in orig:
            sys.exit(f"não há {c} em {idioma}.json para marcar")
        r.setdefault(idioma, {})[c] = versao(orig[c])
    grava_json("revisao.json", r)
    return len(chaves)


def invalida(projeto, idioma=None):
    tudo = le_json("automaticas.json")
    for campo in tudo.get(projeto, {}).values():
        for i in [idioma] if idioma else list(campo):
            campo.pop(i, None)
    if projeto in tudo and not any(tudo[projeto].values()):
        del tudo[projeto]
    grava_json("automaticas.json", tudo)


def main(args):
    sys.stdout.reconfigure(encoding="utf-8")
    match args:
        case ["confere"]:
            problemas = confere()
            print("\n".join(problemas) or "Textos revisados completos e em dia.")
            for p in apoio("pendentes.json") or []:
                if "projeto" in p:
                    print(f"{p['idioma']}: {p['motivo']} projetos.{p['projeto']}.{p['campo']}")
            for nome, campos in apoio("automaticas.json").items():
                for campo, por_idioma in campos.items():
                    print(f"automática, vale uma leitura: {nome}.{campo} ({', '.join(i for i, r in por_idioma.items() if r.get('texto'))})")
            sys.exit(bool(problemas))
        case ["revisado", idioma, chave] if idioma in IDIOMAS:
            print(revisado(idioma, chave), "texto(s) marcados como em dia")
        case ["invalida", projeto, *resto] if len(resto) < 2:
            invalida(projeto, *resto)
        case _:
            sys.exit(__doc__)


if __name__ == "__main__":
    main(sys.argv[1:])
