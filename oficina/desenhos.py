"""Os rabiscos, um por função, em folhas de 200 x 200."""
import math

from shapely.geometry import Point, Polygon
from shapely.ops import unary_union

from caneta import Folha, curva, elipse, espelha, largura

VAPOR = (".vapor{stroke-dasharray:none;animation:v 4s ease-in-out infinite}"
         "@keyframes v{0%,to{transform:translate(0,30px);opacity:.25}50%{transform:translate(12px,-40px);opacity:1}}")
CHAMA = (".chama{stroke-dasharray:none;transform-origin:1000px 560px;animation:c 1.7s ease-in-out infinite}"
         "@keyframes c{0%,to{transform:scale(1,1)}40%{transform:scale(.9,1.12)}70%{transform:scale(1.06,.94)}}")


def chapeu():
    f = Folha(semente=3)
    aba = f.solido(elipse(100, 126, 84, 25, rot=-7))
    for k in (.9, .78):
        f.traco(elipse(100, 126, 84 * k, 25 * k, 10, 175, rot=-7), 1.7, 1)
    copa = curva([(52, 126), (55, 92), (70, 64), (98, 54), (124, 60), (140, 82), (146, 114)]) + \
        elipse(99, 119, 47, 14, 0, 180, rot=-7)[1:-1]
    c = f.solido(copa)
    faixa = [(53, 110)] + elipse(99, 103, 46, 13, 180, 0, rot=-7)[::1][0:0] + \
        curva([(53, 108), (76, 118), (104, 117), (145, 97)]) + curva([(146, 114), (120, 131), (84, 135), (52, 126)])
    f.traco(curva([(53, 108), (76, 118), (104, 117), (145, 97)]), 3)
    f.hachura(faixa[1:], 80, 3.6, 2)
    for a, b in (((62, 92), (138, 84)), ((68, 78), (132, 71))):
        f.traco(curva([a, ((a[0] + b[0]) / 2, a[1] + 6), b]), 1.6, 1)
    for a in (20, 48, 95, 140, 168):
        x, y = elipse(100, 126, 84, 25, a, a + 1, rot=-7)[0]
        f.traco([(x, y), (x + 6 * math.cos(math.radians(a)), y + 6)], 1.8)
    return f


ALGARISMO = {
    "1": [(.08, .22), (.32, 0), (.32, 1)],
    "2": curva([(0, .26), (.16, 0), (.5, .06), (.5, .42), (.02, 1)]) + [(.6, .98)],
    "3": curva([(.02, .1), (.34, 0), (.5, .22), (.18, .46), (.56, .7), (.34, 1), (0, .9)]),
    "4": [(.44, 1), (.42, 0), (0, .68), (.62, .66)],
    "5": [(.52, 0), (.08, .02), (.05, .42)] + curva([(.05, .42), (.36, .38), (.56, .68), (.34, 1), (0, .92)]),
    "6": curva([(.48, .02), (.14, .34), (.02, .74), (.26, 1), (.54, .78), (.32, .52), (.05, .7)]),
    "7": [(0, .02), (.56, 0), (.2, 1)],
    "8": curva([(.28, .46), (.06, .22), (.28, 0), (.5, .22), (.28, .46), (.02, .74), (.28, 1), (.54, .74), (.28, .46)]),
    "0": elipse(.28, .5, .28, .5, -80, 285),
}
ALGARISMO["9"] = [(.56 - x, 1 - y) for x, y in ALGARISMO["6"]]


def numero(f, n, cx, cy, h, w=3.4):
    s = str(n)
    larg = [.36 if c == "1" else .58 for c in s]
    x = cx - h * (sum(larg) + .18 * (len(s) - 1)) / 2
    for c, l in zip(s, larg):
        f.traco([(x + a * h, cy - h / 2 + b * h) for a, b in ALGARISMO[c]], w, amp=.25)
        x += (l + .18) * h


def d20(n=20):
    f = Folha(semente=5)
    H = [(100 + 84 * math.sin(math.radians(60 * k + 4)), 100 - 84 * math.cos(math.radians(60 * k + 4))) for k in range(6)]
    T = [(100 + 50 * math.sin(math.radians(120 * k + 4)), 100 - 50 * math.cos(math.radians(120 * k + 4))) for k in range(3)]
    f.traco(H + [H[0]], amp=.6)
    f.traco(T + [T[0]], amp=.5)
    for i in range(3):
        for k in (-1, 0, 1):
            f.traco([T[i], H[(2 * i + k) % 6]], 2.8, amp=.5)
    f.hachura([T[1], H[1], H[2]], 20, 6)
    f.hachura([T[1], H[2], H[3]], 70, 6)
    f.hachura([T[1], T[2], H[3]], 100, 7)
    f.hachura([T[2], H[3], H[4]], 60, 9, 1.7, 1)
    numero(f, n, 99, 102, 29)
    if n in (6, 9):  # como no dado de verdade
        f.traco([(91, 121), (107, 121)], 2.6, amp=.2)
    f.css = "g{transform-origin:1000px 1000px;animation:d 1.1s cubic-bezier(.2,.8,.3,1)}@keyframes d{from{transform:rotate(-400deg) scale(.7)}}"
    return f


