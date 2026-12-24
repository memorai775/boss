"""帰宅RTAの登場人物をブレンダーで組み立て、ゲーム用データ(people.js)と編集用ファイル(people.blend)を書き出す。
使い方: ブレンダー5.3で `blender -b -P build_people.py`、または bpy 入りの Python で実行。
座標はブレンダーの向き（x=右, y=前, z=上）。単位はメートル。"""
import base64, json, math, os, random, struct
import bpy
from mathutils import Vector as V
from mathutils.bvhtree import BVHTree

HERE = os.path.dirname(os.path.abspath(__file__))
pi = math.pi
# ---- 骨組み（全員共通。休めの姿勢では回転なし）----
A = .22  # 腕の開き
def arm(s, d): return V((s * (.168 + math.sin(A) * d), 0, 1.345 - math.cos(A) * d))
BONES = [('hips', None, V((0, 0, .92))), ('spine', 'hips', V((0, 0, 1.03))), ('chest', 'spine', V((0, 0, 1.18))), ('neck', 'chest', V((0, 0, 1.395))), ('head', 'neck', V((0, 0, 1.46)))]
for n, s in (('L', -1), ('R', 1)):
    BONES += [('arm' + n, 'chest', arm(s, 0)), ('fore' + n, 'arm' + n, arm(s, .265)), ('hand' + n, 'fore' + n, arm(s, .505)),
              ('thigh' + n, 'hips', V((s * .088, 0, .89))), ('shin' + n, 'thigh' + n, V((s * .092, .005, .49))), ('foot' + n, 'shin' + n, V((s * .094, -.01, .085)))]
BONES += [('bag', 'chest', V((0, -.12, 1.34)))]
BONES += [('tail%d' % i, 'tail%d' % (i - 1) if i else 'chest', V((.05, -.105 - .16 * i, 1.425))) for i in range(5)]
BONES += [('pony0', 'head', V((0, -.13, 1.63))), ('pony1', 'pony0', V((0, -.19, 1.50)))]
BONES += [('eyeL', 'head', V((-.0425, .11, 1.560))), ('eyeR', 'head', V((.0425, .11, 1.560)))]  # まばたき用
BI = {b[0]: i for i, b in enumerate(BONES)}; BP = {b[0]: b[2] for b in BONES}
ENDS = {'hips': V((0, 0, 1.03)), 'spine': V((0, 0, 1.18)), 'chest': V((0, 0, 1.39)), 'neck': V((0, 0, 1.46)), 'head': V((0, 0, 1.7)), 'bag': V((0, -.2, .95)), 'pony0': BP['pony1'], 'pony1': V((0, -.2, 1.33)), 'eyeL': V((-.0425, .14, 1.560)), 'eyeR': V((.0425, .14, 1.560)), 'tail4': V((.05, -.92, 1.425))}
for n, s in (('L', -1), ('R', 1)):
    ENDS.update({'arm' + n: BP['fore' + n], 'fore' + n: BP['hand' + n], 'hand' + n: arm(s, .62), 'thigh' + n: BP['shin' + n], 'shin' + n: BP['foot' + n], 'foot' + n: V((s * .094, .14, .03))})
for i in range(4): ENDS['tail%d' % i] = BP['tail%d' % (i + 1)]

def rgb(h): return ((h >> 16 & 255) / 255, (h >> 8 & 255) / 255, (h & 255) / 255)
def mix(a, b, t): t = max(0, min(1, t)); return tuple(x + (y - x) * t for x, y in zip(a, b))
def shade(c, k): return tuple(max(0, min(1, x * k)) for x in c)
def seg_dist(p, a, b): d = b - a; t = max(0, min(1, (p - a).dot(d) / max(d.dot(d), 1e-9))); return (p - a - d * t).length
def cr(p, t):  # なめらかな補間
    n = len(p) - 1; f = min(max(t, 0), 1) * n; i = min(int(f), n - 1); f -= i
    a, b, c, d = p[max(i - 1, 0)], p[i], p[i + 1], p[min(i + 2, n)]
    return [.5 * (2 * y + (z - x) * f + (2 * x - 5 * y + 4 * z - w) * f * f + (3 * y - x - 3 * z + w) * f ** 3) for x, y, z, w in zip(a, b, c, d)]

class Model:
    def __init__(s, name): s.name, s.v, s.f, s.c, s.w, s.noao, s.headn = name, [], [], [], [], set(), 0
    def weigh(s, p, bones, sharp):
        if callable(bones): return bones(p)
        if len(bones) == 1: return {bones[0]: 1}
        d = {b: 1 / max(seg_dist(p, BP[b], ENDS[b]), .004) ** sharp for b in bones}; t = sum(d.values()); return {b: x / t for b, x in d.items()}
    def add(s, vs, fs, col, bones, sharp=5, ao=True):
        o = len(s.v)
        for i, p in enumerate(vs):
            s.v.append(V(p)); s.c.append(col(i, p) if callable(col) else col); s.w.append(s.weigh(V(p), bones, sharp))
            if not ao: s.noao.add(o + i)
        s.f += [[o + i for i in f] for f in fs]
    def tube(s, ctrl, col, bones, n=14, m=None, pw=2, hint=(1, 0, 0), warp=None, sharp=5, caps=True, loop=False):
        """ctrl: [x,y,z,横半径,奥行半径]。hint: 横方向の目安（点ごとの関数も可）"""
        m = m or (len(ctrl) - 1) * 3; rows = [cr(ctrl, i / m) for i in range(m + 1)]; pts = [V(r[:3]) for r in rows]; vs = []; info = []
        for i, r in enumerate(rows):
            a, b = pts[max(i - 1, 0)], pts[min(i + 1, m)]
            if loop and i in (0, m): a, b = pts[m - 1], pts[1]
            t = (b - a).normalized(); h = V(hint(i / m, pts[i]) if callable(hint) else hint); u = (h - t * h.dot(t)).normalized(); w = t.cross(u)
            for k in range(n):
                g = 2 * pi * k / n; c, q = math.cos(g), math.sin(g); e = 2 / pw
                x, y = math.copysign(abs(c) ** e, c), math.copysign(abs(q) ** e, q); z = warp(i / m, g) if warp else 1
                vs.append(pts[i] + u * x * max(r[3], .0006) * z + w * y * max(r[4], .0006) * z); info.append((i / m, g))
        fs = [(i * n + k, i * n + (k + 1) % n, (i + 1) * n + (k + 1) % n, (i + 1) * n + k) for i in range(m) for k in range(n)]
        if caps and not loop:
            for i, rev in ((0, 1), (m, 0)):
                vs.append(pts[i]); info.append((i / m, 0)); c = len(vs) - 1
                fs += [((c, i * n + (k + 1) % n, i * n + k) if rev else (c, i * n + k, i * n + (k + 1) % n)) for k in range(n)]
        s.add(vs, fs, (lambda i, p: col(*info[i])) if callable(col) else col, bones, sharp)
    def ball(s, c, r, col, bones, n=12, m=8):
        vs = [V((c[0] + r[0] * math.sin(pi * i / m) * math.cos(2 * pi * k / n), c[1] + r[1] * math.sin(pi * i / m) * math.sin(2 * pi * k / n), c[2] + r[2] * math.cos(pi * i / m))) for i in range(m + 1) for k in range(n)]
        s.add(vs, [(i * n + k, (i + 1) * n + k, (i + 1) * n + (k + 1) % n, i * n + (k + 1) % n) for i in range(m) for k in range(n)], col, bones)

