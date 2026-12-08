# gen.py から読みこまれる拡張その2：町・ダンジョン・古代都市・宝の地図・NPC・あたらしい敵
# （gen.py / gen_rpg.py の fn / data / j / elder / info / addto / files / objs などをそのまま使う）
import gzip, random, struct

# ================================================================= NBT（構造物ファイル）を書く
class B(int):  # byte
    pass


def _pl(v):
    if isinstance(v, B):
        return 1, struct.pack('>b', v)
    if isinstance(v, int):
        return 3, struct.pack('>i', v)
    if isinstance(v, float):
        return 6, struct.pack('>d', v)
    if isinstance(v, str):
        e = v.encode('utf-8')
        return 8, struct.pack('>H', len(e)) + e
    if isinstance(v, dict):
        return 10, b''.join(_tag(k, x) for k, x in v.items()) + b'\0'
    if isinstance(v, list):
        if not v:
            return 9, b'\0' + struct.pack('>i', 0)
        t = _pl(v[0])[0]
        return 9, bytes([t]) + struct.pack('>i', len(v)) + b''.join(_pl(x)[1] for x in v)
    raise TypeError(v)


def _tag(name, v):
    t, p = _pl(v)
    n = name.encode('utf-8')
    return bytes([t]) + struct.pack('>H', len(n)) + n + p


DATA_VERSION = 5023  # 26.3


class Tpl:
    """構造物テンプレート。書かなかった場所は 元の地形のまま（ストラクチャーヴォイド）。"""

    def __init__(s, sx, sy, sz, seed):
        s.size = (sx, sy, sz)
        s.b = {}
        s.e = []
        s.r = random.Random(seed)

    def ok(s, x, y, z):
        return 0 <= x < s.size[0] and 0 <= y < s.size[1] and 0 <= z < s.size[2]

    def set(s, x, y, z, st, nbt=None):
        if s.ok(x, y, z):
            s.b[(x, y, z)] = (st, nbt)

    def get(s, x, y, z):
        return s.b.get((x, y, z), (None,))[0]

    def fill(s, x1, y1, z1, x2, y2, z2, st):
        for x in range(min(x1, x2), max(x1, x2) + 1):
            for y in range(min(y1, y2), max(y1, y2) + 1):
                for z in range(min(z1, z2), max(z1, z2) + 1):
                    s.set(x, y, z, st(x, y, z) if callable(st) else st)

    def box(s, x1, y1, z1, x2, y2, z2, st):  # 外がわの壁だけ（床・天井なし）
        for y in range(y1, y2 + 1):
            for x in range(x1, x2 + 1):
                s.set(x, y, z1, st(x, y, z1) if callable(st) else st)
                s.set(x, y, z2, st(x, y, z2) if callable(st) else st)
            for z in range(z1, z2 + 1):
                s.set(x1, y, z, st(x1, y, z) if callable(st) else st)
                s.set(x2, y, z, st(x2, y, z) if callable(st) else st)

    def chest(s, x, y, z, facing, table):
        s.set(x, y, z, f'chest[facing={facing}]', {'id': 'minecraft:chest', 'LootTable': f'{NS}:{table}'})

    def spot(s, x, y, z, kind):
        s.e.append({'pos': [x + 0.5, float(y), z + 0.5], 'blockPos': [x, y, z],
                    'nbt': {'id': 'minecraft:marker', 'Tags': ['tk.spot', f'tk.sp.{kind}']}})

    def nbt(s):
        pal, idx, blocks = [], {}, []
        for (x, y, z), (st, nbt) in sorted(s.b.items(), key=lambda kv: (kv[0][1], kv[0][2], kv[0][0])):
            if st not in idx:
                name, props = st, {}
                if '[' in st:
                    name, rest = st[:-1].split('[', 1)
                    props = dict(kv.split('=') for kv in rest.split(','))
                ent = {'id': name if ':' in name else 'minecraft:' + name}
                if props:
                    ent['properties'] = props
                idx[st] = len(pal)
                pal.append(ent)
            b = {'pos': [x, y, z], 'state': idx[st]}
            if nbt:
                b['nbt'] = nbt
            blocks.append(b)
        root = {'size': list(s.size), 'entities': s.e, 'blocks': blocks, 'palette': pal, 'DataVersion': DATA_VERSION}
        return gzip.compress(_tag('', root), mtime=0)


bins = {}


def structure(name, tpl, biomes, spacing, separation, salt, start_height, step='surface_structures',
              adapt='beard_thin', no_monsters=False):
    bins[f'data/{NS}/structure/{name}.nbt'] = tpl.nbt()
    data(f'data/{NS}/worldgen/template_pool/{name}.json', {
        'elements': [{'element': {'element_type': 'minecraft:single_pool_element', 'location': f'{NS}:{name}',
                                  'processors': 'minecraft:empty', 'projection': 'rigid'}, 'weight': 1}],
        'fallback': 'minecraft:empty'})
    over = {}
    if no_monsters:
        over = {'monster': {'bounding_box': 'full', 'spawns': []}}
    data(f'data/{NS}/worldgen/structure/{name}.json', {
        'type': 'minecraft:jigsaw', 'biomes': f'#{NS}:has_structure/{name}', 'max_distance_from_center': 80,
        'project_start_to_heightmap': 'WORLD_SURFACE_WG', 'size': 1, 'spawn_overrides': over,
        'start_height': {'absolute': start_height}, 'start_pool': f'{NS}:{name}', 'step': step,
        'terrain_adaptation': adapt, 'use_expansion_hack': False})
    data(f'data/{NS}/worldgen/structure_set/{name}.json', {
        'placement': {'type': 'minecraft:random_spread', 'salt': salt, 'separation': separation, 'spacing': spacing},
        'structures': [{'structure': f'{NS}:{name}', 'weight': 1}]})
    data(f'data/{NS}/tags/worldgen/biome/has_structure/{name}.json', {'values': [f'minecraft:{b}' for b in biomes]})
    data(f'data/{NS}/tags/worldgen/structure/{name}.json', {'values': [f'{NS}:{name}']})


LAND = ['plains', 'sunflower_plains', 'meadow', 'forest', 'birch_forest', 'flower_forest', 'dark_forest', 'taiga',
        'snowy_plains', 'savanna', 'savanna_plateau', 'desert', 'cherry_grove', 'old_growth_birch_forest',
        'old_growth_pine_taiga', 'old_growth_spruce_taiga', 'snowy_taiga', 'jungle', 'sparse_jungle', 'badlands',
        'wooded_badlands', 'windswept_hills', 'windswept_forest', 'grove', 'swamp']
FLAT = ['plains', 'sunflower_plains', 'meadow', 'forest', 'birch_forest', 'flower_forest', 'taiga', 'snowy_plains',
        'savanna', 'cherry_grove', 'desert']

# ================================================================= 1. 交易の町 ベルン
TW, TH = 41, 16
town = Tpl(TW, TH, TW, 11)
C = 20  # 中心
town.fill(0, 1, 0, TW - 1, TH - 1, TW - 1, 'air')
town.fill(0, 0, 0, TW - 1, 0, TW - 1, lambda x, y, z: 'grass_block')
for x in range(TW):
    for z in range(TW):
        if 19 <= x <= 21 or 19 <= z <= 21:
            town.set(x, 0, z, 'dirt_path')
        d = ((x - C) ** 2 + (z - C) ** 2) ** 0.5
        if d <= 7.3:
            town.set(x, 0, z, 'polished_andesite' if (x + z) % 2 else 'stone_bricks')
# 城壁と見はり塔
def wall_st(x, y, z):
    return 'mossy_stone_bricks' if town.r.random() < 0.2 else 'stone_bricks'


town.box(0, 1, 0, TW - 1, 4, TW - 1, wall_st)
for i in range(0, TW, 2):
    for (x, z) in ((i, 0), (i, TW - 1), (0, i), (TW - 1, i)):
        town.set(x, 5, z, 'stone_bricks')
for g in (19, 20, 21):
    for y in (1, 2, 3):
        for (x, z) in ((g, 0), (g, TW - 1), (0, g), (TW - 1, g)):
            town.set(x, y, z, 'air')
for (x, z) in ((18, 0), (22, 0), (18, TW - 1), (22, TW - 1), (0, 18), (0, 22), (TW - 1, 18), (TW - 1, 22)):
    town.fill(x, 1, z, x, 5, z, 'chiseled_stone_bricks')
    town.set(x, 6, z, 'lantern')
for (cx, cz) in ((1, 1), (TW - 2, 1), (1, TW - 2), (TW - 2, TW - 2)):
    town.fill(cx - 1, 1, cz - 1, cx + 1, 7, cz + 1, 'stone_bricks')
    town.fill(cx - 1, 8, cz - 1, cx + 1, 8, cz + 1, 'stone_brick_slab')
    town.set(cx, 9, cz, 'lantern')
# 広場の噴水と街灯
town.fill(C - 2, 1, C - 2, C + 2, 1, C + 2, 'stone_bricks')
town.fill(C - 1, 1, C - 1, C + 1, 1, C + 1, 'water')
town.fill(C, 1, C, C, 2, C, 'chiseled_stone_bricks')
town.set(C, 3, C, 'sea_lantern')
for (x, z) in ((C - 5, C - 5), (C + 5, C - 5), (C - 5, C + 5), (C + 5, C + 5)):
    town.fill(x, 1, z, x, 2, z, 'oak_fence')
    town.set(x, 3, z, 'lantern')
for (x, z) in ((C - 3, C + 4), (C + 3, C + 4), (C - 3, C - 4), (C + 3, C - 4)):
    town.set(x, 1, z, 'oak_stairs[facing=north]' if z > C else 'oak_stairs[facing=south]')


