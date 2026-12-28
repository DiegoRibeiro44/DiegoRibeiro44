"""Grava os desenhos fixos em ../rabiscos, nos dois temas. Os que mudam saem de vivos.py."""
import sys
from pathlib import Path

sys.dont_write_bytecode = True
import desenhos

sys.path.append(str(Path(__file__).resolve().parent.parent / "scripts"))
from i18n import IDIOMAS, PADRAO

FORA = Path(__file__).resolve().parent.parent / "rabiscos"
FORA.mkdir(exist_ok=True)
for tema in ("claro", "escuro"):
    grava = lambda nome, f: (FORA / f"{nome}-{tema}.svg").write_text(f.svg(tema, 84), encoding="utf-8")
    for nome, d in desenhos.TODOS.items():
        grava(nome, d())
    for n in range(1, 21):
        grava(f"d20-{n}", desenhos.d20(n))
    for nome in ("nova", "crescente", "cheia", "minguante"):
        grava(f"lua-{nome}", desenhos.lua(nome, tema))
    for k, (codigo, i) in enumerate(IDIOMAS.items()):  # as placas saem no tamanho em que foram desenhadas
        for sufixo, ativa in (("", False), ("-ativo", True)):
            f = desenhos.placa(i.nome, ativa, codigo == PADRAO, 131 + k)
            (FORA / f"idioma-{i.curto}{sufixo}-{tema}.svg").write_text(f.svg(tema, dur=1.2), encoding="utf-8")
