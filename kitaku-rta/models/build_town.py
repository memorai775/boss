"""帰宅RTAの町の部品（家・店・木・乗り物・小物）をブレンダーで組み立て、town_kit.js と town.blend を書き出す。
座標: x=右, z=上, 正面は -y。単位はメートル。色の種類: 普通 / 塗り替え可(TINT) / 光る(GLOW)"""
import base64, json, math, os, random, struct
import bpy
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree
HERE = os.path.dirname(os.path.abspath(__file__)); pi = math.pi
NORMAL, GLOW, TINT = 255, 128, 0
def rgb(h): return ((h >> 16 & 255) / 255, (h >> 8 & 255) / 255, (h & 255) / 255)
def sh(c, k): return tuple(max(0, min(1, x * k)) for x in (rgb(c) if isinstance(c, int) else c))
KIT = {}
class K:
    def __init__(s, name): s.name = name; s.p, s.n, s.c, s.k, s.t = [], [], [], [], []; KIT[name] = s; s.off = V((0, 0, 0)); s.rot = 0
    def tr(s, p):
        c, q = math.cos(s.rot), math.sin(s.rot); return V((p[0] * c - p[1] * q, p[0] * q + p[1] * c, p[2])) + s.off
    def poly(s, pts, col, kind=NORMAL, cols=None, normals=None):
        pts = [s.tr(p) for p in pts]; n = V((0, 0, 0))
        for i in range(len(pts)): a, b = pts[i], pts[(i + 1) % len(pts)]; n += V(((a.y - b.y) * (a.z + b.z), (a.z - b.z) * (a.x + b.x), (a.x - b.x) * (a.y + b.y)))
        if n.length < 1e-9: return
        n.normalize(); o = len(s.p); c = rgb(col) if isinstance(col, int) else col
        for i, p in enumerate(pts):
            s.p.append(p); s.c.append(cols[i] if cols else c); s.k.append(kind)
            if normals: q = V(normals[i]); r = s.tr(q) - s.off; s.n.append(r.normalized())
            else: s.n.append(n)
        for i in range(1, len(pts) - 1): s.t.append((o, o + i, o + i + 1))
    def box(s, x0, x1, y0, y1, z0, z1, col, kind=NORMAL, b=0, skip=''):
        c = rgb(col) if isinstance(col, int) else col
        if b:  # 面取り
            X, Y, Z = (x0, x0 + b, x1 - b, x1), (y0, y0 + b, y1 - b, y1), (z0, z0 + b, z1 - b, z1); L = sh(c, 1.12)
            F = [[(X[1], Y[0], Z[1]), (X[2], Y[0], Z[1]), (X[2], Y[0], Z[2]), (X[1], Y[0], Z[2])], [(X[2], Y[3], Z[1]), (X[1], Y[3], Z[1]), (X[1], Y[3], Z[2]), (X[2], Y[3], Z[2])],
                 [(X[3], Y[1], Z[1]), (X[3], Y[2], Z[1]), (X[3], Y[2], Z[2]), (X[3], Y[1], Z[2])], [(X[0], Y[2], Z[1]), (X[0], Y[1], Z[1]), (X[0], Y[1], Z[2]), (X[0], Y[2], Z[2])], [(X[1], Y[1], Z[3]), (X[2], Y[1], Z[3]), (X[2], Y[2], Z[3]), (X[1], Y[2], Z[3])]]
            for f in F: s.poly(f, c, kind)
            E = [[(X[1], Y[0], Z[2]), (X[2], Y[0], Z[2]), (X[2], Y[1], Z[3]), (X[1], Y[1], Z[3])], [(X[2], Y[3], Z[2]), (X[1], Y[3], Z[2]), (X[1], Y[2], Z[3]), (X[2], Y[2], Z[3])], [(X[3], Y[1], Z[2]), (X[3], Y[2], Z[2]), (X[2], Y[2], Z[3]), (X[2], Y[1], Z[3])], [(X[0], Y[2], Z[2]), (X[0], Y[1], Z[2]), (X[1], Y[1], Z[3]), (X[1], Y[2], Z[3])],
                 [(X[2], Y[0], Z[1]), (X[3], Y[1], Z[1]), (X[3], Y[1], Z[2]), (X[2], Y[0], Z[2])], [(X[0], Y[1], Z[1]), (X[1], Y[0], Z[1]), (X[1], Y[0], Z[2]), (X[0], Y[1], Z[2])], [(X[3], Y[2], Z[1]), (X[2], Y[3], Z[1]), (X[2], Y[3], Z[2]), (X[3], Y[2], Z[2])], [(X[1], Y[3], Z[1]), (X[0], Y[2], Z[1]), (X[0], Y[2], Z[2]), (X[1], Y[3], Z[2])]]
            for f in E: s.poly(f, L, kind)
            return
        Q = {'f': [(x0, y0, z0), (x1, y0, z0), (x1, y0, z1), (x0, y0, z1)], 'b': [(x1, y1, z0), (x0, y1, z0), (x0, y1, z1), (x1, y1, z1)], 'r': [(x1, y0, z0), (x1, y1, z0), (x1, y1, z1), (x1, y0, z1)], 'l': [(x0, y1, z0), (x0, y0, z0), (x0, y0, z1), (x0, y1, z1)], 't': [(x0, y0, z1), (x1, y0, z1), (x1, y1, z1), (x0, y1, z1)], 'd': [(x0, y1, z0), (x1, y1, z0), (x1, y0, z0), (x0, y0, z0)]}
        for q in Q:
            if q not in skip: s.poly(Q[q], c, kind)
    def tube(s, a, b, r0, r1, col, n=8, kind=NORMAL, caps=True):
        a, b = V(a), V(b); t = (b - a).normalized(); u = t.cross(V((0, 0, 1)) if abs(t.z) < .9 else V((0, 1, 0))).normalized(); w = t.cross(u); c = rgb(col) if isinstance(col, int) else col
        R = [(u * math.cos(2 * pi * i / n) + w * math.sin(2 * pi * i / n)) for i in range(n)]
        for i in range(n):
            p, q = R[i], R[(i + 1) % n]; s.poly([a + p * r0, a + q * r0, b + q * r1, b + p * r1], c, kind, normals=[p, q, q, p])
        if caps:
            if r1 > .01: s.poly([b + R[i] * r1 for i in range(n)], c, kind)
            if r0 > .01: s.poly([a + R[-i] * r0 for i in range(n)], c, kind)
    def blob(s, c, r, col, n=10, m=7, kind=NORMAL, lump=0, seed=1, top=1.12, low=.78):
        R = random.Random(seed); ph = [R.uniform(0, 6) for _ in range(4)]; base = rgb(col) if isinstance(col, int) else col; c = V(c)
        def P(i, j):
            t, a = pi * i / m, 2 * pi * j / n; d = V((math.sin(t) * math.cos(a), math.sin(t) * math.sin(a), math.cos(t))); k = 1 + lump * (math.sin(3 * a + ph[0] + 2 * t) * math.sin(2 * t + ph[1]) + .6 * math.sin(5 * a + ph[2]) * math.sin(3 * t + ph[3])) * math.sin(t); return V((d.x * r[0], d.y * r[1], d.z * r[2])) * k, V((d.x / r[0], d.y / r[1], d.z / r[2])).normalized()
        for i in range(m):
            for j in range(n):
                q = [P(i, j), P(i + 1, j), P(i + 1, j + 1), P(i, j + 1)]
                if i == 0: q = q[:3]
                if i == m - 1: q = [q[0], q[1], q[3]]
                s.poly([c + x[0] for x in q], base, kind, cols=[sh(base, low + (top - low) * (x[1].z * .5 + .5)) for x in q], normals=[x[1] for x in q])
    def lathe(s, prof, col, n=14, c=(0, 0, 0), kind=NORMAL):
        for (r0, z0, *k0), (r1, z1, *k1) in zip(prof, prof[1:]):
            cc = k1[0] if k1 else col; nz = (r0 - r1); L = math.hypot(nz, z1 - z0) or 1
            for i in range(n):
                a, b = 2 * pi * i / n, 2 * pi * (i + 1) / n; f = lambda r, z, a: (c[0] + r * math.cos(a), c[1] + r * math.sin(a), c[2] + z); g = lambda a: (math.cos(a) * (z1 - z0) / L, math.sin(a) * (z1 - z0) / L, nz / L)
                if r0 < .002: s.poly([f(r0, z0, a), f(r1, z1, b), f(r1, z1, a)][::-1], cc, kind, normals=[g(a), g(b), g(a)][::-1] if 0 else None)
                elif r1 < .002: s.poly([f(r0, z0, a), f(r0, z0, b), f(r1, z1, a)], cc, kind, normals=[g(a), g(b), g(a)])
                else: s.poly([f(r0, z0, a), f(r0, z0, b), f(r1, z1, b), f(r1, z1, a)], cc, kind, normals=[g(a), g(b), g(b), g(a)])