def pixels():
    """Um algarismo de 8 x 8, como na base de dígitos."""
    f = Folha(semente=6)
    m = ["........", "..####..", ".....##.", "...###..", ".....##.", ".....##.", "..####..", "........"]
    for k in range(9):
        f.traco([(28 + 18 * k, 26), (28 + 18 * k, 174)], 1.7, 1, amp=.7)
        f.traco([(26, 28 + 18 * k), (174, 28 + 18 * k)], 1.7, 1, amp=.7)
    f.traco([(28, 28), (172, 28), (172, 172), (28, 172), (28, 28)], 3.4)
    for j, l in enumerate(m):
        for i, c in enumerate(l):
            if c == "#":
                x, y = 28 + 18 * i, 28 + 18 * j
                f.hachura([(x, y), (x + 18, y), (x + 18, y + 18), (x, y + 18)], 55, 3.6, 2.6, folga=.8)
    return f


def labirinto():
    f = Folha(semente=8)
    e, ox, oy = 6.6, 93, 112
    P = lambda x, y: (ox + x * e, oy + y * e)
    A = lambda cx, cy, r, a, b: elipse(*P(cx, cy), r * e, None, a, b)
    f.traco([P(0, 4), P(0, -4)] + A(1, -4, 1, 180, 360)[1:] + [P(2, -2), P(4, -2)] + A(4, -4, 2, 90, 0)[1:]
            + A(1, -4, 5, 360, 180)[1:], 3, amp=.6)
    f.traco([P(-4, -2), P(-2, -2)] + [P(-2, -4)] + A(1, -4, 3, 180, 360)[1:], 3, amp=.6)
    f.traco([P(-4, -2)] + A(-4, -4, 2, 90, 180)[1:] + A(1, -4, 7, 180, 360)[1:] + A(4, -4, 4, 0, 90)[1:] + [P(-4, 0)]
            + A(-4, -4, 4, 90, 180)[1:] + A(1, -4, 9, 180, 360)[1:] + A(4, -4, 6, 0, 90)[1:] + [P(2, 2), P(2, 4)], 3, amp=.6)
    f.traco([P(-2, 4), P(-2, 2), P(-4, 2)] + A(-4, -4, 6, 90, 180)[1:] + A(1, -4, 11, 180, 360)[1:]
            + A(4, -4, 8, 0, 90)[1:], 3, amp=.6)
    # o novelo na entrada
    fio = curva([P(-1, 5.2), P(-1.4, 7), P(-3, 7.6), P(-5, 7)])
    f.traco(fio, 2, 1)
    nx, ny = P(-6.6, 6.6)
    f.solido(elipse(nx, ny, 12), 2.8)
    for a in (-35, 20, 75):
        f.traco(elipse(nx, ny, 11, 4.5, 15, 165, rot=a), 1.7)
    return f


def espada():
    f = Folha(semente=11)
    f.traco(curva([(36, 176), (70, 168), (100, 165), (134, 169), (168, 177)]), 3)
    lam = [(91, 66), (90, 164), (100, 171), (110, 164), (109, 66)]
    f.solido(lam, 3.4)
    f.traco([(100, 72), (100, 158)], 1.8, 1)
    f.hachura([(101, 68), (109, 68), (109, 160), (101, 160)], 35, 6, 1.6)
    f.solido(curva([(60, 56), (72, 60), (128, 60), (140, 56), (143, 63), (130, 68), (70, 68), (57, 63)], True), 3.2)
    f.solido([(94, 28), (106, 28), (105, 59), (95, 59)], 3)
    for y in (34, 41, 48, 55):
        f.traco([(94, y + 3), (106, y - 2)], 1.8)
    f.solido(elipse(100, 20, 9), 3)
    # trepadeira: passa na frente da lâmina, some atrás e volta
    for v in ([(70, 170), (74, 158), (92, 150), (112, 142), (124, 132)], [(76, 118), (88, 112), (108, 104), (122, 94)]):
        v = curva(v)
        f.tapa([(x, y - 3) for x, y in v] + [(x, y + 3) for x, y in v[::-1]])
        f.traco(v, 3, amp=.4)
    f.traco(curva([(124, 132), (122, 127), (112, 124)]), 3, amp=.3)
    f.traco(curva([(90, 122), (78, 121), (76, 118)]), 3, amp=.3)
    f.traco(curva([(122, 94), (125, 86), (120, 80), (115, 84), (119, 88)]), 2.6, amp=.3)
    def folha(x, y, a, s=1):
        c, n = math.cos(math.radians(a)), math.sin(math.radians(a))
        T = lambda u, v: (x + (u * c - v * n) * s, y + (u * n + v * c) * s)
        f.solido(curva([T(0, 0), T(7, -7), T(17, -6), T(25, 0), T(16, 6), T(6, 6)], True), 2.6)
        f.traco([T(0, 0), T(20, 0)], 1.5, 1)
    folha(122, 134, 12)
    folha(80, 116, 205)
    folha(121, 96, 20, .85)
    folha(74, 160, 200, .9)
    for x, h in ((44, 12), (52, 18), (152, 16), (160, 10), (140, 12)):
        f.traco(curva([(x, 174), (x + 1, 174 - h * .6), (x + 4, 174 - h)]), 2)
    return f


