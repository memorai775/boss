# 魔物の 見た目を 1から 作る（形・絵・動き）。もとの 魔物の 形や 絵は 使わない
# 形は 箱の 組み合わせ。絵は 箱ごとに 色・影・模様・顔を 描く。動きは 役割（足・腕・頭・羽・しっぽ など）ごとに つける
import math
import random
import zlib

FRONT = 'front'


def hexc(h):
    if not isinstance(h, str):
        return tuple(h)
    h = h.lstrip('#')
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def shade(c, k):
    return tuple(max(0, min(255, int(v * k))) for v in c)


def mix(a, b, t):
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


class Model:
    def __init__(self, k, seed=0):
        self.k = k
        self.bones = []      # dict(name, parent, pivot, rotation, role, phase)
        self.cubes = []      # (bone, origin, size, col, deco, extra)
        self.rand = random.Random(zlib.crc32(k.encode()) ^ seed)
        self.egg = ('#888888', '#222222')

    def bone(self, name, parent=None, pivot=(0, 0, 0), rot=None, role=None, phase=0.0):
        self.bones.append(dict(name=name, parent=parent, pivot=list(pivot), rotation=rot, role=role, phase=phase))
        return name

    def box(self, bone, origin, size, col, deco=(), rot=None, pivot=None, inflate=0):
        self.cubes.append(dict(bone=bone, origin=list(origin), size=[max(0, s) for s in size], col=hexc(col) if isinstance(col, str) else col,
                               deco=list(deco), rot=rot, pivot=pivot, inflate=inflate))

    # ------------------------------------------------------------ 絵と 形を 書き出す
    def build(self):
        for c in self.cubes:
            w, h, d = (math.ceil(v) for v in c['size'])
            c['fw'], c['fh'] = max(1, 2 * (d + w)), max(1, d + h)
        area = sum(c['fw'] * c['fh'] for c in self.cubes)
        tw = 64 if area < 2600 else 128 if area < 11000 else 256
        while True:
            x = y = rowh = 0
            ok = True
            for c in sorted(self.cubes, key=lambda c: -c['fh']):
                if c['fw'] > tw:
                    ok = False
                    break
                if x + c['fw'] > tw:
                    x, y, rowh = 0, y + rowh, 0
                c['uv'] = [x, y]
                x += c['fw']
                rowh = max(rowh, c['fh'])
            th = y + rowh
            if ok and th <= tw * 2:
                break
            tw *= 2
        th = max(16, (th + 15) // 16 * 16)
        img = [[(0, 0, 0, 0)] * tw for _ in range(th)]
        for c in self.cubes:
            self.paint(img, c)
        bones = []
        for b in self.bones:
            o = {'name': b['name'], 'pivot': b['pivot']}
            if b['parent']:
                o['parent'] = b['parent']
            if b['rotation']:
                o['rotation'] = b['rotation']
            cubes = []
            for c in self.cubes:
                if c['bone'] != b['name']:
                    continue
                q = {'origin': [round(v, 3) for v in c['origin']], 'size': [round(v, 3) for v in c['size']], 'uv': c['uv']}
                if c['inflate']:
                    q['inflate'] = c['inflate']
                if c['rot']:
                    q['rotation'] = c['rot']
                    q['pivot'] = c['pivot'] or [c['origin'][i] + c['size'][i] / 2 for i in range(3)]
                cubes.append(q)
            if cubes:
                o['cubes'] = cubes
            bones.append(o)
        ext = [0, 0, 0, 0]
        for c in self.cubes:
            x0, y0, z0 = c['origin']
            x1, y1, z1 = (c['origin'][i] + c['size'][i] for i in range(3))
            ext = [max(ext[0], abs(x0), abs(x1), abs(z0), abs(z1)), max(ext[1], y1), min(ext[2], y0), 0]
        vw = round(ext[0] * 2 / 16 + 1.5, 1)
        vh = round((ext[1] - ext[2]) / 16 + 1.5, 1)
        geo = {'format_version': '1.12.0', 'minecraft:geometry': [{
            'description': {'identifier': f'geometry.tsumiki.{self.k}', 'texture_width': tw, 'texture_height': th,
                            'visible_bounds_width': vw, 'visible_bounds_height': vh, 'visible_bounds_offset': [0, vh / 2 - 0.5, 0]},
            'bones': bones}]}
        return geo, img, tw, th

    def paint(self, img, c):
        w, h, d = (math.ceil(v) for v in c['size'])
        u, v = c['uv']
        base = c['col']
        rnd = self.rand
        faces = {'up': (u + d, v, w, d, 1.12), 'down': (u + d + w, v, w, d, 0.72), 'side1': (u, v + d, d, h, 0.9),
                 FRONT: (u + d, v + d, w, h, 1.0), 'side2': (u + d + w, v + d, d, h, 0.9), 'back': (u + 2 * d + w, v + d, w, h, 0.82)}
        grad = next((x for x in c['deco'] if x[0] == 'grad'), None)
        for name, (fx, fy, fw, fh, k) in faces.items():
            for yy in range(fh):
                for xx in range(fw):
                    col = base
                    if grad and name not in ('up', 'down') and fh > 1:
                        col = mix(base, hexc(grad[1]), yy / (fh - 1))
                    kk = k * (1 + rnd.uniform(-0.06, 0.06))
                    if fw >= 3 and fh >= 3 and (xx in (0, fw - 1) or yy in (0, fh - 1)):
                        kk *= 0.86
                    self.put(img, fx + xx, fy + yy, shade(col, kk))
            for dd in c['deco']:
                self.deco(img, name, fx, fy, fw, fh, dd, k)

    @staticmethod
    def put(img, x, y, col, a=255):
        if 0 <= y < len(img) and 0 <= x < len(img[0]):
            img[y][x] = tuple(col) + (a,)

    def deco(self, img, face, fx, fy, fw, fh, dd, k):
        kind = dd[0]
        if fw <= 0 or fh <= 0:
            return
        P = lambda x, y, col: self.put(img, fx + x, fy + y, hexc(col) if isinstance(col, str) else col)  # noqa: E731
        side = face not in ('up', 'down')
        if kind in ('face', 'eyes', 'skull', 'visor', 'cyclops') and face == FRONT:
            eye = dd[1] if len(dd) > 1 else '#ffffff'
            ey = int(fh * (dd[2] if len(dd) > 2 else 0.4))
            big = fw >= 8
            if kind == 'cyclops':
                cx = fw // 2 - 1
                for x in (cx, cx + 1):
                    P(x, ey, eye)
                    P(x, ey + 1, shade(hexc(eye), 0.7))
                return
            if kind == 'visor':
                for x in range(1, fw - 1):
                    P(x, ey, '#101014')
                P(fw // 2 - 2, ey, eye); P(fw // 2 + 1, ey, eye)
                return
            xs = [max(0, fw // 4 - (1 if big else 0)), fw - fw // 4 - 1]
            for x in xs:
                if kind == 'skull':
                    for ox in range(2 if big else 1):
                        P(x + ox, ey, '#100c10'); P(x + ox, ey + 1, '#100c10')
                    P(x, ey, eye)
                else:
                    P(x, ey, eye)
                    if big:
                        P(x + (1 if x < fw // 2 else -1), ey, '#101010' if kind == 'face' else eye)
            if kind in ('face', 'skull') and fh >= 5:
                my = min(fh - 2, ey + max(2, fh // 4))
                for x in range(fw // 2 - max(1, fw // 6), fw // 2 + max(1, fw // 6)):
                    P(x, my, '#2a1414' if kind == 'face' else ('#e8e0d0' if x % 2 else '#100c10'))
        elif kind == 'band' and side:
            col, y0, hh = dd[1], dd[2], dd[3]
            for yy in range(y0, min(fh, y0 + hh)):
                for x in range(fw):
                    P(x, yy, shade(hexc(col), k))
        elif kind == 'stripes' and side:
            col, per = dd[1], dd[2]
            for yy in range(fh):
                if yy % per == 0:
                    for x in range(fw):
                        if (x + yy) % 5 != 0:
                            P(x, yy, shade(hexc(col), k))
        elif kind == 'spots':
            col, n = dd[1], dd[2]
            for _ in range(max(1, int(fw * fh * n))):
                x, y = self.rand.randrange(fw), self.rand.randrange(fh)
                P(x, y, shade(hexc(col), k))
                if fw > 4 and fh > 4 and self.rand.random() < 0.5:
                    P(min(fw - 1, x + 1), y, shade(hexc(col), k))
        elif kind == 'bark' and side:
            for x in range(0, fw, 2):
                for yy in range(fh):
                    if self.rand.random() < 0.55:
                        P(x, yy, shade(hexc(dd[1]), k))
        elif kind == 'rivets' and side and fw >= 3 and fh >= 3:
            for x, y in ((1, 1), (fw - 2, 1), (1, fh - 2), (fw - 2, fh - 2)):
                P(x, y, shade(hexc(dd[1]), k))
        elif kind == 'plate' and side:  # よろいの 光る ふち
            for x in range(fw):
                P(x, 0, shade(hexc(dd[1]), k))
            for y in range(fh):
                P(0, y, shade(hexc(dd[1]), k * 0.9))
        elif kind == 'core' and face == FRONT:  # 胸の 光る 核
            col = hexc(dd[1])
            cx, cy = fw // 2, int(fh * (dd[2] if len(dd) > 2 else 0.35))
            for y in range(cy - 1, cy + 2):
                for x in range(cx - 1, cx + 1):
                    P(x, y, col)
            P(cx - 1, cy - 1, mix(col, (255, 255, 255), 0.6))
        elif kind == 'teeth' and face == FRONT:
            for x in range(fw):
                P(x, fh - 1, '#f0ead8' if x % 2 == 0 else '#3a1010')
        elif kind == 'lock' and face == FRONT:
            cx = fw // 2
            for y in range(0, 3):
                P(cx - 1, y, '#e8c040'); P(cx, y, '#c09020')
        elif kind == 'nose' and face == FRONT:
            P(fw // 2 - 1, int(fh * 0.6), dd[1]); P(fw // 2, int(fh * 0.6), dd[1])
        elif kind == 'flame':  # 下から 上へ 明るい 炎
            for yy in range(fh):
                for x in range(fw):
                    if self.rand.random() < 0.35:
                        P(x, yy, mix(hexc(dd[1]), (255, 250, 200), 1 - yy / max(1, fh - 1)))
        elif kind == 'swirl' and side:
            for yy in range(fh):
                x = int((yy * 3 + (0 if face == FRONT else fw // 2)) % max(1, fw))
                P(x, yy, shade(hexc(dd[1]), k))
        elif kind == 'scales' and side:
            for yy in range(fh):
                for x in range(fw):
                    if (x + (yy // 2) % 2) % 3 == 0 and yy % 2 == 0:
                        P(x, yy, shade(hexc(dd[1]), k))


# ================================================================= 部品を 組み立てる 道具
def sword(m, bone, hand_x, hand_y, z0, blade='#d8dce8', length=9, guard='#c8a040', width=1):
    m.box(bone, (hand_x - 1.5, hand_y + 0.5, z0 - 1), (3, 1, 1), guard)
    m.box(bone, (hand_x - width / 2, hand_y, z0 - 1 - length), (width, 2, length), blade, [('plate', '#ffffff')])


def axe(m, bone, hand_x, hand_y, z0, head='#9aa0a8', length=10):
    m.box(bone, (hand_x - 0.5, hand_y + 0.5, z0 - length), (1, 1, length), '#6a4424')
    m.box(bone, (hand_x - 0.5, hand_y - 2, z0 - length), (1, 5, 3), head, [('plate', '#e0e4ea')])


def staff(m, bone, hand_x, hand_y, z0, orb='#c060ff', wood='#5a3a20', length=14):
    m.box(bone, (hand_x - 0.5, hand_y - 3, z0 - 1), (1, length, 1), wood)
    m.box(bone, (hand_x - 1.5, hand_y + length - 4, z0 - 2), (3, 3, 3), orb, [('core', '#ffffff', 0.4)])


def bow(m, bone, hand_x, hand_y, z0, col='#8a5a2b'):
    m.box(bone, (hand_x - 0.5, hand_y - 5, z0 - 2), (1, 12, 1), col)
    m.box(bone, (hand_x - 0.5, hand_y - 6, z0 - 1), (1, 1, 1), col)
    m.box(bone, (hand_x - 0.5, hand_y + 7, z0 - 1), (1, 1, 1), col)
    m.box(bone, (hand_x, hand_y - 5, z0 - 0.5), (0, 12, 0.5), '#e8e8e8')


def shield(m, bone, x_out, y, col='#3a6a8a', rim='#c8c8d0'):
    m.box(bone, (x_out, y, -6), (1, 10, 12), col, [('plate', rim), ('rivets', rim)])


def biped(m, *, skin, shirt, pants, hair=None, head=(8, 8, 8), body=(8, 12, 4), arm=(4, 12, 4), leg=(4, 12, 4),
          face=('face', '#ffffff'), body_deco=(), arm_col=None, leg_deco=(), head_deco=(), boots=None, robe=False):
    lw, lh, ld = leg
    bw, bh, bd = body
    aw, ah, ad = arm
    hw, hh, hd = head
    m.bone('leg_r', pivot=(-lw / 2, lh, 0), role='leg_r')
    m.bone('leg_l', pivot=(lw / 2, lh, 0), role='leg_l')
    m.bone('body', pivot=(0, lh, 0), role='body')
    m.bone('head', pivot=(0, lh + bh, 0), role='head')
    m.bone('arm_r', pivot=(-bw / 2 - aw / 2, lh + bh - 2, 0), role='arm_r')
    m.bone('arm_l', pivot=(bw / 2 + aw / 2, lh + bh - 2, 0), role='arm_l')
    lc = pants
    m.box('leg_r', (-lw, 0, -ld / 2), (lw, lh, ld), lc, list(leg_deco) + ([('band', boots, lh - 3, 3)] if boots else []))
    m.box('leg_l', (0, 0, -ld / 2), (lw, lh, ld), lc, list(leg_deco) + ([('band', boots, lh - 3, 3)] if boots else []))
    m.box('body', (-bw / 2, lh, -bd / 2), (bw, bh, bd), shirt, body_deco)
    if robe:  # すそが 広がった ローブ
        m.box('body', (-bw / 2 - 1, lh - 8, -bd / 2 - 1), (bw + 2, 9, bd + 2), robe, [('plate', shade(hexc(robe) if isinstance(robe, str) else robe, 1.3))])
    m.box('head', (-hw / 2, lh + bh, -hd / 2), (hw, hh, hd), skin, [face] + list(head_deco))
    if hair:
        m.box('head', (-hw / 2, lh + bh + hh - 2, -hd / 2), (hw, 2, hd), hair, inflate=0.3)
    ac = arm_col or skin
    m.box('arm_r', (-bw / 2 - aw, lh + bh - ah, -ad / 2), (aw, ah, ad), ac)
    m.box('arm_l', (bw / 2, lh + bh - ah, -ad / 2), (aw, ah, ad), ac)
    return dict(hand_r=(-bw / 2 - aw / 2, lh + bh - ah), hand_l=(bw / 2 + aw / 2, lh + bh - ah), top=lh + bh + hh,
                neck=lh + bh, ad=ad, bw=bw, bd=bd, hw=hw, hd=hd, hh=hh, lh=lh, bh=bh, aw=aw)


def floater(m, *, y0, body_col, head_col, face=('face', '#80ffff'), head=(7, 7, 7), body=(6, 8, 4), arm=(2, 7, 2),
            tail=True, body_deco=(), head_deco=()):
    bw, bh, bd = body
    hw, hh, hd = head
    aw, ah, ad = arm
    m.bone('root', pivot=(0, y0, 0), role='float')
    m.bone('body', 'root', pivot=(0, y0, 0))
    m.bone('head', 'root', pivot=(0, y0 + bh, 0), role='head')
    m.bone('arm_r', 'root', pivot=(-bw / 2 - aw / 2, y0 + bh - 1, 0), role='arm_r')
    m.bone('arm_l', 'root', pivot=(bw / 2 + aw / 2, y0 + bh - 1, 0), role='arm_l')
    m.box('body', (-bw / 2, y0, -bd / 2), (bw, bh, bd), body_col, body_deco)
    if tail:
        m.bone('tail', 'body', pivot=(0, y0, 0), role='tail')
        m.box('tail', (-bw / 2 + 1, y0 - 4, -bd / 2 + 0.5), (bw - 2, 4, bd - 1), body_col, [('grad', '#ffffff')])
        m.box('tail', (-1, y0 - 7, -1), (2, 3, 2), body_col)
    m.box('head', (-hw / 2, y0 + bh, -hd / 2), (hw, hh, hd), head_col, [face] + list(head_deco))
    m.box('arm_r', (-bw / 2 - aw, y0 + bh - ah, -ad / 2), (aw, ah, ad), body_col)
    m.box('arm_l', (bw / 2, y0 + bh - ah, -ad / 2), (aw, ah, ad), body_col)
    return dict(hand_r=(-bw / 2 - aw / 2, y0 + bh - ah), hand_l=(bw / 2 + aw / 2, y0 + bh - ah), top=y0 + bh + hh, neck=y0 + bh, hw=hw, hd=hd, bw=bw, bd=bd)


def wings(m, parent, y, z, col, span=8, h=7, deco=()):
    m.bone('wing_r', parent, pivot=(-1, y, z), role='wing_r')
    m.bone('wing_l', parent, pivot=(1, y, z), role='wing_l')
    m.box('wing_r', (-1 - span, y - h / 2, z), (span, h, 0), col, deco)
    m.box('wing_l', (1, y - h / 2, z), (span, h, 0), col, deco)


def quad(m, *, col, belly, head=(7, 6, 7), body=(8, 8, 16), leg=(3, 8, 3), eye='#ff40ff', deco=(), head_deco=(), tail_len=6):
    bw, bh, bl = body
    hw, hh, hd = head
    lw, lh, ld = leg
    m.bone('body', pivot=(0, lh, 0), role='body')
    m.box('body', (-bw / 2, lh, -bl / 2), (bw, bh, bl), col, list(deco) + [('grad', belly)])
    m.bone('head', pivot=(0, lh + bh - 2, -bl / 2), role='head')
    m.box('head', (-hw / 2, lh + bh - hh, -bl / 2 - hd), (hw, hh, hd), col, [('face', eye, 0.35)] + list(head_deco))
    for i, (x, z) in enumerate(((-bw / 2 + lw / 2, -bl / 2 + 2), (bw / 2 - lw / 2, -bl / 2 + 2), (-bw / 2 + lw / 2, bl / 2 - 2), (bw / 2 - lw / 2, bl / 2 - 2))):
        n = f'leg{i}'
        m.bone(n, pivot=(x, lh, z), role='leg_r' if i in (0, 3) else 'leg_l')
        m.box(n, (x - lw / 2, 0, z - ld / 2), (lw, lh, ld), shade(hexc(col), 0.8))
    m.bone('tail', 'body', pivot=(0, lh + bh - 1, bl / 2), role='tail')
    m.box('tail', (-1, lh + bh - 3, bl / 2), (2, 2, tail_len), col)
    return dict(bw=bw, bh=bh, bl=bl, lh=lh, hw=hw, hh=hh, hd=hd)


def bug(m, *, col, belly, leg_col, body=(8, 5, 8), abd=(10, 7, 12), head=(6, 5, 5), leg_len=12, eye='#ff2020', y=4, legs=4, deco=()):
    bw, bh, bl = body
    aw, ah, al = abd
    hw, hh, hd = head
    m.bone('body', pivot=(0, y, 0), role='body')
    m.box('body', (-bw / 2, y, -bl / 2), (bw, bh, bl), col, list(deco))
    m.bone('abd', 'body', pivot=(0, y + 2, bl / 2), role='tail')
    m.box('abd', (-aw / 2, y, bl / 2), (aw, ah, al), col, list(deco) + [('grad', belly)])
    m.bone('head', 'body', pivot=(0, y + bh / 2, -bl / 2), role='head')
    m.box('head', (-hw / 2, y, -bl / 2 - hd), (hw, hh, hd), col, [('eyes', eye, 0.3)])
    for i in range(legs):
        z = -bl / 2 + 1 + i * (bl - 2) / max(1, legs - 1)
        for sgn, side in ((-1, 'r'), (1, 'l')):
            n = f'sleg{i}{side}'
            m.bone(n, 'body', pivot=(sgn * bw / 2, y + bh / 2, z), rot=[0, (i - (legs - 1) / 2) * 18 * sgn, sgn * -38], role='sleg', phase=i * 90 + (0 if side == 'r' else 180))
            x0 = sgn * bw / 2 if sgn > 0 else -bw / 2 - leg_len
            m.box(n, (x0, y + bh / 2 - 1, z - 1), (leg_len, 2, 2), leg_col)
    return dict(y=y, bl=bl, al=al, ah=ah, hw=hw, hh=hh, hd=hd, bw=bw)


def dragon(m, *, col, belly, wing_col, horn='#e8e0c8', eye='#ffd020', y=6, scale=1.0):
    s = scale
    m.bone('root', pivot=(0, y, 0), role='float')
    m.bone('body', 'root', pivot=(0, y, 0))
    m.box('body', (-4 * s, y, -7 * s), (8 * s, 6 * s, 14 * s), col, [('scales', shade(hexc(col), 0.75)), ('grad', belly)])
    m.bone('neck', 'root', pivot=(0, y + 4 * s, -7 * s), rot=[-15, 0, 0])
    m.box('neck', (-2 * s, y + 2 * s, -12 * s), (4 * s, 4 * s, 6 * s), col, [('scales', shade(hexc(col), 0.75))])
    m.bone('head', 'neck', pivot=(0, y + 4 * s, -12 * s), role='head')
    m.box('head', (-3 * s, y + 2 * s, -19 * s), (6 * s, 5 * s, 7 * s), col, [('eyes', eye, 0.3)])
    m.box('head', (-2 * s, y + 1 * s, -22 * s), (4 * s, 3 * s, 4 * s), col, [('teeth',)])
    m.box('head', (-3 * s, y + 6 * s, -15 * s), (1 * s, 1 * s, 5 * s), horn, rot=[25, 0, 0])
    m.box('head', (2 * s, y + 6 * s, -15 * s), (1 * s, 1 * s, 5 * s), horn, rot=[25, 0, 0])
    for side, sgn in (('r', -1), ('l', 1)):
        w1, w2 = f'wing_{side}', f'wtip_{side}'
        m.bone(w1, 'root', pivot=(sgn * 4 * s, y + 5 * s, -3 * s), role=f'wing_{side}')
        x0 = sgn * 4 * s if sgn > 0 else -4 * s - 12 * s
        m.box(w1, (x0, y + 5 * s, -4 * s), (12 * s, 1, 10 * s), wing_col, [('band', shade(hexc(wing_col), 0.6), 0, 1)])
        m.box(w1, (x0, y + 5.5 * s, -4.5 * s), (12 * s, 1, 1), horn)
        m.bone(w2, w1, pivot=(sgn * 16 * s, y + 5 * s, -3 * s), role=f'wtip_{side}')
        x1 = sgn * 16 * s if sgn > 0 else -16 * s - 12 * s
        m.box(w2, (x1, y + 5 * s, -4 * s), (12 * s, 1, 8 * s), wing_col)
    m.bone('tail', 'root', pivot=(0, y + 3 * s, 7 * s), role='tail')
    m.box('tail', (-2 * s, y + 1 * s, 7 * s), (4 * s, 4 * s, 8 * s), col, [('scales', shade(hexc(col), 0.75))])
    m.bone('tail2', 'tail', pivot=(0, y + 3 * s, 15 * s), role='tail')
    m.box('tail2', (-1 * s, y + 2 * s, 15 * s), (2 * s, 2 * s, 9 * s), col)
    m.box('tail2', (-2 * s, y + 2.5 * s, 22 * s), (4 * s, 1, 3 * s), horn)


def blob(m, *, col, eye='#101010', deco=(), size=8, crown=None):
    m.bone('body', pivot=(0, 0, 0), role='squish')
    m.box('body', (-size / 2, 0, -size / 2), (size, size, size), col, [('face', eye, 0.35)] + list(deco))
    if crown:
        m.box('body', (-2.5, size, -2.5), (5, 2, 5), crown, [('spots', '#ff4060', 0.15)])


# ================================================================= 1体ずつの 設計
def design(k, M):
    m = Model(k)
    g = None
    if k == 'goblin':
        g = biped(m, skin='#6fbf4a', shirt='#7a5230', pants='#4a3420', head=(8, 7, 7), body=(7, 9, 4), arm=(3, 10, 3), leg=(3, 8, 3),
                  face=('face', '#ffe040'), body_deco=[('band', '#2a1a10', 6, 1)], boots='#2a1a10')
        top = g['top']
        m.box('head', (-6, top - 5, -1), (2, 2, 1), '#6fbf4a', rot=[0, 0, 25])
        m.box('head', (4, top - 5, -1), (2, 2, 1), '#6fbf4a', rot=[0, 0, -25])
        m.box('head', (-1, top - 5, -5.5), (2, 2, 2), '#5aa63a')
        sword(m, 'arm_r', *g['hand_r'], -g['ad'] / 2, length=6, blade='#a8acb4')
        m.egg = ('#6fbf4a', '#7a5230')
    elif k in ('ghost', 'pixie', 'icefairy', 'wisp'):
        C = {'ghost': ('#c8d4ea', '#e8eef8', '#40ffff'), 'pixie': ('#ff90d8', '#ffe0c0', '#40c040'),
             'icefairy': ('#a0e8ff', '#e8f8ff', '#2060ff'), 'wisp': ('#9040ff', '#d0a0ff', '#ffffff')}[k]
        small = k != 'ghost'
        g = floater(m, y0=6 if small else 10, body_col=C[0], head_col=C[1], face=('face', C[2]), head=(6, 6, 6) if small else (8, 8, 8),
                    body=(4, 6, 3) if small else (8, 10, 5), arm=(2, 5, 2) if small else (3, 8, 3), tail=k in ('ghost', 'wisp'),
                    body_deco=[('flame', '#ff60ff')] if k == 'wisp' else [('grad', '#ffffff')] if k == 'ghost' else ())
        if k == 'ghost':
            m.box('head', (-4.5, g['top'] - 9, -4.5), (9, 10, 9), '#9aa8c8', [('stripes', '#7888a8', 3)], inflate=0.2)
            m.box('head', (-3.5, g['top'] - 9, -5), (7, 7, 0.5), '#101828')
            m.box('head', (-2.5, g['top'] - 6, -5.2), (1, 1, 0.2), '#40ffff'); m.box('head', (1.5, g['top'] - 6, -5.2), (1, 1, 0.2), '#40ffff')
            sword(m, 'arm_r', *g['hand_r'], -1.5, length=8, blade='#b8c0d8')
        if k in ('pixie', 'icefairy'):
            wings(m, 'body', g['neck'] - 2, 2, '#ffd8ff' if k == 'pixie' else '#d8f8ff', span=7, h=8, deco=[('spots', '#ffffff', 0.12)])
            m.box('head', (-3.5, g['top'] - 1, -3.5), (7, 2, 7), '#ffd040' if k == 'pixie' else '#c8f0ff', inflate=0.3)
        if k == 'wisp':
            m.box('head', (-2, g['top'], -2), (4, 4, 4), '#d090ff', [('flame', '#a040ff')])
            m.box('head', (-1, g['top'] + 4, -1), (2, 3, 2), '#f0d0ff')
        m.egg = (C[0], C[2])
    elif k in ('knight', 'silverknight', 'darkknight', 'e_fire'):
        C = {'knight': ('#e8e4d8', '#9aa0aa', '#5a6070', '#c03030'), 'silverknight': ('#f0f4fa', '#d8e4f0', '#a0b0c8', '#40a0ff'),
             'darkknight': ('#302040', '#3a2a50', '#201828', '#c040ff'), 'e_fire': ('#ffb040', '#d88a20', '#8a3a10', '#ff4010')}[k]
        bone = k == 'knight'
        g = biped(m, skin=C[1], shirt=C[1], pants=C[2], arm_col=C[0] if bone else C[1], arm=(2, 12, 2) if bone else (4, 12, 4),
                  leg=(2, 12, 2) if bone else (4, 12, 4), face=('visor', C[3], 0.45),
                  body_deco=[('plate', '#ffffff'), ('rivets', '#ffffff'), ('band', '#40301a', 9, 1)], head_deco=[('plate', '#ffffff')])
        t = g['top']
        m.box('head', (-0.5, t, -3), (1, 3, 6), C[3])  # かぶとの 飾り
        if k == 'darkknight':
            m.box('head', (-6, t - 3, -1), (2, 2, 2), '#d8d0c0', rot=[0, 0, 30]); m.box('head', (4, t - 3, -1), (2, 2, 2), '#d8d0c0', rot=[0, 0, -30])
            m.box('body', (-4, 2, 2), (8, 20, 1), '#401060')
        if k == 'e_fire':
            m.box('head', (-1, t + 1, -2), (2, 4, 4), '#ffe060', [('flame', '#ff6010')])
        m.box('body', (-6, g['neck'] - 3, -3), (3, 3, 6), C[1], [('plate', '#ffffff')])
        m.box('body', (3, g['neck'] - 3, -3), (3, 3, 6), C[1], [('plate', '#ffffff')])
        sword(m, 'arm_r', *g['hand_r'], -g['ad'] / 2, length=12 if k == 'darkknight' else 10, blade='#e0e0f0' if k != 'darkknight' else '#7040a0', width=2 if k == 'darkknight' else 1)
        if k in ('knight', 'silverknight'):
            shield(m, 'arm_l', g['hand_l'][0] + g['aw'] / 2, g['hand_l'][1] + 1, '#3a6a8a' if k == 'knight' else '#e8eef8', '#c8c8d0' if k == 'knight' else '#40a0ff')
        m.egg = (C[1], C[3])
    elif k == 'mimic':
        m.bone('leg_r', pivot=(-3, 6, 0), role='leg_r'); m.bone('leg_l', pivot=(3, 6, 0), role='leg_l')
        m.box('leg_r', (-5, 0, -2), (3, 6, 3), '#5a2a20'); m.box('leg_l', (2, 0, -2), (3, 6, 3), '#5a2a20')
        m.bone('body', pivot=(0, 6, 0), role='body')
        m.box('body', (-7, 6, -7), (14, 9, 14), '#a8702a', [('band', '#d8b040', 0, 1), ('rivets', '#e8d060'), ('stripes', '#7a5020', 4)])
        m.box('body', (-6, 14, -6), (12, 1, 12), '#3a0a10')
        m.bone('head', pivot=(0, 15, 7), role='lid')
        m.box('head', (-7, 15, -7), (14, 5, 14), '#a8702a', [('band', '#d8b040', 4, 1), ('lock',), ('rivets', '#e8d060')])
        m.box('head', (-6, 14, -6.5), (12, 1, 1), '#f0ead8', [('teeth',)])
        m.box('body', (-6, 14, -6.5), (12, 1, 1), '#f0ead8', [('teeth',)])
        m.box('body', (-1.5, 14, -9), (3, 1, 5), '#e04060', rot=[-20, 0, 0])
        m.box('head', (-3, 16, -7.2), (2, 2, 0.2), '#ffe020'); m.box('head', (1, 16, -7.2), (2, 2, 0.2), '#ffe020')
        m.egg = ('#a8702a', '#3a0a10')
    elif k in ('mage', 'darkwitch', 'bogwitch'):
        C = {'mage': ('#2a1440', '#5a2a90', '#c060ff', '#3a2050'), 'darkwitch': ('#1a1020', '#40205a', '#ff40c0', '#c8b8d8'),
             'bogwitch': ('#2a4010', '#4a7a20', '#c0ff40', '#a8c080')}[k]
        g = biped(m, skin=C[3], shirt=C[1], pants=C[0], face=('face', C[2]), robe=C[1], arm_col=C[1], leg=(4, 10, 4),
                  body_deco=[('band', '#d8b040', 8, 1)], head_deco=[('nose', '#806070')] if k != 'mage' else ())
        t = g['top']
        if k == 'mage':
            m.box('head', (-4.5, t - 9, -4.5), (9, 10, 9), C[1], [('plate', '#c060ff')], inflate=0.1)
            m.box('head', (-3.5, t - 9, -4.8), (7, 6, 0.3), '#100818')
            m.box('head', (-1, t - 6, -5), (0.5, 0.5, 0.2), C[2])
            staff(m, 'arm_r', *g['hand_r'], -2, orb='#c060ff')
        else:
            m.box('head', (-6, t, -6), (12, 1, 12), C[0])
            m.box('head', (-3.5, t + 1, -3.5), (7, 4, 7), C[0], [('band', C[2], 3, 1)])
            m.box('head', (-2, t + 5, -1.5), (4, 3, 4), C[0], rot=[-15, 0, 0])
            m.box('head', (-1, t + 7, 0.5), (2, 3, 2), C[0], rot=[-30, 0, 0])
            staff(m, 'arm_r', *g['hand_r'], -2, orb=C[2], wood='#3a2a1a')
            if k == 'bogwitch':
                m.box('head', (1, t + 1, -4.5), (3, 2, 3), '#6aa030', [('eyes', '#ffe040', 0.1)])
        m.egg = (C[1], C[2])
    elif k in ('stoneguard', 'golem'):
        big = k == 'golem'
        C = ('#7a8478', '#5a6458', '#3aff90') if not big else ('#8a8a98', '#5a5a6a', '#40e0ff')
        g = biped(m, skin=C[0], shirt=C[0], pants=C[1], head=(10, 8, 8), body=(14, 12, 8), arm=(6, 16, 6), leg=(5, 10, 6),
                  face=('cyclops', C[2], 0.45), body_deco=[('spots', '#4a8a3a', 0.08), ('core', C[2], 0.35)] if not big else [('spots', '#6a6a78', 0.1), ('core', C[2], 0.35), ('plate', '#b0b0c0')],
                  head_deco=[('spots', '#4a8a3a', 0.1)])
        m.box('arm_r', (-14, 3, -4), (8, 6, 8), C[1], [('rivets', C[2])])
        m.box('arm_l', (7, 3, -4), (8, 6, 8), C[1], [('rivets', C[2])])
        m.box('head', (-6, g['top'] - 2, -2), (12, 2, 4), C[1])
        if big:
            m.box('body', (-8, 22, -5), (16, 4, 10), '#4a7a3a', [('spots', '#6aaa4a', 0.2)])
        m.egg = (C[0], C[2])
    elif k in ('warden_g', 'archer', 'icesoldier', 'e_ice', 'skrider', 'zerg', 'pharaoh', 'mummy', 'icequeen'):
        C = {'warden_g': ('#c8a060', '#2a8a9a', '#c8a040', '#40ffff'), 'archer': ('#e0d8c8', '#2a8a9a', '#c8a040', '#40ffff'),
             'icesoldier': ('#d0f0ff', '#80c8f0', '#4080c0', '#2040ff'), 'e_ice': ('#e0f4ff', '#60c0f0', '#3070b0', '#40f0ff'),
             'skrider': ('#e8e4d8', '#6a5a48', '#4a4038', '#ff3030'), 'zerg': ('#e8e0c8', '#4a2a6a', '#d8b030', '#40ffff'),
             'pharaoh': ('#e8dcb8', '#d8b030', '#2a4aa0', '#40ff60'), 'mummy': ('#e8dcb8', '#d8ccaa', '#c8bc98', '#40ff60'),
             'icequeen': ('#e8f4ff', '#a0d8ff', '#ffffff', '#2080ff')}[k]
        skel = k in ('skrider', 'zerg', 'e_ice', 'archer')
        wrap = k in ('mummy', 'pharaoh')
        g = biped(m, skin=C[0], shirt=C[1], pants=C[2], arm=(2, 12, 2) if skel else (4, 12, 4), leg=(2, 12, 2) if skel else (4, 12, 4),
                  arm_col=C[0] if skel or wrap else C[1], face=('skull' if skel else 'cyclops' if k == 'mummy' else 'face', C[3]),
                  body_deco=[('stripes', '#a89878', 2)] if wrap else [('plate', '#ffffff'), ('band', C[2], 9, 1)],
                  robe=C[1] if k in ('zerg', 'icequeen') else False, leg_deco=[('stripes', '#a89878', 2)] if wrap else ())
        t = g['top']
        if k in ('zerg', 'icequeen', 'e_ice'):  # 冠
            cc = '#e8c040' if k == 'zerg' else '#c0f0ff'
            m.box('head', (-4.5, t, -4.5), (9, 2, 9), cc, [('spots', '#ff2040' if k == 'zerg' else '#4080ff', 0.1)])
            for x in (-4, -1, 2):
                m.box('head', (x, t + 2, -4.5), (2, 3 if k != 'icequeen' else 5, 1), cc)
        if k == 'icequeen':
            m.box('head', (-4.5, t - 8, 3.5), (9, 9, 1), '#f0f8ff')
            staff(m, 'arm_r', *g['hand_r'], -2, orb='#80e0ff', wood='#c8e8ff', length=16)
        if k == 'zerg':
            m.box('body', (-5, 2, 2.5), (10, 22, 1), '#6a1a2a')
            staff(m, 'arm_r', *g['hand_r'], -2, orb='#40ffff', wood='#d8b030', length=16)
        if k == 'pharaoh':
            m.box('head', (-4.5, t - 9, -4.5), (9, 10, 9), '#d8b030', [('stripes', '#2a4aa0', 2)], inflate=0.2)
            m.box('head', (-4.5, t - 15, 3), (9, 7, 2), '#d8b030', [('stripes', '#2a4aa0', 2)])
            m.box('head', (-3.5, t - 9, -4.8), (7, 7, 0.3), '#e8dcb8', [('face', '#40ff60', 0.4)])
            m.box('head', (-0.5, t - 3, -6), (1, 2, 2), '#d8b030')
            staff(m, 'arm_r', *g['hand_r'], -2, orb='#d8b030', wood='#2a4aa0')
        if k == 'warden_g':
            m.box('head', (-4.5, t - 3, -4.5), (9, 4, 9), C[2], [('plate', '#ffe080')], inflate=0.2)
            m.box('head', (-0.5, t + 1, -4), (1, 3, 8), '#c03030')
            m.box('arm_r', (g['hand_r'][0] - 0.5, g['hand_r'][1] - 4, -17), (1, 1, 19), '#8a6a3a')
            m.box('arm_r', (g['hand_r'][0] - 1, g['hand_r'][1] - 4.5, -19), (2, 2, 3), '#e0e0f0')
        if k in ('archer', 'icesoldier', 'e_ice', 'skrider'):
            bow(m, 'arm_l', *g['hand_l'], -1, col='#a0e0ff' if k in ('icesoldier', 'e_ice') else '#8a5a2b')
        if k in ('archer', 'skrider'):
            m.box('head', (-4.5, t - 8, -4.5), (9, 9, 9), C[1], [('plate', C[2])], inflate=0.2)
            m.box('head', (-3.5, t - 7, -4.8), (7, 6, 0.3), '#100c10')
            m.box('head', (-2.5, t - 5, -5), (1, 1, 0.2), C[3]); m.box('head', (1.5, t - 5, -5), (1, 1, 0.2), C[3])
        if k == 'icesoldier':
            m.box('head', (-4.5, t - 3, -4.5), (9, 4, 9), '#80c8f0', [('plate', '#ffffff')], inflate=0.2)
            for x in (-7, 5):
                m.box('body', (x, g['neck'] - 2, -1), (2, 5, 2), '#c0f0ff', rot=[0, 0, 20 if x < 0 else -20])
        m.egg = (C[1], C[3])
    elif k == 'thunder':
        m.bone('body', pivot=(0, 4, 0), role='body')
        m.box('body', (-6, 4, -6), (12, 12, 12), '#e8d020', [('face', '#202020', 0.45), ('stripes', '#a08010', 4)])
        m.box('body', (-5, 16, -5), (10, 2, 10), '#e8d020')
        m.box('body', (-1, 18, -1), (2, 4, 2), '#5a4020')
        m.box('body', (-1.5, 22, -1.5), (3, 2, 3), '#ffffff', [('flame', '#40c0ff')])
        for i, (x, z) in enumerate(((-4, -4), (4, -4), (-4, 4), (4, 4))):
            n = f'leg{i}'
            m.bone(n, pivot=(x, 4, z), role='leg_r' if i in (0, 3) else 'leg_l')
            m.box(n, (x - 2, 0, z - 2), (4, 4, 4), '#a08010')
        m.egg = ('#e8d020', '#40c0ff')
    elif k == 'orc' or k == 'ogre':
        big = k == 'ogre'
        g = biped(m, skin='#7a9a5a' if not big else '#c06a4a', shirt='#5a3a20', pants='#4a2a18', head=(9, 8, 8), body=(12, 12, 6), arm=(5, 13, 5), leg=(5, 11, 5),
                  face=('face', '#ff3030'), body_deco=[('band', '#2a1a10', 10, 2), ('rivets', '#c8c8c8')], boots='#2a1a10')
        t = g['top']
        m.box('head', (-3, t - 7, -5), (1, 3, 1), '#f0ead8'); m.box('head', (2, t - 7, -5), (1, 3, 1), '#f0ead8')
        m.box('body', (-9, g['neck'] - 3, -4), (5, 4, 8), '#8a8a90', [('rivets', '#d0d0d8')])
        if big:
            m.box('head', (-1, t, -2), (2, 4, 2), '#e8e0c8', rot=[-15, 0, 0])
            m.box('arm_r', (g['hand_r'][0] - 1, g['hand_r'][1] - 1, -14), (2, 2, 14), '#6a4424')
            m.box('arm_r', (g['hand_r'][0] - 2.5, g['hand_r'][1] - 2.5, -20), (5, 5, 7), '#7a5434', [('rivets', '#c0c0c8')])
        else:
            axe(m, 'arm_r', *g['hand_r'], -g['ad'] / 2)
        m.egg = ('#7a9a5a' if not big else '#c06a4a', '#5a3a20')
    elif k in ('scorpion', 'e_poison'):
        sc = k == 'scorpion'
        C = ('#d8a830', '#a07818', '#8a6010') if sc else ('#2a3a20', '#60ff40', '#1a2410')
        g = bug(m, col=C[0], belly=C[1], leg_col=C[2], legs=4, deco=[('scales', shade(hexc(C[0]), 0.8))] if sc else [('spots', '#60ff40', 0.06)])
        y = g['y']
        if sc:
            m.bone('stinger', 'abd', pivot=(0, y + 6, 4 + g['al']), rot=[55, 0, 0], role='tail')
            m.box('stinger', (-1.5, y + 6, 4 + g['al']), (3, 3, 8), C[0])
            m.box('stinger', (-1, y + 7, 12 + g['al']), (2, 2, 3), '#c02020')
            for sgn, n in ((-1, 'claw_r'), (1, 'claw_l')):
                m.bone(n, 'head', pivot=(sgn * 3, y + 1, -9), role='arm_r' if sgn < 0 else 'arm_l')
                m.box(n, (sgn * 3 - (3 if sgn < 0 else 0), y, -15), (3, 3, 6), C[0])
                m.box(n, (sgn * 3 - (4 if sgn < 0 else -1), y, -18), (3, 2, 3), C[1])
        else:
            m.box('head', (-3, y + 5, -7.5), (6, 2, 3), '#e8c040', [('spots', '#ff2040', 0.2)])
            m.box('abd', (-3, y + 7, 7), (6, 1, 6), '#60ff40', [('scales', '#30a020')])
        m.egg = (C[0], C[1])
    elif k == 'silverbug':
        m.bone('body', pivot=(0, 0, 0), role='body')
        for i in range(5):
            n = f'seg{i}'
            z = -8 + i * 3.5
            m.bone(n, 'body', pivot=(0, 1, z), role='tail', phase=i * 60)
            w = 6 - abs(i - 1.5) * 1.2
            m.box(n, (-w / 2, 0, z), (w, 3 + (1 if 0 < i < 4 else 0), 3.5), '#c8d4e4', [('plate', '#ffffff'), ('rivets', '#8a9ab0')])
            m.box(n, (-w / 2 - 1, 0, z + 1), (w + 2, 1, 1), '#6a7a90')
        m.box('seg0', (-2.5, 1, -9), (5, 3, 1), '#c8d4e4', [('eyes', '#ff2040', 0.3)])
        m.box('seg0', (-2, 4, -9), (1, 0, 3), '#a0b0c8', rot=[-30, 0, 0]); m.box('seg0', (1, 4, -9), (1, 0, 3), '#a0b0c8', rot=[-30, 0, 0])
        m.egg = ('#c8d4e4', '#ff2040')
    elif k in ('firespirit', 'windspirit', 'tempest'):
        C = {'firespirit': ('#ff7010', '#ffd040', '#ffff80'), 'windspirit': ('#d8f8ff', '#a0e0f0', '#2060a0'), 'tempest': ('#8090b0', '#e0f0ff', '#ffff60')}[k]
        big = k == 'tempest'
        g = floater(m, y0=12, body_col=C[0], head_col=C[1], face=('face', C[2]), head=(8, 8, 8), body=(6, 10, 6), arm=(3, 8, 3), tail=False,
                    body_deco=[('flame', '#ffff40')] if k == 'firespirit' else [('swirl', '#ffffff')])
        m.bone('ring', 'root', pivot=(0, 10, 0), role='spin')
        n = 8 if not big else 10
        for i in range(n):
            a = 2 * math.pi * i / n
            r = 9 if not big else 12
            x, z = r * math.cos(a), r * math.sin(a)
            if k == 'firespirit':
                m.box('ring', (x - 1, 4 + (i % 2) * 6, z - 1), (2, 7, 2), '#ffb020', [('flame', '#ff4010')])
            else:
                m.box('ring', (x - 2, 2 + (i % 3) * 5, z - 0.5), (4, 1, 1), '#ffffff', rot=[0, -math.degrees(a) + 90, 0])
        if k != 'firespirit':
            m.bone('ring2', 'root', pivot=(0, 4, 0), role='spin2')
            for i in range(6):
                a = 2 * math.pi * i / 6
                m.box('ring2', (5 * math.cos(a) - 1.5, 2, 5 * math.sin(a) - 0.5), (3, 1, 1), C[1], rot=[0, -math.degrees(a) + 90, 0])
            m.box('body', (-2, 4, -2), (4, 8, 4), C[1], [('swirl', '#ffffff')])
        if big:
            for x in (-4, -1, 2):
                m.box('head', (x, g['top'], -4), (2, 4, 1), '#ffe040')
            m.box('arm_r', (g['hand_r'][0] - 0.5, g['hand_r'][1] - 6, -0.5), (1, 6, 1), '#ffff60', rot=[0, 0, 20])
            m.box('arm_l', (g['hand_l'][0] - 0.5, g['hand_l'][1] - 6, -0.5), (1, 6, 1), '#ffff60', rot=[0, 0, -20])
        m.egg = (C[0], C[2])
    elif k in ('bigslime', 'toxslime', 'goldslime'):
        C = {'bigslime': ('#50d050', None), 'toxslime': ('#a0ff30', None), 'goldslime': ('#ffd020', '#e8c040')}[k]
        blob(m, col=C[0], deco=[('spots', shade(hexc(C[0]), 1.2), 0.06)] if k != 'toxslime' else [('spots', '#40a010', 0.12)], crown=C[1])
        m.egg = (C[0], '#202020')
    elif k == 'snowman':
        m.bone('leg_r', pivot=(-2, 6, 0), role='leg_r'); m.bone('leg_l', pivot=(2, 6, 0), role='leg_l')
        m.box('leg_r', (-4, 0, -2), (3, 6, 4), '#e8f0f8'); m.box('leg_l', (1, 0, -2), (3, 6, 4), '#e8f0f8')
        m.bone('body', pivot=(0, 6, 0), role='body')
        m.box('body', (-7, 6, -6), (14, 12, 12), '#f4f8ff', [('spots', '#d0e0f0', 0.05)])
        m.box('body', (-1, 13, -6.5), (2, 2, 1), '#202028'); m.box('body', (-1, 9, -6.5), (2, 2, 1), '#202028')
        m.box('body', (-6, 17, -6), (12, 2, 12), '#c03030', [('stripes', '#ffffff', 2)])
        m.bone('head', pivot=(0, 18, 0), role='head')
        m.box('head', (-5, 18, -5), (10, 9, 10), '#f4f8ff', [('eyes', '#202028', 0.35)])
        m.box('head', (-1, 21, -9), (2, 2, 4), '#ff8020')
        m.box('head', (-4, 27, -4), (8, 5, 8), '#303038', [('band', '#c03030', 4, 1)])
        for side, x in (('arm_r', -7), ('arm_l', 7)):
            m.bone(side, pivot=(x, 15, 0), role=side)
            m.box(side, (x - 0.5 + (-9 if x < 0 else 0), 15, -0.5), (10, 1, 1), '#6a4424', rot=[0, 0, 25 if x < 0 else -25], pivot=[x, 15, 0])
        m.egg = ('#f4f8ff', '#ff8020')
    elif k == 'shroom':
        g = biped(m, skin='#f0e0c8', shirt='#e8d8b8', pants='#c8b898', head=(6, 5, 6), body=(6, 8, 4), arm=(2, 8, 2), leg=(2, 6, 3),
                  face=('face', '#202020', 0.3))
        t = g['top']
        m.box('head', (-7, t, -7), (14, 4, 14), '#e03030', [('spots', '#ffffff', 0.08)])
        m.box('head', (-5, t + 4, -5), (10, 2, 10), '#e03030', [('spots', '#ffffff', 0.1)])
        m.egg = ('#e03030', '#ffffff')
    elif k == 'treant':
        g = biped(m, skin='#6a4a2a', shirt='#6a4a2a', pants='#5a3a1a', head=(10, 10, 8), body=(12, 14, 8), arm=(4, 16, 4), leg=(5, 10, 6),
                  face=('face', '#ffe040', 0.4), body_deco=[('bark', '#4a3018')], head_deco=[('bark', '#4a3018')], leg_deco=[('bark', '#4a3018')])
        t = g['top']
        m.box('head', (-9, t - 2, -7), (18, 8, 14), '#4a8a2a', [('spots', '#80c040', 0.08)])
        m.box('head', (-6, t + 6, -5), (12, 4, 10), '#4a8a2a', [('spots', '#80c040', 0.08)])
        for side, x in (('arm_r', -1), ('arm_l', 1)):
            hx, hy = g['hand_r' if x < 0 else 'hand_l']
            m.box(side, (hx - 1 + x * 2, hy - 3, -1), (2, 5, 2), '#6a4a2a', rot=[0, 0, -30 * x])
            m.box(side, (hx - 2.5, hy + 8, -3), (5, 4, 5), '#4a8a2a', [('spots', '#80c040', 0.1)])
        m.egg = ('#6a4a2a', '#4a8a2a')
    elif k == 'shadowbeast':
        g = quad(m, col='#2a1838', belly='#140a1c', eye='#ff40ff', head=(8, 7, 8), body=(10, 9, 18), leg=(3, 9, 3),
                 deco=[('spots', '#5a2a7a', 0.05)])
        for z in range(-6, 8, 4):
            m.box('body', (-1, 9 + 9, z), (2, 3, 2), '#8a40c0', rot=[-20, 0, 0])
        m.box('head', (-3, 9 + 9 - 2, -9 - 8), (6, 3, 3), '#2a1838', [('teeth',)])
        m.box('head', (-4, 18, -12), (2, 3, 1), '#2a1838'); m.box('head', (2, 18, -12), (2, 3, 1), '#2a1838')
        m.egg = ('#2a1838', '#ff40ff')
    elif k == 'bogman':
        g = biped(m, skin='#5a7a48', shirt='#3a5a30', pants='#2a3a20', face=('face', '#c0ff40'), body_deco=[('spots', '#7aa050', 0.08)],
                  head_deco=[('spots', '#3a5a28', 0.1)])
        m.box('head', (-4.2, g['top'] - 3, -4.2), (8.4, 4, 8.4), '#4a8a30', [('stripes', '#2a5a20', 2)], inflate=0.2)
        m.box('arm_r', (g['hand_r'][0] - 0.5, g['hand_r'][1] - 2, -16), (1, 1, 18), '#6aa0a0')
        m.box('arm_r', (g['hand_r'][0] - 2, g['hand_r'][1] - 2, -18), (4, 1, 1), '#8ad0d0')
        m.egg = ('#5a7a48', '#c0ff40')
    elif k in ('wyvern', 'varga'):
        if k == 'wyvern':
            dragon(m, col='#c83018', belly='#f0a040', wing_col='#7a1810')
        else:
            dragon(m, col='#4a0808', belly='#c04010', wing_col='#2a0404', horn='#ffd060', eye='#ff2020')
        m.egg = ('#c83018', '#f0a040') if k == 'wyvern' else ('#4a0808', '#ffd060')
    else:
        raise KeyError(k)
    return m


# ================================================================= 動き
def animations(m):
    A = 'math.cos(query.modified_distance_moved * 38.17) * 50 * math.min(1, query.modified_move_speed)'
    move, idle, attack, look = {}, {}, {}, {}
    for b in m.bones:
        r, n = b['role'], b['name']
        if r == 'leg_r':
            move[n] = {'rotation': [A, 0, 0]}
        elif r == 'leg_l':
            move[n] = {'rotation': [f'-{A}', 0, 0]}
        elif r == 'arm_r':
            move[n] = {'rotation': [f'-{A} * 0.6', 0, 0]}
            idle[n] = {'rotation': [0, 0, 'math.cos(query.life_time * 60) * 3 + 3']}
            attack[n] = {'rotation': ['-math.sin(variable.attack_time * 180) * 90', 0, 0]}
        elif r == 'arm_l':
            move[n] = {'rotation': [f'{A} * 0.6', 0, 0]}
            idle[n] = {'rotation': [0, 0, '-math.cos(query.life_time * 60) * 3 - 3']}
        elif r == 'head':
            look[n] = {'rotation': ['query.target_x_rotation', 'query.target_y_rotation', 0]}
        elif r == 'body':
            idle[n] = {'position': [0, 'math.sin(query.life_time * 90) * 0.15', 0]}
        elif r == 'float':
            idle[n] = {'position': [0, 'math.sin(query.life_time * 150) * 1.2', 0]}
        elif r in ('wing_r', 'wing_l'):
            s = '' if r == 'wing_l' else '-'
            idle[n] = {'rotation': [0, f'{s}math.sin(query.life_time * 700) * 25', f'{s}math.sin(query.life_time * 700) * 30']}
        elif r in ('wtip_r', 'wtip_l'):
            s = '' if r == 'wtip_l' else '-'
            idle[n] = {'rotation': [0, 0, f'{s}math.sin(query.life_time * 700 - 40) * 25']}
        elif r == 'tail':
            idle[n] = {'rotation': [0, f"math.sin(query.life_time * 120 + {b['phase']}) * 12", 0]}
        elif r == 'sleg':
            move[n] = {'rotation': [0, f"math.cos(query.modified_distance_moved * 60 + {b['phase']}) * 20 * math.min(1, query.modified_move_speed * 2)",
                                    f"math.abs(math.sin(query.modified_distance_moved * 60 + {b['phase']})) * 12 * math.min(1, query.modified_move_speed * 2)"]}
        elif r == 'spin':
            idle[n] = {'rotation': [0, 'query.life_time * 180', 0]}
        elif r == 'spin2':
            idle[n] = {'rotation': [0, '-query.life_time * 260', 0]}
        elif r == 'lid':
            idle[n] = {'rotation': ['-(math.sin(query.life_time * 200) * 8 + 10) - variable.attack_time * 40', 0, 0]}
        elif r == 'squish':
            idle[n] = {'scale': ['1 + math.sin(query.life_time * 300) * 0.04', '1 - math.sin(query.life_time * 300) * 0.05', '1 + math.sin(query.life_time * 300) * 0.04']}
    k = m.k
    anims = {}
    for nm, bones in (('move', move), ('idle', idle), ('attack', attack), ('look', look)):
        if bones:
            anims[f'animation.tsumiki.{k}.{nm}'] = {'loop': True, 'bones': bones}
    return anims


def make_all(put, png, MOBS, keep_scripts):
    """MOBS の すべての 魔物の 見た目を 作って put で 書き出す。keep_scripts[k] は もとから 引きつぐ 大きさの 式"""
    for k, M in MOBS.items():
        m = design(k, M)
        geo, img, tw, th = m.build()
        put(f'tsumiki_RP/models/entity/tsumiki_{k}.geo.json', geo)
        put(f'tsumiki_RP/textures/entity/tsumiki/{k}.png', png(tw, th, img))
        anims = animations(m)
        put(f'tsumiki_RP/animations/tsumiki_{k}.animation.json', {'format_version': '1.8.0', 'animations': anims})
        names = {a.split('.')[-1]: a for a in anims}
        desc = {
            'identifier': f'tsumiki:{k}',
            'materials': {'default': 'entity_alphatest'},
            'textures': {'default': f'textures/entity/tsumiki/{k}'},
            'geometry': {'default': f'geometry.tsumiki.{k}'},
            'animations': names,
            'scripts': dict(keep_scripts.get(k, {}), animate=list(names)),
            'render_controllers': ['controller.render.default'],
            'spawn_egg': {'base_color': m.egg[0], 'overlay_color': m.egg[1]},
        }
        put(f'tsumiki_RP/entity/{k}.entity.json', {'format_version': '1.10.0', 'minecraft:client_entity': {'description': desc}})
