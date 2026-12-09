"""王都の 家（いろいろな 形と 中身）と お城を つくる。

ブロックは ジャバ版の 名前で おき、gen_bedrock.py の conv_block が 統合版に なおす。
家は 9×9 の 区画に たてる。設計は「とびらが 南」の 向きで 書いて、ほかの 向きは 回して おく。
"""

# 家の 材料の 組み合わせ：かべ・はしら・床・屋根の 階段・屋根の 板
STYLES = [
    dict(wall='oak_planks', post='oak_log', floor='spruce_planks', stair='dark_oak_stairs', ridge='dark_oak_planks', win='glass_pane'),
    dict(wall='white_terracotta', post='dark_oak_log', floor='oak_planks', stair='brick_stairs', ridge='bricks', win='glass_pane'),
    dict(wall='cobblestone', post='spruce_log', floor='spruce_planks', stair='spruce_stairs', ridge='spruce_planks', win='glass_pane'),
    dict(wall='stone_bricks', post='polished_andesite', floor='polished_andesite', stair='deepslate_tile_stairs', ridge='deepslate_tiles',
         win='glass_pane'),
    dict(wall='birch_planks', post='stripped_oak_log', floor='oak_planks', stair='oak_stairs', ridge='oak_planks', win='glass_pane'),
    dict(wall='bricks', post='stone_bricks', floor='spruce_planks', stair='stone_brick_stairs', ridge='stone_bricks', win='glass_pane'),
    dict(wall='mud_bricks', post='stripped_spruce_log', floor='oak_planks', stair='mud_brick_stairs', ridge='packed_mud', win='glass_pane'),
    dict(wall='calcite', post='stripped_dark_oak_log', floor='dark_oak_planks', stair='dark_prismarine_stairs', ridge='dark_prismarine',
         win='glass_pane'),
    dict(wall='cherry_planks', post='stripped_oak_log', floor='birch_planks', stair='cherry_stairs', ridge='cherry_planks', win='glass_pane'),
    dict(wall='smooth_sandstone', post='cut_sandstone', floor='oak_planks', stair='sandstone_stairs', ridge='cut_sandstone', win='glass_pane'),
    dict(wall='tuff_bricks', post='polished_deepslate', floor='spruce_planks', stair='tuff_brick_stairs', ridge='tuff_bricks', win='glass_pane'),
]
KINDS = ['home', 'bakery', 'smithy', 'library', 'alchemist', 'tailor', 'tavern', 'farmer', 'guard', 'home', 'flower']
ROT = {  # とびらが 南の 設計 → 実際の 向き
    'south': (lambda x, z: (x, z), {'north': 'north', 'south': 'south', 'east': 'east', 'west': 'west'}),
    'north': (lambda x, z: (8 - x, 8 - z), {'north': 'south', 'south': 'north', 'east': 'west', 'west': 'east'}),
    'east': (lambda x, z: (z, 8 - x), {'south': 'east', 'east': 'north', 'north': 'west', 'west': 'south'}),
    'west': (lambda x, z: (8 - z, x), {'south': 'west', 'east': 'south', 'north': 'east', 'west': 'north'}),
}