def violao():
    f = Folha(semente=13)
    d = [(106, 84), (124, 88), (130, 104), (121, 121), (130, 136), (140, 154), (131, 180), (100, 190)]
    corpo = curva(d + espelha(d[:-1], 100)[::-1], True)
    f.solido(corpo)
    f.traco(curva([(x + (100 - x) * .13, y + (138 - y) * .1) for x, y in d]), 1.5, 1)
    f.solido(elipse(100, 118, 13), 3)
    f.hachura(elipse(100, 118, 13), 40, 3.4, 1.8, folga=0)
    f.solido([(94, 24), (106, 24), (107, 108), (93, 108)], 3)
    f.solido(curva([(92, 26), (89, 6), (95, 2), (105, 2), (111, 6), (108, 26)]) + [(92, 26)], 3)
    for y in range(34, 104, 10):
        f.traco([(94, y), (106, y)], 1.6, amp=.3)
    for x in (97, 100, 103):
        f.traco([(x, 20), (x, 162)], 1.1, amp=.2)
    f.solido([(84, 158), (116, 158), (116, 165), (84, 165)], 2.8)
    for y in (9, 17):
        f.traco([(89, y), (83, y)], 3)
        f.traco([(111, y), (117, y)], 3)
    f.hachura(curva([(118, 128), (130, 136), (140, 154), (131, 180), (104, 189), (122, 172), (126, 152)], True), 70, 6, 1.7)
    return f


def orbe():
    f = Folha(semente=17)
    base = f.solido(curva([(56, 150), (70, 140), (130, 140), (144, 150), (152, 172), (48, 172)], True))
    f.hachura(base, 10, 6, 1.7)
    o = f.solido(elipse(100, 88, 62))
    luz = curva([(118, 60), (134, 78), (130, 104), (108, 116), (84, 108), (76, 88), (86, 72), (104, 72), (112, 86), (102, 96), (94, 88)])
    f.traco(luz, 2.6)
    for a0, a1, r in ((100, 215, 56), (108, 205, 50), (118, 192, 44), (30, 78, 55), (38, 70, 49)):
        f.traco(elipse(100, 88, r, None, a0, a1), 1.8)
    f.hachura(elipse(100, 88, 60), 48, 6, 1.5, 1, 3, fora=elipse(112, 82, 42))
    f.traco(elipse(100, 88, 53, None, 290, 325), 2.2)
    for x, y, s in ((24, 52, 7), (176, 40, 9), (170, 120, 5)):
        f.traco([(x - s, y), (x + s, y)], 2)
        f.traco([(x, y - s), (x, y + s)], 2)
    return f


def folha():
    f = Folha(semente=19)
    d = [(100, 56), (116, 34), (144, 36), (166, 60), (172, 80), (134, 84), (128, 92), (176, 98), (176, 118), (130, 114),
         (126, 122), (166, 134), (156, 152), (122, 140), (118, 148), (142, 164), (126, 178), (100, 192)]
    e = [(100, 56), (82, 36), (54, 42), (36, 66), (32, 88), (68, 88), (72, 97), (28, 106), (32, 126), (72, 118), (76, 127),
         (42, 144), (56, 160), (80, 144), (84, 152), (70, 172), (84, 180), (100, 192)]
    p = f.solido(curva(d + e[1:-1][::-1], True))
    f.traco(curva([(76, 4), (92, 26), (100, 56), (101, 120), (100, 188)]), 3)
    for y, x, yy in ((62, 160, 60), (84, 164, 107), (106, 154, 142), (130, 130, 168)):
        f.traco(curva([(101, y), ((101 + x) / 2, (y + yy) / 2 - 3), (x, yy)]), 1.7, 1)
        f.traco(curva([(101, y + 3), (101 - (x - 101) / 2, (y + yy) / 2), (200 - x, yy + 8)]), 1.7, 1)
    for x, y in ((116, 74), (84, 78), (114, 102)):
        f.traco(elipse(x, y, 6, 3, rot=25 if x > 100 else -25), 1.8)
    f.hachura(curva([(102, 58), (116, 38), (144, 40), (160, 58), (140, 70), (110, 74)], True), 20, 6, 1.5, 1)
    return f


def esse():
    f = Folha(semente=23)
    P = lambda x, y: (100 + 34 * x + 3 * (y - 2.5), 16 + 33.5 * y)
    for l in ([(-1, 2), (-1, 1), (0, 0), (1, 1), (1, 2), (.5, 2.5)], [(0, 1), (0, 2), (1, 3), (1, 4), (0, 5), (-1, 4), (-1, 3), (-.5, 2.5)],
              [(-1, 2), (0, 3), (0, 4)]):
        f.traco([P(*q) for q in l], 4, amp=.8)
    f.traco([P(-.95, 2), P(-.95, 1)], 2, amp=1)
    f.traco([P(1.05, 3), P(1.05, 4)], 2, amp=1)
    return f


def navio():
    f = Folha(semente=29)
    f.traco([(100, 134), (99, 36)], 3.6)
    vela = f.solido(curva([(101, 48), (132, 54), (156, 80), (160, 112), (130, 118), (101, 116), (112, 82)], True))
    for y in (72, 94):
        f.traco(curva([(110, y - 3), (132, y - 5), (152, y + 4)]), 1.7, 1)
    f.solido(curva([(96, 56), (78, 76), (60, 112), (80, 116), (96, 114)], True), 3.2)
    c = f.solido(curva([(38, 128), (70, 134), (130, 134), (172, 122)]) + curva([(164, 146), (148, 160), (100, 164), (56, 160), (44, 146)]))
    f.traco(curva([(46, 143), (90, 148), (164, 139)]), 2)
    f.hachura([(44, 148), (100, 150), (164, 142), (150, 160), (56, 160)], 12, 5, 1.7)
    # o chapéu no topo do mastro
    f.solido(elipse(99, 38, 27, 7, rot=-6), 3)
    f.solido(elipse(98, 34, 15, 17, 180, 360, rot=-6) + [(112, 36), (84, 39)], 3)
    f.hachura([(84, 30), (112, 27), (113, 35), (84, 38)], 80, 3, 1.8, folga=0)
    for y, x0, x1 in ((166, 14, 78), (172, 88, 190), (182, 44, 140)):
        f.traco(curva([(x0 + (x1 - x0) * i / 8, y + (4 if i % 2 else -2)) for i in range(9)]), 2.2, 1 if y == 182 else 0)
    return f


