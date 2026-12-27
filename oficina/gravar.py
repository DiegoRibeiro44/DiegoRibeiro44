"""Grava os desenhos fixos em ../rabiscos, nos dois temas. Os que mudam saem de vivos.py."""
import sys
from pathlib import Path

sys.dont_write_bytecode = True
import desenhos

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