def house(t, x1, z1, x2, z2, h, wall, corner, roof, door, floor='oak_planks', win='glass_pane'):
    """door = (x, z, facing)"""
    t.fill(x1, 0, z1, x2, 0, z2, floor)
    t.box(x1, 1, z1, x2, h, z2, wall)
    for (x, z) in ((x1, z1), (x2, z1), (x1, z2), (x2, z2)):
        t.fill(x, 1, z, x, h, z, corner)
    t.fill(x1, h + 1, z1, x2, h + 1, z2, roof)
    t.fill(x1 + 1, h + 2, z1 + 1, x2 - 1, h + 2, z2 - 1, roof)
    if x2 - x1 > 4 and z2 - z1 > 4:
        t.fill(x1 + 2, h + 3, z1 + 2, x2 - 2, h + 3, z2 - 2, roof)
    for x in range(x1 + 2, x2 - 1, 3):
        t.set(x, 2, z1, win)
        t.set(x, 2, z2, win)
    for z in range(z1 + 2, z2 - 1, 3):
        t.set(x1, 2, z, win)
        t.set(x2, 2, z, win)
    dx, dz, f = door
    t.set(dx, 1, dz, f'oak_door[facing={f},half=lower]')
    t.set(dx, 2, dz, f'oak_door[facing={f},half=upper]')
    t.set(dx, 3, dz, wall if isinstance(wall, str) else 'oak_planks')
    t.set((x1 + x2) // 2, h, (z1 + z2) // 2, 'lantern[hanging=true]')
    return ((x1 + x2) // 2, (z1 + z2) // 2)


# 武器屋（北西）
cx, cz = house(town, 2, 2, 10, 9, 4, 'cobblestone', 'oak_log', 'dark_oak_planks', (6, 9, 'south'))
town.fill(3, 1, 4, 9, 1, 4, 'oak_slab[type=top]')
town.set(3, 1, 3, 'anvil'); town.set(9, 1, 3, 'grindstone'); town.set(4, 1, 3, 'smithing_table')
town.spot(6, 1, 3, 'npc_weapon')
# 防具屋（北東）
house(town, 30, 2, 38, 9, 4, 'cobblestone', 'spruce_log', 'dark_oak_planks', (34, 9, 'south'))
town.fill(31, 1, 4, 37, 1, 4, 'spruce_slab[type=top]')
town.set(31, 1, 3, 'blast_furnace[facing=south]'); town.set(37, 1, 3, 'barrel')
town.spot(34, 1, 3, 'npc_armor')
# 道具屋（南西）
house(town, 2, 31, 10, 38, 4, 'oak_planks', 'oak_log', 'red_terracotta', (6, 31, 'north'))
town.fill(3, 1, 36, 9, 1, 36, 'oak_slab[type=top]')
for x in (3, 5, 7, 9):
    town.set(x, 1, 37, 'barrel'); town.set(x, 2, 37, 'potted_red_tulip')
town.set(4, 1, 37, 'brewing_stand')
town.spot(6, 1, 37, 'npc_item')
# 宿屋（南東）
house(town, 30, 31, 38, 38, 5, 'spruce_planks', 'stripped_spruce_log', 'blue_terracotta', (34, 31, 'north'), win='white_stained_glass_pane')
for x in (31, 33, 36):
    town.set(x, 1, 37, 'red_bed[facing=north,part=head]'); town.set(x, 1, 36, 'red_bed[facing=north,part=foot]')
town.set(37, 1, 32, 'oak_slab[type=top]'); town.set(31, 1, 32, 'barrel')
town.spot(35, 1, 33, 'npc_inn')
# 地図屋（北の小屋）
house(town, 13, 3, 17, 8, 3, 'birch_planks', 'birch_log', 'spruce_planks', (15, 8, 'south'))
town.set(14, 1, 4, 'cartography_table'); town.set(16, 1, 4, 'lectern[facing=south]')
town.spot(15, 1, 5, 'npc_map')
# 教会（北東の高い建物）
house(town, 23, 2, 27, 9, 6, 'white_concrete', 'quartz_pillar', 'light_blue_terracotta', (25, 9, 'south'), win='light_blue_stained_glass_pane')
town.fill(25, 10, 5, 25, 12, 5, 'quartz_pillar'); town.set(25, 13, 5, 'gold_block'); town.set(25, 14, 5, 'lightning_rod')
town.set(25, 1, 3, 'gold_block'); town.set(25, 2, 3, 'candle[candles=3,lit=true]')
for z in (5, 7):
    town.set(24, 1, z, 'oak_stairs[facing=north]'); town.set(26, 1, z, 'oak_stairs[facing=north]')
town.spot(25, 1, 4, 'npc_priest')
# 民家（南）
house(town, 13, 32, 17, 37, 3, 'oak_planks', 'oak_log', 'brown_terracotta', (15, 32, 'north'))
town.set(16, 1, 36, 'crafting_table'); town.set(14, 1, 36, 'furnace[facing=north]')
house(town, 23, 32, 27, 37, 3, 'oak_planks', 'oak_log', 'brown_terracotta', (25, 32, 'north'))
town.set(24, 1, 36, 'bookshelf'); town.set(26, 1, 36, 'bookshelf')
town.spot(25, 1, 35, 'npc_bard')
# 畑（西）と 市場の屋台（東）
for x in range(3, 12):
    for z in range(14, 27):
        if z == 20:
            town.set(x, 0, z, 'water')
        elif not (19 <= z <= 21):
            town.set(x, 0, z, 'farmland[moisture=7]')
            town.set(x, 1, z, 'wheat[age=7]' if (x + z) % 3 else 'carrots[age=7]')
town.box(2, 1, 13, 12, 1, 27, lambda x, y, z: 'oak_fence')
for z in (19, 20, 21):
    town.set(12, 1, z, 'air')
for i, (x, z, wool) in enumerate([(30, 14, 'red_wool'), (34, 14, 'yellow_wool'), (30, 25, 'lime_wool'), (34, 25, 'light_blue_wool')]):
    for (fx, fz) in ((x, z), (x + 2, z), (x, z + 2), (x + 2, z + 2)):
        town.fill(fx, 1, fz, fx, 2, fz, 'oak_fence')
    town.fill(x, 3, z, x + 2, 3, z + 2, wool)
    town.set(x + 1, 1, z + 1, ['barrel', 'composter', 'hay_block', 'melon'][i])
town.spot(36, 1, 20, 'npc_girl')
town.spot(37, 1, 23, 'npc_rancher')  # 牧場主（乗り物の よびぶえ）
town.set(38, 1, 23, 'hay_block'); town.set(38, 1, 24, 'hay_block'); town.set(38, 2, 23, 'hay_block')
town.box(35, 1, 22, 39, 1, 26, lambda *_: 'oak_fence'); town.set(37, 1, 22, 'oak_fence_gate[facing=north]')
structure('town', town, FLAT, 40, 14, 47205571, -1, no_monsters=True)

# ================================================================= 2. まものの巣（地下ダンジョン）
DW, DH = 31, 22
GY = 14  # 地表の高さ（テンプレート内）
dg = Tpl(DW, DH, DW, 22)


def dwall(x, y, z):
    r = dg.r.random()
    return 'mossy_stone_bricks' if r < 0.25 else 'cracked_stone_bricks' if r < 0.38 else 'cobblestone' if r < 0.45 else 'stone_bricks'


dg.fill(0, 0, 0, DW - 1, GY - 1, DW - 1, dwall)


def room(x1, z1, x2, z2, h=5):
    dg.fill(x1, 1, z1, x2, h, z2, 'air')
    for (x, z) in ((x1, z1), (x2, z1), (x1, z2), (x2, z2)):
        dg.set(x, 1, z, 'soul_lantern')
    for _ in range((x2 - x1) * (z2 - z1) // 12):
        x, z = dg.r.randint(x1, x2), dg.r.randint(z1, z2)
        if dg.get(x, 1, z) == 'air':
            dg.set(x, h, z, 'cobweb')
    for _ in range((x2 - x1) * (z2 - z1) // 6):
        dg.set(dg.r.randint(x1, x2), 0, dg.r.randint(z1, z2), 'mossy_cobblestone')


room(10, 11, 20, 20)          # 中央の広間
room(1, 11, 7, 19)            # 西の部屋
room(23, 11, 29, 19)          # 東の部屋
room(1, 1, 9, 7)              # 宝物庫（北西）
room(21, 1, 29, 7)            # ミミックの部屋（北東）
room(6, 23, 24, 29, 8)        # 主の間（南）
for (a, b, c, d) in ((8, 14, 9, 16), (21, 14, 22, 16), (14, 21, 16, 22), (3, 8, 5, 10), (25, 8, 27, 10)):
    dg.fill(a, 1, b, c, 3, d, 'air')
dg.fill(14, 1, 21, 16, 3, 21, 'iron_bars')   # 主の間の前の格子（まんなかだけ通れる）
dg.fill(15, 1, 21, 15, 2, 21, 'air')
for x in (8, 12, 18, 22):
    dg.fill(x, 1, 29, x, 7, 29, 'chiseled_stone_bricks')
    dg.set(x, 7, 28, 'soul_lantern[hanging=true]')
dg.fill(13, 1, 28, 17, 1, 29, 'blackstone')
# 入口の たて穴（はしご）
for y in range(1, GY + 1):
    dg.set(15, y, 10, 'ladder[facing=south]')
# 宝・ミミック・敵
dg.chest(3, 1, 2, 'south', 'chests/dungeon'); dg.chest(7, 1, 2, 'south', 'chests/dungeon')
dg.fill(4, 1, 1, 6, 1, 1, 'gold_block')
dg.chest(23, 1, 2, 'south', 'chests/dungeon'); dg.set(25, 1, 2, 'chest[facing=south]', {'id': 'minecraft:chest'}); dg.set(27, 1, 2, 'chest[facing=south]', {'id': 'minecraft:chest'})
dg.chest(15, 1, 28, 'north', 'chests/dungeon_boss')
dg.spot(15, 1, 15, 'wave_dungeon'); dg.spot(4, 1, 15, 'wave_dungeon'); dg.spot(26, 1, 15, 'wave_dungeon')
dg.spot(25, 1, 4, 'mimic'); dg.spot(5, 1, 4, 'wave_dungeon')
dg.spot(15, 1, 25, 'boss_ogre')
# 地上のほこら
dg.fill(10, GY + 1, 5, 20, DH - 1, 15, 'air')
dg.fill(10, GY, 5, 20, GY, 15, lambda x, y, z: 'mossy_stone_bricks' if dg.r.random() < 0.4 else 'stone_bricks')
for (x, z) in ((11, 6), (19, 6), (11, 14), (19, 14)):
    dg.fill(x, GY + 1, z, x, GY + 4, z, 'chiseled_stone_bricks')
    dg.set(x, GY + 5, z, 'soul_lantern')
dg.fill(13, GY + 1, 8, 17, GY + 1, 12, 'stone_brick_wall')
dg.fill(14, GY + 1, 9, 16, GY + 1, 11, 'air')
dg.set(15, GY, 10, 'ladder[facing=south]'); dg.set(15, GY, 9, 'stone_bricks')
dg.set(15, GY + 1, 13, 'skeleton_skull[rotation=8]')
structure('dungeon', dg, LAND, 26, 8, 70340118, -(GY + 1))

# ================================================================= 3. 古代都市 ルミナス（地上の遺跡）
AW, AH = 47, 24
an = Tpl(AW, AH, AW, 33)
an.fill(0, 1, 0, AW - 1, AH - 1, AW - 1, 'air')


def afloor(x, y, z):
    r = an.r.random()
    edge = min(x, z, AW - 1 - x, AW - 1 - z)
    if edge < 2 and r < 0.5:
        return 'grass_block'
    return 'moss_block' if r < 0.08 else 'tuff' if r < 0.2 else 'cracked_deepslate_tiles' if r < 0.26 else 'polished_tuff'


an.fill(0, 0, 0, AW - 1, 0, AW - 1, afloor)
for x in range(AW):  # くずれた外壁
    for (xx, zz) in ((x, 0), (x, AW - 1), (0, x), (AW - 1, x)):
        h = an.r.choice([0, 1, 2, 2, 3, 4, 5])
        if 20 <= x <= 26:
            h = 0
        an.fill(xx, 1, zz, xx, h, zz, lambda *_: 'tuff_bricks' if an.r.random() < 0.8 else 'mossy_stone_bricks') if h else None
# 大通りと 柱の列
an.fill(21, 0, 27, 25, 0, AW - 1, 'chiseled_tuff_bricks')
for z in range(30, AW - 2, 4):
    for x in (19, 27):
        h = an.r.choice([2, 4, 7, 8, 8, 9])
        an.fill(x, 1, z, x, h, z, 'chiseled_tuff')
        if h >= 7:
            an.set(x, h + 1, z, 'oxidized_cut_copper')
            an.set(x, h + 2, z, 'soul_lantern')
an.fill(31, 1, 36, 38, 1, 36, 'polished_tuff_wall')  # たおれた柱
an.fill(30, 1, 36, 30, 1, 36, 'chiseled_tuff')
# 神殿（大きな 祭壇の 広場）
an.fill(13, 1, 6, 33, 2, 26, 'tuff_bricks')
an.fill(13, 3, 6, 33, 3, 26, lambda x, y, z: 'polished_deepslate' if (x + z) % 2 else 'deepslate_tiles')
for x in range(21, 26):
    an.set(x, 1, 28, 'tuff_brick_stairs[facing=north]'); an.set(x, 2, 27, 'tuff_brick_stairs[facing=north]')
    an.set(x, 1, 27, 'tuff_bricks')
for x in range(13, 34, 4):
    for z in (6, 26):
        if not (z == 26 and 20 <= x <= 26):
            an.fill(x, 4, z, x, 4 + an.r.choice([3, 6, 9, 10]), z, 'tuff_bricks')
for z in range(10, 26, 4):
    for x in (13, 33):
        an.fill(x, 4, z, x, 4 + an.r.choice([3, 6, 9, 10]), z, 'tuff_bricks')
# 玉座
an.fill(20, 4, 7, 26, 4, 8, 'gilded_blackstone')
an.fill(22, 5, 7, 24, 5, 7, 'gold_block')
an.set(23, 6, 7, 'polished_blackstone_stairs[facing=south]')
an.fill(22, 6, 6, 24, 9, 6, 'gilded_blackstone')
an.set(21, 5, 8, 'soul_campfire'); an.set(25, 5, 8, 'soul_campfire')
for (x, z) in ((16, 10), (30, 10), (16, 22), (30, 22)):
    an.set(x, 4, z, 'amethyst_block'); an.set(x, 5, z, 'amethyst_cluster')
an.spot(23, 4, 16, 'boss_zerg')
# まわりの こわれた家
for (x1, z1, x2, z2, loot) in ((3, 4, 9, 10, True), (37, 4, 43, 10, False), (3, 30, 10, 37, False), (36, 30, 43, 38, True)):
    an.box(x1, 1, z1, x2, 1, z2, 'tuff_bricks')
    for x in range(x1, x2 + 1):
        for z in (z1, z2):
            an.fill(x, 2, z, x, an.r.choice([1, 2, 3, 4]), z, 'tuff_bricks')
    for z in range(z1, z2 + 1):
        for x in (x1, x2):
            an.fill(x, 2, z, x, an.r.choice([1, 2, 3, 4]), z, 'mossy_stone_bricks')
    an.set((x1 + x2) // 2, 1, z2, 'air')
    an.set((x1 + x2) // 2, 1, z1, 'air')
    if loot:
        an.chest(x1 + 1, 1, z1 + 1, 'south', 'chests/ancient')
    an.set(x2 - 1, 1, z1 + 1, 'soul_lantern')
    an.spot((x1 + x2) // 2, 1, (z1 + z2) // 2, 'wave_ancient')
for _ in range(40):
    x, z = an.r.randint(2, AW - 3), an.r.randint(2, AW - 3)
    if an.get(x, 1, z) == 'air':
        an.set(x, 0, z, 'sculk')
an.spot(23, 1, 41, 'npc_sage')
an.spot(23, 1, 30, 'wave_ancient')
structure('ancient', an, ['desert', 'savanna', 'plains', 'badlands', 'snowy_plains', 'meadow', 'sparse_jungle'],
          56, 20, 81920357, -1)

# ================================================================= 4. 宝のありか（宝の地図の バツじるし）
tr = Tpl(3, 4, 3, 44)
tr.fill(0, 0, 0, 2, 1, 2, 'dirt')
tr.chest(1, 0, 1, 'north', 'chests/treasure')
tr.fill(0, 2, 0, 2, 2, 2, 'coarse_dirt')
tr.set(1, 3, 1, 'skeleton_skull[rotation=4]')
structure('treasure', tr, LAND + ['beach', 'snowy_beach', 'stony_shore'], 18, 6, 36600711, -3,
          step='underground_structures', adapt='none')

# ================================================================= 宝の地図
MAPS = {  # id: (なまえ, 色, しるし, 拡大)
    'town': ('交易の町への地図', 'green', 'minecraft:village_plains', 2),
    'dungeon': ('まものの巣への地図', 'red', 'minecraft:trial_chambers', 1),
    'ancient': ('古代都市への地図', 'light_purple', 'minecraft:monument', 1),
    'treasure': ('宝の地図', 'gold', 'minecraft:red_x', 1)}
for k, (nm, col, deco, zoom) in MAPS.items():
    data(f'data/{NS}/loot_table/map/{k}.json', {'type': 'minecraft:command', 'pools': [{'rolls': 1, 'entries': [{
        'type': 'minecraft:item', 'name': 'minecraft:buried_treasure_map',
        'modifier': [
            {'type': 'minecraft:exploration_map', 'decoration': deco, 'destination': f'#{NS}:{k}',
             'search_radius': 100, 'skip_existing_chunks': False, 'zoom': zoom},
            {'type': 'minecraft:filtered', 'item_filter': {'predicates': {'minecraft:map_id': {}}},
             'on_fail': {'type': 'minecraft:discard'}},
            {'type': 'minecraft:set_name', 'target': 'item_name', 'name': {'text': nm, 'color': col}}]}]}]})
    fn(f'map/give/{k}', [
        f'execute store result score #got tk.tmp run loot give @s loot {NS}:map/{k}',
        f'execute if score #got tk.tmp matches 0 run tellraw @s {j({"text": "……近くには 見つからなかったようだ。（地図をもらえなかった）", "color": "gray"})}',
        'execute if score #got tk.tmp matches 0 run return fail',
        f'tellraw @s {j([{"text": "》 ", "color": "gold"}, {"text": nm, "color": col, "bold": True}, {"text": " を 手に入れた！ 地図を 手に持つと 場所が わかる。", "color": "white"}])}',
        'playsound minecraft:item.book.page_turn player @s ~ ~ ~ 1 1',
        'return 1'])


# ================================================================= 宝箱の中身（26.3 のルートテーブルは "modifier"）
def it(name, cnt=None, weight=1, extra=None, nm=None, col=None):
    e = {'type': 'minecraft:item', 'name': name, 'weight': weight}
    mods = []
    if cnt:
        mods.append({'type': 'minecraft:set_count', 'count': cnt if isinstance(cnt, int) else {'type': 'minecraft:uniform', 'min': cnt[0], 'max': cnt[1]}})
    if nm:
        mods.append({'type': 'minecraft:set_name', 'target': 'custom_name', 'name': {'text': nm, 'color': col or 'white', 'italic': False}})
    mods += extra or []
    if mods:
        e['modifier'] = mods
    return e


def pool(rolls, *entries):
    return {'rolls': rolls if isinstance(rolls, int) else {'type': 'minecraft:uniform', 'min': rolls[0], 'max': rolls[1]}, 'entries': list(entries)}


HERB = [{'type': 'minecraft:set_potion', 'id': 'minecraft:healing'}]
ENCH = [{'type': 'minecraft:enchant_randomly'}]


def map_entry(k, weight):
    nm, col, deco, zoom = MAPS[k]
    return {'type': 'minecraft:item', 'name': 'minecraft:buried_treasure_map', 'weight': weight, 'modifier': [
        {'type': 'minecraft:exploration_map', 'decoration': deco, 'destination': f'#{NS}:{k}', 'search_radius': 100,
         'skip_existing_chunks': False, 'zoom': zoom},
        {'type': 'minecraft:filtered', 'item_filter': {'predicates': {'minecraft:map_id': {}}}, 'on_fail': {'type': 'minecraft:discard'}},
        {'type': 'minecraft:set_name', 'target': 'item_name', 'name': {'text': nm, 'color': col}}]}


LOOT = {
    'dungeon': [pool((3, 6), it('minecraft:iron_ingot', (2, 5), 10), it('minecraft:gold_ingot', (1, 4), 6), it('minecraft:emerald', (1, 4), 8),
                     it('minecraft:bread', (2, 5), 8), it('minecraft:arrow', (8, 16), 6), it('minecraft:potion', 1, 6, HERB, 'やくそう', 'green'),
                     it('minecraft:book', 1, 4, ENCH), it('minecraft:diamond', (1, 2), 2), it('minecraft:golden_apple', 1, 1)),
                pool(1, {'type': 'minecraft:empty', 'weight': 3}, map_entry('treasure', 2), map_entry('ancient', 1))],
    'dungeon_boss': [pool(1, it('minecraft:diamond_sword', 1, 1, [{'type': 'minecraft:set_enchantments', 'enchantments': {'minecraft:sharpness': 3, 'minecraft:fire_aspect': 1}}], 'オーガキラー', 'gold')),
                     pool((3, 5), it('minecraft:diamond', (1, 3), 4), it('minecraft:emerald', (4, 10), 6), it('minecraft:golden_apple', (1, 2), 3),
                          it('minecraft:book', 1, 3, ENCH), it('minecraft:experience_bottle', (4, 8), 4)),
                     pool(1, map_entry('ancient', 1))],
    'ancient': [pool((4, 7), it('minecraft:gold_ingot', (2, 6), 10), it('minecraft:gold_nugget', (6, 18), 8, nm='古代の金貨', col='gold'),
                     it('minecraft:diamond', (1, 3), 4), it('minecraft:emerald', (3, 8), 8), it('minecraft:book', 1, 5, ENCH),
                     it('minecraft:amethyst_shard', (2, 6), 5), it('minecraft:enchanted_golden_apple', 1, 1), it('minecraft:echo_shard', (1, 2), 2))],
    'treasure': [pool(1, it('minecraft:diamond', (2, 4))),
                 pool((4, 7), it('minecraft:gold_ingot', (2, 6), 10), it('minecraft:emerald', (4, 12), 10), it('minecraft:golden_apple', 1, 3),
                      it('minecraft:gold_nugget', (8, 24), 6, nm='海賊の金貨', col='gold'), it('minecraft:book', 1, 4, ENCH),
                      it('minecraft:potion', (1, 2), 5, HERB, 'やくそう', 'green'), it('minecraft:spyglass', 1, 2)),
                 pool(1, {'type': 'minecraft:empty', 'weight': 1}, map_entry('treasure', 1))],
}
for k, pools in LOOT.items():
    data(f'data/{NS}/loot_table/chests/{k}.json', {'type': 'minecraft:chest', 'pools': pools})

# ================================================================= あたらしい敵
ENEMY_PREFIX = 'Tags:["tk.mon","tk.seen"],PersistenceRequired:0b,CustomNameVisible:1b,'


def nm(text, color):
    return f'CustomName:{{text:"{text}",color:"{color}",bold:true}},'


def eq(**slots):
    body = ','.join(f'{k}:{{id:"minecraft:{v}",count:1}}' for k, v in slots.items())
    drops = ','.join(f'{k}:0.0f' for k in slots)
    return f'equipment:{{{body}}},drop_chances:{{{drops}}},'


def attrs(**a):
    return 'attributes:[' + ','.join(f'{{id:"minecraft:{k}",base:{v}d}}' for k, v in a.items()) + '],'


def eff(*ids):
    return 'active_effects:[' + ','.join(f'{{id:"minecraft:{i}",amplifier:0b,duration:-1,show_particles:0b}}' for i in ids) + '],'


MON = {  # id: (summon する 中身, 出たときの 見た目)
    'goblin': ('minecraft:piglin', nm('ゴブリン', 'green') + eq(mainhand='stone_sword') + attrs(max_health=22, scale=0.78, movement_speed=0.38) +
               'Health:22f,IsImmuneToZombification:1b,CannotHunt:1b,'),
    'ghost': ('minecraft:vex', nm('さまよう亡霊', 'gray') + attrs(max_health=16) + 'Health:16f,' + eq(mainhand='iron_sword')),
    'knight': ('minecraft:skeleton', nm('ほねの騎士', 'white') + eq(mainhand='iron_sword', offhand='shield', head='iron_helmet', chest='iron_chestplate') +
               attrs(max_health=32, scale=1.15) + 'Health:32f,'),
    'mimic': ('minecraft:zombie', nm('ミミック', 'gold') + eq(head='chest') + attrs(max_health=40, scale=1.2, movement_speed=0.3, attack_damage=7, spawn_reinforcements=0) +
              'Health:40f,IsBaby:0b,CanPickUpLoot:0b,Silent:1b,' + eff('invisibility', 'fire_resistance')),
    'mage': ('minecraft:evoker', nm('やみの魔導士', 'dark_purple') + attrs(max_health=50) + 'Health:50f,'),
    'stoneguard': ('minecraft:zombie', nm('いわの番兵', 'gray') + eq(head='mossy_stone_bricks') +
                   attrs(max_health=44, scale=1.5, movement_speed=0.19, attack_damage=7, knockback_resistance=0.8, spawn_reinforcements=0) +
                   'Health:44f,IsBaby:0b,CanPickUpLoot:0b,' + eff('fire_resistance')),
    'warden_g': ('minecraft:husk', nm('古代のまもり手', 'aqua') + eq(head='golden_helmet', chest='golden_chestplate', mainhand='golden_sword') +
                 attrs(max_health=36, scale=1.2, spawn_reinforcements=0) + 'Health:36f,IsBaby:0b,CanPickUpLoot:0b,'),
    'archer': ('minecraft:stray', nm('古代の弓兵', 'aqua') + eq(head='golden_helmet', mainhand='bow') + attrs(max_health=28) + 'Health:28f,'),
    'thunder': ('minecraft:creeper', nm('いかずちボム', 'yellow') + 'powered:1b,ExplosionRadius:2b,Fuse:24s,' + attrs(max_health=30) + 'Health:30f,'),
}
for k, (typ, body) in MON.items():
    fn(f'mon/s/{k}', [f'summon {typ} ~ ~ ~ {{{ENEMY_PREFIX}{body.rstrip(",")}}}',
                      'particle minecraft:portal ~ ~1 ~ 0.4 0.8 0.4 0.6 40 force @a[distance=..48]'])

# ふつうの 魔物が ときどき 変身する（エリートの 7% のあと）
fn('mon/convert', [
    'execute if entity @s[type=minecraft:zombie] if score #r tk.tmp matches 8..13 run return run function tsumiki:mon/swap {k:"goblin"}',
    'execute if entity @s[type=minecraft:zombie] if score #r tk.tmp matches 14..17 run return run function tsumiki:mon/swap {k:"ghost"}',
    'execute if entity @s[type=minecraft:skeleton] if score #r tk.tmp matches 8..15 run return run function tsumiki:mon/swap {k:"knight"}',
    'execute if entity @s[type=minecraft:creeper] if score #r tk.tmp matches 8..12 run return run function tsumiki:mon/swap {k:"thunder"}'])
fn('mon/swap', ['$execute at @s run function tsumiki:mon/s/$(k)', 'tp @s ~ -400 ~', 'kill @s'])
seen_key = f'data/{NS}/function/mob/seen.mcfunction'
files[seen_key] = files[seen_key].replace('execute unless score #r tk.tmp matches ..7 run return 0\n',
                                          'execute unless score #r tk.tmp matches ..7 run return run function tsumiki:mon/convert\n')
kill_adv('mon_kill', 'tk.mon', 'mon/killed')
fn('mon/killed', ['advancement revoke @s only tsumiki:mon_kill', 'scoreboard players add @s tk.gain 25',
                  'execute store result score #r tk.tmp run random value 1..3',
                  'execute if score #r tk.tmp matches 1 run give @s minecraft:emerald 1'])
fn('mon/aura', [
    'execute if entity @s[type=minecraft:vex] run particle minecraft:soul ~ ~0.4 ~ 0.3 0.3 0.3 0.01 2 force @a[distance=..32]',
    'execute if entity @s[type=minecraft:creeper] run particle minecraft:electric_spark ~ ~1 ~ 0.4 0.6 0.4 0.2 6 force @a[distance=..32]',
    'execute if entity @s[type=minecraft:evoker] run particle minecraft:witch ~ ~1.2 ~ 0.4 0.6 0.4 0 4 force @a[distance=..32]',
    'execute if entity @s[type=minecraft:husk] run particle minecraft:glow ~ ~1.2 ~ 0.4 0.6 0.4 0 1 force @a[distance=..32]'])

# --- ダンジョンの主 オーガ
fn('mon/ogre_spawn', [
    'summon minecraft:piglin_brute ~ ~ ~ {Tags:["tk.ogre","tk.dboss","tk.seen"],PersistenceRequired:1b,CustomNameVisible:1b,'
    'CustomName:{text:"まものの巣の主 オーガ",color:"dark_red",bold:true},IsImmuneToZombification:1b,Health:220f,'
    'attributes:[{id:"minecraft:max_health",base:220d},{id:"minecraft:scale",base:2.0d},{id:"minecraft:attack_damage",base:9d},'
    '{id:"minecraft:knockback_resistance",base:1d},{id:"minecraft:follow_range",base:40d},{id:"minecraft:armor",base:6d}],'
    'equipment:{mainhand:{id:"minecraft:golden_axe",count:1}},drop_chances:{mainhand:0.0f}}',
    'particle minecraft:large_smoke ~ ~2 ~ 2 2 2 0.05 200 force', 'particle minecraft:flame ~ ~1 ~ 2 1 2 0.1 100 force',
    'playsound minecraft:entity.ravager.roar hostile @a[distance=..48] ~ ~ ~ 2 0.6',
    'title @a[distance=..32] times 10 50 20',
    f'title @a[distance=..32] subtitle {j({"text": "まものの巣の主 オーガが あらわれた！", "color": "red"})}',
    f'title @a[distance=..32] title {j({"text": "ボスせんとう", "color": "dark_red", "bold": True})}'])
fn('mon/ogre_tick', [  # 10tickごと
    'particle minecraft:angry_villager ~ ~4 ~ 0.6 0.3 0.6 0 1 force @a[distance=..32]',
    'scoreboard players add @s tk.t 1',
    f'execute if score @s tk.t matches 8 run tellraw @a[distance=..24] {j({"text": "オーガが オノを 大きく ふりかぶった！ はなれろ！", "color": "red"})}',
    'execute if score @s tk.t matches 8 run effect give @s minecraft:slowness 2 5 true',
    'execute if score @s tk.t matches 8..10 run particle minecraft:dust{color:[1.0,0.2,0.0],scale:2.0} ~ ~0.2 ~ 3 0 3 0 50 force @a[distance=..32]',
    'execute if score @s tk.t matches 11.. run function tsumiki:mon/ogre_slam',
    'execute if entity @s[tag=!tk.angry] store result score #h tk.tmp run data get entity @s Health',
    'execute if entity @s[tag=!tk.angry] if score #h tk.tmp matches ..100 run function tsumiki:mon/ogre_angry'])
fn('mon/ogre_slam', [
    'scoreboard players set @s tk.t 0',
    'particle minecraft:explosion_emitter ~ ~ ~ 1 0 1 0 2 force',
    'particle minecraft:block{block_state:{id:"minecraft:cobblestone"}} ~ ~0.3 ~ 3 0.2 3 0 150 force',
    'playsound minecraft:entity.generic.explode hostile @a[distance=..48] ~ ~ ~ 1 0.5',
    'execute as @a[distance=..6,gamemode=!spectator,gamemode=!creative] run damage @s 9 minecraft:mob_attack by @e[tag=tk.ogre,limit=1,sort=nearest]',
    'effect give @a[distance=..6,gamemode=!spectator,gamemode=!creative] minecraft:levitation 1 3 true'])
fn('mon/ogre_angry', [
    'tag @s add tk.angry', 'effect give @s minecraft:speed infinite 0 true', 'effect give @s minecraft:strength infinite 0 true',
    'execute positioned ~3 ~ ~ run function tsumiki:mon/s/goblin', 'execute positioned ~-3 ~ ~ run function tsumiki:mon/s/goblin',
    'execute positioned ~ ~ ~3 run function tsumiki:mon/s/goblin',
    f'tellraw @a[distance=..32] {j({"text": "オーガが ほえ、ゴブリンの 手下を よびよせた！", "color": "dark_red", "bold": True})}',
    'playsound minecraft:entity.ravager.roar hostile @a[distance=..48] ~ ~ ~ 2 0.8'])
kill_adv('ogre_kill', 'tk.ogre', 'mon/ogre_killed')
fn('mon/ogre_killed', [
    'advancement revoke @s only tsumiki:ogre_kill',
    'scoreboard players add @s tk.gain 200', 'give @s minecraft:emerald 8',
    'execute at @s run particle minecraft:totem_of_undying ~ ~1 ~ 1 1 1 0.5 150 force',
    f'tellraw @a {j([{"selector": "@s", "color": "yellow"}, {"text": " は まものの巣の主 オーガを たおした！", "color": "gold", "bold": True}])}',
    'execute at @s run scoreboard players set @a[distance=..48] tk.ogre 1',
    'scoreboard players set @s tk.ogre 1',
    'execute at @s as @a[distance=..48] at @s run playsound minecraft:ui.toast.challenge_complete master @s ~ ~ ~ 1 1'])

# --- 古代王 ゼルグ
fn('mon/zerg_spawn', [
    'summon minecraft:wither_skeleton ~ ~ ~ {Tags:["tk.zerg","tk.dboss","tk.seen"],PersistenceRequired:1b,CustomNameVisible:1b,'
    'CustomName:{text:"古代王 ゼルグ",color:"dark_aqua",bold:true},Health:320f,'
    'attributes:[{id:"minecraft:max_health",base:320d},{id:"minecraft:scale",base:2.4d},{id:"minecraft:attack_damage",base:10d},'
    '{id:"minecraft:knockback_resistance",base:1d},{id:"minecraft:follow_range",base:48d},{id:"minecraft:armor",base:10d},{id:"minecraft:movement_speed",base:0.28d}],'
    'equipment:{mainhand:{id:"minecraft:netherite_sword",count:1},head:{id:"minecraft:golden_helmet",count:1}},'
    'drop_chances:{mainhand:0.0f,head:0.0f},'
    'active_effects:[{id:"minecraft:fire_resistance",amplifier:0b,duration:-1,show_particles:0b}]}',
    'summon minecraft:lightning_bolt ~ ~ ~',
    'particle minecraft:sculk_soul ~ ~2 ~ 2 2 2 0.1 200 force', 'particle minecraft:soul_fire_flame ~ ~1 ~ 3 1 3 0.05 200 force',
    'playsound minecraft:entity.wither.spawn hostile @a[distance=..64] ~ ~ ~ 1 0.8',
    'title @a[distance=..40] times 10 60 20',
    f'title @a[distance=..40] subtitle {j({"text": "古代王 ゼルグが ねむりから さめた！", "color": "aqua"})}',
    f'title @a[distance=..40] title {j({"text": "ボスせんとう", "color": "dark_aqua", "bold": True})}'])
fn('mon/zerg_tick', [  # 10tickごと
    'particle minecraft:soul_fire_flame ~ ~3 ~ 0.8 1.4 0.8 0.02 6 force @a[distance=..48]',
    'particle minecraft:sculk_soul ~ ~1 ~ 1 0.2 1 0.02 2 force @a[distance=..48]',
    'scoreboard players add @s tk.t 1', 'scoreboard players add @s tk.t2 1',
    'execute if score @s tk.t matches 6 if entity @a[distance=..14,gamemode=!creative,gamemode=!spectator] run function tsumiki:mob/breath {p:"minecraft:soul_fire_flame",q:"minecraft:sculk_soul",kind:"soul",n:22}',
    'execute if score @s tk.t matches 6.. run scoreboard players set @s tk.t 0',
    'execute if score @s tk.t2 matches 24.. run function tsumiki:mon/zerg_call',
    'execute if entity @s[tag=tk.angry] if score @s tk.t2 matches 12 run function tsumiki:mon/zerg_bolts',
    'execute if entity @s[tag=!tk.angry] store result score #h tk.tmp run data get entity @s Health',
    'execute if entity @s[tag=!tk.angry] if score #h tk.tmp matches ..160 run function tsumiki:mon/zerg_angry'])
fn('mon/zerg_call', [
    'scoreboard players set @s tk.t2 0',
    'execute store result score #c tk.tmp if entity @e[type=minecraft:vex,tag=tk.mon,distance=..32]',
    'execute if score #c tk.tmp matches 6.. run return 0',
    'execute positioned ~2 ~2 ~ run function tsumiki:mon/s/ghost', 'execute positioned ~-2 ~2 ~ run function tsumiki:mon/s/ghost',
    f'tellraw @a[distance=..32] {j({"text": "ゼルグが 亡霊を よびだした！", "color": "dark_aqua"})}',
    'playsound minecraft:entity.evoker.prepare_summon hostile @a[distance=..48] ~ ~ ~ 1 0.6'])
fn('mon/zerg_angry', [
    'tag @s add tk.angry', 'effect give @s minecraft:speed infinite 0 true',
    'summon minecraft:lightning_bolt ~ ~ ~',
    f'tellraw @a[distance=..40] {j({"text": "ゼルグの 王冠が 光った！ いかずちが ふりそそぐ！ 青い輪から はなれろ！", "color": "aqua", "bold": True})}'])
fn('mon/zerg_bolts', ['execute at @a[distance=..28,gamemode=!creative,gamemode=!spectator] run summon minecraft:marker ~ ~ ~ {Tags:["tk.bolt"]}',
                      'playsound minecraft:entity.evoker.prepare_attack hostile @a[distance=..40] ~ ~ ~ 1 0.6'])
fn('mon/bolt_tick', ['scoreboard players add @s tk.t 1'] +
   [ln.replace('^', '~') for ln in ring('minecraft:dust{color:[0.2,0.7,1.0],scale:2.0}', 2.0, 0.15, 16)] + [
    'execute if score @s tk.t matches 26.. run summon minecraft:lightning_bolt ~ ~ ~',
    'execute if score @s tk.t matches 26.. run kill @s'])
fn('mob/hit/soul', ['tag @s add tk.burned', f'damage @s 6 minecraft:in_fire {BY}', 'effect give @s minecraft:wither 3 0'])
kill_adv('zerg_kill', 'tk.zerg', 'mon/zerg_killed')
fn('mon/zerg_killed', [
    'advancement revoke @s only tsumiki:zerg_kill',
    'scoreboard players add @s tk.gain 400', 'give @s minecraft:emerald 16',
    'execute at @s run particle minecraft:end_rod ~ ~2 ~ 3 3 3 0.2 300 force',
    'execute at @s run particle minecraft:totem_of_undying ~ ~2 ~ 2 2 2 0.6 200 force',
    'kill @e[type=minecraft:vex,tag=tk.mon,distance=..48]',
    f'tellraw @a {j([{"selector": "@s", "color": "yellow"}, {"text": " は 古代王ゼルグを しずめた！ 都に 光が もどっていく……", "color": "aqua", "bold": True}])}',
    'execute at @s run scoreboard players set @a[distance=..48] tk.zerg 1',
    'scoreboard players set @s tk.zerg 1',
    'execute at @s as @a[distance=..48] at @s run playsound minecraft:ui.toast.challenge_complete master @s ~ ~ ~ 1 0.8'])

# --- ダンジョンボスの HPバー（いちばん近い ボス）
fn('mon/dbar', [
    'scoreboard players set #b tk.tmp 0',
    'execute as @a[gamemode=!spectator] at @s as @e[tag=tk.dboss,distance=..40,limit=1,sort=nearest] run function tsumiki:mon/dbar_here',
    'execute if score #b tk.tmp matches 0 run bossbar set tsumiki:dboss visible false'])
fn('mon/dbar_here', [
    'scoreboard players set #b tk.tmp 1',
    'bossbar set tsumiki:dboss visible true',
    'bossbar set tsumiki:dboss name {"selector":"@s"}',
    'execute at @s run bossbar set tsumiki:dboss players @a[distance=..40]',
    'execute store result bossbar tsumiki:dboss max run attribute @s minecraft:max_health base get',
    'execute store result bossbar tsumiki:dboss value run data get entity @s Health'])

# ================================================================= 構造物の しかけ（マーカー）
SPOTS = {  # kind: (近づく距離, 中身)
    'wave_dungeon': (9, ['function tsumiki:spot/wave_dungeon']),
    'wave_ancient': (10, ['function tsumiki:spot/wave_ancient']),
    'mimic': (4, ['function tsumiki:mon/s/mimic', 'playsound minecraft:block.chest.open hostile @a[distance=..16] ~ ~ ~ 1 0.5',
                  f'tellraw @a[distance=..16] {j({"text": "宝箱が……うごいた！？ ミミックだ！", "color": "gold", "bold": True})}']),
    'boss_ogre': (11, ['function tsumiki:mon/ogre_spawn']),
    'boss_zerg': (12, ['function tsumiki:mon/zerg_spawn']),
}
WAVES = {
    'dungeon': [('goblin', 'stoneguard', 'goblin'), ('knight', 'goblin', 'knight'), ('stoneguard', 'mage'), ('goblin', 'goblin', 'knight')],
    'ancient': [('warden_g', 'archer', 'ghost'), ('warden_g', 'warden_g'), ('archer', 'ghost', 'ghost')]}
for w, sets in WAVES.items():
    lines = ['execute store result score #r tk.tmp run random value 1..%d' % len(sets)]
    for i, s in enumerate(sets):
        fn(f'spot/{w}_{i}', [f'execute positioned ~{(n - 1) * 1.5} ~ ~{(n % 2) * 1.5} run function tsumiki:mon/s/{m}' for n, m in enumerate(s)])
        lines.append(f'execute if score #r tk.tmp matches {i + 1} run function tsumiki:spot/{w}_{i}')
    fn(f'spot/wave_{w}', lines + ['particle minecraft:large_smoke ~ ~1 ~ 1.5 0.5 1.5 0.05 60 force',
                                  'playsound minecraft:entity.evoker.prepare_summon hostile @a[distance=..24] ~ ~ ~ 1 0.9',
                                  f'tellraw @a[distance=..16] {j({"text": "魔物の むれが あらわれた！", "color": "red"})}'])

# --- NPC
SAY = {}
NPCS = {  # id: (なまえ, 色, 職業, 種類, 話す？)
    'weapon': ('武器屋 ガルド', 'gold', 'weaponsmith', 'plains', False),
    'armor': ('防具屋 ブレン', 'gold', 'armorer', 'plains', False),
    'item': ('道具屋 ミル', 'gold', 'cleric', 'plains', False),
    'inn': ('宿屋の おかみ マーサ', 'aqua', 'butcher', 'plains', True),
    'map': ('地図屋 コンパ', 'aqua', 'cartographer', 'plains', True),
    'priest': ('神父 ロウ', 'aqua', 'cleric', 'snow', True),
    'girl': ('町むすめ リナ', 'light_purple', 'none', 'savanna', True),
    'bard': ('吟遊詩人 ソラ', 'light_purple', 'librarian', 'taiga', True),
    'sage': ('古代の語り部', 'dark_aqua', 'nitwit', 'swamp', True),
}


def comp(name=None, col='white', ench=None):
    c = {}
    if name:
        c['"minecraft:custom_name"'] = f'{{text:"{name}",color:"{col}",italic:0b}}'
    if ench:
        c['"minecraft:enchantments"'] = '{' + ','.join(f'"minecraft:{k}":{v}' for k, v in ench.items()) + '}'
    return (',components:{' + ','.join(f'{k}:{v}' for k, v in c.items()) + '}') if c else ''


def offer(price, item, cnt=1, name=None, col='white', ench=None, buy='emerald', extra=''):
    return (f'{{buy:{{id:"minecraft:{buy}",count:{price}}},sell:{{id:"minecraft:{item}",count:{cnt}{comp(name, col, ench)}{extra}}},'
            'maxUses:9999,rewardExp:0b,xp:0,priceMultiplier:0.0f}')


HERB_C = ',components:{"minecraft:potion_contents":{potion:"minecraft:healing"},"minecraft:custom_name":{text:"やくそう",color:"green",italic:0b}}'
HERB2_C = ',components:{"minecraft:potion_contents":{potion:"minecraft:strong_healing"},"minecraft:custom_name":{text:"じょうやくそう",color:"green",italic:0b}}'
HOLY_C = (',components:{"minecraft:custom_name":{text:"まほうのせいすい",color:"aqua",italic:0b},"minecraft:custom_data":{tk_mp:1b},'
          '"minecraft:lore":[{text:"のむと MPが 30 回復する",color:"gray",italic:0b}],"minecraft:enchantment_glint_override":1b}')
SHOPS = {
    'weapon': [offer(3, 'iron_sword', 1, 'はがねの剣', 'white', {'sharpness': 1}),
               offer(6, 'bow', 1, 'かりゅうどの弓', 'green', {'power': 2}),
               offer(1, 'arrow', 16),
               offer(7, 'crossbow', 1, 'はやうちボウガン', 'green', {'quick_charge': 2}),
               offer(10, 'diamond_sword', 1, 'せいなる剣', 'aqua', {'sharpness': 3, 'smite': 2}),
               offer(16, 'mace', 1, 'ほしくだきのハンマー', 'gold', {'density': 2})],
    'armor': [offer(3, 'iron_helmet'), offer(5, 'iron_chestplate'), offer(4, 'iron_leggings'), offer(2, 'iron_boots'),
              offer(2, 'shield', 1, 'うろこの盾', 'white'),
              offer(14, 'diamond_chestplate', 1, 'まもりのよろい', 'aqua', {'protection': 2})],
    'item': ['{buy:{id:"minecraft:emerald",count:1},sell:{id:"minecraft:potion",count:1' + HERB_C + '},maxUses:9999,rewardExp:0b,xp:0,priceMultiplier:0.0f}',
             '{buy:{id:"minecraft:emerald",count:3},sell:{id:"minecraft:potion",count:1' + HERB2_C + '},maxUses:9999,rewardExp:0b,xp:0,priceMultiplier:0.0f}',
             '{buy:{id:"minecraft:emerald",count:2},sell:{id:"minecraft:honey_bottle",count:1' + HOLY_C + '},maxUses:9999,rewardExp:0b,xp:0,priceMultiplier:0.0f}',
             offer(1, 'bread', 6), offer(1, 'torch', 16), offer(2, 'golden_carrot', 4), offer(2, 'firework_rocket', 8),
             offer(16, 'emerald', 1, buy='rotten_flesh'), offer(12, 'emerald', 1, buy='bone'),
             offer(8, 'emerald', 1, buy='string'), offer(6, 'emerald', 1, buy='gunpowder')],
}
for k, (name, col, prof, vtype, talk) in NPCS.items():
    tags = f'"tk.townnpc","tk.n.{k}"'
    offers = f',Offers:{{Recipes:[{",".join(SHOPS[k])}]}}' if k in SHOPS else ''
    body = [f'summon minecraft:villager ~ ~ ~ {{NoAI:1b,Invulnerable:1b,PersistenceRequired:1b,CustomNameVisible:1b,'
            f'CustomName:{{text:"{name}",color:"{col}",bold:true}},Tags:[{tags}],'
            f'VillagerData:{{profession:"minecraft:{prof}",type:"minecraft:{vtype}",level:5}},VillagerDataFinalized:1b,Xp:250{offers}}}']
    if talk:
        body.append(f'summon minecraft:interaction ~ ~ ~ {{width:1.0f,height:2.2f,response:1b,Tags:["tk.townnpc","tk.ntalk","tk.n.{k}"]}}')
    body += ['execute as @e[type=minecraft:villager,tag=tk.townnpc,distance=..0.5] at @s run tp @s ~ ~ ~ facing entity @p',
             'particle minecraft:happy_villager ~ ~1 ~ 0.4 0.8 0.4 0 10']
    fn(f'npc/make/{k}', body)
    SPOTS[f'npc_{k}'] = (40, [f'function tsumiki:npc/make/{k}'])
go = []
for k, (dist, body) in SPOTS.items():
    if body:
        fn(f'spot/do/{k}', [f'execute unless entity @a[distance=..{dist},gamemode=!spectator] run return 0'] + body + ['kill @s'])
        go.append(f'execute if entity @s[tag=tk.sp.{k}] run return run function tsumiki:spot/do/{k}')
fn('spot/go', go)

# --- 場所に 入ったときの あいさつ（1人 1回）
for k, (title, sub, col, flag) in {
    'town': ('交易の町 ベルン', 'お店・宿屋・地図屋が ある 安全な 町', 'green', 'tk.town'),
    'dungeon': ('まものの巣', '奥には 巣の主が ひそんでいる……', 'red', None),
    'ancient': ('古代都市 ルミナス', 'ねむれる 王の 都', 'aqua', None)}.items():
    data(f'data/{NS}/advancement/visit_{k}.json', {
        'criteria': {'v': {'trigger': 'minecraft:location', 'conditions': {'player': {
            'type': 'minecraft:entity_properties', 'entity': 'this', 'predicate': {'minecraft:location': {'structures': f'{NS}:{k}'}}}}}},
        'rewards': {'function': f'{NS}:place/{k}'}})
    fn(f'place/{k}', ['title @s times 10 70 20', f'title @s subtitle {j({"text": sub, "color": "white"})}',
                      f'title @s title {j({"text": title, "color": col, "bold": True})}',
                      'playsound minecraft:block.note_block.chime master @s ~ ~ ~ 1 0.8'] +
       ([f'scoreboard players set @s {flag} 1'] if flag else []))

# --- 話す NPC
data(f'data/{NS}/advancement/talk_npc.json', {
    'criteria': {'t': {'trigger': 'minecraft:player_interacted_with_entity',
                       'conditions': {'entity': {'type': 'minecraft:entity_properties', 'entity': 'this',
                                                 'predicate': {'minecraft:entity_type': 'minecraft:interaction',
                                                               'minecraft:entity_tags': {'any_of': ['tk.ntalk']}}}}}},
    'rewards': {'function': f'{NS}:npc/talk'}})
talk = ['advancement revoke @s only tsumiki:talk_npc', 'tag @s add tk.me',
        'execute as @e[type=minecraft:interaction,tag=tk.ntalk,distance=..8] if function tsumiki:npc/is_me run tag @s add tk.hit',
        'playsound minecraft:entity.villager.ambient neutral @s ~ ~ ~ 1 1']
for k, v in NPCS.items():
    if v[4]:
        talk.append(f'execute if entity @e[type=minecraft:interaction,tag=tk.hit,tag=tk.n.{k}] run function tsumiki:npc/say/{k}')
talk += ['execute as @e[type=minecraft:interaction,tag=tk.hit] run data remove entity @s interaction',
         'tag @e[type=minecraft:interaction,tag=tk.hit] remove tk.hit', 'tag @s remove tk.me']
fn('npc/talk', talk)
fn('npc/is_me', ['execute on target if entity @s[tag=tk.me] run return 1', 'return 0'])


def who(k):
    name, col = NPCS[k][0], NPCS[k][1]
    return {'text': f'【{name}】', 'color': col}


def says(k, *t):
    return [f'tellraw @s {j([who(k), {"text": x, "color": "white"}])}' for x in t]


def rnd_say(k, lines):
    out = [f'execute store result score #r tk.tmp run random value 1..{len(lines)}']
    for i, ln in enumerate(lines):
        out.append(f'execute if score #r tk.tmp matches {i + 1} run tellraw @s {j([who(k), {"text": ln, "color": "white"}])}')
    return out


def dialog(name, title, msg, buttons, exit_label='やめる'):
    data(f'data/{NS}/dialog/{name}.json', {
        'type': 'minecraft:multi_action', 'title': title,
        'body': [{'type': 'minecraft:plain_message', 'width': 320, 'contents': {'text': msg}}],
        'actions': [{'label': lb, 'tooltip': {'text': tip}, 'action': {'type': 'minecraft:run_command', 'command': cmd}}
                    for lb, tip, cmd in buttons],
        'columns': 1, 'exit_action': {'label': {'text': exit_label}}})


dialog('inn', {'text': '宿屋', 'color': 'aqua', 'bold': True},
       'マーサ「旅の おかた、ようこそ！ ひと晩 エメラルド 2つ だよ。HPも MPも すっかり 元気に なるよ。ここで 目ざめるように なるからね。」',
       [({'text': 'とまる（エメラルド 2）', 'color': 'green'}, 'HP・MP 全回復。この宿が 復活地点になる', '/trigger tk.shop set 1')])
dialog('map', {'text': '地図屋', 'color': 'aqua', 'bold': True},
       'コンパ「どこへでも 案内するよ。地図を 手に持てば、しるしの 場所が わかるのさ。」',
       [({'text': '宝の地図（エメラルド 3）', 'color': 'gold'}, '赤い バツじるしを 掘ってみよう', '/trigger tk.shop set 2'),
        ({'text': 'まものの巣への地図（エメラルド 5）', 'color': 'red'}, '地下ダンジョン。奥に 巣の主 オーガ', '/trigger tk.shop set 3'),
        ({'text': '古代都市への地図（エメラルド 10）', 'color': 'light_purple'}, 'ねむれる 古代王の 都', '/trigger tk.shop set 4'),
        ({'text': 'べつの 交易の町への地図（エメラルド 2）', 'color': 'green'}, 'ほかの 町を さがす', '/trigger tk.shop set 5')])
dialog('priest', {'text': '教会', 'color': 'aqua', 'bold': True},
       'ロウ「迷える 子よ、なにを のぞみますか？」',
       [({'text': 'どく・のろいを はらう（無料）', 'color': 'green'}, 'わるい 効果を ぜんぶ 消す', '/trigger tk.shop set 6'),
        ({'text': '役職を かえる', 'color': 'aqua'}, '役職えらびの 画面を ひらく', '/trigger tk.menu'),
        ({'text': 'つよさを みる', 'color': 'yellow'}, 'レベル・けいけんち・クエスト', '/trigger tk.status')])
fn('npc/say/inn', says('inn', 'いらっしゃい！ 宿屋へ ようこそ。') + ['dialog show @s tsumiki:inn'])
fn('npc/say/map', says('map', 'やあ、冒険者さん。地図は いらないかい？') + ['dialog show @s tsumiki:map'])
fn('npc/say/priest', says('priest', 'よくぞ 来られました。神の ご加護を。') + ['dialog show @s tsumiki:priest'])
fn('npc/say/girl', rnd_say('girl', [
    '南の 森の 地下には「まものの巣」が あるんだって。奥には 大きな オーガが いるらしいわ！',
    '地図屋の コンパさんは、宝の地図も 売ってるのよ。赤い バツじるしの 下を 掘ってみて！',
    '宿屋に とまると HPも MPも ぜんぶ 回復するの。マーサさんの シチューは 最高よ！',
    '道具屋で ゾンビの くさった肉や ほねを 買いとってくれるの。エメラルドを かせげるわ。',
    '夜は「いかずちボム」に 気をつけて！ 光る クリーパーは 爆発が 大きいの。']))
fn('npc/say/bard', rnd_say('bard', [
    '♪ 東の 空に ヴァルガ 舞い、炎の 雨が 大地を こがす～',
    '♪ 古代の 都 ルミナス、王は 亡霊と ともに ねむる～ 王冠に いかずち やどり～',
    '♪ 宝箱には ご用心～ ときどき 牙を むく ミミック～',
    '♪ ほねの 騎士は 盾を かまえ、ゴブリンは むれで おそいかかる～',
    '旅の 話を 歌に するのが ぼくの 仕事さ。きみの 冒険も いつか 歌に しよう！']))
fn('npc/say/sage', rnd_say('sage', [
    'ここは かつて 栄えた 都 ルミナス……。王ゼルグは 死してなお 都を まもりつづけて おる。',
    '神殿の 祭壇に 近づけば、王が 目を さますであろう。王冠が 光れば いかずちが ふる。青い輪から はなれるのじゃ。',
    '王を しずめれば、この 都に ふたたび 光が もどるであろう……。',
    'こわれた 家々には、古代の 金貨が ねむっておる。亡霊たちに 気をつけてな。']))

# --- お店の トリガー（tk.shop）
fn('shop/pay', [  # #p tk.tmp こ の エメラルドを はらう（たりなければ 失敗）
    'execute store result score #e tk.tmp run clear @s minecraft:emerald 0',
    'execute if score #e tk.tmp < #p tk.tmp run return fail',
    'execute store result storage tsumiki:tmp pay.n int 1 run scoreboard players get #p tk.tmp',
    'function tsumiki:shop/clear with storage tsumiki:tmp pay',
    'return 1'])
fn('shop/clear', ['$clear @s minecraft:emerald $(n)'])
NOMONEY = f'tellraw @s {j({"text": "エメラルドが たりない……。", "color": "red"})}'
FAR = f'tellraw @s {j({"text": "お店の 人の 近くで えらんでね。", "color": "gray"})}'
fn('shop/use', [
    'scoreboard players operation #s tk.tmp = @s tk.shop', 'scoreboard players set @s tk.shop 0',
    'execute if score #s tk.tmp matches 1 run return run function tsumiki:shop/inn',
    'execute if score #s tk.tmp matches 2 run return run function tsumiki:shop/map {k:"treasure",n:3}',
    'execute if score #s tk.tmp matches 3 run return run function tsumiki:shop/map {k:"dungeon",n:5}',
    'execute if score #s tk.tmp matches 4 run return run function tsumiki:shop/map {k:"ancient",n:10}',
    'execute if score #s tk.tmp matches 5 run return run function tsumiki:shop/map {k:"town",n:2}',
    'execute if score #s tk.tmp matches 6 run return run function tsumiki:shop/cure',
    'execute if score #s tk.tmp matches 11..14 run return run function tsumiki:shop/remap'])
REMAP = {11: (9, 'town'), 12: (10, 'treasure'), 13: (11, 'dungeon'), 14: (12, 'ancient')}
fn('shop/remap', [
    f'execute unless entity @e[type=minecraft:villager,tag=tk.elder,distance=..8] run return run {FAR}'] + [
    f'execute if score #s tk.tmp matches {v} if score @s tk.q matches {q} run return run function tsumiki:map/give/{k}' for v, (q, k) in REMAP.items()])
addto('elder/remind_q', [
    f'execute if score @s tk.q matches {q} run tellraw @s {j([{"text": "　"}, {"text": "[地図を もう一度 もらう]", "color": "gold", "click_event": {"action": "run_command", "command": f"/trigger tk.shop set {v}"}}])}'
    for v, (q, k) in REMAP.items()])
fn('shop/inn', [
    f'execute unless entity @e[type=minecraft:villager,tag=tk.n.inn,distance=..8] run return run {FAR}',
    'scoreboard players set #p tk.tmp 2',
    f'execute unless function tsumiki:shop/pay run return run {NOMONEY}',
    'effect give @s minecraft:instant_health 1 10 true', 'effect give @s minecraft:saturation 1 10 true',
    'effect give @s minecraft:regeneration 30 1 true',
    'scoreboard players operation @s tk.mp = @s tk.mpmax',
    'spawnpoint @s ~ ~ ~',
    'execute store result score #time tk.tmp run time query minecraft:day',
    'execute if score #time tk.tmp matches 12500.. run time set 0',
    'title @s times 20 60 20', f'title @s title {j({"text": "おはようございます", "color": "yellow"})}',
    f'title @s subtitle {j({"text": "ぐっすり 眠って HPも MPも 元どおり！", "color": "white"})}',
    'playsound minecraft:block.note_block.bell master @s ~ ~ ~ 1 0.8',
    'playsound minecraft:block.note_block.bell master @s ~ ~ ~ 1 1.2',
    'playsound minecraft:block.note_block.chime master @s ~ ~ ~ 1 1.6',
    f'tellraw @s {j({"text": "（この 宿屋が 復活地点に なった）", "color": "gray"})}'])
fn('shop/map', [
    f'execute unless entity @e[type=minecraft:villager,tag=tk.n.map,distance=..8] run return run {FAR}',
    '$scoreboard players set #p tk.tmp $(n)',
    f'execute unless function tsumiki:shop/pay run return run {NOMONEY}',
    '$execute unless function tsumiki:map/give/$(k) run give @s minecraft:emerald $(n)'])
fn('shop/cure', [
    f'execute unless entity @e[type=minecraft:villager,tag=tk.n.priest,distance=..8] run return run {FAR}',
    'effect clear @s minecraft:poison', 'effect clear @s minecraft:wither', 'effect clear @s minecraft:slowness',
    'effect clear @s minecraft:weakness', 'effect clear @s minecraft:hunger', 'effect clear @s minecraft:mining_fatigue',
    'effect clear @s minecraft:blindness', 'effect clear @s minecraft:darkness', 'effect clear @s minecraft:nausea',
    'particle minecraft:end_rod ~ ~1 ~ 0.4 0.8 0.4 0.05 40', 'playsound minecraft:block.beacon.activate player @s ~ ~ ~ 1 1.5',
    *says('priest', 'わるいものは はらわれました。ゆきなさい。')])

# --- まほうのせいすい（MP回復）
data(f'data/{NS}/advancement/drink_mp.json', {
    'criteria': {'d': {'trigger': 'minecraft:consume_item', 'conditions': {
        'item': {'items': 'minecraft:honey_bottle', 'predicates': {'minecraft:custom_data': '{tk_mp:1b}'}}}}},
    'rewards': {'function': f'{NS}:magic/drink'}})
fn('magic/drink', ['advancement revoke @s only tsumiki:drink_mp', 'scoreboard players add @s tk.mp 30',
                   'execute if score @s tk.mp > @s tk.mpmax run scoreboard players operation @s tk.mp = @s tk.mpmax',
                   'particle minecraft:glow ~ ~1 ~ 0.4 0.6 0.4 0 20', 'playsound minecraft:block.amethyst_block.chime player @s ~ ~ ~ 1 1.4',
                   f'tellraw @s {j({"text": "MPが 30 回復した！", "color": "aqua"})}'])

# --- 宝を 掘りあてた
data(f'data/{NS}/advancement/dig_treasure.json', {
    'criteria': {'d': {'trigger': 'minecraft:player_generates_container_loot', 'conditions': {'loot_tables': f'{NS}:chests/treasure'}}},
    'rewards': {'function': f'{NS}:place/treasure'}})
fn('place/treasure', [
    'advancement revoke @s only tsumiki:dig_treasure',
    'scoreboard players set @s tk.dig 1', 'scoreboard players add @s tk.gain 60',
    'title @s times 5 50 20', f'title @s title {j({"text": "お宝 はっけん！", "color": "gold", "bold": True})}',
    'particle minecraft:totem_of_undying ~ ~1 ~ 0.6 0.6 0.6 0.4 80', 'particle minecraft:wax_on ~ ~1 ~ 1 1 1 0 40',
    'playsound minecraft:ui.toast.challenge_complete master @s ~ ~ ~ 1 1.3'])

# ================================================================= 既存の処理への つなぎこみ
new_objs = [('tk.town', 'dummy'), ('tk.dig', 'dummy'), ('tk.ogre', 'dummy'), ('tk.zerg', 'dummy'), ('tk.shop', 'trigger')]
for n, c in new_objs:
    objs.append((n, c, None))
addto('load', [f'scoreboard objectives add {n} {c}' for n, c in new_objs] + [
    f'bossbar add tsumiki:dboss {j({"text": "ボス", "color": "red"})}', 'bossbar set tsumiki:dboss color red',
    'bossbar set tsumiki:dboss style notched_10'])
addto('tick', ['execute as @e[type=minecraft:marker,tag=tk.bolt] at @s run function tsumiki:mon/bolt_tick'])
addto('loop', [
    'scoreboard players enable @a tk.shop',
    'execute as @a[scores={tk.shop=1..}] at @s run function tsumiki:shop/use',
    'execute as @e[type=minecraft:marker,tag=tk.spot] at @s if entity @a[distance=..48] run function tsumiki:spot/go',
    'execute as @e[tag=tk.mon] at @s run function tsumiki:mon/aura',
    'execute as @e[type=minecraft:piglin_brute,tag=tk.ogre] at @s run function tsumiki:mon/ogre_tick',
    'execute as @e[type=minecraft:wither_skeleton,tag=tk.zerg] at @s run function tsumiki:mon/zerg_tick',
    'function tsumiki:mon/dbar'])
addto('player/init', ['scoreboard players set @s tk.town 0', 'scoreboard players set @s tk.dig 0',
                      'scoreboard players set @s tk.ogre 0', 'scoreboard players set @s tk.zerg 0'])
hp_key = f'data/{NS}/function/player/help.mcfunction'
lines = files[hp_key].rstrip('\n').split('\n')
lines[-1:-1] = [info('・世界には「交易の町」「まものの巣（ダンジョン）」「古代都市」「宝のありか」が ある。地図は 村長や 町の地図屋から'),
                info('・町では 武器屋・防具屋・道具屋で エメラルドと 交換。宿屋で 全回復、教会で どく消し'),
                info('・ゴブリン・ほねの騎士・さまよう亡霊・いかずちボム・ミミック などの 魔物も いる')]
files[hp_key] = '\n'.join(lines) + '\n'
un_key = f'data/{NS}/function/uninstall.mcfunction'
files[un_key] = files[un_key].replace('bossbar remove tsumiki:golem\n', 'bossbar remove tsumiki:golem\nbossbar remove tsumiki:dboss\n'
                                      'kill @e[tag=tk.townnpc]\nkill @e[tag=tk.mon]\nkill @e[tag=tk.dboss]\nkill @e[tag=tk.bolt]\n')
files[un_key] = files[un_key].replace('tag @a remove tk.init\n', 'tag @a remove tk.init\n' + ''.join(f'scoreboard objectives remove {n}\n' for n, _ in new_objs), 1)
rm_key = f'data/{NS}/function/reset_me.mcfunction'
files[rm_key] = files[rm_key].replace('tag @s remove tk.init\n', 'tag @s remove tk.init\nadvancement revoke @s only tsumiki:visit_dungeon\nadvancement revoke @s only tsumiki:visit_ancient\n')