SKIN = rgb(0xf7cba6)
HC, HR = V((0, .005, 1.578)), (.104, .114, .138)  # 頭の中心と大きさ
def head_pt(x, y, z):
    k = 1
    if z < 0: k = 1 - .40 * (-z) ** 1.9
    fx = x * k; fy = y * (1 - .16 * max(0, -z) ** 1.5) + (.10 * max(0, -z) ** 2 if y > -.3 else 0)
    if y > 0: fy = fy * .93 + .05 * math.exp(-(x / .42) ** 2 - ((z + .5) / .35) ** 2)
    if y > .5: fy += .13 * math.exp(-(x / .085) ** 2 - ((z + .30) / .10) ** 2) - .010 * math.exp(-((abs(x) - .40) / .2) ** 2 - ((z + .06) / .16) ** 2)
    if y < 0 and z < -.2: fy *= 1 - .35 * (-z - .2)
    return V((HC.x + HR[0] * fx, HC.y + HR[1] * fy, HC.z + HR[2] * z))
def scalp(az, th, r=1.0):  # az=0 が正面、th=0 が頭頂
    return head_pt(math.sin(th) * math.sin(az), math.sin(th) * math.cos(az), math.cos(th)) * 1 + (V((math.sin(th) * math.sin(az) * HR[0], math.sin(th) * math.cos(az) * HR[1], math.cos(th) * HR[2])) * (r - 1))

def head(m, skin=SKIN, eye=0x5a3320, brow=0x2b1d25, female=False, old=False, mouth='smile', brow_w=.0032, tilt=-.0022):
    n, k = 36, 26; vs = []
    for i in range(k + 1):
        for j in range(n): t, a = pi * i / k, 2 * pi * j / n; vs.append(head_pt(math.sin(t) * math.sin(a), math.sin(t) * math.cos(a), math.cos(t)))
    fs = [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(k) for j in range(n)]
    blush = rgb(0xf09a84)
    def hc(i, p):
        b = sum(math.exp(-((p.x - s * .056) / .018) ** 2 - ((p.z - 1.533) / .011) ** 2) for s in (-1, 1)) if p.y > .03 else 0
        return mix(skin, blush, b * (.55 if female else .35))
    m.add(vs, fs, hc, ['head'], ao=True); m.headn = len(vs)
    bvh = BVHTree.FromPolygons(vs, fs)
    def proj(x, z, lay): h = bvh.ray_cast(V((x, 1, z)), V((0, -1, 0))); return V((x, (h[0].y if h[0] else .1) + .0011 * lay, z))
    def disc(cx, cz, rx, rz, col, lay, top=9, grad=None, bone='head'):
        N = 18; vs = [proj(cx, cz, lay)]; 
        for q in (.5, 1):
            for j in range(N): a = 2 * pi * j / N; vs.append(proj(cx + rx * q * math.cos(a), min(cz + rz * q * math.sin(a), top), lay))
        fs = [(0, 1 + (j + 1) % N, 1 + j) for j in range(N)] + [(1 + j, 1 + (j + 1) % N, 1 + N + (j + 1) % N, 1 + N + j) for j in range(N)]
        m.add(vs, fs, (lambda i, p: mix(col, grad, (cz + rz * .5 - p.z) / rz / 1.3)) if grad else col, [bone], ao=False)
    def strip(pts, col, lay, bone='head'):  # (x, z, 太さの半分)
        vs = []
        for x, z, h in pts: vs += [proj(x, z + h, lay), proj(x, z - h, lay)]
        m.add(vs, [(2 * i, 2 * i + 1, 2 * i + 3, 2 * i + 2) if pts[0][0] > pts[1][0] else (2 * i, 2 * i + 2, 2 * i + 3, 2 * i + 1) for i in range(len(pts) - 1)], col, [bone], ao=False)
    dark = rgb(0x2a1820); ez = 1.564; rx, rz = (.0245, .0300) if female else (.0222, .0262)
    if old: rz *= .62
    for s in (-1, 1):
        eb = 'eyeL' if s < 0 else 'eyeR'; cx = s * .0425; top = ez + rz * .82
        disc(cx, ez, rx, rz, rgb(0xfffaf4), 1, top, bone=eb)
        disc(cx - s * .001, ez - .001, rx * .68, rz * .9, shade(rgb(eye), .5), 2, top, mix(rgb(eye), (1, .75, .5), .35), eb)
        disc(cx - s * .001, ez, rx * .32, rz * .45, rgb(0x170d14), 3, bone=eb)
        disc(cx - .0055, ez + rz * .36, .0048, .0058, (1, 1, 1), 4, bone=eb); disc(cx + .0055, ez - rz * .42, .0026, .003, (1, .95, .9), 4, bone=eb)
        P = [(cx + s * rx * 1.18 * u, ez + rz * .82 * math.sqrt(max(0, 1 - (u * .86) ** 2)) + (.004 * max(0, u) if female else 0), .0012 + .0024 * (.35 + .65 * (u + 1) / 2)) for u in [-1 + i / 5 for i in range(11)]]
        strip(P, dark, 4, eb)
        strip([(cx + s * rx * u, ez - rz * (1 - .2 * u * u) + .001, .0006) for u in (-.5, 0, .5, .8)], rgb(0x9a5a48), 3, eb)
        bz = ez + rz + .0105
        strip([(cx + s * .021 * u, bz + .0045 * (1 - u * u) - (.004 * u if old else -tilt * u), brow_w * (1 - .55 * abs(u))) for u in [-1 + i / 4 for i in range(9)]], rgb(brow), 2)
        e = V((s * .100, -.005, 1.556)); m.ball(e, (.012, .021, .031), shade(skin, .97), ['head']); m.ball(e + V((s * .008, .002, .002)), (.006, .012, .019), rgb(0xe09a7c), ['head'], 8, 6)
    if mouth == 'smile': strip([(.018 * u, 1.496 + .005 * u * u, .0013 * (1 - .5 * abs(u))) for u in [-1 + i / 4 for i in range(9)]], rgb(0x9a3f3a), 3)
    if mouth == 'open':
        disc(0, 1.497, .014, .0095, rgb(0x8a2f34), 2, 1.5005); disc(0, 1.4915, .008, .0035, rgb(0xe87a74), 3); strip([(.0125 * u, 1.4992, .0012) for u in (-1, 0, 1)], (1, 1, 1), 3)
    if mouth == 'shout':
        disc(0, 1.493, .019, .014, rgb(0x7a2228), 2, 1.500); strip([(.016 * u, 1.4983, .002) for u in (-1, 0, 1)], (1, 1, 1), 3)
    m.tube([(0, -.012, 1.36, .052, .050), (0, -.008, 1.41, .047, .047), (0, 0, 1.47, .047, .052), (0, .0, 1.50, .045, .05)], shade(skin, .94), ['chest', 'neck', 'head'], 14)

def hair_col(c): 
    c = rgb(c); lite = mix(c, (1, .72, .6), .30)
    return lambda th: mix(shade(c, 1.0), lite, math.exp(-((th - .82) / .13) ** 2) * .8)
def cap(m, col, front=1.02, side=1.35, back=2.15, r=1.06):
    f = hair_col(col); n, k = 32, 12; vs = []; T = []
    for i in range(k + 1):
        for j in range(n):
            a = 2 * pi * j / n; w = (1 - math.cos(a)) / 2; lim = front + (side - front) * min(1, w * 2) if w < .5 else side + (back - side) * (w * 2 - 1)
            t = lim * i / k; T.append(t); vs.append(scalp(a, t, r if i < k else 1.0))
    m.add(vs, [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(k) for j in range(n)], lambda i, p: f(T[i]), ['head'])
