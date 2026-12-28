"""Os desenhos que mudam com os projetos: o gráfico de linguagens e a estante."""
import math
import zlib

import desenhos as D
from caneta import Folha, curva, elipse

# a mesma textura vale na barra e na lombada
TEXTURA = {"Python": (58, 5), "R": (0, 4.4), "PHP": (-45, 5), "TypeScript": (90, 4.4), "JavaScript": (90, 7), "C#": (20, 4)}


def _textura(f, pts, ling, ang=0, folga=1.5):
    a, passo = TEXTURA.get(ling, (135, 6))
    f.hachura(pts, a + ang, passo, 1.7, folga=folga)


def linguagens(conta, legenda=("projetos", "exercícios")):
    """Barras horizontais: (linguagem, projetos, exercícios). Projeto tem a textura da linguagem; exercício fica só no contorno."""
    n = len(conta)
    f = Folha(350, 30 * n + 38, 301)
    maior = max(p + e for _, p, e in conta)
    f.traco([(92, 3), (92, 30 * n + 5)], 2.2, 1)
    for i, (l, p, e) in enumerate(conta):
        y, x = 8 + 30 * i, 92
        for v, cheia in ((p, True), (e, False)):
            if not v:
                continue
            w = max(5, 205 * v / maior)
            r = [(x, y), (x + w, y), (x + w, y + 17), (x, y + 17)]
            f.traco(r, 2.2, 0 if cheia else 1, amp=.5)
            if cheia:
                _textura(f, r, l)
            x += w + 3
        f.texto(84, y + 14, l, 16, ancora="end")
        f.texto(x + 6, y + 14, str(p + e), 16)
    y = 30 * n + 18
    for x, nome, cheia in ((92, legenda[0], True), (176, legenda[1], False)):
        r = [(x, y), (x + 15, y), (x + 15, y + 12), (x, y + 12), (x, y)]
        f.traco(r, 1.8, 0 if cheia else 1, amp=.3)
        if cheia:
            _textura(f, r, "", folga=1)
        escreve = f.texto if max(nome) < "\u2e80" else f.contorno  # a Patrick Hand não tem ideogramas
        escreve(x + 21, y + 11, nome, 14, tom=1)
    return f


def _titulo(t, cabe):
    for corte in (" — ", " - ", ": "):
        t = t.split(corte)[0]
    p = t.split()
    while len(" ".join(p)) > cabe and len(p) > 1:
        p.pop()
    while len(p) > 1 and len(p[-1]) <= 3 and p[-1].islower():
        p.pop()
    return " ".join(p)


def _livro(f, x, y, w, h, titulo, ling, ang=0):
    """Lombada em pé sobre (x, y); ang inclina para a esquerda, apoiada no canto."""
    c, s = math.cos(math.radians(ang)), math.sin(math.radians(ang))
    T = lambda u, v: (x + u * c - v * s, y - u * s - v * c)
    f.traco([T(0, 0), T(0, h), T(w, h), T(w, 0), T(0, 0)], 2.4, amp=.5)
    for v in (8, 20, h - 8, h - 20):
        f.traco([T(1, v), T(w - 1, v)], 1.5, amp=.3)
    for a in (8, h - 20):
        _textura(f, [T(0, a), T(w, a), T(w, a + 12), T(0, a + 12)], ling, -ang, 1.2)
    util = h - 46
    tam = min(16, w * .5, util / (max(1, len(titulo)) * .43))
    f.texto(*T(w / 2 + tam * .32, h / 2), titulo, tam, -90 - ang, ancora="middle")