FR = 0x4a4450; LIT = 0xffdf96; DIM = 0x65708f; ROOFS = [0x46557a, 0x8c4334, 0x54465a, 0x5f6f62, 0xa8563c]
def win(k, x, z, w, h, y, lit, curtain=None, face='f'):
    """壁 y に付く窓。face は f/b/l/r"""
    o, r = k.off.copy(), k.rot
    if face != 'f': k.rot = r + {'b': pi, 'r': pi / 2, 'l': -pi / 2}[face]
    k.box(x - w / 2 - .07, x + w / 2 + .07, y - .07, y, z - .07, z + h + .07, FR); g = LIT if lit else DIM; kd = GLOW if lit else NORMAL
    c = rgb(g); k.poly([(x - w / 2, y - .08, z), (x + w / 2, y - .08, z), (x + w / 2, y - .08, z + h), (x - w / 2, y - .08, z + h)], g, kd, cols=[sh(c, .86), sh(c, .86), sh(c, 1.08), sh(c, 1.08)])
    if curtain and lit:
        for a in (-1, 1): q = x + a * w * .38; k.box(q - w * .11, q + w * .11, y - .085, y - .08, z, z + h, sh(curtain, .95), GLOW, skip='btdlr')
    k.box(x - .03, x + .03, y - .11, y - .08, z, z + h, FR, skip='bd'); k.box(x - w / 2 - .12, x + w / 2 + .12, y - .16, y, z - .14, z - .06, 0xcfc6bc, skip='b')
    k.off, k.rot = o, r
def tiled_roof(k, w, d, z, h, col, over=.55, ribs=True):
    """x方向に棟が通る瓦屋根"""
    x0, x1, y = -w / 2 - over, w / 2 + over, d / 2 + over; ze = z - h * over / (d / 2); c = rgb(col)
    for s in (-1, 1):
        a = [(x0, s * y, ze), (x1, s * y, ze), (x1, 0, z + h), (x0, 0, z + h)]; k.poly(a if s < 0 else a[::-1], c, cols=[sh(c, .82), sh(c, .82), sh(c, 1.05), sh(c, 1.05)] if s < 0 else [sh(c, 1.05), sh(c, 1.05), sh(c, .82), sh(c, .82)])
        b = [(x0, s * y, ze - .12), (x1, s * y, ze - .12), (x1, 0, z + h - .12), (x0, 0, z + h - .12)]; k.poly(b[::-1] if s < 0 else b, sh(c, .6))
        k.poly([(x0, s * y, ze - .12), (x1, s * y, ze - .12), (x1, s * y, ze), (x0, s * y, ze)][::(1 if s < 0 else -1)], sh(c, .7))
        if ribs:
            n = int((x1 - x0) / .42)
            for i in range(n + 1):
                x = x0 + (x1 - x0) * i / n; q = .055; P = [(x - q, s * y, ze), (x, s * y, ze + .09), (x, 0, z + h + .09), (x - q, 0, z + h)]; Q = [(x, s * y, ze + .09), (x + q, s * y, ze), (x + q, 0, z + h), (x, 0, z + h + .09)]
                k.poly(P if s < 0 else P[::-1], sh(c, .95)); k.poly(Q if s < 0 else Q[::-1], sh(c, 1.15))
        for m in (.33, .66): k.box(x0, x1, min(s * y * (1 - m), s * y * (1 - m) + .05), max(s * y * (1 - m), s * y * (1 - m) + .05), ze + (z + h - ze) * m, ze + (z + h - ze) * m + .05, sh(c, .8), skip='bd')
    for x in (x0, x1): k.poly([(x, -y, ze - .12), (x, y, ze - .12), (x, 0, z + h - .02)][::(1 if x > 0 else -1)], sh(c, .62))
    k.box(x0 - .05, x1 + .05, -.14, .14, z + h - .02, z + h + .2, sh(c, 1.05), b=.05)
    for x in (x0 - .08, x1 - .14): k.box(x, x + .22, -.2, .2, z + h - .06, z + h + .36, sh(c, .9), b=.06)
def gable(k, w, d, z, h, col, kind):
    for x in (-w / 2, w / 2): k.poly([(x, -d / 2, z), (x, d / 2, z), (x, 0, z + h)][::(1 if x > 0 else -1)], col, kind)
def ac(k, x, y, z): k.box(x - .4, x + .4, y - .32, y - .02, z, z + .6, 0xe6e2da, b=.03); k.tube((x - .1, y - .33, z + .3), (x - .1, y - .345, z + .3), .22, .22, 0x8d8a90, 10); k.box(x - .45, x + .45, y - .34, y, z - .08, z, 0x7d7078)
def door(k, x, y, z=.25, col=0x6d3f2a):
    k.box(x - .62, x + .62, y - .1, y, z, z + 2.25, FR); k.box(x - .5, x + .5, y - .14, y - .08, z + .05, z + 2.12, col, b=.02); k.box(x - .3, x + .3, y - .15, y - .13, z + 1.2, z + 1.9, 0xffe3a0, GLOW); k.box(x + .34, x + .42, y - .2, y - .13, z + .95, z + 1.15, 0xd9b45a)
    k.box(x - 1.0, x + 1.0, y - 1.0, y, 0, z - .1, 0xaaa09c); k.box(x - .8, x + .8, y - .7, y, 0, z, 0xbdb3ae); k.box(x - 1.1, x + 1.1, y - 1.15, y, z + 2.45, z + 2.6, 0x5c5060, b=.03); k.tube((x + .85, y - .12, z + 1.9), (x + .85, y - .2, z + 1.9), .09, .09, 0xfff0c0, 8, GLOW)
def house(name, w, d, roof, seed, style=0, floors=2):
    k = K(name); R = random.Random(seed); H = 2.9 * floors + .25; W, D = w / 2, d / 2; wall = (1, 1, 1)
    k.box(-W - .05, W + .05, -D - .05, D + .05, 0, .28, 0x8e8580); k.box(-W, W, -D, D, .28, H, wall, TINT, skip='td')
    if floors > 1: k.box(-W - .06, W + .06, -D - .06, D + .06, 3.0, 3.16, 0x6b4a3a if style == 1 else 0xd9cfc4)
    if style == 1:  # 真壁風: 柱と板張り
        for x in (-W, 0, W): k.box(x - .09, x + .09, -D - .05, -D, .28, H, 0x5d3f30); k.box(x - .09, x + .09, D, D + .05, .28, H, 0x5d3f30)
        k.box(-W - .03, W + .03, -D - .03, D + .03, .28, 1.2, 0x7a5540, skip='td')
        for i in range(int(w / .5)): k.box(-W + i * .5, -W + i * .5 + .04, -D - .05, -D - .03, .28, 1.2, 0x5d3f30, skip='btd')
    if style == 2: k.box(-W - .03, W + .03, -D - .03, D + .03, .28, 3.0, 0xa8604a, skip='td'); [k.box(-W - .035, W + .035, -D - .035, D + .035, .5 + i * .28, .53 + i * .28, 0x8a4a3a, skip='td') for i in range(9)]
    dx = R.choice((-1, 1)) * (W - 1.6); door(k, dx, -D, col=R.choice((0x6d3f2a, 0x3f5a52, 0x8a4438)))
    cu = [0xe8a080, 0x9fb890, 0xd8c0a0]
    win(k, -dx * .62, .75, 2.2, 1.7, -D, True, cu[seed % 3])
    if floors > 1:
        for x in (-W * .5, W * .5): win(k, x, 3.9, 1.7, 1.25, -D, R.random() < .55, cu[(seed + 1) % 3])
        bx = -dx * .55; k.box(bx - 1.6, bx + 1.6, -D - 1.0, -D, 3.05, 3.2, 0xcfc6bc)  # ベランダ
        for a, b, c, e in ((bx - 1.6, bx + 1.6, -D - 1.0, -D - .94), (bx - 1.6, bx - 1.54, -D - 1, -D), (bx + 1.54, bx + 1.6, -D - 1, -D)): k.box(a, b, c, e, 4.0, 4.08, 0x6a606c); k.box(a, b, c, e, 3.2, 3.3, 0x6a606c)
        for i in range(17): k.box(bx - 1.58 + i * .1965, bx - 1.55 + i * .1965, -D - .99, -D - .96, 3.3, 4.0, 0x6a606c, skip='bd')
        if seed % 2: 
            k.tube((bx - 1.4, -D - .5, 4.7), (bx + 1.4, -D - .5, 4.7), .02, .02, 0xb9b4b8, 5)
            for i, c in enumerate((0xf3ead9, 0x5b8fb0, 0xe8a0a0, 0xf3ead9)): k.box(bx - 1.2 + i * .62, bx - .72 + i * .62, -D - .52, -D - .49, 4.0 + .1 * (i % 2), 4.68, c)
    for f in ('l', 'r'):
        for y in (-D * .45, D * .45):
            for z in ((1.1, 4.0) if floors > 1 else (1.1,)): win(k, y, z, 1.2, 1.0, -W, R.random() < .4, None, f)
    for x in (-W * .5, W * .5):
        for z in ((1.1, 4.0) if floors > 1 else (1.1,)): win(k, x, z, 1.3, 1.0, -D, R.random() < .4, None, 'b')
    ac(k, W - .7 if dx < 0 else -W + .7, -D, .3)
    for x in (-W + .08, W - .08): k.tube((x, -D - .08, .1), (x, -D - .08, H), .045, .045, 0x7d7078, 6, caps=False)
    if style == 3:  # 平らな屋上の家
        k.box(-W - .12, W + .12, -D - .12, D + .12, H, H + .14, 0xb8aea8); [k.box(a, b, c, e, H + .14, H + .7, 0xd9cfc4) for a, b, c, e in ((-W, W, -D, -D + .12), (-W, W, D - .12, D), (-W, -W + .12, -D, D), (W - .12, W, -D, D))]
        k.tube((W * .4, D * .3, H + .1), (W * .4, D * .3, H + 1.7), .7, .7, 0xb7c6cf, 14); k.tube((W * .4, D * .3, H + 1.7), (W * .4, D * .3, H + 1.95), .7, .2, 0x9fb0ba, 14)
    else:
        rh = 1.5 + .12 * d; gable(k, w, d, H, rh, wall, TINT); tiled_roof(k, w, d, H, rh, roof)
        if seed % 3 == 0: k.tube((W * .5, .5, H + rh * .6), (W * .5, .5, H + rh + 2.1), .025, .025, 0x9a94a0, 5); [k.box(W * .5 - .5 + i * .06, W * .5 + .5 - i * .06, .49, .51, H + rh + 1.5 + i * .16, H + rh + 1.53 + i * .16, 0xb0aab4) for i in range(4)]
    if floors > 1 and style != 3 and seed % 2 == 0:  # 1階の下屋
        x = -dx * .55; k.poly([(x - 1.9, -D - .9, 2.75), (x + 1.9, -D - .9, 2.75), (x + 1.9, -D, 3.1), (x - 1.9, -D, 3.1)], sh(roof, 1)); k.box(x - 1.9, x + 1.9, -D - .9, -D, 2.68, 2.75, sh(roof, .7))