def lock(m, col, a0, t0, a1, t1, w=.03, lift=.05, flare=.12, r0=1.05, seg=8, bones=('head',)):
    """頭の丸みに沿う毛束。(a0,t0)から(a1,t1)へ流れ、先はとがる"""
    f = hair_col(col); ctrl = []; 
    for i in range(7):
        t = i / 6; p = scalp(a0 + (a1 - a0) * t ** 1.15, t0 + (t1 - t0) * t, r0 + lift * math.sin(pi * min(1, t * 1.2)) + flare * t ** 2.4)
        q = (1 - t ** 2.6) ** .8 * (.55 + .45 * min(1, t * 3)); ctrl.append((*p, w * q, w * .42 * q))
    def h(t, p): d = p - HC; d.normalize(); tan = V((math.cos(a0 + (a1 - a0) * t), -math.sin(a0 + (a1 - a0) * t), 0)); return tan
    m.tube(ctrl, lambda t, g: shade(f(t0 + (t1 - t0) * t), .86 + .22 * t), list(bones), seg, 9, hint=h)
def short_hair(m, col, seed=1, spiky=1.0, fringe=1.0, part=0):
    R = random.Random(seed); cap(m, col)
    for ring, (t0, cnt, d) in enumerate(((.10, 11, .85), (.45, 15, .95), (.95, 17, .9))):
        for i in range(cnt):
            a = 2 * pi * (i + .5 * (ring % 2)) / cnt + R.uniform(-.1, .1); w = (1 - math.cos(a)) / 2
            lim = 1.20 if w < .16 else (1.62 if w < .55 else 2.28); t1 = min(t0 + d + R.uniform(-.1, .15), lim)
            if t1 - t0 < .3: continue
            lock(m, col, a, t0, a + R.uniform(.12, .42) * (1 if part == 0 else part), t1, R.uniform(.03, .04), .045, R.uniform(.08, .26) * spiky)
    for i in range(7):  # 前髪
        u = -1 + i / 3; lock(m, col, u * .55 + .12, .55, u * .78 + .16 * R.uniform(.4, 1.4), (1.36 + .10 * abs(u) + R.uniform(-.05, .05)) * fringe, .031, .05, .05)
    for s in (-1, 1): lock(m, col, s * 1.3, .9, s * 1.36, 1.98, .022, .03, .02)
    if spiky > .8:
        for a in (-.5, .5, 2.6): lock(m, col, a, .05, a + .6, .75, .02, .10, .55)

# ---- 服と体 ----
def folds(amp, n, ph=0, lo=.0, hi=1.0): return lambda t, g: 1 + amp * math.sin(n * g + ph + t * 5) * max(0, min(1, (t - lo) / max(hi - lo, .01)))
def coat_w(p):
    t = max(0, min(1, (.94 - p.z) / .14)) * .85; q = 1 / (1 + math.exp(-p.x / .03)); base = {b: 1 / max(seg_dist(p, BP[b], ENDS[b]), .004) ** 4 for b in ('hips', 'spine', 'chest')}
    k = sum(base.values()); out = {b: v / k * (1 - t) for b, v in base.items()}; out['thighL'] = t * (1 - q); out['thighR'] = t * q; return out
def torso(m, col, w=1, hem=.80, belly=0, flare=0, trim=None, d=1, tuck=False):
    c = rgb(col)
    ctrl = [(0, 0, 1.418, .060 * w, .058), (0, -.005, 1.400, .112 * w, .074 * d), (0, -.006, 1.364, .166 * w, .092 * d), (0, 0, 1.27, .182 * w, .116 * d), (0, .004, 1.17, .172 * w, .115 * d + belly * .5), (0, .004, 1.05, .155 * w, .104 * d + belly), (0, 0, .94, .162 * w, .114 * d + belly * .7), (0, 0, hem, .176 * w + flare, .124 * d + flare)]
    if tuck: ctrl = ctrl[:6] + [(0, 0, .985, .128 * w, .086 * d)]
    m.tube(ctrl, lambda t, g: shade(c, 1.04 - .1 * t), coat_w, 26, 22, 2.35, warp=folds(.022, 7, 1, .45))
    if trim is not None: m.tube([(0, 0, hem + .026, .1765 * w + flare, .1245 * d + flare), (0, 0, hem - .004, .179 * w + flare, .127 * d + flare)], rgb(trim), coat_w, 26, 2, 2.35)
def sleeves(m, col, r=1, cuff=None, short=False, stripe=None, skin=SKIN):
    c = rgb(col); L = .20 if short else .485
    for n, s in (('L', -1), ('R', 1)):
        def P(d, a, b, dx=0): q = arm(s, d); return (q.x + s * dx, q.y, q.z, a * r, b * r)
        q = arm(s, 0); ctrl = [P(-.050, .006, .006, -.014), P(-.043, .032, .036, -.012), P(-.022, .050, .057, -.008), P(.015, .057, .064, -.002), P(.07, .056, .062), P(.16, .053, .056), P(.265, .050, .053), P(.37, .046, .048), P(L, .043, .045)]
        if short: ctrl = ctrl[:5] + [P(L, .058, .060)]
        m.tube(ctrl, lambda t, g: shade(c, 1.04 - .08 * t), ['chest', 'arm' + n, 'fore' + n], 14, 18, 2, warp=lambda t, g: 1 + .035 * math.sin(3 * g + 26 * t) * min(1, max(0, t - .38) * 5), sharp=6)
        if cuff is not None: m.tube([P(L - .028, .0455, .0475), P(L + .004, .046, .048)], rgb(cuff), ['fore' + n], 14, 2)
        if stripe is not None: m.tube([P(d, .010, .006, .058 - d * .035) for d in (.01, .1, .2, .3, .4, L - .03)], rgb(stripe), ['arm' + n, 'fore' + n], 8, 12, hint=(0, 1, 0), sharp=8)
        if short: m.tube([P(.14, .042, .043), P(.265, .036, .038), P(.38, .033, .034), P(.51, .024, .027)], skin, ['arm' + n, 'fore' + n], 12, 10, sharp=6)
        hand(m, n, s, skin)
def hand(m, n, s, skin):
    ax = (arm(s, 1) - arm(s, 0)).normalized(); o = arm(s, .485); F = V((0, 1, 0)); I = ax.cross(F) * -s; I.normalize(); I = -I if I.x * s > 0 else I
    def P(a, f, i, r, q=None): v = o + ax * a + F * f + I * i; return (*v, r, q or r)
    b = ['hand' + n]
    m.tube([P(-.02, 0, 0, .023, .020), P(.02, 0, 0, .027, .019), P(.055, .002, .002, .035, .019), P(.085, .002, .006, .033, .017), P(.095, .002, .008, .024, .011)], skin, b, 12, 9, hint=F)
    for k in range(4):
        f = .027 - k * .0175; L = (.9, 1.05, 1, .8)[k]
        m.tube([P(.078, f, .006, .0098), P(.078 + .028 * L, f, .010, .0095), P(.078 + .046 * L, f * .95, .026, .0088), P(.078 + .040 * L, f * .9, .046, .007), P(.078 + .032 * L, f * .9, .050, .002)], shade(skin, .98), b, 8, 8, hint=F)
    m.tube([P(.025, .024, .004, .012), P(.05, .042, .012, .0115), P(.078, .046, .024, .0095), P(.092, .044, .030, .003)], shade(skin, .98), b, 8, 7, hint=ax)
