"""Tira das fontes só as letras das placas e das legendas e guarda os contornos em fonte/letreiro.json.

Só é preciso rodar de novo para um idioma novo ou uma palavra nova com ideogramas. Pede fonttools e brotli:

    pip install fonttools brotli
    python oficina/recorta.py LXGWWenKai-Medium.ttf   # de github.com/lxgw/LxgwWenKai/releases
"""
import base64
import io
import json
import sys
from pathlib import Path

from fontTools.pens.svgPathPen import SVGPathPen
from fontTools.pens.transformPen import TransformPen
from fontTools.ttLib import TTFont

sys.dont_write_bytecode = True
AQUI = Path(__file__).resolve().parent
sys.path.append(str(AQUI.parent / "scripts"))
import i18n

latina = TTFont(io.BytesIO(base64.b64decode((AQUI / "fonte" / "patrick-hand.b64").read_text())))
outra = TTFont(sys.argv[1])

quero = set("".join(i.nome for i in i18n.IDIOMAS.values()))
for i in i18n.IDIOMAS:
    quero |= {c for k in ("projetos", "exercicios") for c in i18n.texto(f"grafico.{k}", i) if c >= "\u2e80"}

saida = {}
for c in sorted(quero):
    f = next((f for f in (latina, outra) if ord(c) in f.getBestCmap()), None)
    if f is None:
        sys.exit(f"nenhuma das fontes tem {c!r}")
    nome, e = f.getBestCmap()[ord(c)], 1000 / f["head"].unitsPerEm
    caneta = SVGPathPen(None, ntos=lambda v: str(round(v)))
    f.getGlyphSet()[nome].draw(TransformPen(caneta, (e, 0, 0, -e, 0, 0)))
    saida[c] = [round(f["hmtx"][nome][0] * e), caneta.getCommands()]
(AQUI / "fonte" / "letreiro.json").write_text(json.dumps(saida, ensure_ascii=False, indent=0) + "\n", encoding="utf-8")
print(len(saida), "letras")
