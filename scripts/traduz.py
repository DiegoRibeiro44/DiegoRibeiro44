"""Traduz no próprio computador o que o pendentes.json pede. Só roda quando apareceu texto novo de projeto.

Usa os pacotes de idioma do Argos Translate direto no CTranslate2, sem a biblioteca argostranslate, que traria o
PyTorch junto. Nenhum texto sai da máquina: a rede só serve para baixar os modelos, conferidos por SHA-256.

    python scripts/traduz.py --falta          escreve "sim" ou "nao", sem precisar de nada instalado
    python scripts/traduz.py [--modelos DIR]  traduz; com DIR, os modelos ficam guardados para a próxima
"""
import argparse
import hashlib
import re
import shutil
import sys
import tempfile
import zipfile
from functools import lru_cache
from pathlib import Path
from urllib.request import Request, urlopen

import i18n

FONTE = "https://argos-net.com/v1/translate-{}.argosmodel"
MODELOS = {
    ("pt-BR", "en"): ("pb_en-1_9", "578e9c504595ac85f8e8e0b31e4f53c84e38e7638db8c3c8df384d05eac2671b"),
    ("pt-BR", "es"): ("pt_es-1_0", "72bdf5ef169f4321a810a03fe8639b207c925434d2abc90dfa6adc9a42197180"),
    ("en", "pt-BR"): ("en_pb-1_9", "1d1cd5e9540c6b38c258bed002a42d3b311b8a189acb74feaa311ef30d175c5b"),
    ("en", "es"): ("en_es-1_0", "d698d0ef87ad70d5d184b7fa6965905bf4368f09a2bb9ffb165a79bac96af0c4"),
    ("en", "zh-CN"): ("en_zh-1_9", "433e7c4f034d87fbe2353161e05f18646d7999452f801a4e1f0378522b9850ab"),
}
# Nomes que o modelo gosta de traduzir ("React" já virou "reação"). Siglas e nomes com maiúscula no meio entram sozinhos.
NOMES = set("Angular Astro Bash Bootstrap Celery Dart Deno Django Docker Express Flask Flutter Git Go Java Julia Kafka Keras Kotlin "
            "Kubernetes Laravel Linux Node Pandas Python Rails React Redis Ruby Rust Scala Selenium Spark Spring Svelte Swift Symfony "
            "Tailwind Vue Vite Windows".split())
SIGLAS_QUE_MUDAM = {"IA", "AI"}


class Recusada(Exception):
    """O modelo respondeu, mas a resposta não serve."""


def rota(de, para):
    """Direto quando há modelo; se não, pelo inglês. None quando não há caminho."""
    if (de, para) in MODELOS:
        return [(de, para)]
    if (de, "en") in MODELOS and ("en", para) in MODELOS:
        return [(de, "en"), ("en", para)]
    return None


def intocaveis(t):
    """Endereços, siglas e nomes técnicos que precisam sair como entraram."""
    urls = re.findall(r"https?://\S+", t)
    palavras = set(re.findall(r"[A-Za-z][A-Za-z0-9+#]*", re.sub(r"https?://\S+", "", t)))
    return set(urls) | {p for p in palavras if p not in SIGLAS_QUE_MUDAM and (p in NOMES or re.search(r".[A-Z]", p))}


def confere(original, saida, para):
    """Recusa o que perdeu nome ou número, voltou sem traduzir ou desandou em repetição."""
    faltou = [p for p in intocaveis(original) if p not in saida]
    if faltou:
        raise Recusada("sumiu " + ", ".join(sorted(faltou)))
    if sorted(re.findall(r"\d+", original)) != sorted(re.findall(r"\d+", saida)):
        raise Recusada("os números mudaram")
    chines = bool(re.search(r"[\u4e00-\u9fff]", saida))
    if not saida or chines != (para == "zh-CN") or (saida.casefold() == original.casefold() and " " in original):
        raise Recusada("voltou sem tradução")
    if len(saida) > 2.5 * len(original) + 20 or re.search(r"(\w{2,}\W+)\1\1", saida):
        raise Recusada("texto repetido")


def pontua_chines(t):
    t = t.translate(str.maketrans({",": "，", ";": "；", "?": "？", "!": "！"}))
    t = re.sub(r":(?!//)", "：", t)
    t = re.sub(r"(?<=\d)，(?=\d)", ",", t)
    t = re.sub(r"\.(?=\s|$)", "。", t)
    return re.sub(r"\s*([，；？！。：])\s*", r"\1", t)