def caneca():
    f = Folha(semente=31)
    f.traco(curva([(134, 96), (164, 92), (170, 118), (156, 140), (131, 142)]), 3.6)
    f.traco(curva([(133, 106), (153, 104), (157, 118), (148, 130), (132, 131)]), 2.6)
    corpo = f.solido([(44, 84), (50, 156)] + curva([(52, 162), (66, 171), (90, 173), (114, 171), (128, 162)]) + [(130, 156), (136, 84)])
    f.solido(elipse(90, 84, 46, 12))
    f.hachura(elipse(90, 87, 38, 8), 8, 2.8, 1.8, folga=0)
    f.hachura([(110, 98), (134, 94), (128, 160), (108, 168)], 70, 6, 1.8)
    f.traco(curva([(24, 178), (90, 184), (168, 177)]), 2, 1)
    for x in (70, 92, 114):
        f.traco(curva([(x, 66), (x - 7, 54), (x + 5, 42), (x - 3, 28), (x + 3, 16)]), 2.4, 1, cl="vapor")
    f.css = VAPOR
    return f


def galinha(f=None):
    f = f or Folha(semente=37)
    corpo = curva([(46, 66), (54, 52), (68, 50), (76, 64), (80, 86), (104, 96), (128, 86), (146, 58), (164, 54), (168, 78),
                   (158, 112), (138, 138), (104, 148), (72, 138), (56, 112), (52, 84)], True)
    c = f.solido(corpo)
    f.traco(curva([(50, 52), (49, 42), (56, 46), (59, 37), (64, 45), (71, 38), (71, 51)]), 3)
    f.traco([(47, 63), (34, 69), (47, 73)], 3)
    f.traco(curva([(48, 75), (43, 84), (51, 88), (54, 78)]), 2.6)
    f.ponto(59, 63, 2.4)
    f.traco(curva([(86, 106), (112, 104), (136, 112), (118, 126), (94, 124), (86, 108)]), 2.8)
    for x in (100, 112, 124):
        f.traco(curva([(x - 6, 109), (x, 115), (x - 4, 122)]), 1.7)
    for a, b in (((150, 70), (142, 96)), ((158, 72), (150, 102)), ((142, 80), (132, 98))):
        f.traco([a, b], 1.8)
    f.hachura(curva([(72, 132), (104, 142), (136, 132), (156, 108), (146, 110), (128, 128), (96, 132)], True), 30, 5, 1.6)
    for x, y in ((66, 92), (72, 102), (64, 106)):
        f.traco(curva([(x - 4, y), (x, y + 4), (x + 4, y)]), 1.6)
    return f


def galinha_em_pe():
    f = Folha(semente=38)
    for x in (94, 116):
        f.traco([(x, 142), (x - 1, 176)], 3)
        for d in (-12, 0, 10):
            f.traco([(x - 1, 172), (x - 1 + d, 181)], 2.6)
    return galinha(f)


def caixa():
    f = Folha(semente=41)
    f.cola(galinha(), 98, 72, .82, trava=False)
    for i in f.it:
        i[1] *= 1.15
    f.solido([(30, 100), (12, 122), (36, 128), (48, 106)], 3)
    f.solido([(158, 104), (180, 100), (196, 118), (166, 126)], 3)
    c = f.solido([(34, 106), (164, 106), (160, 182), (40, 182)])
    f.hachura([(90, 107), (110, 107), (109, 140), (92, 140)], 0, 4, 1.7, folga=0)
    f.traco([(90, 107), (92, 141), (109, 140), (110, 107)], 2.2)
    f.traco(curva([(128, 168), (146, 168)]), 2)
    f.traco([(132, 164), (132, 152), (128, 156)], 2)
    f.traco([(132, 152), (136, 156)], 2)
    f.traco([(143, 164), (143, 152), (139, 156)], 2)
    f.traco([(143, 152), (147, 156)], 2)
    f.hachura([(36, 150), (70, 182), (40, 182)], 45, 6, 1.7, 1)
    return f


def meeple():
    f = Folha(semente=43)
    d = [(100, 22), (120, 30), (124, 48), (116, 62), (140, 68), (170, 88), (168, 106), (138, 106), (132, 116), (146, 150), (154, 176),
         (120, 178), (110, 160), (100, 150)]
    p = f.solido(curva(d + espelha(d[1:-1], 100)[::-1], True, 6), 6.5, amp=.7)
    f.hachura(curva([(118, 40), (116, 62), (140, 70), (168, 92), (138, 104), (130, 116), (152, 174), (122, 176), (116, 130)], True), 60, 13, 3.6)
    return f


def podio():
    f = Folha(semente=44)
    for x, y, e in ((46, 82, .36), (100, 50, .4), (154, 98, .34)):
        f.cola(meeple(), x, y, e, trava=False)
    for i in f.it:
        i[1] *= 1.25
    f.solido([(22, 116), (72, 116), (72, 178), (22, 178)])
    f.solido([(128, 130), (180, 130), (180, 178), (128, 178)])
    b = f.solido([(72, 88), (128, 88), (128, 178), (72, 178)])
    f.traco([(95, 116), (101, 110), (101, 136)], 3.4, amp=.3)
    f.traco(curva([(40, 136), (46, 131), (52, 137), (48, 146), (40, 154)]) + [(54, 154)], 3, amp=.3)
    f.traco(curva([(147, 145), (155, 142), (158, 149), (152, 153), (159, 157), (155, 165), (147, 162)]), 3, amp=.3)
    f.hachura([(112, 90), (127, 90), (127, 177), (112, 177)], 60, 6, 1.8)
    f.traco([(8, 179), (194, 180)], 2.4, 1)
    return f


