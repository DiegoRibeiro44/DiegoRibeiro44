"""Uma caneta sobre papel: traço trêmulo, hachura e oclusão. Gera SVG de linha."""
import html
import json
import math
import random
from functools import lru_cache
from pathlib import Path

from shapely import affinity
from shapely.geometry import LineString, MultiLineString, Polygon

FONTE = Path(__file__).parent / "fonte" / "patrick-hand.b64"
LETREIRO = FONTE.with_name("letreiro.json")  # letras já em contorno, feitas por recorta.py
TINTA = {"claro": ("#2f343b", "#8a9099"), "escuro": ("#d0d7de", "#7d8590")}


def curva(pts, fecha=False, n=9):
    """Catmull-Rom pelos pontos dados."""
    p = list(pts)
    p = [p[-1]] + p + p[:2] if fecha else [p[0]] + p + [p[-1]]
    out = []
    for i in range(len(p) - 3):
        a, b, c, d = p[i:i + 4]
        for j in range(n):
            t = j / n
            out.append(tuple(.5 * (2 * b[k] + (c[k] - a[k]) * t + (2 * a[k] - 5 * b[k] + 4 * c[k] - d[k]) * t * t
                                   + (3 * b[k] - a[k] - 3 * c[k] + d[k]) * t ** 3) for k in (0, 1)))
    out.append(p[-2])
    return out


def elipse(cx, cy, rx, ry=None, a0=0, a1=360, rot=0):
    ry = rx if ry is None else ry
    n = max(8, int(abs(a1 - a0) / 9))
    c, s = math.cos(math.radians(rot)), math.sin(math.radians(rot))
    out = []
    for i in range(n + 1):
        a = math.radians(a0 + (a1 - a0) * i / n)
        x, y = rx * math.cos(a), ry * math.sin(a)
        out.append((cx + x * c - y * s, cy + x * s + y * c))
    return out


def espelha(pts, eixo):
    return [(2 * eixo - x, y) for x, y in pts]


@lru_cache
def letreiro():
    """{letra: [avanço, contorno]}, em milésimos do tamanho."""
    return json.loads(LETREIRO.read_text(encoding="utf-8"))


def largura(s, tam):
    return sum(letreiro()[c][0] for c in s) * tam / 1000