def trousers(m, col, r=1, stripe=None, cuff=None):
    c = rgb(col)
    m.tube([(0, 0, 1.0, .130 * r, .088 * r), (0, 0, .93, .144 * r, .100 * r), (0, -.004, .86, .150 * r, .106 * r), (0, -.004, .82, .112 * r, .086 * r)], c, coat_w, 20, 8, 2.3)
    for n, s in (('L', -1), ('R', 1)):
        x = s * .09
        m.tube([(s * .076, 0, .90, .066 * r, .084 * r), (s * .084, 0, .79, .080 * r, .092 * r), (x, .003, .65, .076 * r, .083 * r), (x, .008, .49, .062 * r, .066 * r), (x, -.004, .34, .059 * r, .064 * r), (x, -.008, .19, .055 * r, .061 * r), (x, -.008, .085, .057 * r, .066 * r)],
               lambda t, g: shade(c, 1.03 - .1 * t), lambda p, n=n: coat_w(p) if p.z > .80 else m.weigh(p, ['thigh' + n, 'shin' + n], 6), 16, 24, 2.15, warp=lambda t, g: 1 + .035 * math.sin(2 * g + 40 * t) * (max(0, t - .45) * 2), sharp=6)
        if stripe is not None: m.tube([(x + s * w, y, z, .011, .006) for w, y, z in ((.084 * r, 0, .86), (.088 * r, 0, .78), (.077 * r, .003, .65), (.063 * r, .008, .49), (.060 * r, -.004, .34), (.057 * r, -.008, .12))], rgb(stripe), ['thigh' + n, 'shin' + n], 8, 16, hint=(0, 1, 0), sharp=8)
        if cuff is not None: m.tube([(x, -.008, .112, .0585 * r, .0675 * r), (x, -.008, .080, .0585 * r, .0675 * r)], rgb(cuff), ['shin' + n], 16, 2)
def bare_legs(m, skin, sock=None, top=.30):
    for n, s in (('L', -1), ('R', 1)):
        x = s * .09; b = ['thigh' + n, 'shin' + n]
        leg = [(s * .085, 0, .86, .076, .084), (x, .002, .66, .063, .068), (x, .008, .50, .047, .050), (x, -.012, .36, .049, .054), (x, -.012, .20, .036, .040), (x, -.008, .07, .032, .037)]
        m.tube(leg, skin, b, 14, 18, sharp=6)
        if sock is not None:
            L = [cr(leg, i / 60) for i in range(61)]; L = [q for q in L if q[2] <= top][::3] + [L[-1]]
            L = [(q[0], q[1], q[2], q[3] + .005, q[4] + .005) for q in L]; L.insert(0, (*L[0][:2], L[0][2] + .004, L[0][3] - .003, L[0][4] - .003)); m.tube(L, rgb(sock), b, 14, len(L) - 1, sharp=6)
def shoes(m, up, sole=0xffffff, accent=None, low=False):
    u = rgb(up)
    for n, s in (('L', -1), ('R', 1)):
        x = s * .096; b = ['foot' + n]; h = .8 if low else 1
        m.tube([(x, -.088, .055, .020, .020), (x, -.074, .058, .037, .042 * h), (x, -.03, .062, .043, .050 * h), (x, .03, .058, .045, .044 * h), (x, .09, .045, .050, .031), (x, .14, .040, .043, .025), (x, .164, .036, .020, .014)], u, b, 14, 18, 2.4)
        m.tube([(x, -.098, .016, .018, .014), (x, -.08, .016, .043, .016), (x, .0, .016, .046, .016), (x, .09, .016, .054, .016), (x, .150, .018, .046, .015), (x, .176, .020, .020, .012)], rgb(sole), b, 14, 16, 3)
        if accent is not None:
            m.tube([(x, -.09, .066, .018, .012), (x, -.082, .072, .030, .014), (x, -.07, .072, .030, .012)], rgb(accent), b, 10, 5)
            for i in range(4): y = .025 + i * .022; z = .101 - i * .0085; m.tube([(x - .024, y, z - .010, .0045, .0035), (x, y, z, .0045, .0035), (x + .024, y, z - .010, .0045, .0035)], rgb(0xffffff), b, 6, 4, hint=(0, 1, 0))
            for e in (-1, 1): m.tube([(x + e * .044, -.045, .050, .008, .003), (x + e * .047, 0, .060, .008, .003), (x + e * .046, .045, .040, .008, .003)], rgb(accent), b, 6, 6, hint=(0, 0, 1))
def skirt(m, col, hem=.45, w=.20, pleat=0, amp=.02, hemcol=None, band=None, slim=1):
    c = rgb(col); N = pleat * 4 or 28
    def wt(p):
        t = max(0, min(1, (.90 - p.z) / .32)) * .8; r = 1 / (1 + math.exp(-p.x / .035)); return {'hips': 1 - t, 'thighL': t * (1 - r), 'thighR': t * r}
    m.tube([(0, 0, 1.045, .150 * slim, .107 * slim), (0, 0, .95, .164 * slim, .120 * slim), (0, 0, .84, .180 * slim, .137 * slim), (0, 0, (.84 + hem) / 2, (.178 + w) / 2 + .006, .150 + (w - .178) / 2), (0, 0, hem, w, w * .86)],
           lambda t, g: shade(rgb(hemcol) if hemcol and .86 < t < .95 else c, 1 + (.13 * math.sin(pleat * g) if pleat else 0) - .1 * t), wt, N, 32, 2.1,
           warp=lambda t, g: 1 + (.035 * t * math.sin(pleat * g) if pleat else amp * t * math.sin(7 * g + 1)), caps=False)
    if slim == 1: m.tube([(0, .002, 1.062, .1485, .106), (0, .002, 1.035, .1545, .1115)], shade(c, .8), ['spine', 'hips'], 26, 2, 2.2)
    m.tube([(0, 0, hem + .01, w * .97, w * .83), (0, 0, .86, .165, .12)], shade(c, .5), wt, 20, 6, caps=False)
def buttons(m, col, zs, y=.116, x=0, r=.0085, d=1):
    for z in zs: m.ball((x, y * d - max(0, z - 1.27) * .20 + .004, z), (r, .005, r), rgb(col), ['spine', 'chest'] if z > 1.03 else ['hips', 'spine'], 8, 5)
def front(z, w=0): return .1205 - max(0, z - 1.27) * .22 - max(0, 1.17 - z) * .06
def placket(m, pts, col, bones=('hips', 'spine', 'chest'), th=.004): m.tube([(x, y, z, w, th) for x, y, z, w in pts], rgb(col), list(bones), 8, 12, 3)
def ring(m, z, rx, ry, a, b, col, bones, tilt=0, y=0, n=20):
    m.tube([(rx * math.sin(q), y + ry * math.cos(q), z + tilt * math.cos(q), a, b) for q in [2 * pi * i / n for i in range(n + 1)]], rgb(col) if isinstance(col, int) else col, bones, 10, n * 1, hint=(0, 0, 1), loop=True)