def house(B, rnd, x0, z0, door, kind, style):
    f, fm = ROT[door]
    swap = door in ('east', 'west')

    def P(x, y, z, jid, props=None):
        props = dict(props or {})
        if 'facing' in props and props['facing'] in fm:
            props['facing'] = fm[props['facing']]
        if swap and props.get('axis') in ('x', 'z'):
            props['axis'] = 'z' if props['axis'] == 'x' else 'x'
        gx, gz = f(x, z)
        B(x0 + gx, y, z0 + gz, jid, props)

    S = style
    two = kind in ('home', 'library', 'tavern', 'guard', 'alchemist') and rnd.random() < 0.6 or kind == 'tavern'
    top = 8 if two else 4  # かべの いちばん 上
    roof = rnd.choice(['gable_x', 'gable_z', 'gable_x', 'gable_z', 'flat']) if S['wall'] in ('stone_bricks', 'tuff_bricks', 'bricks') \
        else rnd.choice(['gable_x', 'gable_z'])
    # 床・かべ・はしら
    for x in range(9):
        for z in range(9):
            P(x, 0, z, S['floor'] if kind not in ('smithy', 'guard') else 'polished_andesite')
            edge = x in (0, 8) or z in (0, 8)
            corner = x in (0, 8) and z in (0, 8)
            for y in range(1, top + 1):
                if corner:
                    P(x, y, z, S['post'], {'axis': 'y'})
                elif edge:
                    band = two and y == 5
                    mid = (x in (2, 3, 5, 6) and z in (0, 8)) or (z in (2, 3, 5, 6) and x in (0, 8))
                    if mid and (y in (2, 3) or (two and y in (6, 7))) and not (x == 4):
                        P(x, y, z, S['win'])
                    else:
                        P(x, y, z, S['post'] if band else S['wall'], {'axis': 'x' if z in (0, 8) else 'z'} if band else None)
                elif two and y == 5:
                    P(x, y, z, S['floor'])
    # 屋根
    if roof == 'flat':
        for x in range(9):
            for z in range(9):
                P(x, top + 1, z, S['ridge'])
                if (x in (0, 8) or z in (0, 8)) and (x + z) % 2 == 0:
                    P(x, top + 2, z, S['wall'])
        P(4, top, 4, 'lantern', {'hanging': 'true'})
        if two:
            P(4, 4, 4, 'lantern', {'hanging': 'true'})
    else:
        along_x = roof == 'gable_x'  # 棟が 東西に のびる
        for k in range(5):
            y = top + 1 + k
            for t in range(9):
                if along_x:
                    if k < 4:
                        P(t, y, k, S['stair'], {'facing': 'south'}); P(t, y, 8 - k, S['stair'], {'facing': 'north'})
                    else:
                        P(t, y, 4, S['ridge'])
                else:
                    if k < 4:
                        P(k, y, t, S['stair'], {'facing': 'east'}); P(8 - k, y, t, S['stair'], {'facing': 'west'})
                    else:
                        P(4, y, t, S['ridge'])
            # 妻かべ
            for u in range(k + 1, 8 - k):
                if along_x:
                    P(0, y, u, S['wall']); P(8, y, u, S['wall'])
                else:
                    P(u, y, 0, S['wall']); P(u, y, 8, S['wall'])
            if k == 2:
                if along_x:
                    P(0, y, 4, S['win']); P(8, y, 4, S['win'])
                else:
                    P(4, y, 0, S['win']); P(4, y, 8, S['win'])
        P(4, top + 4, 4, 'lantern', {'hanging': 'true'})
        if two:
            P(4, 4, 4, 'lantern', {'hanging': 'true'})
    # えんとつ（煙が 出る）
    if kind in ('bakery', 'smithy', 'tavern', 'home') and roof != 'flat':
        cx, cz = (7, 0)
        for y in range(1, top + 6):
            P(cx, y, cz, 'bricks')
        P(cx, top + 6, cz, 'campfire', {'lit': 'true'})
    # とびら（南）
    P(4, 1, 8, 'oak_door', {'facing': 'south', 'half': 'lower', 'hinge': 'left', 'open': 'false'})
    P(4, 2, 8, 'oak_door', {'facing': 'south', 'half': 'upper', 'hinge': 'left', 'open': 'false'})
    P(4, 3, 8, S['wall'])
    # 2階へ はしご（北西の すみ）と 2階の 寝室
    if two:
        for y in range(1, 6):
            P(1, y, 1, 'ladder', {'facing': 'south'})
        upstairs(P, rnd, kind)
    INSIDE[kind](P, rnd, two)


def bed_at(P, x, y, z, color, facing='east'):
    dx, dz = {'east': (1, 0), 'west': (-1, 0), 'north': (0, -1), 'south': (0, 1)}[facing]
    P(x, y, z, f'{color}_bed', {'facing': facing, 'part': 'foot'})
    P(x + dx, y, z + dz, f'{color}_bed', {'facing': facing, 'part': 'head'})


def table(P, x, y, z, top='oak_pressure_plate', leg='oak_fence'):
    P(x, y, z, leg)
    P(x, y + 1, z, top)