class Folha:
    def __init__(self, w=200, h=200, semente=1):
        self.w, self.h, self.r, self.it, self.css, self.tx, self.ct = w, h, random.Random(semente), [], "", [], []

    def treme(self, pts, amp):
        g = LineString(pts)
        n = max(2, int(g.length / 5)) if g.length > 75 or len(pts) < 5 else 18
        f = [(self.r.uniform(.03, .09), self.r.uniform(0, 6.3), self.r.uniform(0, 6.3)) for _ in range(3)]
        out = []
        for i in range(n + 1):
            d = g.length * i / n
            q = g.interpolate(d)
            out.append((q.x + amp * sum(math.sin(d * w + a) for w, a, _ in f) / 1.7,
                        q.y + amp * sum(math.sin(d * w * 1.1 + b) for w, _, b in f) / 1.7))
        return out

    def traco(self, pts, w=3.6, tom=0, amp=.9, cl=""):
        self.it.append([LineString(self.treme(pts, amp)), w, tom, cl])

    def tapa(self, pts):
        p = Polygon(pts).buffer(0)
        for i in self.it:
            i[0] = i[0].difference(p)
        self.it = [i for i in self.it if not i[0].is_empty]

    def solido(self, pts, w=3.6, tom=0, amp=.9, cl=""):
        """Forma fechada que esconde o que está atrás. Devolve o contorno."""
        t = self.treme(list(pts) + [pts[0]], amp)
        t[-1] = t[0]
        self.tapa(t)
        self.it.append([LineString(t), w, tom, cl])
        return t

    def hachura(self, pts, ang=60, passo=7, w=1.9, tom=0, folga=2, cl="", fora=None):
        p = Polygon(pts).buffer(0).buffer(-folga)
        if fora:
            p = p.difference(Polygon(fora).buffer(folga))
        if p.is_empty:
            return
        cx, cy = p.centroid.x, p.centroid.y
        R = 2 * max(p.bounds[2] - p.bounds[0], p.bounds[3] - p.bounds[1])
        c, s = math.cos(math.radians(ang)), math.sin(math.radians(ang))
        d, L = -R, []
        while d < R:
            j = self.r.uniform(-1.6, 1.6)
            a = (cx - s * d - c * R + j, cy + c * d - s * R)
            b = (cx - s * d + c * R - j, cy + c * d + s * R)
            g = LineString([a, ((a[0] + b[0]) / 2 + j * .6, (a[1] + b[1]) / 2 + j * .6), b]).intersection(p)
            for k in getattr(g, "geoms", [g]):
                if k.geom_type == "LineString" and k.length > 3:
                    x, y = self.r.uniform(0, .07), self.r.uniform(.9, 1)
                    q = [k.interpolate(t, True) for t in (x, (x + y) / 2, y)]
                    L.append([(o.x, o.y) for o in q])
            d += passo * self.r.uniform(.8, 1.2)
        if L:
            self.it.append([MultiLineString(L), w, tom, cl])

    def ponto(self, x, y, r=2.6):
        self.it.append([LineString([(x, y), (x + .1, y)]), r * 2, 0, ""])

    def texto(self, x, y, s, tam=15, rot=0, tom=0, ancora="start"):
        self.tx.append((x, y, s, tam, rot, tom, ancora))

    def contorno(self, x, y, s, tam=15, tom=0):
        """Texto como desenho, sem fonte dentro do SVG. É o único jeito para o que a Patrick Hand não tem, como o chinês."""
        for c in s:
            avanco, d = letreiro()[c]
            if d:
                self.ct.append((x, y, tam, tom, d))
            x += avanco * tam / 1000

    def cola(self, o, x, y, esc=1, rot=0, trava=True):
        """Põe outra folha aqui, com o centro em (x, y). O traço mantém a grossura se trava."""
        for g, w, t, cl in o.it:
            g = affinity.translate(g, -o.w / 2, -o.h / 2)
            g = affinity.scale(g, esc, esc, origin=(0, 0))
            g = affinity.translate(affinity.rotate(g, rot, origin=(0, 0)), x, y)
            self.it.append([g, w * (max(esc, .62) if trava else esc), t, cl])
        self.css += o.css

    def svg(self, tema, largura=None, dur=2.4):
        cor = TINTA[tema]
        total = sum(i[0].length for i in self.it) or 1
        ate, corpo = 0, []
        for g, w, tom, cl in self.it:
            d = ""
            for l in getattr(g, "geoms", [g]):
                c = [(round(x * 10), round(y * 10)) for x, y in l.coords]
                d += f"M{c[0][0]} {c[0][1]}l" + " ".join(f"{b[0] - a[0]} {b[1] - a[1]}" for a, b in zip(c, c[1:]))
            t = max(.12, dur * g.length / total)
            corpo.append(f'<path{f" class={chr(34)}{cl}{chr(34)}" if cl else ""} stroke="{cor[tom]}" '
                         f'stroke-width="{w * 10:.0f}" pathLength="1" style="--a:{ate:.2f}s;--t:{t:.2f}s" d="{d.replace(" -", "-")}"/>')
            ate += dur * g.length / total * .92
        letra = ""
        if self.tx:
            letra = (f"@font-face{{font-family:m;src:url(data:font/woff2;base64,{FONTE.read_text()})}}text{{font-family:m,cursive;stroke:none}}")
            for x, y, s, tam, rot, tom, ancora in self.tx:
                g = f' transform="rotate({rot:g} {x * 10:.0f} {y * 10:.0f})"' if rot else ""
                corpo.append(f'<text x="{x * 10:.0f}" y="{y * 10:.0f}" font-size="{tam * 10:.0f}" fill="{cor[tom]}" text-anchor="{ancora}"{g}>'
                             f"{html.escape(s)}</text>")
        for x, y, tam, tom, d in self.ct:
            corpo.append(f'<path transform="translate({x * 10:.0f} {y * 10:.0f}) scale({tam / 100:g})" fill="{cor[tom]}" d="{d}"/>')
        lw = largura or self.w
        return (f'<svg xmlns="http://www.w3.org/2000/svg" width="{lw:g}" height="{lw * self.h / self.w:.0f}" '
                f'viewBox="0 0 {self.w * 10:g} {self.h * 10:g}" fill="none" stroke-linecap="round" stroke-linejoin="round">'
                f"<style>{letra}@media (prefers-reduced-motion:no-preference){{path{{stroke-dasharray:1.02;"
                "animation:r var(--t) linear var(--a) backwards}}"
                f"@keyframes r{{from{{stroke-dashoffset:1.02}}}}{self.css}}}</style><g>" + "".join(corpo) + "</g></svg>")