def hero():
    m = Model('hero'); head(m, eye=0x7a4a28, mouth='open'); short_hair(m, 0x3a2430, 3, 1.15)
    K = 0x2c3966; torso(m, K, 1, .79, trim=0x232d52); sleeves(m, K, 1, 0xe8e2da); trousers(m, 0x252c4a, .95); shoes(m, 0xf4f1ec, 0xffffff, 0xe8343f)
    ring(m, 1.418, .062, .060, .020, .007, 0x222b4e, ['chest', 'neck']); ring(m, 1.436, .056, .055, .010, .004, 0xffffff, ['neck'])
    placket(m, [(0, front(1.37) - .012, 1.37, .010), (0, front(1.27) + .001, 1.27, .011), (0, .1215, 1.12, .011), (0, .119, .95, .011), (0, .127, .80, .011)], 0x222b4e)
    buttons(m, 0xffcf4a, (1.34, 1.24, 1.14, 1.04, .94), .125)
    for s in (-1, 1): placket(m, [(s * .115, .100, .915, .034), (s * .115, .101, .895, .034)], 0x222b4e, ('hips',), .009)
    placket(m, [(-.085, .112, 1.245, .03), (-.085, .114, 1.232, .03)], 0x222b4e, ('chest',), .008)
    # マフラー
    red, dk = rgb(0xe8343f), rgb(0xb01f30)
    knit = lambda t, g: shade(red, .93 + .1 * math.sin(t * 150))
    ring(m, 1.432, .088, .086, .036, .024, knit, ['chest', 'neck'], -.010, 0, 24); ring(m, 1.462, .082, .080, .028, .021, knit, ['neck'], -.012, .002, 24)
    m.ball((.05, -.092, 1.44), (.034, .026, .034), red, ['chest', 'neck'])
    T = ['chest'] + ['tail%d' % i for i in range(5)]
    for dx, dz, L in ((0, 0, .80), (.045, -.022, .62)):
        m.tube([(.05 + dx * min(1, i / 2), -.10 - L * i / 6, 1.428 + dz, .030 + .026 * min(1, i / 2), .011) for i in range(7)], lambda t, g: (rgb(0xfff0dc) if .80 < t < .85 or .90 < t < .95 else shade(red, .95 + .07 * math.sin(t * 90))), T, 10, 40, 3)
        for k in range(6): x = .05 + dx + (k - 2.5) * .018; m.tube([(x, -.10 - L, 1.428 + dz, .007, .006), (x, -.135 - L, 1.426 + dz, .006, .006), (x, -.165 - L, 1.424 + dz, .003, .003)], dk, ['tail4' if L > .7 else 'tail3'], 6, 3)
    # リュック
    B = ['bag']; c = rgb(0xb5703a); d = rgb(0x7c4522)
    m.tube([(0, -.200, .950, .110, .055), (0, -.202, .965, .142, .078), (0, -.206, 1.10, .152, .088), (0, -.202, 1.28, .146, .082), (0, -.196, 1.375, .118, .062), (0, -.194, 1.392, .070, .035)], lambda t, g: shade(c, .9 + .14 * t), B, 28, 20, 3.4)
    m.tube([(0, -.292, .985, .085, .012), (0, -.297, 1.0, .108, .026), (0, -.300, 1.09, .112, .031), (0, -.297, 1.155, .106, .024), (0, -.292, 1.168, .085, .010)], lambda t, g: shade(c, 1.12), B, 20, 12, 3.4)
    m.tube([(0, -.294, 1.158, .108, .029), (0, -.298, 1.125, .115, .037), (0, -.299, 1.10, .108, .036)], d, B, 20, 5, 3.4)
    m.tube([(0, -.204, 1.205, .1525, .0895), (0, -.204, 1.222, .1525, .0895)], rgb(0xffe9a8), B, 28, 2, 3.4)
    m.tube([(-.12, -.262, 1.30, .005, .004), (-.07, -.264, 1.352, .005, .004), (.07, -.264, 1.352, .005, .004), (.12, -.262, 1.30, .005, .004)], d, B, 6, 14, hint=(0, 1, 0))
    m.tube([(-.035, -.19, 1.385, .010, .006), (-.028, -.19, 1.418, .010, .006), (.028, -.19, 1.418, .010, .006), (.035, -.19, 1.385, .010, .006)], d, B, 8, 12, hint=(0, 1, 0))
    m.ball((0, -.336, 1.112), (.012, .006, .012), rgb(0xffcf4a), B, 10, 6)
    m.tube([(-.12, -.27, 1.17, .003, .003), (-.135, -.28, 1.13, .003, .003), (-.138, -.285, 1.10, .003, .003)], rgb(0xeeeeee), B, 6, 5); m.ball((-.138, -.288, 1.072), (.026, .020, .026), rgb(0xffd23f), B, 12, 8)
    for s in (-1, 1): m.ball((-.138 + s * .017, -.288, 1.096), (.009, .007, .011), rgb(0xffd23f), B, 8, 5)
    for s in (-1, 1): m.tube([(s * .085, -.135, 1.33, .022, .008), (s * .096, -.09, 1.402, .022, .009), (s * .102, 0, 1.418, .023, .009), (s * .104, .078, 1.372, .023, .009), (s * .112, .118, 1.26, .022, .008), (s * .135, .108, 1.12, .016, .007), (s * .172, .03, 1.02, .011, .006), (s * .150, -.12, .985, .011, .006)], d, ['chest', 'spine'], 8, 26, 3, hint=(1, 0, 0))
    return m
def teacher():
    m = Model('teacher'); sk = rgb(0xe3a678); head(m, sk, 0x2b1d1a, 0x1d1416, mouth='shout', brow_w=.0055, tilt=.0065)
    cap(m, 0x2a2226, .98, 1.42, 2.1, 1.05); R = random.Random(5)
    for i in range(46): a = R.uniform(-pi, pi); t = R.uniform(.05, .8 if abs(a) < .8 else 1.2); lock(m, 0x2a2226, a, t, a + .12, t + .30, .022, .02, .05, 1.03, 6)
    J = 0xd6382e; torso(m, J, 1.16, .84, .012, trim=0x9d2320, d=1.12); sleeves(m, J, 1.22, 0x9d2320, stripe=0xffffff, skin=sk); trousers(m, 0xc73029, 1.08, stripe=0xffffff); shoes(m, 0xffffff, 0xe8e4dc, 0x2f5fa8)
    ring(m, 1.415, .070, .064, .024, .008, 0xd6382e, ['chest', 'neck']); ring(m, 1.44, .066, .06, .004, .008, 0xffffff, ['chest', 'neck'])
    placket(m, [(0, .092, 1.40, .012), (0, .122, 1.34, .011), (0, .141, 1.24, .006), (0, .142, 1.1, .005), (0, .150, .85, .005)], 0xffffff)
    placket(m, [(-.10, .129, 1.27, .034), (-.10, .131, 1.245, .034)], 0xffffff, ('chest',), .006)
    for s in (-1, 1): m.tube([(s * .068, -.02, 1.43, .004, .004), (s * .075, .072, 1.39, .004, .004), (s * .035, .146, 1.25, .004, .004), (0, .152, 1.19, .004, .004)], rgb(0x2a4f9a), ['chest'], 6, 14)
    m.ball((0, .160, 1.175), (.014, .012, .012), rgb(0xffd23f), ['chest']); m.tube([(0, .162, 1.182, .007, .006), (.024, .162, 1.184, .007, .005)], rgb(0xffd23f), ['chest'], 8, 3, 3, hint=(0, 1, 0))
    return m