house('house0', 8, 7, ROOFS[0], 1, 1); house('house1', 9, 8, ROOFS[1], 2, 0); house('house2', 8, 8, ROOFS[2], 3, 2); house('house3', 9, 7, ROOFS[3], 4, 0); house('house4', 8, 7, 0, 5, 3); house('house5', 10, 8, ROOFS[4], 6, 1); house('house6', 7, 7, ROOFS[0], 9, 0, 1); house('house7', 9, 8, ROOFS[2], 8, 2)

def shop(name, kind, aw, seed):
    k = K(name); W, D, H = 4.15, 4, 6.4; R = random.Random(seed); k.box(-W, W, -D + 1.3, D, 0, H, (1, 1, 1), TINT, skip='d'); k.box(-W, W, -D, -D + 1.3, 2.9, H, (1, 1, 1), TINT, skip='')
    for x in (-W, W - .3): k.box(x, x + .3, -D, -D + 1.3, 0, 2.9, 0x8a7468)
    if kind == 'shut':
        for i in range(15): k.box(-W + .3, W - .3, -D + .2 - (i % 2) * .03, -D + .3, i * .19, (i + 1) * .19, 0x9aa3a8 if i % 2 else 0x8a9398, skip='bdlr')
    else:
        k.poly([(-W + .3, -D + 1.28, 0), (W - .3, -D + 1.28, 0), (W - .3, -D + 1.28, 2.9), (-W + .3, -D + 1.28, 2.9)], LIT, GLOW, cols=[sh(0xf0b765, 1), sh(0xf0b765, 1), sh(0xffeab0, 1), sh(0xffeab0, 1)]); k.box(-W + .3, W - .3, -D + .1, -D + 1.28, 0, .06, 0xb59a7c)
        for t, z in enumerate((.55, 1.15, 1.75)):
            if kind == 'cafe' and t: continue
            y = -D + .5 + t * .25; k.box(-W + .5, W - .5, y, y + .4, z - .08, z, 0x8a5a3a)
            P = {'veg': (0xe8442f, 0x6a9a3a, 0xf2a23a, 0xf6e27a, 0x7a4a8a), 'book': (0x3a5f9a, 0xb5383a, 0xe8d8b0, 0x4a7a5a, 0xd98a3a), 'fish': (0x8fb4c8, 0xc8d8e0, 0xe88a7a, 0x6f94aa), 'toy': (0xffd23f, 0xe8343f, 0x31a0d6, 0x7ac86a, 0xf08ac0), 'cafe': (0x8a5a3a, 0xf3ead9)}[kind]
            for i in range(14):
                x = -W + .65 + i * .53
                if kind == 'veg': k.blob((x, y + .15, z + .14), (.2, .17, .15), P[(i // 3 + t) % 5], 6, 4)
                elif kind == 'book': [k.box(x + j * .11, x + j * .11 + .09, y + .05, y + .3, z, z + .3 + .05 * ((i + j) % 3), P[(i * 3 + j) % 5], skip='bd') for j in range(4)]
                else: k.box(x, x + .4, y + .04, y + .34, z, z + .16 + .1 * ((i * 7 + t) % 3), P[(i * 3 + t) % len(P)], b=.02)
        for i in range(3): k.lathe([(.02, 2.62), (.05, 2.6), (.2, 2.42, 0xfff0c0), (.02, 2.40, 0xfffbe0)], 0x4a4450, 8, (-2.4 + i * 2.4, -D + .7, 0), GLOW)
    a, b = aw; n = 16  # しま模様の日よけ
    for i in range(n):
        x, X = -W + i * 2 * W / n, -W + (i + 1) * 2 * W / n; c = a if i % 2 else b; k.poly([(x, -D - 1.25, 2.45), (X, -D - 1.25, 2.45), (X, -D, 3.0), (x, -D, 3.0)], c); k.poly([(x, -D, 2.96), (X, -D, 2.96), (X, -D - 1.25, 2.41), (x, -D - 1.25, 2.41)], sh(c, .7)); k.poly([(x, -D - 1.25, 2.28 + .06 * (i % 2)), (X, -D - 1.25, 2.28 + .06 * (i % 2)), (X, -D - 1.25, 2.45), (x, -D - 1.25, 2.45)], sh(c, .92))
    k.box(-W + .15, W - .15, -D - .16, -D, 3.1, 4.45, 0x3a3040, b=.04)  # 看板の台
    for x in (-2.6, 0, 2.6): win(k, x, 4.85, 1.5, 1.05, -D, R.random() < .6, 0xe8b090)
    k.box(-W - .1, W + .1, -D - .12, D + .1, H, H + .22, 0x9a8a88, b=.04); k.box(-W, W, -D, -D + .15, H + .2, H + .75, 0xc9b8a8); ac(k, W - .8, -D, 4.6); ac(k, 1.6, 1.0, H + .3); k.tube((-W + .1, -D - .1, 0), (-W + .1, -D - .1, H), .05, .05, 0x7d7078, 6, caps=False)
    k.box(W - .2, W + .02, -D - .95, -D - .1, 3.3, 5.2, a if isinstance(a, int) else 0xe8343f, b=.03); k.box(W - .21, W + .03, -D - .85, -D - .2, 3.45, 5.05, 0xfff0c8, GLOW, skip='td')
shop('shop0', 'veg', (0x4a8a4a, 0xf3ead9), 1); shop('shop1', 'book', (0x2f5f8f, 0xf3ead9), 2); shop('shop2', 'fish', (0xe8343f, 0xf3ead9), 3); shop('shop3', 'toy', (0xe89a2f, 0xf3ead9), 4); shop('shop4', 'cafe', (0x7a4a3a, 0xe8d0a8), 5); shop('shop5', 'shut', (0x6a606c, 0xb8aea8), 6)

k = K('bay')  # 団地の1区画 6 x 2.75
k.box(-3, 3, -.02, 0, 0, 2.75, 0xe2d6c4, skip='tdlr'); k.box(-3, 3, -1.1, 0, -.08, .1, 0xc4b8aa); k.box(-3, -2.9, -1.1, 0, 0, 2.75, 0xd6cab8); k.box(-2.9, 2.96, -1.1, -1.02, .1, .95, 0xcbd3cf); k.box(-2.9, 2.96, -1.14, -.98, .95, 1.03, 0x7d8a88)
win(k, -1.2, .15, 2.4, 2.0, -.02, True, 0xe8b090); win(k, 1.7, .9, 1.3, 1.1, -.02, False); ac(k, 2.4, -.3, .12); k.tube((-2.4, -.8, 2.25), (.6, -.8, 2.25), .02, .02, 0xb9b4b8, 5)
for i, c in enumerate((0xf3ead9, 0xe8a0a0, 0x7fa8c8, 0xf3ead9)): k.box(-2.2 + i * .65, -1.7 + i * .65, -.82, -.79, 1.4 - .15 * (i % 2), 2.22, c)

def tree(name, cols, seed, kind='round'):
    k = K(name); R = random.Random(seed); T = 0x6b4636
    if kind == 'pine':
        k.tube((0, 0, 0), (.15, 0, 5), .22, .1, T, 7)
        for i in range(6): r = 1.9 - i * .28; k.lathe([(r, 1.6 + i * .85), (r * .55, 2.0 + i * .85), (.05, 2.9 + i * .85)], cols[i % len(cols)], 9, (.03 * i, 0, 0)); k.lathe([(.05, 1.75 + i * .85), (r, 1.6 + i * .85)], sh(cols[0], .5), 9)
        return
    k.tube((0, 0, 0), (.08, .05, 1.3), .26, .17, T, 8); k.tube((.08, .05, 1.3), (-.05, 0, 2.7), .17, .11, T, 7)
    for a in range(4): q = a * 1.6 + .4; k.tube((0, 0, 1.5 + a * .22), (math.cos(q) * 1.1, math.sin(q) * 1.1, 2.7 + a * .2), .09, .04, T, 5)
    for i in range(11): a = i * 2.4; r = 1.15 * math.sqrt((i + .3) / 11) * 1.25; z = 3.55 + .85 * math.cos(r) + R.uniform(-.3, .35) - .35 * r; q = R.uniform(.75, 1.1); k.blob((math.cos(a) * r, math.sin(a) * r, z), (q, q, q * .82), cols[i % len(cols)], 9, 6, lump=.13, seed=i + seed, top=1.2, low=.62)
tree('tree0', (0xe0762f, 0xe89038, 0xd2602c), 1); tree('tree1', (0xc94a3a, 0xd65f3c, 0xb83c38), 2); tree('tree2', (0xf0a6a8, 0xf4bcb8, 0xe6909a), 3); tree('tree3', (0x5f8a48, 0x76a04e, 0x4e7840), 4); tree('pine', (0x3f6a4a, 0x4b7a52), 5, 'pine')
k = K('bush'); [k.blob((x, y, .32), (.5, .42, .4), c, 8, 5, lump=.12, seed=i, low=.6) for i, (x, y, c) in enumerate(((-.5, 0, 0x5f8a48), (.1, .12, 0x6f9a4c), (.6, -.05, 0x5a8244)))]; [k.blob((-.7 + i * .17, -.38 + .05 * (i % 3), .4 + .1 * (i % 4)), (.06, .06, .06), (0xf6c8d0, 0xffe08a)[i % 2], 5, 3) for i in range(9)]
k = K('grass'); R = random.Random(3)
for i in range(22): x, y, a, h = R.uniform(-.5, .5), R.uniform(-.5, .5), R.uniform(0, 6), R.uniform(.18, .5); c, s = math.cos(a) * .035, math.sin(a) * .035; q = (x + R.uniform(-.12, .12), y + R.uniform(-.12, .12), h); G = rgb((0x8aa04a, 0xa8a04c, 0x74904a)[i % 3]); [k.poly(p, G, cols=[sh(G, .6), sh(G, .6), sh(G, 1.2)], normals=[(0, 0, 1)] * 3) for p in ([(x - c, y - s, 0), (x + c, y + s, 0), q], [(x + c, y + s, 0), (x - c, y - s, 0), q])]

k = K('vend'); k.box(-.55, .55, -.4, .4, .05, 1.9, (1, 1, 1), TINT, b=.04); k.box(-.45, .45, -.43, -.4, .85, 1.75, 0xf6faff, GLOW)
for r in range(3):
    for i in range(7): k.tube((-.38 + i * .126, -.45, .92 + r * .28), (-.38 + i * .126, -.45, 1.10 + r * .28), .042, .042, (0xe8343f, 0x2f7fb0, 0xffd23f, 0x4a9a5a, 0xf3ead9)[(i + r * 2) % 5], 6)
k.box(-.4, .4, -.43, -.4, .2, .5, 0x2a2430); k.box(.15, .4, -.43, -.4, .6, .78, 0xcfd6da)
k = K('pole'); G = 0x9a9298; k.tube((0, 0, 0), (0, 0, 9), .17, .11, G, 9)
for z, w in ((8.2, 1.0), (7.5, .8)): k.box(-w, w, -.05, .05, z, z + .1, 0x6a606c); [k.lathe([(.05, 0), (.07, .08), (.04, .14), (.06, .2), (.02, .24)], 0xf3ead9, 6, (x * w, 0, z + .1)) for x in (-.9, 0, .9)]
k.tube((.36, 0, 6.0), (.36, 0, 7.0), .27, .27, 0x8d96a0, 12); k.box(0, .3, -.06, .06, 6.2, 6.3, 0x6a606c); k.box(-.2, .2, -.16, -.12, 1.7, 2.5, 0x3f6a8a)
for i in range(6): k.box(-.17, .17, -.03, .03, 2.8 + i * .5, 2.84 + i * .5, 0x6a606c)
for i in range(4): k.box(-.175, .175, -.175, .175, .5 + i * .3, .65 + i * .3, 0xffd23f if i % 2 else 0x2a2430, skip='td')
k = K('lamp'); k.tube((0, 0, 0), (0, 0, 4.6), .07, .05, 0x4a4456, 7); k.tube((0, 0, 0), (0, 0, .5), .12, .1, 0x4a4456, 8); k.tube((0, 0, 4.5), (0, -.9, 4.9), .04, .035, 0x4a4456, 6); k.box(-.16, .16, -1.35, -.75, 4.86, 4.98, 0x4a4456, b=.03); k.box(-.12, .12, -1.3, -.8, 4.80, 4.86, 0xfff3c8, GLOW)
k = K('bench'); [k.box(-.9, .9, -.25 + i * .14, -.14 + i * .14, .42, .47, 0xa9713f) for i in range(4)]; [k.box(-.9, .9, .3, .34, .58 + i * .15, .69 + i * .15, 0xa9713f) for i in range(3)]; [k.box(x, x + .08, -.25, .36, 0, .95 if q else .42, 0x4a4456) for x in (-.75, .67) for q in (0,)]; [k.box(x, x + .08, .28, .36, 0, .98, 0x4a4456) for x in (-.75, .67)]
k = K('cone'); k.box(-.22, .22, -.22, .22, 0, .05, 0xd84a2f); k.lathe([(.17, .05), (.12, .3), (.12, .3, 0xffffff), (.09, .45, 0xffffff), (.09, .45), (.035, .72), (.02, .74)], 0xf0562f, 10)
k = K('planter'); k.box(-.7, .7, -.22, .22, 0, .38, 0xb0634a, b=.03); [k.blob((-.55 + i * .16, .05 * (i % 2), .46 + .05 * (i % 3)), (.12, .12, .13), (0x5f8a48, 0xe8606a, 0xffd87a, 0x6f9a4c)[i % 4], 6, 4) for i in range(8)]
k = K('post'); k.tube((0, 0, 0), (0, 0, .5), .1, .1, 0x8a2a2a, 8); k.box(-.25, .25, -.2, .2, .5, 1.35, 0xd83a34, b=.05); k.box(-.18, .18, -.22, -.2, 1.1, 1.17, 0x2a1a20); k.box(-.16, .16, -.215, -.2, .7, .95, 0xf3ead9)
k = K('mirror'); k.tube((0, 0, 0), (0, 0, 2.9), .045, .045, 0xf08a2f, 7); k.tube((0, -.05, 2.75), (0, -.16, 2.75), .42, .42, 0xf08a2f, 16); k.tube((0, -.16, 2.75), (0, -.17, 2.75), .36, .36, 0xf6d3b8, 16)
k = K('stop'); k.tube((0, 0, 0), (0, 0, 2.6), .035, .035, 0xe6e2da, 6); k.poly([(-.42, -.05, 2.6), (0, -.05, 1.87), (.42, -.05, 2.6)], 0xffffff); k.poly([(-.36, -.055, 2.565), (0, -.055, 1.94), (.36, -.055, 2.565)], 0xd8322f); k.poly([(.42, -.045, 2.6), (0, -.045, 1.87), (-.42, -.045, 2.6)], 0x9a94a0); k.box(-.2, .2, -.06, -.055, 2.36, 2.46, 0xffffff, skip='b')
k = K('bike')
for y in (-.55, .55):
    for i in range(14): a, b = 2 * pi * i / 14, 2 * pi * (i + 1) / 14; k.tube((0, y + .33 * math.cos(a), .35 + .33 * math.sin(a)), (0, y + .33 * math.cos(b), .35 + .33 * math.sin(b)), .02, .02, 0x2a2430, 4, caps=False)
    for i in range(4): a = i * pi / 4; k.tube((0, y - .32 * math.cos(a), .35 - .32 * math.sin(a)), (0, y + .32 * math.cos(a), .35 + .32 * math.sin(a)), .006, .006, 0xb9b4b8, 3, caps=False)
for a, b in (((0, -.55, .35), (0, -.4, .95)), ((0, -.42, .85), (0, .15, .35)), ((0, .15, .35), (0, .22, .9)), ((0, .15, .35), (0, .55, .35)), ((0, .55, .35), (0, .2, .8))): k.tube(a, b, .024, .024, (1, 1, 1), 6, TINT)
k.box(-.08, .08, .1, .36, .9, .97, 0x3a2a24, b=.02); k.tube((-.27, -.36, 1.0), (.27, -.36, 1.0), .016, .016, 0xb9b4b8, 5); k.box(-.17, .17, -.8, -.5, .72, .95, 0xa08a70)
k = K('rail'); [k.tube((x, 0, 0), (x, 0, .8), .055, .055, 0xf3ead9, 7) for x in (-1.4, 1.4)]; k.box(-1.5, 1.5, -.05, .05, .5, .78, 0xf3ead9, b=.03); k.box(-1.5, 1.5, -.06, -.05, .6, .67, 0xe8a03a)
k = K('hedge'); [k.blob((-1.25 + i * .5, 0, .5), (.4, .36, .52), (0x55803f, 0x628f47, 0x4e763c)[i % 3], 7, 5, lump=.12, seed=i, low=.55) for i in range(6)]
k = K('wall'); k.box(-1, 1, -.09, .09, 0, 1.75, 0xbfb1a8, skip='td'); [k.box(-1, 1, -.095, .095, i * .35 + .33, i * .35 + .35, 0x978a84, skip='tdlr') for i in range(5)]; [k.box(x, x + .02, -.095, .095, i * .35, i * .35 + .33, 0x978a84, skip='tdlr') for i in range(5) for x in ((-.5, .3) if i % 2 else (-.9, -.1, .7))]; k.box(-1, 1, -.14, .14, 1.75, 1.86, 0x8a7d7a, skip='lr'); [k.box(-.2 + j * .15, -.12 + j * .15, -.1, .1, 1.12, 1.32, 0x5a4a50, skip='td') for j in range(3)]

def car(name, L, W, H, cab, body=(1, 1, 1)):
    k = K(name); l, w = L / 2, W / 2; b = body
    k.box(-w, w, -l, l, .3, .92, b, TINT, b=.1); a0, a1 = cab
    P = [(-w * .92, a0, .9), (w * .92, a0, .9), (w * .92, a1, .9), (-w * .92, a1, .9)]; Q = [(-w * .8, a0 + .42, H), (w * .8, a0 + .42, H), (w * .8, a1 - .18, H), (-w * .8, a1 - .18, H)]
    for i in range(4): j = (i + 1) % 4; k.poly([P[i], P[j], Q[j], Q[i]], 0x37405c, cols=[sh(0x37405c, .9)] * 2 + [sh(0x8a86a8, 1)] * 2)
    k.poly(Q, b, TINT); k.box(-w * .82, w * .82, a0 + .4, a1 - .16, H - .02, H + .05, b, TINT, b=.02)
    for s in (-1, 1):
        for y in (a0 + .02, (a0 + a1) / 2, a1 - .02): k.tube((s * w * .92, y, .9), (s * w * .8, y + (.42 if y < 0 and y == a0 + .02 else 0 if y != a1 - .02 else -.18), H), .035, .035, b, 5, TINT)
        for y in (-l * .62, l * .62): k.tube((s * (w - .14), y, .31), (s * (w + .03), y, .31), .31, .31, 0x26222c, 14); k.tube((s * (w + .03), y, .31), (s * (w + .04), y, .31), .17, .15, 0xc0bcc4, 10)
        k.box(s * w * .72 - .16, s * w * .72 + .16, -l - .02, -l + .05, .58, .76, 0xfff6d0, GLOW); k.box(s * w * .78 - .1, s * w * .78 + .1, l - .05, l + .02, .6, .82, 0xff4a3a, GLOW); k.box(s * (w + .02), s * (w + .16) if s > 0 else s * w, a0 + .2, a0 + .32, .95, 1.08, b, TINT) if s > 0 else k.box(-w - .16, -w - .02, a0 + .2, a0 + .32, .95, 1.08, b, TINT)
    k.box(-w * .95, w * .95, -l - .06, -l + .1, .3, .46, 0x4a4456, b=.03); k.box(-w * .95, w * .95, l - .1, l + .06, .3, .46, 0x4a4456, b=.03); k.box(-.24, .24, -l - .08, -l - .05, .36, .5, 0xffe08a); k.box(-.3, .3, -l - .02, -l + .02, .6, .72, 0x2a2430)
car('car', 4.1, 1.75, 1.5, (-1.0, 1.55)); car('kei', 3.4, 1.55, 1.85, (-1.35, 1.6))
k = K('truck'); k.box(-1.1, 1.1, -3.4, 3.4, .55, .8, 0x4a4456); k.box(-1.1, 1.1, -3.5, -1.8, .7, 2.5, (1, 1, 1), TINT, b=.12); k.box(-.95, .95, -3.53, -3.45, 1.5, 2.25, 0x4a5678); k.box(-1.15, 1.15, -1.6, 3.5, .8, 2.9, 0xe8e2d6, b=.05); k.box(-1.17, 1.17, -1.4, 3.3, 1.7, 2.0, (1, 1, 1), TINT)
for s in (-1, 1): [k.tube((s * .85, y, .45), (s * 1.12, y, .45), .45, .45, 0x26222c, 14) for y in (-2.5, 1.2, 2.3)]; k.box(s * .75 - .18, s * .75 + .18, -3.55, -3.48, .85, 1.05, 0xfff6d0, GLOW)
k = K('container'); k.box(-1.25, 1.25, -3.05, 3.05, .02, 2.58, (.86, .86, .86), TINT, b=.05)
for i in range(18): y = -2.85 + i * .335; [k.box(s * 1.25 - .035, s * 1.25 + .035, y, y + .16, .2, 2.4, (1, 1, 1), TINT) for s in (-1, 1)]
[k.box(-1.05 + i * .33, -.88 + i * .33, -3.09, -3.03, .2, 2.4, (1, 1, 1), TINT) for i in range(7)]; [k.tube((x, -3.12, .15), (x, -3.12, 2.45), .03, .03, 0xd0ccd4, 6) for x in (-.35, .35)]; [k.box(x - .13, x + .13, y - .1, y + .1, z, z + .18, 0x4a4456) for x in (-1.16, 1.16) for y in (-2.98, 2.98) for z in (0, 2.45)]

k = K('boat'); P = [(-4.5, 0), (-3.9, -1.9), (3, -2.2), (4.8, 0), (3, 2.2), (-3.9, 1.9)]
for i in range(6): a, b = P[i], P[(i + 1) % 6]; k.poly([(a[0] * .9, a[1] * .85, -1.1), (b[0] * .9, b[1] * .85, -1.1), (*b, .0), (*a, .0)], (1, 1, 1), TINT); k.poly([(*a, 0), (*b, 0), (*b, .18), (*a, .18)], 0xf3ead9)
k.poly([(*p, .02) for p in P], 0xb98a58); [k.box(-3.6 + i * .5, -3.56 + i * .5, -1.95, 1.95, .02, .03, 0x8a6240, skip='bd') for i in range(14)]; [k.tube((x, y, 0), (x, y, .35), .16, .16, 0x2a2430, 9) for x in (-3, 0, 2.6) for y in (-2.2, 2.2)]
k = K('torii'); C = 0xd8402e
for s in (-1, 1): k.tube((s * 3.2, 0, 0), (s * 2.95, 0, 6), .3, .25, C, 12); k.tube((s * 3.2, 0, 0), (s * 3.18, 0, .5), .38, .38, 0x2a2430, 12)
k.box(-3.7, 3.7, -.16, .16, 4.7, 5.1, C, b=.04); k.box(-.25, .25, -.2, .2, 5.1, 5.9, 0x3a2a24); k.box(-.18, .18, -.23, -.2, 5.2, 5.8, 0xffcf5a, GLOW)
for a, b, za, zb in ((-4.4, -2, 6.35, 6.0), (-2, 2, 6.0, 6.0), (2, 4.4, 6.0, 6.35)):
    for w, o, h, c in ((.28, 0, .3, C), (.36, .3, .22, 0x2f2a36)): k.poly([(a, -w, za + o), (b, -w, zb + o), (b, -w, zb + o + h), (a, -w, za + o + h)], c); k.poly([(b, w, zb + o), (a, w, za + o), (a, w, za + o + h), (b, w, zb + o + h)], c); k.poly([(a, -w, za + o + h), (b, -w, zb + o + h), (b, w, zb + o + h), (a, w, za + o + h)], sh(c, 1.1)); k.poly([(a, w, za + o), (b, w, zb + o), (b, -w, zb + o), (a, -w, za + o)], sh(c, .7))
for x, s in ((-4.4, -1), (4.4, 1)): k.poly([(x, -.36, 6.35), (x, .36, 6.35), (x, .36, 6.87), (x, -.36, 6.87)][::s], 0x2f2a36)
k = K('toro'); S = 0xa8a0a0; k.lathe([(.45, 0), (.45, .15), (.22, .25), (.17, .4), (.17, 1.0), (.4, 1.15), (.4, 1.25), (.28, 1.27)], S, 8); k.box(-.26, .26, -.26, .26, 1.27, 1.7, S); [k.box(*q, 1.34, 1.62, 0xffd27a, GLOW) for q in ((-.15, .15, -.27, .27), (-.27, .27, -.15, .15))]; k.lathe([(.62, 1.7), (.6, 1.78), (.2, 2.0), (.12, 2.05), (.14, 2.15), (.02, 2.3)], S, 8)
k = K('shrine'); k.box(-6, 6, -4.5, 4.5, 0, 1.0, 0xa8a0a0); [k.box(-2, 2, -5.9 + i * .35, -4.5, 0, .25 + i * .25, 0xb8b0b0) for i in range(4)]; k.box(-4.5, 4.5, -2.8, 3.2, 1, 4.6, 0xe8dcc6); k.box(-2.0, 2.0, -2.86, -2.8, 1.1, 3.8, 0xffcf7a, GLOW)
[k.box(x, x + .06, -2.92, -2.84, 1.1, 3.8, 0x6d3f2a) for x in [-2 + i * .4 for i in range(11)]]; [k.box(-2, 2, -2.92, -2.84, z, z + .06, 0x6d3f2a) for z in (1.6, 2.2, 2.8, 3.4)]; [k.tube((x, y, 1), (x, y, 4.7), .2, .2, 0xc93a2c, 10) for x in (-5, -2.4, 2.4, 5) for y in (-3.8,)]; [k.tube((x, 3.4, 1), (x, 3.4, 4.7), .2, .2, 0xc93a2c, 10) for x in (-5, 5)]
k.box(-5.3, 5.3, -4.05, -3.6, 4.5, 4.85, 0xc93a2c); gable(k, 10, 8, 4.8, 3.2, 0xe8dcc6, NORMAL); tiled_roof(k, 11, 9, 4.8, 3.4, 0x3f6660, 1.0); k.tube((-1.9, -4.1, 4.2), (1.9, -4.1, 4.2), .17, .17, 0xe8d8a0, 10); [k.lathe([(.12, -.7), (.1, 0)], 0xe8d8a0, 7, (x, -4.1, 4.1)) for x in (-1.2, 0, 1.2)]; k.box(-.9, .9, -4.7, -4.2, 1, 1.7, 0x7a4a34, b=.03)
k = K('fox'); S = 0xe6ded6; k.box(-.4, .4, -.4, .4, 0, .9, 0xa8a0a0, b=.04); k.blob((0, .12, 1.25), (.22, .3, .38), S, 9, 6); k.blob((0, -.1, 1.5), (.17, .18, .28), S, 8, 6); k.blob((0, -.17, 1.85), (.17, .2, .17), S, 9, 6); k.tube((0, -.28, 1.82), (0, -.5, 1.77), .09, .03, S, 7); [k.tube((s * .1, -.13, 1.95), (s * .13, -.1, 2.2), .07, .01, S, 5) for s in (-1, 1)]; k.blob((0, .45, 1.5), (.12, .14, .5), S, 7, 6); k.tube((0, -.14, 1.6), (0, -.14, 1.68), .21, .2, 0xd8322f, 10)
k = K('daruma'); k.blob((0, 0, 0), (1.1, 1.1, 1.1), 0xd8302c, 16, 12, top=1.15, low=.75); k.blob((0, -.42, .22), (.72, .74, .58), 0xf6dcc0, 12, 8); [k.blob((s * .28, -1.02, .32), (.2, .12, .2), 0xffffff, 9, 6) for s in (-1, 1)]; [k.blob((s * .28, -1.12, .32), (.09, .05, .09), 0x1d1418, 7, 5) for s in (-1, 1)]; [k.box(s * .3 - .2, s * .3 + .2, -1.1, -.9, .56, .66, 0x1d1418) for s in (-1, 1)]; k.box(-.2, .2, -1.14, -1.0, -.1, -.03, 0x1d1418); [k.box(-.06 + s * .4, .02 + s * .4, -1.0, -.7, -.75, -.3, 0xffcf5a) for s in (-1, 0, 1)]
def stall(name, a, b, goods):
    k = K(name); [k.tube((x, y, 0), (x, y, 2.5), .05, .05, 0xd0ccd4, 6) for x in (-1.7, 1.7) for y in (-1, 1)]; k.box(-1.7, 1.7, -1.05, .2, .0, .95, a, b=.02); k.box(-1.8, 1.8, -1.15, .3, .95, 1.03, 0xd9b98a); k.poly([(-1.6, .9, .9), (1.6, .9, .9), (1.6, .9, 2.4), (-1.6, .9, 2.4)], 0xffd98a, GLOW)
    for i in range(12):
        x, X = -2 + i / 3, -2 + (i + 1) / 3; c = a if i % 2 else b
        for s in (-1, 1): P = [(x, s * 1.5, 2.35), (X, s * 1.5, 2.35), (X, 0, 3.1), (x, 0, 3.1)]; k.poly(P if s < 0 else P[::-1], c); k.poly(P[::-1] if s < 0 else P, sh(c, .8)); Q = [(x, s * 1.5, 2.0), (X, s * 1.5, 2.0), (X, s * 1.5, 2.35), (x, s * 1.5, 2.35)]; k.poly(Q, c); k.poly(Q[::-1], sh(c, .85))
    for i in range(10): k.blob((-1.5 + i * .33, -.8 + .3 * (i % 2), 1.16), (.13, .13, .14), goods[i % len(goods)], 7, 5)
    for x in (-1.3, 0, 1.3): k.blob((x, -1.3, 2.05), (.16, .16, .2), 0xffb45a, 9, 6, GLOW)
stall('stall0', 0xd8322f, 0xf6ead2, (0xe8442f, 0xd83a34)); stall('stall1', 0x2f5f9a, 0xf6ead2, (0xe8a04a, 0xc07a3a)); stall('stall2', 0xe89a2f, 0xf6ead2, (0xf6c8d8, 0xc8e0f6, 0xfff0b0)); stall('stall3', 0x4a8a5a, 0xf6ead2, (0x8a4a2a, 0x5a9a4a))
k = K('chochin'); k.lathe([(.09, -.34, 0x2a2430), (.12, -.3, 0x2a2430), (.24, -.2), (.29, 0), (.24, .2), (.12, .3), (.12, .3, 0x2a2430), (.08, .36, 0x2a2430)], (1, 1, 1), 10, kind=GLOW)
k.k = [64 if c == (1, 1, 1) else NORMAL for c in k.c]
k = K('mikoshi'); [k.tube((x, -4, 1.3), (x, 4, 1.3), .12, .12, 0x8a4a2a, 8) for x in (-.8, .8)]; k.box(-1.2, 1.2, -1.2, 1.2, 1.4, 1.7, 0x2a2430, b=.04); k.box(-.9, .9, -.9, .9, 1.7, 2.7, 0xe8b03a, b=.04); k.box(-.55, .55, -.93, .93, 1.8, 2.5, 0xd8322f); k.lathe([(1.75, 2.65), (1.5, 2.85), (.6, 3.4), (.2, 3.6)], 0x2f2a36, 4); k.lathe([(1.8, 2.6), (1.75, 2.68)], 0xffcf5a, 4); k.blob((0, 0, 3.75), (.2, .3, .3), 0xffcf5a, 8, 6); k.blob((0, -.3, 4.0), (.1, .16, .12), 0xffcf5a, 6, 5); [k.tube((s * .15, .1, 3.8), (s * .6, .3, 4.2), .12, .02, 0xffcf5a, 5) for s in (-1, 1)]
k = K('drum'); k.lathe([(1.35, 0), (1.62, .45), (1.62, .75), (1.35, 1.2), (1.35, 1.2, 0xf6ead2), (.02, 1.22, 0xf6ead2)], 0x9a3a28, 20); [k.blob((1.36 * math.cos(a), 1.36 * math.sin(a), z), (.06, .06, .06), 0xffcf5a, 5, 4) for z in (.12, 1.08) for a in [2 * pi * i / 18 for i in range(18)]]; k.lathe([(.55, 1.23), (.02, 1.235)], 0xd8322f, 16)
k = K('futon'); k.box(-1.6, 1.6, -1.6, 1.6, 0, .32, 0x7d8a98, b=.05); k.box(-1.5, 1.5, -1.5, 1.5, .3, .72, 0xf6f0f4, b=.18); k.box(-1.52, 1.52, -.6, 1.52, .36, .8, 0xf08a9a, b=.2); [k.blob((x, y, .8), (.22, .22, .04), 0xffffff, 8, 3) for x in (-.9, 0, .9) for y in (0, .9)]; k.box(-.7, .7, -1.35, -.8, .6, .95, 0xffffff, b=.12)
k = K('girder'); [k.box(-1.3, 1.3, -.5, .5, z, z + .08, 0xe8662f) for z in (-.34, -.08)]; k.box(-.05, .05, -.5, .5, -.3, -.05, 0xc04a20)
k = K('ball'); k.blob((0, 0, 0), (1.25, 1.25, 1.25), 0x4a4456, 16, 12, top=1.4, low=.7); k.tube((0, 0, 1.1), (0, 0, 1.6), .18, .14, 0x7d7888, 8); k.lathe([(1.27, -.12), (1.27, .12)], 0xffd23f, 16)
k = K('ride')  # メリーゴーラウンドの床 (半径7)
k.lathe([(7, -.5, 0xd84a5a), (7, 0, 0xd84a5a), (6.6, .001, 0xffd87a)], 0xd84a5a, 28)
for i in range(28): a, b = 2 * pi * i / 28, 2 * pi * (i + 1) / 28; k.poly([(0, 0, 0), (6.6 * math.cos(a), 6.6 * math.sin(a), 0), (6.6 * math.cos(b), 6.6 * math.sin(b), 0)], (0xf6ead2, 0xf0a0b0)[i // 2 % 2])
k.tube((0, 0, 0), (0, 0, 4.4), .7, .6, 0xf6ead2, 14); k.lathe([(4.6, 4.2, 0xffcf5a), (4.6, 4.5, 0xffcf5a), (.1, 6.3)], 0xd84a5a, 14); k.lathe([(.3, 4.35), (4.6, 4.2)], 0xffe6a8, 14, kind=GLOW)
for i in range(6):
    k.off = V((3.6 * math.cos(i * pi / 3), 3.6 * math.sin(i * pi / 3), 0)); k.rot = i * pi / 3; c = (0xffffff, 0xf6dcc0, 0xd8e6f6)[i % 3]
    k.tube((0, 0, 0), (0, 0, 4.3), .04, .04, 0xffcf5a, 6); k.blob((0, 0, 1.3), (.24, .6, .27), c, 9, 6); k.tube((0, -.4, 1.4), (0, -.75, 1.95), .17, .12, c, 7); k.blob((0, -.9, 1.98), (.12, .26, .13), c, 7, 5); k.box(-.05, .05, -.72, -.45, 1.5, 2.1, 0xe8606a); k.box(-.26, .26, -.18, .2, 1.45, 1.6, 0x4a6fb0, b=.03); [k.tube((s * .13, y, 1.2), (s * .15, y + q, .6), .07, .05, c, 6) for s, y, q in ((-1, -.4, -.3), (1, -.4, -.1), (-1, .4, .3), (1, .4, .1))]
k.off = V((0, 0, 0)); k.rot = 0
k = K('cart'); k.box(-.8, .8, -1.5, 1.3, .25, .55, 0x3a3040, b=.05); k.box(-.85, .85, -1.7, 1.3, .5, 1.0, 0xe8343f, b=.12); k.box(-.65, .65, -.9, 1.1, .9, 1.02, 0x3a3040); k.box(-.7, .7, .9, 1.25, .9, 1.7, 0xffd23f, b=.08); k.blob((0, -1.7, .75), (.5, .3, .25), 0xffd23f, 9, 6); [k.tube((s * .7, y, .2), (s * .85, y, .2), .2, .2, 0x9a94a0, 10) for s in (-1, 1) for y in (-1.1, .9)]
k = K('ferris'); C = 0xf3ead9  # 半径13 の観覧車の輪
for y in (-1, 1):
    for i in range(24): a, b = 2 * pi * i / 24, 2 * pi * (i + 1) / 24; k.tube((13 * math.cos(a), y, 13 * math.sin(a)), (13 * math.cos(b), y, 13 * math.sin(b)), .14, .14, C, 5, caps=False); k.blob((13 * math.cos(a), y * 1.15, 13 * math.sin(a)), (.22, .1, .22), (0xffd23f, 0xff7a8a, 0x7ad8e8)[i % 3], 6, 4, GLOW)
    for i in range(12): a = 2 * pi * i / 12; k.tube((0, y, 0), (13 * math.cos(a), y, 13 * math.sin(a)), .08, .06, C, 4, caps=False)
k.tube((0, -1.6, 0), (0, 1.6, 0), .8, .8, 0xe8343f, 12)
k = K('gondola'); k.box(-1.0, 1.0, -.9, .9, -2.4, -1.5, (1, 1, 1), TINT, b=.12); k.box(-.95, .95, -.85, .85, -1.5, -.7, 0xffe6a8, GLOW, skip='td'); k.box(-1.05, 1.05, -.95, .95, -.7, -.5, (1, 1, 1), TINT, b=.05); k.tube((0, 0, -.5), (0, 0, 0), .06, .06, 0x9a94a0, 5)
k = K('dog'); C = 0xd98a45; W = 0xfff2e0; k.blob((0, .05, .55), (.2, .42, .21), C, 10, 7, low=.85); k.blob((0, -.25, .5), (.17, .2, .2), W, 9, 6); k.blob((0, -.48, .82), (.2, .2, .19), C, 10, 7, low=.9); k.blob((0, -.64, .76), (.11, .14, .09), W, 8, 6); k.blob((0, -.77, .79), (.035, .03, .03), 0x1d1418, 6, 4); [k.blob((s * .085, -.64, .87), (.03, .02, .035), 0x1d1418, 6, 4) for s in (-1, 1)]; [k.tube((s * .11, -.45, .94), (s * .16, -.44, 1.12), .07, .01, C, 5) for s in (-1, 1)]; k.lathe([(.17, .66), (.17, .71)], 0xe8343f, 10, (0, -.36, 0)); k.blob((0, .5, .85), (.08, .17, .17), C, 8, 6); k.blob((0, .42, .95), (.05, .09, .09), W, 6, 5); k.box(-.04, .04, -.8, -.7, .62, .7, 0xf08a8a)
k = K('leg'); k.tube((0, 0, 0), (0, 0, -.36), .065, .05, 0xd98a45, 7); k.blob((0, -.03, -.37), (.065, .09, .05), 0xfff2e0, 6, 4)
k = K('crane'); C = 0xf0b030
for z in range(0, 26, 2):
    for a, b in ((-1, -1), (1, -1), (1, 1), (-1, 1)): k.box(a * .9 - .08, a * .9 + .08, b * .9 - .08, b * .9 + .08, z, z + 2, C, skip='td')
    for (a, b), (c, d) in (((-1, -1), (1, -1)), ((1, -1), (1, 1)), ((1, 1), (-1, 1)), ((-1, 1), (-1, -1))): k.tube((a * .9, b * .9, z), (c * .9, d * .9, z + 2), .05, .05, C, 4, caps=False); k.tube((a * .9, b * .9, z), (c * .9, d * .9, z), .05, .05, C, 4, caps=False)
k.box(-1, 1, -1.3, 1, 24.4, 26.4, 0xf3ead9, b=.08); k.box(-.8, .8, -1.33, -1.3, 25, 26, 0x4a5678); [k.tube((-9, s * .6, 27), (22, s * .6, 27), .09, .09, C, 5) for s in (-1, 1)]; k.tube((-9, 0, 28.3), (22, 0, 28), .09, .09, C, 5); [k.tube((-9 + i * 1.55, (-.6, .6)[i % 2], 27), (-8.2 + i * 1.55, 0, 28.2), .05, .05, C, 4, caps=False) for i in range(20)]; k.box(-9.3, -6.5, -.9, .9, 25.6, 27, 0x8d8a90); k.blob((0, 0, 28.8), (.25, .25, .25), 0xff3a2a, 8, 5, GLOW)
k = K('fountain'); S = 0xc8beb8; k.lathe([(3, 0), (3, .6), (2.7, .6), (2.65, .4, 0x7ab0c8), (.4, .42, 0x9accd8), (.35, 1.6), (1.2, 1.9), (1.1, 1.95), (.02, 1.9, 0x9accd8)], S, 18)
k = K('forklift'); k.box(-.65, .65, -1, 1.1, .3, 1.0, 0xf0a030, b=.08); k.box(-.6, .6, .5, 1.25, .5, 1.3, 0x4a4456, b=.05); [k.tube((s * .55, y, 1), (s * .55, y, 2.2), .04, .04, 0x4a4456, 5) for s in (-1, 1) for y in (-.7, .7)]; k.box(-.65, .65, -.8, .8, 2.2, 2.28, 0x4a4456); [k.box(s * .4 - .07, s * .4 + .07, -1.2, -1.08, .1, 2.6, 0x6a606c) for s in (-1, 1)]; [k.box(s * .4 - .08, s * .4 + .08, -2.2, -1.1, .12, .18, 0x9a94a0) for s in (-1, 1)]; k.box(-.7, .7, -2.2, -1.2, .2, 1.1, 0xb98a58, b=.03); [k.tube((s * .5, y, .28), (s * .72, y, .28), .28, .28, 0x26222c, 12) for s in (-1, 1) for y in (-.65, .75)]
k = K('mortar'); k.lathe([(.7, 0), (.75, .3), (.75, .3, 0xd8322f), (.7, 2.6, 0xd8322f), (.74, 2.6, 0xffcf5a), (.74, 2.8, 0xffcf5a), (.6, 2.8), (.58, .4)], 0x2a2430, 16); k.box(-1.1, 1.1, -1.1, 1.1, 0, .3, 0x8a5a3a, b=.05)
k = K('shrub'); [k.blob((math.cos(i * 2.4) * .5, math.sin(i * 2.4) * .5, .5 + .2 * (i % 3)), (.55, .55, .5), (0x4f7a44, 0x5f8a4a, 0x466e40)[i % 3], 8, 5, lump=.15, seed=i, low=.55) for i in range(6)]
k = K('rock'); k.blob((0, 0, .3), (.9, .75, .65), 0x8f8688, 7, 5, lump=.2, seed=4)
k = K('jizo'); k.lathe([(.28, 0), (.28, .1), (.22, .12), (.2, .5), (.13, .62)], 0xb0a8a4, 10); k.blob((0, 0, .75), (.15, .15, .17), 0xb8b0ac, 9, 7); k.lathe([(.24, .48), (.15, .64)], 0xd8322f, 10)

k = K('bamboo'); R = random.Random(9)
for i in range(6):
    x, y, L, h = R.uniform(-.9, .9), R.uniform(-.9, .9), R.uniform(-.09, .09), R.uniform(8, 11); c = (0x7fa04a, 0x6b9446, 0x93a852)[i % 3]
    for j in range(5): z0, z1 = h * j / 5, h * (j + 1) / 5; k.tube((x + L * z0, y + L * z0 * .5, z0), (x + L * z1, y + L * z1 * .5, z1), .085, .08, c, 6, caps=False); k.tube((x + L * z1, y + L * z1 * .5, z1 - .03), (x + L * z1, y + L * z1 * .5, z1 + .03), .1, .1, sh(c, 1.25), 6, caps=False)
    for j in range(9): a, z = R.uniform(0, 6.28), h * R.uniform(.55, 1.0); p = V((x + L * z, y + L * z * .5, z)); d = V((math.cos(a), math.sin(a), 0)); w = V((-d.y, d.x, 0)) * .28; e = p + d * R.uniform(1.0, 1.7) - V((0, 0, .5)); q = [p, p + d * .6 + w - V((0, 0, .05)), e, p + d * .6 - w - V((0, 0, .05))]; f = (0x7fa84a, 0x5f8f44, 0x9ab85a)[j % 3]; k.poly(q, f); k.poly(q[::-1], sh(f, .8))
k = K('lotus'); n = 20
for i in range(1, n): a, q = 2 * pi * i / n, 2 * pi * (i + 1) / n; A, B = (2.5 * math.cos(a), 2.5 * math.sin(a), -.02), (2.5 * math.cos(q), 2.5 * math.sin(q), -.02); c = 0x4f9a58 if i % 2 else 0x5dab62; k.poly([(0, 0, -.08), A, B], c); k.poly([(A[0], A[1], -.4), (B[0], B[1], -.4), B, A], 0x3a7a48)
[k.blob((1.5 + .22 * math.cos(i * 1.05), 1.3 + .22 * math.sin(i * 1.05), .2), (.17, .17, .26), 0xf6b0c8, 6, 5) for i in range(6)]; k.blob((1.5, 1.3, .22), (.12, .12, .14), 0xffd87a, 6, 4)
k = K('log'); k.tube((-2.6, 0, 0), (2.6, 0, 0), .55, .55, 0x7a5236, 14); [k.tube((s * 2.6, 0, 0), (s * 2.63, 0, 0), .46, .46, 0xd9b07a, 14) for s in (-1, 1)]; [k.tube((x, 0, 0), (x + .12, 0, 0), .58, .58, 0xc9a45a, 14) for x in (-1.6, 0, 1.5)]

# ---- 陰の焼きこみと書き出し ----
bpy.ops.wm.read_factory_settings(use_empty=True); binary = bytearray(); meta = {}
R = [V((math.sqrt(1 - ((i + .5) / 14) ** 2) * math.cos(i * 2.4), math.sqrt(1 - ((i + .5) / 14) ** 2) * math.sin(i * 2.4), (i + .5) / 14)) for i in range(14)]
mat = bpy.data.materials.new('town'); mat.use_nodes = True; nt = mat.node_tree; at = nt.nodes.new('ShaderNodeVertexColor'); at.layer_name = 'Col'; nt.links.new(at.outputs[0], next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED').inputs['Base Color'])
for idx, k in enumerate(KIT.values()):
    lo, hi = [min(p[i] for p in k.p) for i in range(3)], [max(p[i] for p in k.p) for i in range(3)]; size = max(hi[0] - lo[0], hi[2] - lo[2]); far = min(1.6, max(.35, size * .16))
    g = 60; o = len(k.p); ground = [V((-g, -g, 0)), V((g, -g, 0)), V((g, g, 0)), V((-g, g, 0))] if abs(lo[2]) < .06 else []
    tree_ = BVHTree.FromPolygons(k.p + ground, k.t + ([(o, o + 1, o + 2), (o, o + 2, o + 3)] if ground else [])); cen = {}
    for t in k.t:
        m = (k.p[t[0]] + k.p[t[1]] + k.p[t[2]]) / 3
        for i in t: cen.setdefault(i, m)
    col = []
    for i, (p, n) in enumerate(zip(k.p, k.n)):
        if k.k[i] == GLOW: col.append(k.c[i]); continue
        q = V((0, 0, 1)).rotation_difference(n); s = p + (cen[i] - p) * .06 + n * .012; h = 0
        for d in R:
            r = tree_.ray_cast(s, q @ d, far)
            if r[0]: h += 1 - r[3] / far
        a = 1 - .6 * min(1, h / len(R) * 1.3); c = k.c[i]; col.append((c[0] * a ** .85, c[1] * a, c[2] * a ** .9))
    sc = 32000 / max(1, *[abs(x) for x in lo + hi]); uniq = {}; vi = []; rows = []
    for p, n, c, f in zip(k.p, k.n, col, k.k):
        r = struct.pack('<3hxx4b4B', *[round(x * sc) for x in (p.x, p.z, -p.y)], *[round(x * 127) for x in (n.x, n.z, -n.y)], 0, *[max(0, min(255, round(x * 255))) for x in c], f)
        if r not in uniq: uniq[r] = len(rows); rows.append(r)
        vi.append(uniq[r])
    off = len(binary); assert len(rows) < 65536, k.name
    for r in rows: binary += r
    tri = [vi[i] for t in k.t for i in t]; binary += struct.pack('<%dH' % len(tri), *tri); binary += b'\0' * (-len(binary) % 4); meta[k.name] = [off, len(rows), len(tri), round(sc, 4)]
    me = bpy.data.meshes.new(k.name); me.from_pydata(k.p, [], k.t); ca = me.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT')
    for i, c in enumerate(col): ca.data[i].color = (*[x ** 2.2 for x in c], 1)
    me.materials.append(mat); ob = bpy.data.objects.new(k.name, me); bpy.context.scene.collection.objects.link(ob); ob.location = (idx % 10 * 16, -(idx // 10) * 18, 0)
print({n: m[2] // 3 for n, m in meta.items()}, len(binary))
with open(os.path.join(HERE, '..', 'town_kit.js'), 'w') as f: f.write('// models/build_town.py がブレンダーで作った町の部品（手で編集しない）\nwindow.KIT = ' + json.dumps({'m': meta}, separators=(',', ':')) + ';\nwindow.KIT.data = "' + base64.b64encode(bytes(binary)).decode() + '";\n')
bpy.context.preferences.filepaths.save_version = 0; bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, 'town.blend'), compress=True)