def montanhas():
    f = Folha(semente=47)
    f.traco(elipse(152, 46, 15), 2.6)
    s = [(8, 160), (30, 124), (42, 134), (60, 96), (68, 104), (92, 46), (104, 66), (110, 60), (130, 104), (140, 96), (158, 130), (168, 122), (192, 160)]
    f.tapa(s)
    f.traco(s, 3.6, amp=.7)
    f.hachura([(92, 48), (104, 68), (110, 62), (130, 106), (122, 140), (108, 110), (104, 90)], 118, 6, 1.9)
    f.hachura([(140, 98), (158, 132), (168, 124), (190, 158), (160, 154), (146, 124)], 118, 6, 1.9)
    f.hachura([(30, 126), (42, 136), (52, 156), (38, 152)], 118, 5, 1.7)
    f.traco(curva([(91, 48), (84, 74), (74, 92)]), 1.7, 1)
    f.traco([(92, 46), (92, 20)], 2.8)
    f.traco(curva([(92, 21), (102, 18), (110, 24), (120, 21)]) + [(118, 33)] + curva([(118, 33), (108, 36), (100, 31), (92, 34)]), 2.6)
    trilha = curva([(20, 188), (60, 176), (96, 180), (120, 168), (92, 154), (76, 140), (90, 122), (88, 100)], n=6)
    for a, b in list(zip(trilha, trilha[1:]))[::3]:
        f.traco([a, b], 2.4)
    return f


def bondinho():
    f = Folha(semente=53)
    f.traco(elipse(40, 40, 14), 2.6)
    p = f.solido(curva([(96, 162), (108, 126), (118, 84), (134, 56), (150, 50), (166, 64), (176, 104), (186, 162)]) + [(96, 162)])
    f.hachura(curva([(150, 54), (164, 66), (174, 104), (182, 158), (158, 158), (160, 110)], True), 76, 6, 1.9)
    f.traco(curva([(128, 84), (124, 112), (116, 140)]), 1.7, 1)
    u = f.solido(curva([(10, 162), (28, 134), (50, 122), (72, 126), (96, 146), (112, 162)]) + [(10, 162)])
    f.hachura(curva([(70, 128), (94, 148), (106, 160), (80, 160)], True), 60, 6, 1.8)
    f.traco(curva([(56, 121), (96, 92), (136, 55)]), 2)
    f.traco([(92, 95), (92, 104)], 2.4)
    f.solido([(80, 104), (104, 103), (105, 118), (81, 119)], 3)
    f.traco([(82, 110), (103, 109)], 1.6)
    for y, a, b in ((170, 6, 194), (180, 34, 150)):
        f.traco(curva([(a + (b - a) * i / 12, y + (3 if i % 2 else -2)) for i in range(13)]), 2.3, 0 if y == 170 else 1)
    return f


def lagartixa():
    f = Folha(semente=59)
    f.traco([(18, 14), (17, 184), (190, 185)], 2.2, 1)
    eixo = curva([(66, 26), (70, 44), (74, 60), (82, 80), (88, 102), (90, 120), (94, 138), (108, 158), (130, 162), (150, 146), (156, 122), (170, 102)], n=8)
    L = len(eixo) - 1
    larg = [(0, 5), (.045, 11), (.1, 14), (.15, 12), (.2, 8.5), (.28, 13), (.37, 14), (.45, 11), (.52, 7.5), (.7, 5), (.88, 2.6), (1, .6)]
    def w(t):
        for (a, x), (b, y) in zip(larg, larg[1:]):
            if t <= b:
                k = (t - a) / (b - a)
                k = k * k * (3 - 2 * k)
                return x + (y - x) * k
        return .6
    def perna(i, lado, dobra, pe):
        x, y = eixo[i]
        a = (x + 8 * lado, y)
        j, p = (x + dobra[0] * lado, y + dobra[1]), (x + pe[0] * lado, y + pe[1])
        for o in (-3, 3):
            f.traco(curva([(a[0], a[1] + o), (j[0], j[1] + o), (p[0] + (o if pe[1] > dobra[1] else -o) * .8, p[1])]), 2.9, amp=.4)
        s = 1 if pe[1] > dobra[1] else -1
        for d in (-8, 0, 8):
            f.traco([(p[0], p[1]), (p[0] + d, p[1] + s * 8)], 2.4, amp=.2)
            f.ponto(p[0] + d, p[1] + s * 9, 2.2)
    perna(22, -1, (24, 0), (26, -18)); perna(22, 1, (24, -4), (30, -20))
    perna(38, -1, (26, 0), (30, 18)); perna(38, 1, (26, -2), (32, 14))
    e, d = [], []
    for i, (x, y) in enumerate(eixo):
        a, b = eixo[max(0, i - 1)], eixo[min(L, i + 1)]
        n = math.hypot(b[0] - a[0], b[1] - a[1])
        u = ((b[1] - a[1]) / n, -(b[0] - a[0]) / n)
        k = w(i / L)
        d.append((x + u[0] * k, y + u[1] * k)); e.append((x - u[0] * k, y - u[1] * k))
    c = f.solido(d + e[::-1], 3.4, amp=.4)
    for i in range(18, L - 4, 5):
        x, y = eixo[i]
        a, b = eixo[i - 1], eixo[i + 1]
        n = math.hypot(b[0] - a[0], b[1] - a[1]); u = ((b[1] - a[1]) / n, -(b[0] - a[0]) / n); k = w(i / L) * .62
        f.traco([(x - u[0] * k, y - u[1] * k), (x + u[0] * k, y + u[1] * k)], 1.8, amp=.3)
    f.ponto(62, 38, 2.6); f.ponto(78, 36, 2.6)
    f.traco(curva([(46, 30), (64, 23), (88, 14)]), 2.8)
    f.solido(curva([(86, 14), (92, 4), (104, 2), (102, 12), (92, 17)], True), 2.4)
    for x, y in ((118, 180), (134, 146), (170, 134), (178, 90)):
        f.traco([(x - 3.5, y - 3.5), (x + 3.5, y + 3.5)], 2.2, amp=.2); f.traco([(x + 3.5, y - 3.5), (x - 3.5, y + 3.5)], 2.2, amp=.2)
    return f