def baixa(nome, sha, pasta):
    """Só os três arquivos que interessam, depois de conferir o pacote inteiro."""
    destino = pasta / nome
    if (destino / "pronto").exists():
        return destino
    destino.mkdir(parents=True, exist_ok=True)
    pacote, soma = destino / "pacote.zip", hashlib.sha256()
    with urlopen(Request(FONTE.format(nome), headers={"User-Agent": "perfil-readme"}), timeout=60) as r, pacote.open("wb") as f:
        while parte := r.read(1 << 20):
            soma.update(parte)
            f.write(parte)
    if soma.hexdigest() != sha:
        pacote.unlink()
        raise OSError(f"{nome}: o arquivo baixado não é o esperado")
    with zipfile.ZipFile(pacote) as z:
        for i in z.namelist():
            arquivo = i.rsplit("/", 1)[-1]
            if arquivo == "sentencepiece.model" or re.search(r"/model/[\w.]+$", i):
                with z.open(i) as de, (destino / arquivo).open("wb") as para:
                    shutil.copyfileobj(de, para)
    pacote.unlink()
    (destino / "pronto").touch()
    return destino


@lru_cache(maxsize=2)  # cada modelo ocupa memória; dois bastam para a rota pelo inglês
def motor(par, pasta):
    import ctranslate2
    import sentencepiece
    d = baixa(*MODELOS[par], pasta)
    return (ctranslate2.Translator(str(d), "cpu", compute_type="int8", intra_threads=2),
            sentencepiece.SentencePieceProcessor(model_file=str(d / "sentencepiece.model")))


def passa(t, par, pasta):
    modelo, corta = motor(par, pasta)
    frases = re.split(r"(?<=[.!?;])\s+", t)  # os modelos foram treinados com uma frase por vez
    r = modelo.translate_batch([corta.encode(f, out_type=str) for f in frases], beam_size=5, replace_unknowns=True)
    return " ".join("".join(x.hypotheses[0]).replace("\u2581", " ").strip() for x in r)


def traduz(t, de, para, pasta):
    saida = t
    for par in rota(de, para):
        saida = passa(saida, par, pasta)
    if para == "zh-CN":
        saida = pontua_chines(saida)
    confere(t, saida, para)
    return saida


def a_fazer():
    return [p for p in i18n.le_ou_vazio("pendentes.json") or [] if p["motivo"] == "traduzir" and rota(p["origem"], p["idioma"])]


def main(args):
    ap = argparse.ArgumentParser()
    ap.add_argument("--falta", action="store_true")
    ap.add_argument("--modelos", type=Path)
    a = ap.parse_args(args)
    fila = a_fazer()
    if a.falta:
        print("sim" if fila else "nao")
        return
    tudo = i18n.le_json("automaticas.json")  # ilegível? para aqui, em vez de gravar por cima
    with tempfile.TemporaryDirectory(ignore_cleanup_errors=True) as tmp:
        pasta = a.modelos or Path(tmp)
        for p in sorted(fila, key=lambda p: (p["origem"], p["idioma"])):  # agrupa por modelo
            nome, campo, idioma, v = p["projeto"], p["campo"], p["idioma"], i18n.versao(p["texto"])
            try:
                novo = {"origem": p["origem"], "versao": v, "fonte": p["texto"], "texto": traduz(p["texto"], p["origem"], idioma, pasta)}
            except Recusada as e:  # não adianta insistir com o mesmo texto; o que havia antes fica
                print(f"{nome} ({idioma}): {e}", file=sys.stderr)
                novo = tudo.get(nome, {}).get(campo, {}).get(idioma, {}) | {"recusada": v}
            except (OSError, ImportError, RuntimeError, ValueError, zipfile.BadZipFile) as e:  # a próxima execução tenta de novo
                print(f"{nome} ({idioma}) não traduzido: {e!r}", file=sys.stderr)
                continue
            tudo.setdefault(nome, {}).setdefault(campo, {})[idioma] = novo
            i18n.grava_json("automaticas.json", tudo)
        motor.cache_clear()


if __name__ == "__main__":
    main(sys.argv[1:])
