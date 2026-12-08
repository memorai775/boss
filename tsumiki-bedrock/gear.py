# 剣・斧・防具の 見た目を 描きなおす（もちの アイコンと、着たときの よろいの 絵）。
# もとの 絵と 同じ 場所に 置くと、ゲームの 中の 全ての 剣と 防具が この 絵に なる
import math

MAT = {  # 素材ごとの 色：本体（明・中・暗）、ふち、宝石
    'wood': dict(hi='#d8a868', mid='#a8743c', lo='#6a4420', trim='#4a6a2a', gem='#7ad040'),
    'stone': dict(hi='#b8bcc0', mid='#868a90', lo='#505458', trim='#6a4a2a', gem='#d0a060'),
    'chain': dict(hi='#c8ccd8', mid='#7a8090', lo='#3a3e4a', trim='#2a2c34', gem='#a0b0c8'),
    'iron': dict(hi='#f4f8ff', mid='#b8c4d4', lo='#6a7890', trim='#2a4a8a', gem='#40a0ff'),
    'gold': dict(hi='#fff4a0', mid='#f0c030', lo='#a87010', trim='#a01820', gem='#ff3040'),
    'diamond': dict(hi='#e8ffff', mid='#60e8f0', lo='#1898b0', trim='#1a2a5a', gem='#ffffff'),
    'netherite': dict(hi='#6a6070', mid='#3a3440', lo='#1a161e', trim='#a040ff', gem='#e080ff'),
}


def hexc(h):
    if not isinstance(h, str):
        return tuple(h)
    h = h.lstrip('#')
    return tuple(int(h[i:i + 2], 16) for i in (0, 2, 4))


def mix(a, b, t):
    a, b = hexc(a), hexc(b)
    return tuple(int(a[i] + (b[i] - a[i]) * t) for i in range(3))