def _vaso(f, x, y):
    """Vaso com uma jiboia que escorre pela borda da prateleira."""
    f.solido([(x - 19, y - 32), (x + 19, y - 32), (x + 14, y), (x - 14, y)], 2.4, amp=.5)
    f.solido([(x - 22, y - 39), (x + 22, y - 39), (x + 21, y - 31), (x - 21, y - 31)], 2.4, amp=.5)
    f.hachura([(x + 4, y - 30), (x + 18, y - 30), (x + 13, y - 1), (x + 4, y - 1)], 70, 4, 1.5)

    def folha(px, py, a, e=1):
        c, s = math.cos(math.radians(a)), math.sin(math.radians(a))
        T = lambda u, v: (px + (u * c - v * s) * e, py + (u * s + v * c) * e)
        f.solido(curva([T(2, 0), T(-2, -7), T(6, -10), T(16, -6), T(24, 0), T(16, 6), T(6, 10), T(-2, 7)], True), 2, amp=.2)
        f.traco([T(2, 0), T(18, 0)], 1.3, 1, amp=.2)

    for g in ([(x - 6, y - 39), (x - 10, y - 58), (x - 20, y - 70)], [(x + 2, y - 39), (x + 4, y - 64), (x + 1, y - 82)],
              [(x + 9, y - 39), (x + 16, y - 52), (x + 26, y - 58)], [(x + 14, y - 39), (x + 32, y - 40), (x + 36, y - 16), (x + 34, y + 12), (x + 39, y + 30)]):
        f.traco(curva(g), 2, amp=.3)
    for q in ((x - 19, y - 69, 215), (x + 1, y - 80, 265), (x + 25, y - 58, -25), (x + 3, y - 62, 200, .8), (x + 35, y - 26, 20, .8), (x + 34, y - 4, 160, .75),
              (x + 35, y + 14, 30, .8), (x + 39, y + 28, 100, .8)):
        folha(*q)


def estante(livros, larg):
    """Um livro por projeto, do mais antigo ao mais novo. livros: (título, linguagem, bytes de código)."""
    esq, dirt, alt = 22, larg - 22, 180
    fila, x, linhas = [], esq, []
    for t, l, b in livros:
        z = zlib.crc32(t.encode())
        w = max(25, min(46, 22 + 5 * math.log2(1 + b / 3000)))
        h = 120 + z % 32
        if x + w > dirt:
            linhas.append((fila, x))
            fila, x = [], esq
        fila.append((w, h, _titulo(t, 19), l))
        x += w + 1.5
    linhas.append((fila, x))
    f = Folha(larg, alt * len(linhas) + 34, 307)
    for i, (fila, fim) in enumerate(linhas):
        y, x = alt * (i + 1) - 14, esq
        ultima = i == len(linhas) - 1
        for k, (w, h, t, l) in enumerate(fila):
            if ultima and k == len(fila) - 1 and k and dirt - fim > 40:  # o mais novo fica encostado nos outros
                ang = 9
                x += h * math.sin(math.radians(ang)) * min(1, fila[k - 1][1] / (h * math.cos(math.radians(ang)))) + 1
                _livro(f, x, y, w, h, t, l, ang)
                x += w * math.cos(math.radians(ang))
            else:
                _livro(f, x, y, w, h, t, l)
            x += w + 1.5
        f.traco([(8, y + 1), (larg - 8, y + 1), (larg - 8, y + 10), (8, y + 10), (8, y + 1)], 2.6, amp=.7)
        for a, b in ((.08, .3), (.42, .55), (.7, .93)):
            f.traco([(larg * a, y + 5.5), (larg * b, y + 5)], 1.4, 1, amp=.5)
        for m in (larg * .14, larg * .86):
            f.traco([(m, y + 11), (m, y + 27), (m + 15, y + 11)], 2, amp=.4)
        if not ultima:
            continue
        sobra = dirt - x
        if sobra > 80:
            _vaso(f, dirt - 48, y)
            sobra -= 100
        if sobra > 80:
            f.cola(D.galinha_em_pe(), x + 46 + max(0, sobra - 190) * .3, y - 36, .46)
            sobra -= 90
        if sobra > 85:
            f.cola(D.chapeu(), dirt - 142, y - 21, .5, 6)
    return f