def bilhete():
    f = Folha(semente=61)
    def um(dx, dy, cheio):
        def T(x, y, a=math.radians(-14 if cheio else 8)):
            return (100 + dx + x * math.cos(a) - y * math.sin(a), 100 + dy + x * math.sin(a) + y * math.cos(a))
        b = [(-80, -38), (80, -38), (80, -10)] + elipse(80, 0, 10, None, 270, 90)[1:-1] + [(80, 10), (80, 38), (-80, 38), (-80, 10)] \
            + elipse(-80, 0, 10, None, 90, -90)[1:-1] + [(-80, -10)]
        c = f.solido([T(*q) for q in b])
        if cheio:
            for y in range(-34, 34, 10):
                f.traco([T(36, y), T(36, y + 5)], 2.4, amp=.2)
            es = [T(-20 + 22 * math.sin(math.radians(144 * k)), -22 * math.cos(math.radians(144 * k))) for k in range(6)]
            f.traco(es, 2.8, amp=.5)
            f.hachura([T(38, -36), T(78, -36), T(78, -10), T(70, 0), T(78, 10), T(78, 36), T(38, 36)], 40, 7, 1.8)
            f.traco([T(-66, -28), T(-46, -28)], 2, 1); f.traco([T(4, 28), T(26, 28)], 2, 1)
    um(6, -22, False)
    um(-4, 18, True)
    return f


def livros():
    f = Folha(semente=67)
    def livro(x, y, w, h, tit):
        c = f.solido([(x + 6, y), (x + w, y)] + [(x + w, y + h)] + [(x + 6, y + h)] + curva([(x + 6, y + h), (x, y + h * .5), (x + 6, y)])[1:-1], 3.4)
        f.traco([(x + w - 14, y + 2), (x + w - 14, y + h - 2)], 2)
        f.traco([(x + 26, y + 2), (x + 26, y + h - 2)], 2)
        for k in range(1, 4):
            f.traco([(x + w - 11, y + h * k / 4), (x + w - 2, y + h * k / 4)], 1.2, 1, amp=.2)
        if tit:
            f.hachura([(x + 28, y), (x + w - 16, y), (x + w - 16, y + h), (x + 28, y + h)], 60, 6, 1.7, folga=3)
    livro(26, 156, 148, 25, True)
    livro(44, 130, 126, 26, False)
    livro(34, 106, 112, 24, True)
    v = f.solido([(90, 66), (110, 66), (110, 106), (90, 106)], 3)
    f.traco(curva([(90, 72), (94, 82), (97, 74), (103, 88), (107, 74), (110, 78)]), 2.2)
    f.traco([(100, 66), (100, 57)], 2)
    f.solido(elipse(100, 107, 22, 5, 0, 360), 2.8)
    f.solido([(90, 98), (110, 98), (110, 106), (90, 106)], 3)
    f.tapa([(92, 90), (108, 90), (108, 104), (92, 104)])
    f.traco(curva([(100, 57), (91, 46), (95, 32), (101, 20), (106, 34), (109, 47), (100, 57)]), 3, cl="chama")
    f.traco(curva([(100, 54), (97, 47), (100, 40)]), 1.8, 1, cl="chama")
    f.traco([(12, 182), (190, 183)], 2.2, 1)
    f.css = CHAMA
    return f