class Pix:
    def __init__(self, w, h):
        self.w, self.h = w, h
        self.p = [[None] * w for _ in range(h)]

    def set(self, x, y, c):
        x, y = int(round(x)), int(round(y))
        if 0 <= x < self.w and 0 <= y < self.h:
            self.p[y][x] = hexc(c) if c is not None else None

    def get(self, x, y):
        return self.p[y][x] if 0 <= x < self.w and 0 <= y < self.h else None

    def rect(self, x, y, w, h, c):
        for yy in range(y, y + h):
            for xx in range(x, x + w):
                self.set(xx, yy, c)

    def outline(self, c='#141018'):
        src = [row[:] for row in self.p]
        for y in range(self.h):
            for x in range(self.w):
                if src[y][x] is None and any(0 <= x + dx < self.w and 0 <= y + dy < self.h and src[y + dy][x + dx] is not None
                                             for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                    self.p[y][x] = hexc(c)

    def rows(self):
        return [[(c + (255,)) if c else (0, 0, 0, 0) for c in row] for row in self.p]


# ================================================================= 剣（左下が 持ち手、右上が 刃先）
def sword(mat):
    M = MAT[mat]
    cv = Pix(16, 16)
    wide = mat in ('diamond', 'netherite', 'gold')
    tip = 14
    for i in range(4, tip + 1):  # 刃：まんなかが 明るく、下の ふちが 暗い
        x, y = i, 15 - i
        cv.set(x, y, M['mid'])
        cv.set(x - 1, y, M['hi'])
        cv.set(x, y + 1, M['lo'])
        if wide and i < tip - 1:
            cv.set(x + 1, y + 1, M['lo'])
            cv.set(x - 1, y - 1, M['hi'])
    cv.set(tip, 1, M['hi']); cv.set(15, 0, M['hi'])
    for i in range(6, tip - 1, 2):  # 刃の みぞ
        cv.set(i, 15 - i, mix(M['mid'], M['trim'], 0.5) if mat == 'netherite' else mix(M['mid'], M['hi'], 0.6))
    if mat == 'netherite':
        for i in range(5, tip, 3):
            cv.set(i, 16 - i, M['trim'])
    # つば（太く、はしが はね上がる）
    g = M['trim'] if mat in ('iron', 'diamond', 'netherite') else '#c8a040' if mat != 'gold' else '#e8b020'
    for d in range(-3, 4):
        cv.set(4 + d, 11 + d, g)
    cv.set(1, 9, g); cv.set(7, 15, g)
    cv.set(4, 11, M['gem'])
    # にぎり と 柄頭
    cv.set(3, 12, '#5a3420'); cv.set(2, 13, '#3a2010'); cv.set(3, 13, '#7a4a28')
    cv.set(1, 14, M['gem']); cv.set(0, 15, g)
    cv.outline()
    return cv


AXE_ART = [  # H=明 M=中 L=暗 G=宝石 S=柄
    "........HHH.....",
    ".......HMMMH....",
    "......HMMMMML...",
    ".....HMMMMMMML..",
    "....HMMGMMMMMML.",
    "....LMMMMMMMMML.",
    ".....LMMSMMMML..",
    "......LLS.LLL...",
    ".......S........",
    "......S.........",
    ".....S..........",
    "....S...........",
    "...S............",
    "..S.............",
    ".S..............",
    "S...............",
]


def axe(mat):
    M = MAT[mat]
    cv = Pix(16, 16)
    col = {'H': M['hi'], 'M': M['mid'], 'L': M['lo'], 'G': M['gem'], 'S': '#6a4024'}
    for y, row in enumerate(AXE_ART):
        for x, ch in enumerate(row):
            if ch in col:
                cv.set(x, y, col[ch])
    for y in range(8, 16):  # 柄の 巻き
        if y % 2 == 0:
            cv.set(15 - y, y, '#a06a3a')
    cv.outline()
    return cv


# ================================================================= 防具の アイコン
def armor_icon(mat, part):
    M = MAT[mat]
    cv = Pix(16, 16)
    hi, mid, lo, trim, gem = M['hi'], M['mid'], M['lo'], M['trim'], M['gem']
    if part == 'helmet':
        cv.rect(3, 3, 10, 9, mid)
        cv.rect(4, 2, 8, 1, mid)
        cv.rect(4, 3, 8, 1, hi)
        cv.rect(5, 7, 6, 2, '#141018')  # のぞき穴
        cv.rect(7, 7, 2, 4, mid)
        cv.rect(3, 11, 2, 2, lo); cv.rect(11, 11, 2, 2, lo)
        cv.rect(7, 0, 2, 3, trim)  # 飾り
        cv.set(7, 5, gem); cv.set(8, 5, gem)
    elif part == 'chestplate':
        cv.rect(1, 2, 4, 4, mid); cv.rect(11, 2, 4, 4, mid)  # 肩
        cv.rect(1, 2, 4, 1, hi); cv.rect(11, 2, 4, 1, hi)
        cv.rect(4, 3, 8, 11, mid)
        cv.rect(6, 3, 4, 2, None)
        cv.rect(5, 5, 1, 8, hi)
        cv.rect(4, 9, 8, 1, trim)
        cv.rect(7, 6, 2, 2, gem)
        cv.rect(4, 13, 8, 1, lo)
    elif part == 'leggings':
        cv.rect(3, 2, 10, 3, mid)
        cv.rect(3, 2, 10, 1, trim)
        cv.rect(3, 5, 4, 9, mid); cv.rect(9, 5, 4, 9, mid)
        cv.rect(3, 5, 1, 9, hi); cv.rect(9, 5, 1, 9, hi)
        cv.rect(4, 8, 3, 2, lo); cv.rect(10, 8, 3, 2, lo)
        cv.set(7, 3, gem); cv.set(8, 3, gem)
    else:  # boots
        cv.rect(2, 6, 4, 6, mid); cv.rect(10, 6, 4, 6, mid)
        cv.rect(1, 11, 6, 3, mid); cv.rect(9, 11, 6, 3, mid)
        cv.rect(2, 6, 4, 1, trim); cv.rect(10, 6, 4, 1, trim)
        cv.rect(2, 7, 1, 5, hi); cv.rect(10, 7, 1, 5, hi)
        cv.rect(1, 13, 6, 1, lo); cv.rect(9, 13, 6, 1, lo)
        cv.set(4, 9, gem); cv.set(12, 9, gem)
    cv.outline()
    return cv


# ================================================================= 着たときの よろいの 絵（64×32、もとと 同じ 並び）
def box_faces(u, v, w, h, d):
    return {'top': (u + d, v, w, d), 'bottom': (u + d + w, v, w, d), 'right': (u, v + d, d, h),
            'front': (u + d, v + d, w, h), 'left': (u + d + w, v + d, d, h), 'back': (u + 2 * d + w, v + d, w, h)}


def fill_face(cv, f, M, rows=None, plate=True):
    x0, y0, w, h = f
    r0, r1 = rows if rows else (0, h)
    for y in range(r0, r1):
        for x in range(w):
            t = y / max(1, h - 1)
            c = mix(M['hi'], M['mid'], min(1, t * 2.2)) if y < h * 0.45 else mix(M['mid'], M['lo'], (t - 0.45) * 1.6)
            if plate and (x in (0, w - 1)):
                c = mix(c, M['lo'], 0.5)
            cv.set(x0 + x, y0 + y, c)


def armor_layer(mat, layer):
    M = MAT[mat]
    cv = Pix(64, 32)
    head = box_faces(0, 0, 8, 8, 8)
    body = box_faces(16, 16, 8, 12, 4)
    arm = box_faces(40, 16, 4, 12, 4)
    leg = box_faces(0, 16, 4, 12, 4)
    if layer == 1:
        # かぶと：顔の 前は 目の 部分を あける
        for n, f in head.items():
            fill_face(cv, f, M)
        fx, fy, _, _ = head['front']
        for y in range(3, 8):
            for x in range(1, 7):
                if not (x in (3, 4) and y >= 4):  # 鼻あて だけ 残す
                    cv.set(fx + x, fy + y, None)
        for x in range(8):
            cv.set(fx + x, fy + 2, M['trim'])
        cv.set(fx + 3, fy + 1, M['gem']); cv.set(fx + 4, fy + 1, M['gem'])
        for n in ('left', 'right', 'back'):
            x0, y0, w, h = head[n]
            for x in range(w):
                cv.set(x0 + x, y0 + 2, M['trim'])
        tx, ty, tw, th = head['top']
        for y in range(th):
            cv.set(tx + 3, ty + y, M['trim']); cv.set(tx + 4, ty + y, M['trim'])
        # むね よろい
        for n, f in body.items():
            fill_face(cv, f, M)
        bx, by, bw, bh = body['front']
        for x in range(bw):
            cv.set(bx + x, by + 7, M['trim'])
        for y in range(1, 7):
            cv.set(bx + 3, by + y, M['hi'] if y < 4 else M['mid'])
        cv.set(bx + 3, by + 3, M['gem']); cv.set(bx + 4, by + 3, M['gem']); cv.set(bx + 3, by + 4, M['gem']); cv.set(bx + 4, by + 4, M['gem'])
        for n, f in arm.items():  # 肩あて（上の 半分）
            x0, y0, w, h = f
            if n in ('top', 'bottom'):
                fill_face(cv, f, M, plate=False)
            else:
                fill_face(cv, f, M, rows=(0, 6))
                for x in range(w):
                    cv.set(x0 + x, y0 + 4, M['trim'])
        # くつ（足の 下の 4段）
        for n, f in leg.items():
            x0, y0, w, h = f
            if n == 'bottom':
                fill_face(cv, f, M, plate=False)
            elif n != 'top':
                fill_face(cv, f, M, rows=(h - 4, h))
                for x in range(w):
                    cv.set(x0 + x, y0 + h - 4, M['trim'])
    else:
        for n, f in body.items():  # こし
            x0, y0, w, h = f
            if n in ('front', 'back', 'left', 'right'):
                fill_face(cv, f, M, rows=(h - 4, h))
                for x in range(w):
                    cv.set(x0 + x, y0 + h - 4, M['trim'])
                if n == 'front':
                    cv.set(x0 + 3, y0 + h - 3, M['gem']); cv.set(x0 + 4, y0 + h - 3, M['gem'])
        for n, f in leg.items():  # すね
            x0, y0, w, h = f
            if n != 'top':
                fill_face(cv, f, M, rows=(0, h - 3) if n != 'bottom' else None)
            if n == 'front':
                for y in (4, 5):
                    for x in range(w):
                        cv.set(x0 + x, y0 + y, M['lo'] if y == 5 else M['hi'])
    return cv


SWORDS = {'wood': 'wood_sword', 'stone': 'stone_sword', 'iron': 'iron_sword', 'gold': 'gold_sword', 'diamond': 'diamond_sword', 'netherite': 'netherite_sword'}
AXES = {'wood': 'wood_axe', 'stone': 'stone_axe', 'iron': 'iron_axe', 'gold': 'gold_axe', 'diamond': 'diamond_axe', 'netherite': 'netherite_axe'}
ARMOR_ICON = {'chain': 'chainmail', 'iron': 'iron', 'gold': 'gold', 'diamond': 'diamond', 'netherite': 'netherite'}
ARMOR_TEX = {'chain': 'chain', 'iron': 'iron', 'gold': 'gold', 'diamond': 'diamond', 'netherite': 'netherite'}


def make_all(put, png):
    for mat, name in SWORDS.items():
        put(f'tsumiki_RP/textures/items/{name}.png', png(16, 16, sword(mat).rows()))
    for mat, name in AXES.items():
        put(f'tsumiki_RP/textures/items/{name}.png', png(16, 16, axe(mat).rows()))
    for mat, name in ARMOR_ICON.items():
        for part in ('helmet', 'chestplate', 'leggings', 'boots'):
            put(f'tsumiki_RP/textures/items/{name}_{part}.png', png(16, 16, armor_icon(mat, part).rows()))
    for mat, name in ARMOR_TEX.items():
        for layer in (1, 2):
            put(f'tsumiki_RP/textures/models/armor/{name}_{layer}.png', png(64, 32, armor_layer(mat, layer).rows()))