def woman():
    m = Model('woman'); h = 0x7a452c; head(m, eye=0x4a6a48, brow=0x5a3322, female=True); cap(m, h, 1.0, 1.5, 2.2)
    for i in range(15): a = -pi + 2 * pi * (i + .5) / 15; w = (1 - math.cos(a)) / 2; lock(m, h, a, .08 if w > .1 else .3, pi if a > 0 else -pi, 1.35 + .1 * w, .040, .04, .0) if w > .22 else None
    for i in range(8): u = -1 + i / 3.5; lock(m, h, u * .3 - .1, .35, u * 1.02 - .06, 1.30 + .45 * abs(u) ** 2, .033, .055, .04)
    for s in (-1, 1): lock(m, h, s * 1.15, .8, s * 1.25, 2.35, .022, .05, .06)
    m.ball((0, -.128, 1.632), (.024, .018, .024), rgb(0xe8343f), ['head'])
    for dx, k in ((0, 1), (-.02, .85), (.02, .9)): m.tube([(dx * .3, -.12, 1.632, .018, .018), (dx, -.165, 1.62, .036 * k, .032), (dx * 1.4, -.195, 1.53, .042 * k, .034), (dx * 1.8, -.190, 1.42, .030 * k, .024), (dx * 2.4, -.165, 1.34, .003, .003)], hair_col(h)(.6 + abs(dx) * 8), ['pony0', 'pony1'], 10, 14)
    torso(m, 0xf3e6d0, .9, tuck=True, d=.98); sleeves(m, 0xf3e6d0, .86, 0xe2cfae); skirt(m, 0x5b7fa6, .40, .215); bare_legs(m, SKIN, 0xffffff, .16); shoes(m, 0x8a4a3a, 0x5a3026, low=True)
    ring(m, 1.41, .062, .060, .014, .006, 0xffffff, ['chest', 'neck'])
    c = rgb(0xe8705a)  # エプロン
    m.tube([(0, .115, 1.27, .075, .006), (0, .122, 1.17, .082, .006), (0, .116, 1.05, .10, .008), (0, .124, .94, .125, .016), (0, .150, .80, .138, .022), (0, .172, .62, .150, .026), (0, .180, .55, .150, .026)], c, lambda p: {'chest': 1} if p.z > 1.1 else ({'spine': 1} if p.z > 1 else {'hips': 1 - max(0, .9 - p.z), 'thighL': max(0, .9 - p.z) / 2, 'thighR': max(0, .9 - p.z) / 2}), 18, 18, 3)
    m.tube([(0, .152, .86, .07, .02), (0, .168, .76, .066, .02)], shade(c, .85), ['hips'], 14, 5, 4)
    ring(m, 1.045, .147, .110, .012, .005, 0xd05a48, ['spine']); 
    for s in (-1, 1): m.tube([(s * .068, .112, 1.27, .010, .004), (s * .085, .075, 1.375, .010, .004), (s * .085, -.03, 1.412, .010, .004), (s * .03, -.121, 1.25, .010, .004), (0, -.122, 1.06, .010, .004)], c, ['chest', 'spine'], 6, 18); m.ball((s * .04, -.125, 1.045), (.036, .012, .022), c, ['spine'])
    basket(m, 'R', 1, 0xf6ead2, True); return m
def basket(m, n, s, col, leek=False):
    o = arm(s, .60); b = ['hand' + n]; c = rgb(col); x, z = o.x + .01 * s, o.z
    for y in (-.05, .05): m.tube([(x, y * 1.3, z - .16, .007, .004), (x, y * .8, z - .03, .007, .004), (x, 0, z, .007, .004)], shade(c, .8), b, 6, 7)
    m.tube([(x, 0, z - .15, .050, .110), (x, 0, z - .16, .054, .116), (x, 0, z - .27, .058, .122), (x, 0, z - .37, .050, .108)], c, b, 18, 8, 3.2)
    if leek:
        for i, y in enumerate((.05, .075)): m.tube([(x, y, z - .24, .010, .010), (x, y + .02, z - .08, .010, .010), (x, y + .05, z + .02, .013, .009), (x + .01, y + .09, z + .10, .003, .003)], lambda t, g: mix(rgb(0xfaf6e6), rgb(0x5a9a4a), (t - .35) * 3), b, 8, 10)
        m.ball((x, -.04, z - .15), (.032, .034, .034), rgb(0xe8442f), b, 12, 8)
def granny():
    m = Model('granny'); h = 0xcfc8cc; head(m, rgb(0xf0c4a2), 0x4a3a34, 0xa8a0a4, True, True); cap(m, h, 1.0, 1.5, 2.15)
    for i in range(18):
        a = -pi + 2 * pi * (i + .5) / 18; w = (1 - math.cos(a)) / 2; lock(m, h, a, (1.18 if w < .3 else 1.55 if w < .6 else 2.1), a * .6 + (pi if a > 0 else -pi) * .4, .30, .034, .05, 0)
    m.ball((0, -.055, 1.735), (.050, .050, .042), rgb(h), ['head'], 16, 10); ring(m, 1.722, .040, .040, .012, .012, 0xb8b0b6, ['head'], 0, -.055, 16); m.tube([(-.085, -.05, 1.745, .003, .003), (.085, -.06, 1.755, .003, .003)], rgb(0xc7402f), ['head'], 6, 2, hint=(0, 1, 0)); m.ball((.088, -.06, 1.755), (.011, .011, .011), rgb(0xe8343f), ['head'], 8, 6)
    for s in (-1, 1): m.tube([(s * .0425 + .024 * math.cos(q), .1235 - .010 * abs(math.cos(q)) * (1 if math.cos(q) * s > 0 else 0), 1.560 + .020 * math.sin(q), .0018, .0018) for q in [2 * pi * i / 14 for i in range(15)]], rgb(0x6a4a3a), ['head'], 5, 14, hint=(0, 1, 0), loop=True); m.tube([(s * .066, .112, 1.562, .002, .002), (s * .095, .06, 1.564, .002, .002), (s * .103, -.01, 1.562, .002, .002)], rgb(0x6a4a3a), ['head'], 5, 6)
    m.tube([(-.018, .124, 1.563, .002, .002), (.018, .124, 1.563, .002, .002)], rgb(0x6a4a3a), ['head'], 5, 2, hint=(0, 1, 0))
    P = 0x8a5f9a; torso(m, P, 1.0, .82, .020, .014, 0x6d477c, 1.05); sleeves(m, P, .95, 0x6d477c, skin=rgb(0xf0c4a2)); skirt(m, 0x5a4a52, .27, .205, slim=.86); bare_legs(m, rgb(0xe8c8a8), 0xd8c8b8, .3); shoes(m, 0x4a3a3a, 0x2a2224, low=True)
    ring(m, 1.408, .068, .064, .018, .010, 0xf6ead2, ['chest', 'neck']); placket(m, [(0, .105, 1.36, .014), (0, .124, 1.27, .014), (0, .135, 1.1, .014), (0, .146, .85, .014)], 0xf6ead2); buttons(m, 0xffcf4a, (1.24, 1.13, 1.02, .92), .143)
    basket(m, 'R', 1, 0x9a6a3a, True); return m