def cobra():
    f = Folha(semente=71)
    lapis = [(90, 26), (110, 26), (110, 158), (100, 186), (90, 158)]
    g = lambda t: (100 + 36 * math.sin(t), 158 - 12.4 * t)
    def tubo(t0, t1, r0, r1, ini, fim):
        n = 26; E = [g(t0 + (t1 - t0) * i / n) for i in range(n + 1)]; a, b = [], []
        for i, (x, y) in enumerate(E):
            p, q = E[max(0, i - 1)], E[min(n, i + 1)]; m = math.hypot(q[0] - p[0], q[1] - p[1])
            u = ((q[1] - p[1]) / m, -(q[0] - p[0]) / m); k = r0 + (r1 - r0) * i / n
            a.append((x + u[0] * k, y + u[1] * k)); b.append((x - u[0] * k, y - u[1] * k))
        f.tapa(a + b[::-1]); f.traco(a, 3.2, amp=.3); f.traco(b, 3.2, amp=.3)
        for i in range(3, n - 1, 4):
            f.traco([a[i], ((a[i][0] + b[i][0]) / 2, (a[i][1] + b[i][1]) / 2)], 1.7, amp=.2)
    p2 = math.pi / 2
    tubo(p2, 3 * p2, 6, 8.5, 0, 0)          # atrás
    tubo(5 * p2, 7 * p2 - .5, 9, 9, 0, 0)
    f.solido(lapis, 3.4)
    f.traco([(97, 28), (97, 156)], 1.7, 1); f.traco([(104, 28), (104, 156)], 1.7, 1)
    f.traco(curva([(90, 158), (95, 153), (100, 159), (105, 153), (110, 158)]), 2)
    f.hachura([(96, 174), (104, 174), (100, 186)], 0, 2, 2, folga=0)
    f.traco([(90, 36), (110, 36)], 2.4); f.traco([(90, 42), (110, 42)], 2.4)
    tubo(-p2 + .1, p2, .8, 6, 0, 0)          # frente
    tubo(3 * p2, 5 * p2, 8.5, 9, 0, 0)
    x, y = g(7 * p2 - .5)
    c = f.solido(curva([(x + 12, y + 7), (x - 2, y + 12), (x - 20, y + 4), (x - 28, y - 7), (x - 18, y - 15), (x + 2, y - 13), (x + 13, y - 8)], True), 3.2)
    f.ponto(x - 12, y - 6, 2.4)
    f.traco([(x - 27, y - 5), (x - 38, y - 7), (x - 44, y - 12)], 2.2); f.traco([(x - 38, y - 7), (x - 45, y - 3)], 2.2)
    return f


def arvore(sozinha=False):
    f = Folha(semente=73)
    f.traco(curva([(10, 178), (60, 174), (120, 176), (190, 179)]), 2.6)
    t = curva([(92, 100), (91, 140), (84, 164), (68, 178)]) + curva([(94, 175), (104, 179), (112, 175)]) + curva([(136, 178), (122, 162), (116, 138), (117, 100)])
    f.tapa(t); f.traco(curva([(92, 96), (91, 140), (84, 164), (68, 178)]), 3.6); f.traco(curva([(136, 178), (122, 162), (116, 138), (117, 96)]), 3.6)
    f.hachura([(106, 104), (116, 104), (117, 140), (124, 170), (110, 172)], 95, 4.5, 1.8)
    f.traco(curva([(98, 120), (99, 142), (95, 160)]), 1.7)
    bolas = [(104 + 56 * math.cos(math.radians(a)), 64 + 34 * math.sin(math.radians(a)), 19 + a * 7 % 5) for a in range(0, 360, 33)]
    f.solido(list(unary_union([Point(x, y).buffer(r) for x, y, r in bolas + [(104, 64, 44)]]).exterior.coords)[:-1], 3.4, amp=.7)
    for x, y, r, a in ((78, 52, 13, 200), (112, 42, 15, 190), (140, 60, 13, 200), (92, 78, 14, 20), (126, 82, 13, 10), (60, 74, 10, 20), (108, 64, 9, 200)):
        f.traco(elipse(x, y, r, r * .8, a, a + 140), 2, 0 if a < 100 else 1)
    f.hachura(curva([(60, 88), (104, 96), (150, 84), (164, 66), (140, 78), (100, 84), (70, 78)], True), 25, 6, 1.7)
    if not sozinha:  # a muda ao lado
        f.traco(curva([(26, 177), (27, 160), (25, 146)]), 2.8)
        for s in (-1, 1):
            f.traco(curva([(26, 152), (26 + 8 * s, 140), (26 + 18 * s, 140), (26 + 10 * s, 151), (26, 153)]), 2.5)
    return f


def iris():
    f = Folha(semente=79)
    f.traco(curva([(101, 118), (103, 150), (99, 192)]), 3.4)
    f.traco(curva([(106, 118), (108, 150), (105, 192)]), 2.4)
    for p in ([(96, 192), (70, 160), (54, 118), (44, 96), (66, 124), (84, 156), (99, 184)], [(108, 192), (128, 156), (148, 130), (160, 120), (146, 148), (124, 184), (116, 192)]):
        f.traco(curva(p), 3)
    f.traco(curva([(94, 184), (76, 152), (56, 114)]), 1.6, 1)
    for m in (0, 1):
        k = (lambda P: espelha(P, 100)) if m else (lambda P: P)
        c = f.solido(curva(k([(100, 72), (82, 58), (72, 36), (80, 18), (92, 14), (100, 26)]), True), 3.2)
        f.traco(curva(k([(97, 66), (86, 46), (84, 28)])), 1.6, 1)
    f.solido(curva([(100, 74), (88, 52), (90, 26), (100, 12), (110, 26), (112, 52)], True), 3.2)
    f.traco(curva([(100, 70), (99, 46), (100, 26)]), 1.6, 1)
    for m in (0, 1):
        k = (lambda P: espelha(P, 101)) if m else (lambda P: P)
        f.solido(curva(k([(100, 74), (74, 66), (44, 78), (26, 104), (30, 122), (48, 120), (74, 102), (96, 88)]), True), 3.4)
        for a in ([(94, 78), (66, 82), (38, 108)], [(94, 82), (70, 92), (46, 112)], [(90, 75), (64, 76), (40, 94)]):
            f.traco(curva(k(a)), 1.6, 0 if m else 1)
    f.solido(curva([(100, 72), (84, 92), (80, 120), (92, 138), (104, 140), (116, 130), (120, 108), (112, 86)], True), 3.4)
    f.hachura(elipse(101, 90, 5, 14), 0, 3.4, 2, folga=0)
    for a in ([(100, 104), (98, 118), (95, 130)], [(103, 104), (106, 118), (108, 129)], [(96, 100), (90, 112), (88, 122)]):
        f.traco(curva(a), 1.6)
    return f