def upstairs(P, rnd, kind):
    c = rnd.choice(['red', 'blue', 'green', 'yellow', 'light_blue', 'purple', 'white'])
    bed_at(P, 6, 6, 6, c, 'north')
    bed_at(P, 5, 6, 6, c, 'north') if rnd.random() < 0.5 else P(5, 6, 7, 'chest', {'facing': 'north'})
    P(7, 6, 2, 'bookshelf'); P(7, 7, 2, 'potted_' + rnd.choice(['red_tulip', 'blue_orchid', 'azure_bluet', 'fern']))
    P(2, 6, 7, 'chest', {'facing': 'north'})
    P(3, 6, 4, f'{c}_carpet'); P(4, 6, 4, f'{c}_carpet'); P(5, 6, 4, f'{c}_carpet')
    P(2, 6, 2, 'candle', {'candles': '2', 'lit': 'true'}) if kind != 'library' else P(2, 6, 2, 'lectern', {'facing': 'south'})


def in_home(P, rnd, two):
    c = rnd.choice(['red', 'blue', 'green', 'yellow', 'light_blue', 'purple', 'orange'])
    if not two:
        bed_at(P, 1, 1, 7, c, 'east')
        P(1, 1, 5, 'chest', {'facing': 'east'})
    else:
        P(1, 1, 7, 'chest', {'facing': 'east'}); P(2, 1, 7, 'barrel', {'facing': 'up'})
    P(7, 1, 2, 'furnace', {'facing': 'west'})
    P(7, 1, 3, 'crafting_table')
    P(7, 1, 4, 'barrel', {'facing': 'up'})
    table(P, 4, 1, 3)
    P(3, 1, 3, 'oak_stairs', {'facing': 'west'}); P(5, 1, 3, 'oak_stairs', {'facing': 'east'})
    P(7, 1, 7, 'potted_' + rnd.choice(['red_tulip', 'poppy', 'dandelion', 'fern']))
    P(6, 1, 7, 'bookshelf')
    for x in (3, 4, 5):
        P(x, 1, 5, f'{c}_carpet')


def in_bakery(P, rnd, two):
    P(2, 1, 1, 'smoker', {'facing': 'south'}); P(3, 1, 1, 'furnace', {'facing': 'south'}); P(4, 1, 1, 'smoker', {'facing': 'south'})
    P(6, 1, 1, 'hay_block', {'axis': 'y'}); P(6, 2, 1, 'hay_block', {'axis': 'x'}); P(5, 1, 1, 'hay_block', {'axis': 'z'})
    for x in range(1, 8):
        if x != 4:
            P(x, 1, 5, 'spruce_slab', {'type': 'top'})
    P(2, 2, 5, 'cake'); P(6, 2, 5, 'cake')
    P(1, 1, 3, 'barrel', {'facing': 'east'}); P(1, 2, 3, 'barrel', {'facing': 'east'}); P(1, 1, 2, 'crafting_table')
    P(7, 1, 3, 'composter'); P(7, 1, 7, 'barrel', {'facing': 'up'}); P(1, 1, 7, 'barrel', {'facing': 'up'})


def in_smithy(P, rnd, two):
    P(2, 1, 1, 'blast_furnace', {'facing': 'south'}); P(3, 1, 1, 'blast_furnace', {'facing': 'south'})
    P(5, 1, 1, 'anvil', {'facing': 'east'}); P(6, 1, 1, 'smithing_table'); P(7, 1, 2, 'grindstone', {'facing': 'west'})
    P(1, 1, 4, 'cauldron'); P(1, 1, 3, 'iron_block')
    P(7, 1, 5, 'chest', {'facing': 'west'}); P(7, 1, 6, 'chest', {'facing': 'west'})
    for z in (5, 6):
        P(1, 1, z, 'iron_bars'); P(1, 2, z, 'iron_bars')
    P(4, 1, 3, 'stonecutter', {'facing': 'south'})