def salaryman():
    m = Model('salaryman'); h = 0x231c24; head(m, eye=0x3a2a24, mouth='smile'); short_hair(m, h, 8, .3, .86, 1)
    S = 0x4a5266; torso(m, 0xffffff, .90, tuck=True, d=.92); torso(m, S, 1.02, .77, trim=0x3d4457, d=1.03); sleeves(m, S, 1.02, 0xffffff); trousers(m, 0x434a5e); shoes(m, 0x3a241c, 0x1d1412, low=True)
    m.tube([(0, .078, 1.40, .035, .010), (0, .112, 1.33, .040, .008), (0, .124, 1.22, .030, .006), (0, .125, 1.12, .004, .003)], (1, 1, 1), ['chest'], 10, 10, 3)
    m.tube([(0, .094, 1.398, .014, .009), (0, .108, 1.375, .009, .007), (0, .124, 1.30, .015, .006), (0, .133, 1.20, .019, .006), (0, .131, 1.12, .012, .004)], rgb(0xb5283a), ['chest', 'spine'], 8, 12, 3)
    for s in (-1, 1): m.tube([(s * .062, -.01, 1.425, .014, .007), (s * .066, .066, 1.402, .020, .006), (s * .060, .112, 1.32, .028, .006), (s * .034, .128, 1.21, .024, .006), (s * .006, .129, 1.11, .006, .004)], rgb(0x3d4457), ['chest', 'neck'], 8, 16, 3); m.tube([(s * .045, .04, 1.43, .016, .004), (s * .034, .076, 1.415, .017, .004), (s * .016, .088, 1.40, .006, .003)], (1, 1, 1), ['neck', 'chest'], 8, 7, 3)
    buttons(m, 0x20242e, (1.07, .97), .131); ring(m, 1.42, .057, .055, .014, .004, 0xffffff, ['neck'])
    o = arm(-1, .60); b = ['handL']; x, z = o.x, o.z; c = rgb(0x6a3f28)
    m.tube([(x, 0, z - .06, .034, .170), (x, 0, z - .07, .040, .182), (x, 0, z - .29, .044, .186), (x, 0, z - .30, .036, .176)], c, b, 24, 6, 6); m.tube([(x, -.045, z - .06, .007, .007), (x, -.04, z, .008, .008), (x, .04, z, .008, .008), (x, .045, z - .06, .007, .007)], shade(c, .7), b, 8, 10); m.ball((x - .042, 0, z - .11), (.006, .018, .012), rgb(0xffcf4a), b, 8, 6)
    return m
def uncle():
    m = Model('uncle'); sk = rgb(0xe8b288); head(m, sk, 0x2b1d1a, 0x8a8288, False, True, brow_w=.0055); cap(m, 0x9a9298, 1.05, 1.5, 2.15, 1.04)
    for i in range(16): a = .9 + (2 * pi - 1.8) * i / 15; lock(m, 0x9a9298, a, 1.2, a + .1, 1.72 if abs(a - pi) > 1.4 else 2.2, .026, .03, .06)
    for s in (-1, 1): m.tube([(s * .002, .124, 1.512, .003, .006), (s * .014, .121, 1.511, .006, .007), (s * .032, .110, 1.503, .002, .002)], rgb(0x9a9298), ['head'], 8, 6, hint=(0, 0, 1))
    c = rgb(0x7a6a4a); n, k = 28, 8  # ハンチング帽
    vs = [scalp(2 * pi * j / n, 1.12 * i / k, 1.14 + .10 * math.sin(pi * i / k)) + V((0, .012 * math.cos(2 * pi * j / n) * i / k, 0)) for i in range(k + 1) for j in range(n)]
    m.add(vs, [(i * n + j, i * n + (j + 1) % n, (i + 1) * n + (j + 1) % n, (i + 1) * n + j) for i in range(k) for j in range(n)], lambda i, p: shade(c, 1 + .1 * (int(p.x * 40 + 100) % 2)), ['head'])
    ring(m, HC.z + HR[2] * math.cos(1.12) * 1.12, .108, .124, .012, .007, 0x5a4c34, ['head'], 0, .008); m.tube([(0, .095, 1.648, .080, .008), (0, .135, 1.640, .076, .008), (0, .170, 1.628, .055, .006), (0, .180, 1.624, .028, .003)], shade(c, .8), ['head'], 16, 7, 2.6); m.ball((0, 0, 1.742), (.010, .010, .006), shade(c, .7), ['head'], 8, 5)
    torso(m, 0xe6e0d2, .97, tuck=True); torso(m, 0x5f7a4a, 1.05, .82, .032, trim=0x4a603a, d=1.08); sleeves(m, 0xe6e0d2, 1.05, 0xcfc8b6, skin=sk); trousers(m, 0x8a7458, 1.05); shoes(m, 0x6a4a34, 0x3a2a20, low=True)
    m.tube([(0, .070, 1.405, .032, .012), (0, .112, 1.33, .036, .010), (0, .136, 1.23, .022, .006), (0, .144, 1.16, .004, .003)], rgb(0xe6e0d2), ['chest'], 10, 9, 3); buttons(m, 0x3a2a20, (1.12, 1.03, .94), .154); ring(m, 1.415, .064, .062, .016, .007, 0xe6e0d2, ['chest', 'neck'])
    for s in (-1, 1): placket(m, [(s * .11, .128, .98, .036), (s * .11, .130, .955, .036)], 0x4a603a, ('spine', 'hips'), .010)
    return m
def girl():
    m = Model('girl'); h = 0x4a2c34; head(m, eye=0x7a3f5a, brow=0x3a2228, female=True, mouth='open'); cap(m, h, 1.0, 1.55, 2.2); R = random.Random(4)
    for i in range(26): a = -pi + 2 * pi * (i + .5) / 26; w = (1 - math.cos(a)) / 2; lock(m, h, a * .9, .12 + .3 * (i % 2), a + (-.12 if a > 0 else .12), 2.35 + R.uniform(-.06, .1), .040, .10, -.02) if w > .2 else None
    for i in range(9): u = -1 + i / 4; lock(m, h, u * .4, .3, u * .86, 1.36 + .12 * abs(u), .030, .055, .03)
    m.ball((.085, .062, 1.625), (.016, .014, .014), rgb(0xffd23f), ['head'], 10, 6)
    torso(m, 0xfaf6f0, .88, tuck=True, d=.96); sleeves(m, 0xfaf6f0, .86, 0x2c3966); skirt(m, 0x2c3966, .56, .215, 14); bare_legs(m, SKIN, 0x2a2c40, .40); shoes(m, 0x4a2c24, 0x2a1814, low=True)
    N = rgb(0x2c3966)  # セーラー襟
    m.tube([(0, -.070, 1.405, .070, .012), (0, -.102, 1.36, .105, .010), (0, -.120, 1.28, .110, .007), (0, -.122, 1.225, .110, .006)], lambda t, g: rgb(0xffffff) if .80 < t < .88 else N, ['chest'], 16, 16, 4)
    for s in (-1, 1): m.tube([(s * .070, -.05, 1.418, .026, .008), (s * .078, .03, 1.412, .030, .008), (s * .066, .092, 1.36, .030, .007), (s * .030, .124, 1.255, .020, .006), (s * .004, .126, 1.20, .004, .003)], N, ['chest'], 8, 14, 3); m.tube([(0, .130, 1.215, .010, .008), (s * .045, .132, 1.235, .024, .010), (s * .062, .128, 1.225, .018, .006)], rgb(0xe8343f), ['chest'], 8, 6, hint=(0, 0, 1)); m.tube([(0, .130, 1.21, .010, .006), (s * .024, .133, 1.15, .017, .005), (s * .032, .130, 1.10, .010, .003)], rgb(0xd02a36), ['chest', 'spine'], 8, 6, 3)
    m.ball((0, .136, 1.215), (.015, .010, .015), rgb(0xd02a36), ['chest'], 10, 6)
    o = arm(1, .60); x, z = o.x, o.z; c = rgb(0x5a3426); b = ['handR']; m.tube([(x, 0, z - .07, .036, .150), (x, 0, z - .08, .046, .165), (x, 0, z - .26, .050, .170), (x, 0, z - .275, .042, .160)], c, b, 24, 6, 5); m.tube([(x, -.05, z - .07, .007, .007), (x, -.04, z, .008, .008), (x, .04, z, .008, .008), (x, .05, z - .07, .007, .007)], shade(c, .7), b, 8, 10); m.ball((x + .046, .06, z - .13), (.010, .02, .026), rgb(0xf08aa0), b, 10, 6)
    return m