def lapis():
    """Um lápis no meio do próprio rabisco."""
    f = Folha(semente=113)
    a = math.radians(-52)
    T = lambda u, v: (84 + u * math.cos(a) - v * math.sin(a), 146 + u * math.sin(a) + v * math.cos(a))
    f.traco(curva([(14, 150), (26, 128), (36, 152), (48, 128), (58, 154), (70, 134), (84, 146)]), 2.8, amp=.4)
    f.traco([(12, 172), (150, 173)], 2, 1)
    f.solido([T(0, 0), T(26, -11), T(132, -11), T(132, 11), T(26, 11)], 3.4, amp=.5)
    f.traco(curva([T(26, -11), T(21, -6), T(27, 0), T(21, 6), T(26, 11)]), 2, amp=.2)
    f.hachura([T(0, 0), T(9, -4), T(9, 4)], 0, 2, 2, folga=0)
    f.traco([T(28, -3), T(110, -3)], 1.7, 1)
    f.hachura([T(28, 3), T(112, 3), T(112, 11), T(28, 11)], 8, 4.5, 1.7, folga=1)
    f.traco([T(112, -11), T(112, 11)], 2.4); f.traco([T(118, -11), T(118, 11)], 2.4)
    return f


def placa(nome, ativa=False, volta=False, semente=131):
    """Placa de estrada de terra com o nome de um idioma. volta: a ponta fica para a esquerda, no caminho de casa."""
    t = 19 if max(nome) < "\u2e80" else 17
    letras = largura(nome, t)
    w = letras + 46
    f = Folha(w, 40, semente)
    L = (lambda *p: espelha(p, w / 2)) if volta else (lambda *p: list(p))
    j = f.r.uniform
    f.solido(L((4, 6 + j(-1, 1)), (w * .45, 5 + j(-1, 1)), (w - 15, 5 + j(-1, 1)), (w - 4, 20 + j(-2, 2)), (w - 16, 35 + j(-1, 1)), (w * .5, 34 + j(-1, 1)),
               (5, 35 + j(-1, 1)), (3, 27), (6.5, 23), (4, 18)), 2.7 if ativa else 1.9, amp=.45)
    for a, b, y in ((.12, .46, 9.5), (.56, .8, 9), (.2, .36, 31.5), (.5, .84, 31)):  # veios, longe das letras
        if not (ativa and y > 20):
            f.traco(L((w * a, y), (w * (a + b) / 2, y + j(-.8, .8)), (w * b, y)), 1, 1, amp=.35)
    for y in (13, 27):
        f.ponto(*L((11, y))[0], 1.1)
    f.hachura(L((w - 18, 7), (w - 14, 7), (w - 6, 20), (w - 15, 33), (w - 19, 33), (w - 11, 20)), 62, 3 if ativa else 4.2, 1.2, 0 if ativa else 1, folga=.4)
    x = (w - letras) / 2 + (1 if volta else -1)
    f.contorno(x, 25.5, nome, t)
    if ativa:
        f.traco(curva([(x - 1, 30.5), (x + letras * .3, 29.6), (x + letras * .7, 31), (x + letras + 2, 29.8)]), 1.8, amp=.4)
    return f


def lua(nome, tema):
    f = Folha(semente=107)
    o = elipse(100, 100, 76)
    f.traco(o + elipse(100, 100, 76.5, None, 0, 40), 3.4)
    k = {"nova": None, "crescente": 1, "minguante": -1, "cheia": 0}[nome]   # hemisfério sul: crescente acende à esquerda
    if k is None:
        luz = []
    elif k == 0:
        luz = o
    else:
        luz = elipse(100, 100, 76, None, 90, 270) + elipse(100, 100, 12, 76, 270, 90)
        luz = luz if k == 1 else espelha(luz, 100)
        f.traco(elipse(100, 100, 12 * -k * -1, 76, 270, 90) if k == 1 else espelha(elipse(100, 100, 12, 76, 270, 90), 100), 2.4)
    if tema == "claro":  # tinta escura faz a sombra
        if k != 0:
            f.hachura(o, 52, 5, 2.1, fora=luz or None); f.hachura(o, -38, 7, 1.8, fora=luz or None)
    elif luz:            # tinta clara faz a luz
        f.hachura(luz, 52, 5, 2.1); f.hachura(luz, -38, 9, 1.6)
    area = Polygon(luz).buffer(-9) if luz else None
    for x, y, r in ((72, 74, 13), (124, 66, 8), (118, 112, 17), (66, 122, 9), (92, 148, 7), (146, 98, 6), (52, 96, 5), (96, 92, 5)):
        if area and area.contains(Point(x, y).buffer(r)):
            f.solido(elipse(x, y, r, r * .9), 2.4)
            f.traco(elipse(x, y, r * .72, r * .62, 180, 300), 1.6, 1)
    return f


# desenho próprio de cada projeto, e o sorteio dos que ainda vão nascer
TODOS = dict(navio=navio, livros=livros, cobra=cobra, bilhete=bilhete, montanhas=montanhas, bondinho=bondinho, lagartixa=lagartixa, caneca=caneca,
             pixels=pixels, caixa=caixa, podio=podio, arvore=arvore, iris=iris, chapeu=chapeu, labirinto=labirinto, violao=violao, espada=espada,
             orbe=orbe, folha=folha, esse=esse, lapis=lapis)