def in_library(P, rnd, two):
    for x in range(1, 8):
        for y in (1, 2, 3):
            if x != 1 or not two:
                P(x, y, 1, 'bookshelf')
    for z in range(2, 7):
        for y in (1, 2, 3):
            P(1, y, z, 'bookshelf'); P(7, y, z, 'bookshelf')
    P(4, 1, 4, 'lectern', {'facing': 'south'})
    P(3, 1, 3, 'enchanting_table') if rnd.random() < 0.5 else P(3, 1, 3, 'cartography_table')
    for x in range(2, 7):
        for z in range(3, 7):
            if (x, z) not in ((4, 4), (3, 3)):
                P(x, 1, z, 'red_carpet')
    P(5, 1, 3, 'candle', {'candles': '3', 'lit': 'true'})


def in_alchemist(P, rnd, two):
    P(4, 1, 2, 'brewing_stand'); P(3, 1, 2, 'cauldron'); P(5, 1, 2, 'cauldron')
    for z in range(2, 7):
        P(7, 1, z, 'barrel', {'facing': 'west'})
    P(7, 2, 3, 'amethyst_cluster', {'facing': 'up'}); P(7, 2, 5, 'potted_blue_orchid')
    P(1, 1, 3, 'bookshelf'); P(1, 2, 3, 'bookshelf'); P(1, 1, 4, 'crafting_table'); P(1, 1, 5, 'amethyst_block')
    P(2, 1, 6, 'purple_candle', {'candles': '4', 'lit': 'true'}); P(1, 1, 6, 'potted_fern')
    for x in (3, 4, 5):
        P(x, 0, 5, 'purpur_block')