def occlude(m):  # くぼみの陰を頂点の色に焼きこむ
    tree = BVHTree.FromPolygons(m.v, m.f); R = random.Random(2); dirs = []
    for i in range(22): z = (i + .5) / 22; a = i * 2.39996; r = math.sqrt(1 - z * z); dirs.append(V((r * math.cos(a), r * math.sin(a), z)))
    return tree, dirs
def bake(m, normals):
    tree, dirs = occlude(m); out = []
    for i, (p, n) in enumerate(zip(m.v, normals)):
        if i in m.noao: out.append(m.c[i]); continue
        q = V((0, 0, 1)).rotation_difference(n); hit = 0
        for d in dirs:
            h = tree.ray_cast(p + n * .004, q @ d, .16)
            if h[0]: hit += 1 - h[3] / .16
        k = 1 - (.30 if i < m.headn else .62) * min(1, hit / len(dirs) * 1.35); c = m.c[i]; out.append((c[0] * k ** .85, c[1] * k, c[2] * k ** .92))
    return out

bpy.ops.wm.read_factory_settings(use_empty=True)
mat = bpy.data.materials.new('people'); mat.use_nodes = True; nt = mat.node_tree; at = nt.nodes.new('ShaderNodeVertexColor'); at.layer_name = 'Col'; bs = next(n for n in nt.nodes if n.type == 'BSDF_PRINCIPLED'); nt.links.new(at.outputs[0], bs.inputs['Base Color'])
binary = bytearray(); meta = {'bones': [[b[0], BI[b[1]] if b[1] else -1, *[round(x, 5) for x in (lambda q: (q.x, q.z, -q.y))(b[2] - (BP[b[1]] if b[1] else V()))]] for b in BONES], 'models': {}}
def emit(name, v, N, col, J, W, tris):
    off = len(binary); nv = len(v); tri = [i for t in tris for i in t]; assert nv < 65536
    for p in v: binary.extend(struct.pack('<3hxx', *[round(x * 8000) for x in (p.x, p.z, -p.y)]))
    for n in N: binary.extend(struct.pack('<4b', *[round(x * 127) for x in (n.x, n.z, -n.y)], 0))
    for c in col: binary.extend(struct.pack('<4B', *[max(0, min(255, round(x * 255))) for x in c], 255))
    for j in J: binary.extend(struct.pack('<4B', *j))
    for w in W: binary.extend(struct.pack('<4B', *w))
    binary.extend(struct.pack('<%dH' % len(tri), *tri)); binary.extend(b'\0' * (-len(binary) % 4))
    meta['models'][name] = [off, nv, len(tri)]; print(name, nv, len(tri) // 3)
for idx, make in enumerate((hero, teacher, woman, granny, salaryman, uncle, girl)):
    m = make(); me = bpy.data.meshes.new(m.name); me.from_pydata(m.v, [], m.f); me.validate(); me.polygons.foreach_set('use_smooth', [True] * len(me.polygons)); me.update()
    assert len(me.vertices) == len(m.v)
    N = [V(n.vector) for n in me.vertex_normals]
    # 折り返した面をそろえた後の法線は面の向き次第なので、極点のゼロ法線だけ補正
    N = [n if n.length > .5 else V((0, 0, 1)) for n in N]
    for i in range(m.headn):  # 顔の陰影をなめらかに
        d = m.v[i] - HC; N[i] = (N[i] * .3 + V((d.x, d.y, d.z * .7)).normalized() * .7).normalized()
    col = bake(m, N)
    ca = me.color_attributes.new('Col', 'FLOAT_COLOR', 'POINT')
    for i, c in enumerate(col): ca.data[i].color = (*[x ** 2.2 for x in c], 1)
    me.materials.append(mat); ob = bpy.data.objects.new(m.name, me); bpy.context.scene.collection.objects.link(ob)
    ad = bpy.data.armatures.new(m.name + '_bones'); ao = bpy.data.objects.new(m.name + '_bones', ad); bpy.context.scene.collection.objects.link(ao); bpy.context.view_layer.objects.active = ao; bpy.ops.object.mode_set(mode='EDIT')
    for b, p, h in BONES: e = ad.edit_bones.new(b); e.head = h; e.tail = ENDS[b]; e.parent = ad.edit_bones[p] if p else None
    bpy.ops.object.mode_set(mode='OBJECT'); ao.location.x = ob.location.x = 0
    for b in BI: ob.vertex_groups.new(name=b)
    J, W = [], []
    for i, w in enumerate(m.w):
        t = sorted(w.items(), key=lambda q: -q[1])[:4]; s = sum(q[1] for q in t); q = [round(x[1] / s * 255) for x in t]; q[0] += 255 - sum(q)
        J.append([BI[x[0]] for x in t] + [0] * (4 - len(t))); W.append(q + [0] * (4 - len(t)))
        for b, x in t: ob.vertex_groups[b].add([i], x / s, 'REPLACE')
    ob.parent = ao; ob.modifiers.new('bones', 'ARMATURE').object = ao; ao.location.x = idx * 1.0
    me.calc_loop_triangles(); emit(m.name, m.v, N, col, J, W, [t.vertices for t in me.loop_triangles if t.area > 1e-10])
    # 遠景用: 三角形を約4分の1に減らす
    lo = bpy.data.objects.new(m.name + '_LOD1', me.copy()); bpy.context.scene.collection.objects.link(lo)
    for b in BI: lo.vertex_groups.new(name=b)
    d = lo.modifiers.new('dec', 'DECIMATE'); d.ratio = .24
    q = lo.evaluated_get(bpy.context.evaluated_depsgraph_get()).to_mesh(); q.calc_loop_triangles(); names = list(BI); ql, qw = [], []
    for v in q.vertices:
        t = sorted(((g.group, g.weight) for g in v.groups if g.weight > 0), key=lambda x: -x[1])[:4] or [(0, 1)]; k = sum(x[1] for x in t); w = [round(x[1] / k * 255) for x in t]; w[0] += 255 - sum(w)
        ql.append([x[0] for x in t] + [0] * (4 - len(t))); qw.append(w + [0] * (4 - len(t)))
    emit(m.name + '_far', [v.co.copy() for v in q.vertices], [V(n.vector) for n in q.vertex_normals], [[max(0, x) ** (1 / 2.2) for x in c.color[:3]] for c in q.color_attributes['Col'].data], ql, qw, [t.vertices for t in q.loop_triangles if t.area > 1e-10])
    lo.location.x = idx * 1.0; lo.location.y = -2; lo.hide_render = True
with open(os.path.join(HERE, '..', 'people.js'), 'w') as f: f.write('// models/build_people.py がブレンダーで作った人物データ（手で編集しない）\nwindow.PEOPLE = ' + json.dumps(meta, separators=(',', ':')) + ';\nwindow.PEOPLE.data = "' + base64.b64encode(bytes(binary)).decode() + '";\n')
bpy.context.preferences.filepaths.save_version = 0
bpy.ops.wm.save_as_mainfile(filepath=os.path.join(HERE, 'people.blend'), compress=True)