def in_tailor(P, rnd, two):
    P(2, 1, 1, 'loom', {'facing': 'south'}); P(3, 1, 1, 'loom', {'facing': 'south'})
    for i, c in enumerate(['red', 'yellow', 'blue', 'green', 'purple', 'light_blue']):
        P(7, 1 + i % 2, 2 + i // 2, f'{c}_wool')
    P(1, 1, 4, 'chest', {'facing': 'east'}); P(1, 1, 5, 'chest', {'facing': 'east'})
    P(5, 1, 1, 'cartography_table'); P(6, 1, 1, 'white_wool'); P(6, 2, 1, 'white_wool')
    for x in range(2, 7):
        P(x, 1, 4, ['red', 'yellow', 'blue', 'green', 'white'][x - 2] + '_carpet')


def in_tavern(P, rnd, two):
    for z in (5, 6, 7):
        P(7, 1, z, 'barrel', {'facing': 'west'}); P(7, 2, z, 'barrel', {'facing': 'west'})
    for x in range(3, 8):
        P(x, 1, 3, 'spruce_slab', {'type': 'top'})
    P(5, 1, 1, 'smoker', {'facing': 'south'}); P(6, 1, 1, 'barrel', {'facing': 'up'}); P(7, 1, 1, 'cake')
    for (tx, tz) in ((2, 6), (5, 6)):
        table(P, tx, 1, tz, 'white_carpet', 'spruce_fence')
        P(tx - 1, 1, tz, 'spruce_stairs', {'facing': 'west'}); P(tx + 1, 1, tz, 'spruce_stairs', {'facing': 'east'})
    P(4, 1, 5, 'red_carpet')


def in_farmer(P, rnd, two):
    P(1, 1, 1, 'composter'); P(2, 1, 1, 'composter')
    P(7, 1, 1, 'hay_block', {'axis': 'y'}); P(7, 2, 1, 'hay_block', {'axis': 'y'}); P(6, 1, 1, 'hay_block', {'axis': 'x'})
    P(7, 1, 3, 'pumpkin', {'facing': 'west'}); P(7, 1, 4, 'melon'); P(7, 2, 3, 'carved_pumpkin', {'facing': 'west'})
    P(1, 1, 4, 'barrel', {'facing': 'up'}); P(1, 1, 5, 'barrel', {'facing': 'up'}); P(1, 1, 3, 'crafting_table')
    c = rnd.choice(['brown', 'green', 'yellow'])
    bed_at(P, 6, 1, 7, c, 'west') if not two else P(6, 1, 7, 'chest', {'facing': 'north'})


def in_guard(P, rnd, two):
    for x in (2, 3, 4):
        P(x, 1, 1, 'chest', {'facing': 'south'})
    P(6, 1, 1, 'anvil', {'facing': 'east'}); P(7, 1, 1, 'grindstone', {'facing': 'south'})
    P(7, 1, 4, 'target'); P(7, 1, 3, 'hay_block', {'axis': 'y'})
    for z in (4, 5, 6):
        P(1, 1, z, 'iron_bars'); P(1, 2, z, 'iron_bars')
    if not two:
        bed_at(P, 6, 1, 7, 'gray', 'west')
    table(P, 4, 1, 3, 'white_carpet', 'dark_oak_fence')


def in_flower(P, rnd, two):
    for x in range(1, 8):
        for z in range(1, 8):
            if z <= 2 or x in (1, 7):
                if (x, z) != (1, 1):
                    P(x, 0, z, 'grass_block')
                    if (x + z) % 2 == 0:
                        P(x, 1, z, rnd.choice(['poppy', 'dandelion', 'blue_orchid', 'azure_bluet', 'oxeye_daisy', 'cornflower']))
    P(4, 1, 4, 'spruce_slab', {'type': 'top'}); P(4, 2, 4, 'potted_red_tulip'); P(3, 1, 4, 'barrel', {'facing': 'up'})
    P(5, 1, 4, 'composter')


INSIDE = {'home': in_home, 'bakery': in_bakery, 'smithy': in_smithy, 'library': in_library, 'alchemist': in_alchemist,
          'tailor': in_tailor, 'tavern': in_tavern, 'farmer': in_farmer, 'guard': in_guard, 'flower': in_flower}


def castle(B, x0, x1, z0, z1):
    """王都の 北の お城。正面（南, z1）に 門。まんなかに 玉座の間、西に 食堂、東に 武器庫。"""
    W = 'stone_bricks'

    def wallblk(x, y, z):
        h = (x * 7 + y * 13 + z * 3) % 11
        if y == 1:
            return 'deepslate_bricks'
        return 'cracked_stone_bricks' if h == 0 else 'mossy_stone_bricks' if h == 1 else W
    top = 10
    for x in range(x0, x1 + 1):
        for z in range(z0, z1 + 1):
            for y in range(1, 24):
                B(x, y, z, 'air')
            edge = x in (x0, x1) or z in (z0, z1)
            inner = x in (x0 + 9, x1 - 10)
            B(x, 0, z, 'polished_deepslate' if not (x0 + 9 < x < x1 - 10) else ('quartz_block' if (x + z) % 2 else 'polished_andesite'))
            for y in range(1, top + 1):
                if edge:
                    win = (y in (3, 4, 5, 6, 7) and ((z in (z0, z1) and x % 4 == 2) or (x in (x0, x1) and z % 4 == 2)))
                    B(x, y, z, 'glass_pane' if win else wallblk(x, y, z))
                elif inner:
                    B(x, y, z, W)
            B(x, top + 1, z, W)
            if edge and (x + z) % 2 == 0:
                B(x, top + 2, z, W)
    # 仕切りの とびら
    for xi in (x0 + 9, x1 - 10):
        for y in (1, 2, 3):
            for z in ((z0 + z1) // 2, (z0 + z1) // 2 + 1):
                B(xi, y, z, 'air')
    # 正面の 門（とびらの かわりに 大きな アーチ）
    cx = (x0 + x1) // 2
    for x in range(cx - 4, cx + 5):
        for y in range(1, 14):
            B(x, y, z1, wallblk(x, y, z1) if y > 1 else 'deepslate_bricks')
        if (x - cx) % 2 == 0:
            B(x, 14, z1, W)
    for x in range(cx - 1, cx + 2):
        for y in range(1, 5):
            B(x, y, z1, 'air')
    for x in (cx - 2, cx + 2):
        B(x, 5, z1, 'chiseled_stone_bricks')
    for x in range(cx - 3, cx + 4):
        B(x, 8, z1, 'gold_block' if x == cx else 'red_wool')
        B(x, 9, z1, 'red_wool' if abs(x - cx) <= 1 else wallblk(x, 9, z1))
    # 正面の 角の 塔（7×7、高さ 16、屋根は とがった 青）
    def tower(tx, tz, h):
        for x in range(tx, tx + 7):
            for z in range(tz, tz + 7):
                edge = x in (tx, tx + 6) or z in (tz, tz + 6)
                for y in range(1, h + 1):
                    if edge:
                        win = y % 4 == 2 and (z == tz + 3 or (x == tx + 3 and z == tz + 6))
                        B(x, y, z, 'glass_pane' if win else wallblk(x, y, z))
                    elif y in (top + 1, h):
                        B(x, y, z, 'spruce_planks')
                    else:
                        B(x, y, z, 'air')
        for k in range(4):
            y = h + 1 + k
            for t in range(k, 7 - k):
                B(tx + t, y, tz + k, 'dark_prismarine_stairs', {'facing': 'south'})
                B(tx + t, y, tz + 6 - k, 'dark_prismarine_stairs', {'facing': 'north'})
                B(tx + k, y, tz + t, 'dark_prismarine_stairs', {'facing': 'east'})
                B(tx + 6 - k, y, tz + t, 'dark_prismarine_stairs', {'facing': 'west'})
        B(tx + 3, h + 4, tz + 3, 'dark_prismarine')
        B(tx + 3, h + 5, tz + 3, 'lightning_rod', {'facing': 'up'})
        for y in range(1, h + 1):
            B(tx + 3, y, tz + 1, 'ladder', {'facing': 'south'})
        B(tx + 3, h - 1, tz + 3, 'lantern', {'hanging': 'true'})
        B(tx + 3, top - 1, tz + 3, 'lantern', {'hanging': 'true'})
    tower(x0, z1 - 6, 16)
    tower(x1 - 6, z1 - 6, 16)
    # 塔への 入口（城の 中から）
    for (x, z) in ((x0 + 6, z1 - 3), (x1 - 6, z1 - 3)):
        B(x, 1, z, 'air'); B(x, 2, z, 'air')
    # まんなかの 高い 塔（玉座の 上）
    mx0, mz0 = cx - 4, z0 + 1
    for x in range(mx0, mx0 + 9):
        for z in range(mz0, mz0 + 7):
            edge = x in (mx0, mx0 + 8) or z in (mz0, mz0 + 6)
            for y in range(top + 1, 19):
                if edge:
                    win = y in (14, 15) and (x - mx0) in (2, 4, 6)
                    B(x, y, z, 'glass_pane' if win else wallblk(x, y, z))
                elif y == top + 1:
                    B(x, y, z, 'spruce_planks')
                else:
                    B(x, y, z, 'air')
    for k in range(4):
        y = 19 + k
        for t in range(k, 9 - k):
            B(mx0 + t, y, mz0 + k, 'dark_prismarine_stairs', {'facing': 'south'})
            B(mx0 + t, y, mz0 + 6 - k, 'dark_prismarine_stairs', {'facing': 'north'})
        for t in range(k, 7 - k):
            B(mx0 + k, y, mz0 + t, 'dark_prismarine_stairs', {'facing': 'east'})
            B(mx0 + 8 - k, y, mz0 + t, 'dark_prismarine_stairs', {'facing': 'west'})
        for x in range(mx0 + k + 1, mx0 + 8 - k):
            for z in range(mz0 + k + 1, mz0 + 6 - k):
                B(x, y, z, 'dark_prismarine')
    B(cx, 23, mz0 + 3, 'gold_block')
    B(cx, 17, mz0 + 3, 'lantern', {'hanging': 'true'})
    # ---- 玉座の間
    hx0, hx1 = x0 + 10, x1 - 11
    for z in range(z0 + 4, z1):
        for x in (cx - 1, cx, cx + 1):
            B(x, 1, z, 'red_carpet')
    for x in range(cx - 3, cx + 4):  # 玉座の 台
        for z in (z0 + 1, z0 + 2, z0 + 3):
            B(x, 1, z, 'quartz_block' if z < z0 + 3 else 'smooth_quartz_slab', {'type': 'bottom'} if z == z0 + 3 else None)
    B(cx, 2, z0 + 2, 'quartz_stairs', {'facing': 'north'})  # 玉座（南を むく）
    B(cx - 1, 2, z0 + 2, 'gold_block'); B(cx + 1, 2, z0 + 2, 'gold_block')
    B(cx - 1, 3, z0 + 2, 'lantern'); B(cx + 1, 3, z0 + 2, 'lantern')
    for y in range(2, 8):
        B(cx, y, z0 + 1, 'red_wool' if y < 7 else 'gold_block')
        B(cx - 1, y, z0 + 1, 'red_wool' if y < 6 else 'quartz_block'); B(cx + 1, y, z0 + 1, 'red_wool' if y < 6 else 'quartz_block')
    for x in (cx - 3, cx + 3):
        B(x, 2, z0 + 1, 'potted_red_tulip')
    # 柱の 列と シャンデリア
    for z in range(z0 + 3, z1 - 1, 3):
        for x in (hx0 + 3, hx1 - 3):
            for y in range(1, top + 1):
                B(x, y, z, 'quartz_pillar', {'axis': 'y'})
        for x in (cx - 5, cx + 5):
            B(x, top, z, 'glowstone'); B(x, top - 1, z, 'lantern', {'hanging': 'true'})
    B(cx, top, (z0 + z1) // 2 + 1, 'glowstone')
    for (dx, dz) in ((0, 0), (1, 0), (-1, 0), (0, 1), (0, -1)):
        B(cx + dx, top - 1 if (dx, dz) == (0, 0) else top, (z0 + z1) // 2 + 1 + dz, 'chain' if (dx, dz) == (0, 0) else 'glowstone',
          {'axis': 'y'} if (dx, dz) == (0, 0) else None)
    B(cx, top - 2, (z0 + z1) // 2 + 1, 'lantern', {'hanging': 'true'})
    # 横に 赤い 旗（羊毛の たれ幕）
    for x in range(hx0 + 1, hx1, 4):
        for y in (6, 7, 8):
            B(x, y, z0 + 1, 'red_wool' if y > 6 else 'yellow_wool')
    # ---- 西の 食堂
    wx0, wx1 = x0 + 1, x0 + 8
    for z in range(z0 + 2, z1 - 7):
        B(wx0 + 3, 1, z, 'spruce_slab', {'type': 'top'}); B(wx0 + 4, 1, z, 'spruce_slab', {'type': 'top'})
        B(wx0 + 2, 1, z, 'spruce_stairs', {'facing': 'west'}); B(wx0 + 5, 1, z, 'spruce_stairs', {'facing': 'east'})
        if z % 2 == 0:
            B(wx0 + 3, 2, z, 'candle', {'candles': '3', 'lit': 'true'})
        else:
            B(wx0 + 4, 2, z, 'cake')
    for z in (z0 + 1,):
        for x in range(wx0, wx1 + 1):
            B(x, 1, z, 'smoker' if x % 2 else 'barrel', {'facing': 'south'})
    for z in range(z0 + 2, z1 - 7, 2):
        B(wx0 + 3, top, z, 'glowstone'); B(wx0 + 3, top - 1, z, 'lantern', {'hanging': 'true'})
    # ---- 東の 武器庫
    ex0, ex1 = x1 - 9, x1 - 1
    for x in range(ex0, ex1 + 1):
        B(x, 1, z0 + 1, 'chest', {'facing': 'south'}) if x % 2 else B(x, 1, z0 + 1, 'barrel', {'facing': 'south'})
        B(x, 2, z0 + 1, 'iron_bars'); B(x, 3, z0 + 1, 'iron_bars')
    B(ex0 + 2, 1, z0 + 4, 'anvil', {'facing': 'east'}); B(ex0 + 3, 1, z0 + 4, 'smithing_table')
    B(ex0 + 4, 1, z0 + 4, 'grindstone', {'facing': 'south'}); B(ex0 + 5, 1, z0 + 4, 'blast_furnace', {'facing': 'south'})
    B(ex1, 1, z0 + 3, 'target'); B(ex1, 1, z0 + 4, 'hay_block', {'axis': 'y'}); B(ex1, 2, z0 + 4, 'target')
    for z in range(z0 + 2, z1 - 7, 2):
        B(ex0 + 4, top, z, 'glowstone'); B(ex0 + 4, top - 1, z, 'lantern', {'hanging': 'true'})
    # 屋上へ（塔の はしごから 出られるよう 塔の 屋上の ゆか だけ 開ける）
    return cx
