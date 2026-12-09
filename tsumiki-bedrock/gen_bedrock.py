#!/usr/bin/env python3
"""幻想の森（統合版アドオン。もとは「つみきの勇者」）生成スクリプト。

python3 gen_bedrock.py で build/ に ビヘイビアーパック（BP）と リソースパック（RP）を作り、
genso-no-mori.mcaddon にまとめる。

・敵やボスは、統合版の もともとの敵の データ（VANILLA_BP）を写して、名前・HP・大きさ・色を かえて作る
・建物は、ジャバ版データパック（../tsumiki-datapack/pack）の 構造物を 統合版の ブロックに 置きかえて .mcstructure にする
・ゲームの しくみ（クエスト・魔法・ボスの わざ など）は scripts/ の JavaScript
"""
import io, json, math, os, shutil, struct, sys, uuid, zipfile, gzip

ROOT = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, ROOT)
import jsonc  # noqa: E402

REF = os.environ.get('TK_REF', '/tmp/claude-0/s/076498975686/scratchpad/bsam')  # Mojang の bedrock-samples（1.26.60）
VANILLA_BP = os.path.join(REF, 'behavior_pack', 'entities')
VANILLA_RP = os.path.join(REF, 'resource_pack')
JAVA_PACK = os.path.join(ROOT, '..', 'tsumiki-datapack', 'pack')
OUT = os.path.join(ROOT, 'build')
BP = os.path.join(OUT, 'tsumiki_BP')
RP = os.path.join(OUT, 'tsumiki_RP')
NS = 'tsumiki'
# 版の 番号：作り直す たびに 1つ 上げる。同じ 番号だと ゲームが「もう 取り込み済み」と して 古い 中身の まま 使うため
_VF = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'version.txt')
BUILD_NO = int(open(_VF).read().strip()) + 1 if os.path.exists(_VF) else 2
open(_VF, 'w').write(f'{BUILD_NO}\n')
VERSION = [1, BUILD_NO, 0]
MIN_ENGINE = [1, 26, 10]
SCRIPT_SERVER = '2.6.0'
SCRIPT_UI = '2.0.0'
BLOCK_VERSION = (1 << 24) | (26 << 16)  # 1.26.0

files = {}  # 相対パス -> bytes


def put(path, data):
    if isinstance(data, (dict, list)):
        data = json.dumps(data, ensure_ascii=False, indent=2) + '\n'
    if isinstance(data, str):
        data = data.encode('utf-8')
    files[path] = data


def uid(name):  # いつも 同じ UUID（作りなおしても かわらない）
    return str(uuid.uuid5(uuid.NAMESPACE_URL, f'tsumiki-bedrock/{name}'))


# ================================================================= マニフェスト
BP_UUID, RP_UUID = uid('bp'), uid('rp')
put('tsumiki_BP/manifest.json', {
    'format_version': 2,
    'header': {'name': '幻想の森', 'description': f'幻想のバイオーム・役職と魔法・町とダンジョン（ビヘイビアー・第{BUILD_NO}版）',
               'uuid': BP_UUID, 'version': VERSION, 'min_engine_version': MIN_ENGINE},
    'modules': [{'type': 'data', 'uuid': uid('bp-data'), 'version': VERSION},
                {'type': 'script', 'language': 'javascript', 'entry': 'scripts/main.js', 'uuid': uid('bp-script'), 'version': VERSION}],
    'dependencies': [{'uuid': RP_UUID, 'version': VERSION},
                     {'module_name': '@minecraft/server', 'version': SCRIPT_SERVER},
                     {'module_name': '@minecraft/server-ui', 'version': SCRIPT_UI}]})
put('tsumiki_RP/manifest.json', {
    'format_version': 2,
    'header': {'name': '幻想の森', 'description': f'幻想のバイオーム・役職と魔法・町とダンジョン（リソース・第{BUILD_NO}版）',
               'uuid': RP_UUID, 'version': VERSION, 'min_engine_version': MIN_ENGINE},
    'modules': [{'type': 'resources', 'uuid': uid('rp-res'), 'version': VERSION}],
    'dependencies': [{'uuid': BP_UUID, 'version': VERSION}]})

LANG = {}  # キー -> 日本語


# ================================================================= 色
def rgb(h):
    return [int(h[i:i + 2], 16) / 255 for i in (1, 3, 5)]


# ================================================================= 敵・ボス・NPC（もともとの敵を 写して つくる）
#   base: 写す もとの 敵 / hp / atk: こうげき力 / scale: 大きさ / spd: 速さの 倍率
#   tint: 色（#rrggbb, こさ 0〜1） / boss: ボスの HPバー / fire: 火に 強い / spawn: 出たときの イベント
MOBS = {
    # --- ふつうの 魔物に まざる 敵
    'goblin': dict(base='piglin', name='ゴブリン', hp=22, scale=0.78, spd=1.1, tint=('#3fbf3f', .45), spawn='spawn_adult'),
    'ghost': dict(base='vex', name='さまよう亡霊', hp=16, tint=('#c8d0e0', .5)),
    'knight': dict(base='wither_skeleton', name='骨の騎士', hp=32, scale=0.85, tint=('#f0f0f0', .7), no_attack_effect=True),
    'mimic': dict(base='zombie', name='ミミック', hp=40, scale=1.2, spd=1.3, atk=7, tint=('#b07a2a', .55), spawn='minecraft:as_adult', fire=True),
    'mage': dict(base='evocation_illager', name='闇の魔導士', hp=50, tint=('#6a2aa0', .45)),
    'stoneguard': dict(base='zombie', name='岩の番兵', hp=44, scale=1.5, spd=0.8, atk=7, kb=0.8, tint=('#6f7f6a', .6), spawn='minecraft:as_adult', fire=True),
    'warden_g': dict(base='husk', name='古代の守り手', hp=36, scale=1.2, tint=('#4fd0e0', .4), spawn='minecraft:as_adult'),
    'archer': dict(base='stray', name='古代の弓兵', hp=28, tint=('#4fd0e0', .4)),
    'thunder': dict(base='creeper', name='雷ボム', hp=30, tint=('#f0e040', .45), spawn_add=['minecraft:charged_creeper']),
    'orc': dict(base='vindicator', name='オークの戦士', hp=36, scale=1.25, tint=('#2f6f2f', .5)),
    'scorpion': dict(base='cave_spider', name='毒サソリ', hp=26, scale=2.4, tint=('#d0a020', .5), spawn_add=['minecraft:spider_hostile', 'minecraft:spider_poison_normal']),
    'firespirit': dict(base='blaze', name='炎の精霊', hp=30, tint=('#ff4020', .35)),
    'windspirit': dict(base='breeze', name='風の精霊', hp=30, tint=('#ffffff', .45)),
    'darkwitch': dict(base='witch', name='暗闇の魔女', hp=40, tint=('#3a1050', .5)),
    'bigslime': dict(base='slime', name='ジャイアントスライム', hp=36, scale=1.5, tint=('#30c030', .3), spawn='spawn_large'),
    'icesoldier': dict(base='stray', name='氷の兵', hp=30, tint=('#a0e8ff', .5)),
    'snowman': dict(base='zombie', name='雪だるま兵', hp=30, scale=1.2, tint=('#ffffff', .75), spawn='minecraft:as_adult', fire=True),
    'mummy': dict(base='husk', name='ミイラ', hp=32, tint=('#f0e8c8', .6), spawn='minecraft:as_adult'),
    'skrider': dict(base='skeleton', name='骨の騎兵', hp=30, tint=('#e8e8e8', .3)),
    # --- 幻想の森の 魔物（バイオームごと。最後の 1体は 強敵）
    'pixie': dict(base='vex', name='いたずら妖精', hp=14, tint=('#ff80d0', .5)),
    'shroom': dict(base='zombie', name='踊りキノコ', hp=24, scale=0.75, spd=1.15, tint=('#e04040', .45), spawn='minecraft:as_adult', fire=True),
    'treant': dict(base='zombie', name='迷いの大樹', hp=70, scale=2.1, spd=0.75, atk=8, kb=0.9, tint=('#5a7a30', .6), spawn='minecraft:as_adult'),
    'shadowbeast': dict(base='zoglin', name='影の獣', hp=34, tint=('#301040', .6), spawn='minecraft:as_adult'),
    'wisp': dict(base='phantom', name='迷い火の鬼火', hp=20, scale=0.7, tint=('#a040ff', .5)),
    'darkknight': dict(base='wither_skeleton', name='闇の森の騎士', hp=64, scale=1.3, kb=0.6, tint=('#40206a', .5), fire=True),
    'silverbug': dict(base='silverfish', name='銀色の甲虫', hp=24, scale=2.6, atk=4, tint=('#e0f0ff', .55)),
    'icefairy': dict(base='vex', name='氷の妖精', hp=18, tint=('#a0f0ff', .55)),
    'silverknight': dict(base='zombie', name='白銀の騎士', hp=60, scale=1.3, kb=0.6, tint=('#d8e8f8', .6), spawn='minecraft:as_adult', fire=True),
    'toxslime': dict(base='slime', name='毒沼スライム', hp=24, tint=('#a0ff30', .45), spawn='spawn_medium'),
    'bogman': dict(base='drowned', name='沼の亡者', hp=32, tint=('#4a6a20', .5), spawn='minecraft:as_ranged_adult'),
    'bogwitch': dict(base='witch', name='毒沼の魔女', hp=60, scale=1.25, tint=('#60c020', .45), fire=True),
    # --- 光る 強敵（エリート）・空の 敵
    'e_fire': dict(base='zombie', name='炎の騎士', hp=44, scale=1.35, tint=('#ff8020', .45), spawn='minecraft:as_adult', fire=True),
    'e_ice': dict(base='skeleton', name='氷の射手', hp=36, scale=1.25, tint=('#60d8ff', .45), fire=True),
    'e_poison': dict(base='spider', name='毒蜘蛛の女王', hp=60, scale=2.2, tint=('#40e040', .45), spawn_add=['minecraft:spider_hostile'], fire=True),
    'wyvern': dict(base='phantom', name='飛竜', hp=60, scale=3.5, atk=7, tint=('#ff3010', .5), fire=True),
    'goldslime': dict(base='slime', name='金色ぷるキューブ', hp=4, spd=1.6, tint=('#ffd700', .7), spawn='spawn_small'),
    # --- ボス
    'golem': dict(base='zombie', name='しじまのゴーレム', hp=220, scale=2.5, atk=8, spd=1.04, kb=1, tint=('#5a4a7a', .55), boss=True, spawn='minecraft:as_adult', fire=True),
    'varga': dict(base='phantom', name='空の覇者ヴァルガ', hp=360, scale=8, atk=12, tint=('#a00000', .55), boss=True, fire=True),
    'ogre': dict(base='piglin_brute', name='魔物の巣の主オーガ', hp=220, scale=2.0, atk=9, kb=1, tint=('#a03020', .4), boss=True),
    'zerg': dict(base='wither_skeleton', name='古代王ゼルグ', hp=320, scale=2.4, atk=10, spd=1.12, kb=1, tint=('#1f8fa0', .45), boss=True, fire=True),
    'icequeen': dict(base='stray', name='氷の女王セリシア', hp=280, scale=2.4, kb=1, tint=('#bff4ff', .6), boss=True, fire=True),
    'pharaoh': dict(base='husk', name='ファラオアンク', hp=300, scale=2.3, atk=9, kb=1, tint=('#ffd040', .45), boss=True, spawn='minecraft:as_adult', fire=True),
    'tempest': dict(base='breeze', name='風の王テンペスト', hp=260, scale=3.0, kb=1, tint=('#e0ffff', .5), boss=True, fire=True),
}


def scale_box(c, s):
    if 'minecraft:collision_box' in c:
        cb = c['minecraft:collision_box']
        cb['width'] = round(min(cb['width'] * s, 8.0), 3)
        cb['height'] = round(min(cb['height'] * s, 12.0), 3)


def set_num(c, key, field, val=None, mul=None):
    if key in c and isinstance(c[key], dict) and field in c[key] and isinstance(c[key][field], (int, float)):
        c[key][field] = val if val is not None else round(c[key][field] * mul, 4)


def make_mob(k, M):
    src = jsonc.load(os.path.join(VANILLA_BP, M['base'] + '.json'))
    ent = src['minecraft:entity']
    d = ent['description']
    base_id = d['identifier']
    d['identifier'] = f'{NS}:{k}'
    d['is_spawnable'] = True
    d['is_summonable'] = True
    d['runtime_identifier'] = base_id
    d.pop('is_experimental', None)
    d.pop('spawn_category', None)
    comps = ent['components']
    groups = ent.get('component_groups') or {}
    allc = [comps] + list(groups.values())
    for c in allc:
        c.pop('minecraft:transformation', None)
        c.pop('minecraft:burns_in_daylight', None)
        if 'minecraft:health' in c:
            c['minecraft:health'] = {'value': M['hp'], 'max': M['hp']}
        if M.get('atk'):
            set_num(c, 'minecraft:attack', 'damage', val=M['atk'])
        if M.get('spd'):
            set_num(c, 'minecraft:movement', 'value', mul=M['spd'])
        if M.get('scale'):
            scale_box(c, M['scale'])
        if M.get('no_attack_effect') and 'minecraft:attack' in c:
            c['minecraft:attack'].pop('effect_name', None)
            c['minecraft:attack'].pop('effect_duration', None)
    if 'minecraft:health' not in comps and not any('minecraft:health' in g for g in groups.values()):
        comps['minecraft:health'] = {'value': M['hp'], 'max': M['hp']}
    elif 'minecraft:health' not in comps:
        pass
    if M.get('scale'):
        comps['minecraft:scale'] = {'value': M['scale']}
    if M.get('kb'):
        comps['minecraft:knockback_resistance'] = {'value': M['kb']}
    if M.get('fire'):
        comps['minecraft:fire_immune'] = {}
    comps['minecraft:nameable'] = {'always_show': False, 'allow_name_tag_renaming': False}
    fam = comps.setdefault('minecraft:type_family', {'family': []})['family']
    for f in ('tsumiki', 'tk_boss' if M.get('boss') else 'tk_mon'):
        if f not in fam:
            fam.append(f)
    if 'monster' not in fam:
        fam.append('monster')
    if M.get('boss'):
        comps['minecraft:boss'] = {'hud_range': 48, 'should_darken_sky': False}
        comps.pop('minecraft:despawn', None)
        for g in groups.values():
            g.pop('minecraft:despawn', None)
        comps['minecraft:persistent'] = {}
    ev = ent.get('events')
    if ev is None:
        ev = ent['events'] = {}
    if M.get('spawn'):
        ev['minecraft:entity_spawned'] = {'trigger': M['spawn']}
        assert M['spawn'] in ev, (k, M['spawn'], list(ev))
    if M.get('spawn_add'):
        for g in M['spawn_add']:
            assert g in groups, (k, g)
        ev['minecraft:entity_spawned'] = {'add': {'component_groups': M['spawn_add']}}
    if k == 'skrider' or M['base'] in ('skeleton', 'stray'):  # 弓を もたせる（もとの 装備表）
        pass
    put(f'tsumiki_BP/entities/{k}.json', src)
    LANG[f'entity.{NS}:{k}.name'] = M['name']
    LANG[f'item.spawn_egg.entity.{NS}:{k}.name'] = M['name'] + 'の出現卵'


for k, M in MOBS.items():
    make_mob(k, M)

# --- NPC（村長・町の人）: うごかない、こわれない、話しかけられる
NPC_SKINS = ['farmer', 'librarian', 'priest', 'smith', 'butcher']
npc_groups = {f'tsumiki:skin_{i}': {'minecraft:variant': {'value': i}} for i in range(len(NPC_SKINS))}
put('tsumiki_BP/entities/npc.json', {
    'format_version': '1.21.90',
    'minecraft:entity': {
        'description': {'identifier': f'{NS}:npc', 'is_spawnable': False, 'is_summonable': True},
        'component_groups': npc_groups,
        'components': {
            'minecraft:type_family': {'family': ['tsumiki', 'tsumiki_npc', 'npc']},
            'minecraft:health': {'value': 20, 'max': 20},
            'minecraft:damage_sensor': {'triggers': [{'cause': 'all', 'deals_damage': 'no'}]},
            'minecraft:collision_box': {'width': 0.6, 'height': 1.9},
            'minecraft:physics': {},
            'minecraft:pushable': {'is_pushable': False, 'is_pushable_by_piston': False},
            'minecraft:knockback_resistance': {'value': 1},
            'minecraft:nameable': {'always_show': True, 'allow_name_tag_renaming': False},
            'minecraft:persistent': {},
            'minecraft:fire_immune': {},
            'minecraft:breathable': {'total_supply': 15, 'suffocate_time': 0, 'breathes_water': True},
            'minecraft:movement': {'value': 0},
            'minecraft:movement.basic': {},
            'minecraft:jump.static': {},
            'minecraft:navigation.walk': {},
            'minecraft:behavior.look_at_player': {'priority': 0, 'look_distance': 8, 'probability': 0.8},
            'minecraft:behavior.random_look_around': {'priority': 1},
            'minecraft:variant': {'value': 0},
            'minecraft:interact': {'interactions': [{'interact_text': 'action.tsumiki.talk', 'swing': True,
                                                     'on_interact': {'event': 'tsumiki:talked', 'target': 'self'}}]},
        },
        'events': dict({'tsumiki:talked': {}},
                       **{f'tsumiki:skin_{i}': {'remove': {'component_groups': [g for g in npc_groups if g != f'tsumiki:skin_{i}']},
                                                'add': {'component_groups': [f'tsumiki:skin_{i}']}} for i in range(len(NPC_SKINS))})}})
LANG[f'entity.{NS}:npc.name'] = '町の人'
LANG['action.tsumiki.talk'] = '話す'

# --- 魂（死んだ 場所に うかぶ。タップすると 持ち物が もどる）
put('tsumiki_BP/entities/soul.json', {
    'format_version': '1.21.90',
    'minecraft:entity': {
        'description': {'identifier': f'{NS}:soul', 'is_spawnable': False, 'is_summonable': True},
        'components': {
            'minecraft:type_family': {'family': ['tsumiki_soul', 'inanimate']},
            'minecraft:health': {'value': 20, 'max': 20},
            'minecraft:damage_sensor': {'triggers': [{'cause': 'all', 'deals_damage': 'no'}]},
            'minecraft:collision_box': {'width': 0.8, 'height': 1.0},
            'minecraft:physics': {'has_gravity': False, 'has_collision': False},
            'minecraft:pushable': {'is_pushable': False, 'is_pushable_by_piston': False},
            'minecraft:knockback_resistance': {'value': 1},
            'minecraft:nameable': {'always_show': True, 'allow_name_tag_renaming': False},
            'minecraft:persistent': {},
            'minecraft:fire_immune': {},
            'minecraft:breathable': {'total_supply': 15, 'suffocate_time': 0, 'breathes_water': True},
            'minecraft:scale': {'value': 1.3},
            'minecraft:inventory': {'container_type': 'inventory', 'inventory_size': 54, 'private': True},
            'minecraft:interact': {'interactions': [{'interact_text': 'action.tsumiki.soul', 'swing': True,
                                                     'on_interact': {'event': 'tsumiki:touched', 'target': 'self'}}]},
        },
        'events': {'tsumiki:touched': {}}}})
LANG[f'entity.{NS}:soul.name'] = '魂'
LANG['action.tsumiki.soul'] = '回収する'

# ---------------------------------------------------------------- 見た目（クライアント側）
RC_DEFS = {}
for f in os.listdir(os.path.join(VANILLA_RP, 'render_controllers')):
    if f.endswith('.json'):
        RC_DEFS.update(jsonc.load(os.path.join(VANILLA_RP, 'render_controllers', f)).get('render_controllers', {}))
CLIENT = {}
for f in os.listdir(os.path.join(VANILLA_RP, 'entity')):
    if f.endswith('.json'):
        d = jsonc.load(os.path.join(VANILLA_RP, 'entity', f))
        CLIENT[d['minecraft:client_entity']['description']['identifier']] = d
RCS = {}


def client_copy(k, base_id, tint=None, skins=None):
    src = json.loads(json.dumps(CLIENT[base_id]))
    desc = src['minecraft:client_entity']['description']
    desc['identifier'] = f'{NS}:{k}'
    if skins:
        desc['textures'] = {s: f'textures/entity/villager/{s}' for s in skins}
    new_rc = []
    for i, rc in enumerate(desc.get('render_controllers', [])):
        name, cond = (rc, None) if isinstance(rc, str) else next(iter(rc.items()))
        if tint:
            body = json.loads(json.dumps(RC_DEFS[name]))
            col, a = tint
            r, g, b = rgb(col)
            body['overlay_color'] = {'r': round(r, 3), 'g': round(g, 3), 'b': round(b, 3), 'a': a}
            nn = f'controller.render.{NS}.{k}.{i}'
            RCS[nn] = body
            name = nn
        new_rc.append(name if cond is None else {name: cond})
    desc['render_controllers'] = new_rc
    if 'spawn_egg' in desc:
        c = tint[0] if tint else '#888888'
        desc['spawn_egg'] = {'base_color': c, 'overlay_color': '#202020'}
    put(f'tsumiki_RP/entity/{k}.entity.json', src)


client_copy('soul', 'minecraft:allay', ('#9ff0ff', .55))
client_copy('npc', 'minecraft:villager', None, NPC_SKINS)
put('tsumiki_RP/render_controllers/tsumiki.render_controllers.json', {'format_version': '1.8.0', 'render_controllers': RCS})

# ================================================================= アイテム
TEX = set()
with open(os.path.join(REF, '..', 'texlist.txt')) as f:
    for ln in f:
        p = ln.strip()
        if p.startswith('resource_pack/') and (p.endswith('.png') or p.endswith('.tga')):
            TEX.add(p[len('resource_pack/'):-4])
ITEM_TEX = {}


def icon(key, path):
    assert path in TEX, path
    ITEM_TEX[key] = {'textures': path}
    return key


JOBS = ['戦士', '魔法使い', '僧侶', '狩人', '魔物使い', '盗賊', '竜騎士']
SPELLS = [  # id, 役職(1〜7), 習得Lv, 名前, MP, 待ち(tick), 絵
    ('fire', 2, 1, '炎の矢', 5, 10, 'textures/items/blaze_rod'),
    ('thunder', 2, 5, '雷の槍', 12, 24, 'textures/blocks/lightning_rod'),
    ('meteor', 2, 12, '流星群', 28, 60, 'textures/items/fireball'),
    ('heal', 3, 1, '癒しの光', 6, 20, 'textures/items/glow_berries'),
    ('guard', 3, 5, '守りの祈り', 12, 60, 'textures/items/totem'),
    ('holy', 3, 12, '光の柱', 24, 40, 'textures/blocks/end_rod'),
    ('spin', 1, 1, '回転斬り', 6, 16, 'textures/items/breeze_rod'),
    ('warcry', 1, 5, '雄叫び', 10, 60, 'textures/items/goat_horn'),
    ('quake', 1, 12, '大地割り', 20, 40, 'textures/blocks/heavy_core'),
    ('pierce', 4, 1, '貫きの矢', 5, 8, 'textures/items/arrow'),
    ('wind', 4, 5, '風のステップ', 8, 40, 'textures/items/feather'),
    ('rain', 4, 12, '矢の雨', 22, 50, 'textures/items/arrow'),
    ('wolves', 5, 1, '狼呼び', 8, 60, 'textures/items/bone'),
    ('golem', 5, 5, 'ゴーレム呼び', 16, 200, 'textures/blocks/iron_block'),
    ('stampede', 5, 12, '獣の大行進', 26, 160, 'textures/items/leather'),
    ('shadow', 6, 1, '影縫い', 5, 20, 'textures/items/ender_pearl'),
    ('vanish', 6, 5, '姿消し', 12, 200, 'textures/items/phantom_membrane'),
    ('steal', 6, 12, '盗む', 14, 60, 'textures/items/gold_nugget'),
    ('dbreath', 7, 1, '竜の息吹', 6, 16, 'textures/items/magma_cream'),
    ('dive', 7, 5, 'ドラゴンダイブ', 12, 40, 'textures/items/elytra'),
    ('tornado', 7, 12, '炎の竜巻', 26, 120, 'textures/items/blaze_powder'),
]
# 消費魔力は 1.6倍、待ち時間は 2.5倍（最低 1.5秒）。待ち時間は クロスボウなどと 同じ 道具の 白い くもりで 見せる
SPELLS = [(a, b, c, d, round(mp * 1.6), max(30, round(cd * 2.5)), t) for (a, b, c, d, mp, cd, t) in SPELLS]
MOUNTS = [  # id, 名前, 絵, 値段
    ('horse', '疾風の馬', 'textures/items/saddle', 5),
    ('camel', 'キャラバンらくだ', 'textures/blocks/sandstone_normal', 6),
    ('bonehorse', '骨の馬', 'textures/blocks/bone_block_side', 8),
    ('nautilus', '海のノーチラス', 'textures/items/nautilus', 8),
    ('whale', '空くじら', 'textures/items/ghast_tear', 20),
]
MAPS = [  # id, 名前
    ('town', '交易の町への地図'), ('dungeon', '魔物の巣への地図'), ('ancient', '古代都市への地図'), ('treasure', '宝の地図'),
    ('icecastle', '氷の城への地図'), ('pyramid', '大ピラミッドへの地図'), ('tower', '天空の塔への地図')]


def item(iid, name, tex_key, glint=True, extra=None, category='equipment'):
    comps = {'minecraft:icon': tex_key, 'minecraft:display_name': {'value': name},
             'minecraft:max_stack_size': 1, 'minecraft:glint': glint, 'minecraft:hand_equipped': False}
    comps.update(extra or {})
    put(f'tsumiki_BP/items/{iid}.json', {'format_version': '1.21.90', 'minecraft:item': {
        'description': {'identifier': f'{NS}:{iid}', 'menu_category': {'category': category}}, 'components': comps}})
    LANG[f'item.{NS}:{iid}'] = name


for sid, job, lv, name, mp, cd, tex in SPELLS:
    ITEM_TEX[f'tsumiki_sp_{sid}'] = {'textures': f'textures/items/tsumiki/sp_{sid}'}
    item(f'sp_{sid}', name, f'tsumiki_sp_{sid}', extra={'minecraft:cooldown': {'category': f'tsumiki_sp_{sid}', 'duration': cd / 20}})
for mid, name, tex, price in MOUNTS:
    item(f'ride_{mid}', f'呼び笛：{name}', icon(f'tsumiki_ride_{mid}', tex))
for mk, name in MAPS:
    item(f'map_{mk}', name, icon(f'tsumiki_map_{mk}', 'textures/items/map_filled' if mk != 'treasure' else 'textures/items/map_empty'))
item('holy_water', '魔法の聖水', icon('tsumiki_holy_water', 'textures/items/potion_bottle_drinkable'), extra={
    'minecraft:max_stack_size': 16,
    'minecraft:food': {'can_always_eat': True, 'nutrition': 0, 'saturation_modifier': 0, 'using_converts_to': 'minecraft:glass_bottle'},
    'minecraft:use_animation': 'drink', 'minecraft:use_modifiers': {'use_duration': 1.6, 'movement_modifier': 0.35}}, category='items')
item('guide', '冒険の書', icon('tsumiki_guide', 'textures/items/book_writable'), glint=False, category='items')
put('tsumiki_RP/textures/item_texture.json', {'resource_pack_name': 'tsumiki', 'texture_name': 'atlas.items', 'texture_data': ITEM_TEX})

# ================================================================= しかけブロック（目に見えない。近づくと NPC・魔物の むれ・ボスが あらわれる）
SPOT_KINDS = ['wave_dungeon', 'wave_ancient', 'wave_ice', 'wave_desert', 'wave_tower', 'mimic',
              'boss_ogre', 'boss_zerg', 'boss_ice', 'boss_pharaoh', 'boss_wind',
              'npc_weapon', 'npc_armor', 'npc_item', 'npc_inn', 'npc_map', 'npc_priest', 'npc_girl', 'npc_bard', 'npc_sage', 'npc_rancher', 'npc_elder']
for kind in SPOT_KINDS:
    put(f'tsumiki_BP/blocks/sp_{kind}.json', {'format_version': '1.21.90', 'minecraft:block': {
        'description': {'identifier': f'{NS}:sp_{kind}', 'menu_category': {'category': 'none'}},
        'components': {
            'minecraft:collision_box': False, 'minecraft:selection_box': False,
            'minecraft:geometry': 'minecraft:geometry.full_block',
            'minecraft:material_instances': {'*': {'texture': 'tsumiki_blank', 'render_method': 'alpha_test', 'ambient_occlusion': 0, 'face_dimming': False}},
            'minecraft:light_dampening': 0,
            'minecraft:destructible_by_explosion': False,
            'minecraft:destructible_by_mining': {'seconds_to_destroy': 0},
            'minecraft:loot': 'loot_tables/empty.json',
            'minecraft:tick': {'interval_range': [20, 20], 'looping': True},
            f'{NS}:spot': {'kind': kind}}}})
    LANG[f'tile.{NS}:sp_{kind}.name'] = '仕掛け'
put('tsumiki_BP/loot_tables/empty.json', {'pools': []})
put('tsumiki_RP/textures/terrain_texture.json', {'resource_pack_name': 'tsumiki', 'texture_name': 'atlas.terrain', 'padding': 8, 'num_mip_levels': 4,
                                                 'texture_data': {'tsumiki_blank': {'textures': 'textures/blocks/tsumiki_blank'}}})


def png(w, h, pixels):  # pixels: 行ごとの (r,g,b,a) のリスト
    import zlib
    raw = b''.join(b'\0' + bytes(c for px in row for c in px) for row in pixels)

    def chunk(t, d):
        return struct.pack('>I', len(d)) + t + d + struct.pack('>I', zlib.crc32(t + d) & 0xffffffff)
    return (b'\x89PNG\r\n\x1a\n' + chunk(b'IHDR', struct.pack('>IIBBBBB', w, h, 8, 6, 0, 0, 0)) +
            chunk(b'IDAT', zlib.compress(raw, 9)) + chunk(b'IEND', b''))


put('tsumiki_RP/textures/blocks/tsumiki_blank.png', png(16, 16, [[(0, 0, 0, 0)] * 16 for _ in range(16)]))

# 魔物の 見た目は models.py で 1から 作る（形・絵・動き）。スライムだけは 大きさの 式を もとから 引きつぐ
import models  # noqa: E402
KEEP_SCRIPTS = {}
for k, M in MOBS.items():
    if M['base'] == 'slime':
        sc = CLIENT['minecraft:slime']['minecraft:client_entity']['description'].get('scripts', {})
        KEEP_SCRIPTS[k] = {x: sc[x] for x in ('pre_animation', 'scaleX', 'scaleY', 'scaleZ') if x in sc}
models.make_all(put, png, MOBS, KEEP_SCRIPTS)
import gear  # noqa: E402
gear.make_all(put, png)  # 剣・斧・防具の 絵を 描きなおす


def icon_png():  # パックの アイコン（つみき と 剣）
    S = 64
    px = [[(40, 90, 160, 255)] * S for _ in range(S)]
    blocks = [(8, 36, (230, 90, 70)), (30, 36, (240, 200, 60)), (19, 16, (90, 190, 90))]
    for bx, by, col in blocks:
        for y in range(by, by + 20):
            for x in range(bx, bx + 22):
                edge = x in (bx, bx + 21) or y in (by, by + 19)
                px[y][x] = (20, 20, 20, 255) if edge else col + (255,)
    for i in range(30):
        x, y = 50 - i // 2, 4 + i
        if 0 <= x < S and y < S:
            px[y][x] = (230, 230, 240, 255)
            px[y][x - 1] = (180, 180, 200, 255)
    return png(S, S, px)



# ================================================================= 魔法アイテムの 絵（16×16 ドット）
class Canvas:
    def __init__(self):
        self.p = [[None] * 16 for _ in range(16)]

    def set(self, x, y, c):
        if 0 <= x < 16 and 0 <= y < 16:
            self.p[y][x] = c

    def line(self, x0, y0, x1, y1, c, w=1):
        n = max(abs(x1 - x0), abs(y1 - y0), 1)
        for i in range(n + 1):
            x = round(x0 + (x1 - x0) * i / n)
            y = round(y0 + (y1 - y0) * i / n)
            for dx in range(w):
                for dy in range(w):
                    self.set(x + dx, y + dy, c)

    def disc(self, cx, cy, r, c):
        for y in range(16):
            for x in range(16):
                if (x - cx) ** 2 + (y - cy) ** 2 <= r * r + 0.5:
                    self.set(x, y, c)

    def ring(self, cx, cy, r, c, t=1.0):
        for y in range(16):
            for x in range(16):
                d = ((x - cx) ** 2 + (y - cy) ** 2) ** 0.5
                if r - t <= d <= r + 0.4:
                    self.set(x, y, c)

    def poly(self, pts, c):  # 中を ぬる
        for y in range(16):
            for x in range(16):
                inside = False
                j = len(pts) - 1
                for i in range(len(pts)):
                    xi, yi = pts[i]
                    xj, yj = pts[j]
                    if (yi > y + 0.5) != (yj > y + 0.5) and x + 0.5 < (xj - xi) * (y + 0.5 - yi) / (yj - yi) + xi:
                        inside = not inside
                    j = i
                if inside:
                    self.set(x, y, c)

    def outline(self, c=(25, 20, 30)):  # まわりに くろい ふち
        src = [row[:] for row in self.p]
        for y in range(16):
            for x in range(16):
                if src[y][x] is None and any(0 <= x + dx < 16 and 0 <= y + dy < 16 and src[y + dy][x + dx] is not None
                                             for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                    self.p[y][x] = c

    def png(self):
        return png(16, 16, [[(c + (255,)) if c else (0, 0, 0, 0) for c in row] for row in self.p])


def rgbt(h):
    return tuple(int(h[i:i + 2], 16) for i in (1, 3, 5))


def staff(cv, gem, glow, wood='#8a5a2b'):
    cv.line(3, 13, 10, 6, rgbt(wood), 1)
    cv.line(2, 14, 3, 13, rgbt('#5a3a1a'))
    cv.disc(11.5, 4.5, 2.2, rgbt(gem))
    cv.set(11, 3, rgbt(glow)); cv.set(12, 4, rgbt(glow))


def draw_spell(sid):
    cv = Canvas()
    C = rgbt
    if sid == 'fire':
        staff(cv, '#e8401c', '#ffd040')
        cv.set(12, 1, C('#ff9020')); cv.set(13, 2, C('#ffd040')); cv.set(10, 2, C('#ff9020'))
    elif sid == 'thunder':
        cv.poly([(9, 0), (4, 8), (8, 8), (5, 15), (12, 6), (8, 6), (11, 0)], C('#ffe040'))
        cv.line(9, 1, 6, 7, C('#fffbd0'))
    elif sid == 'meteor':
        for i in range(4):
            cv.line(1 + i, 1, 7 + i, 7, C(['#ff6020', '#ff9030', '#ffc040', '#ff6020'][i]))
        cv.disc(10, 10, 4, C('#b04018')); cv.disc(9, 9, 2.5, C('#ff7a30')); cv.set(8, 8, C('#ffd080'))
    elif sid == 'heal':
        cv.disc(7.5, 7.5, 6.5, C('#f4fff4'))
        cv.poly([(6, 2), (9, 2), (9, 6), (13, 6), (13, 9), (9, 9), (9, 13), (6, 13), (6, 9), (2, 9), (2, 6), (6, 6)], C('#30c050'))
    elif sid == 'guard':
        cv.poly([(2, 2), (13, 2), (13, 8), (7.5, 14), (2, 8)], C('#3070d0'))
        cv.poly([(4, 4), (11, 4), (11, 8), (7.5, 12), (4, 8)], C('#80b8ff'))
        cv.line(7, 4, 7, 11, C('#ffd040')); cv.line(5, 7, 10, 7, C('#ffd040'))
    elif sid == 'holy':
        cv.line(7, 1, 7, 14, C('#fff6c0')); cv.line(1, 7, 14, 7, C('#fff6c0'))
        cv.line(3, 3, 12, 12, C('#ffd860')); cv.line(12, 3, 3, 12, C('#ffd860'))
        cv.disc(7.5, 7.5, 2.5, C('#ffffff'))
    elif sid == 'spin':
        cv.ring(7.5, 7.5, 6, C('#a8d8ff'), 1.3)
        cv.line(4, 11, 11, 4, C('#e0e8f0'), 1); cv.line(3, 12, 4, 11, C('#6a4a2a')); cv.line(5, 12, 3, 10, C('#c0a040'))
    elif sid == 'warcry':
        cv.ring(7.5, 7.5, 7, C('#ff3030'), 1); cv.ring(7.5, 7.5, 5, C('#ff8040'), 1)
        cv.disc(7.5, 7.5, 3.5, C('#ffd040'))
        cv.line(7, 3, 7, 6, C('#c01010'), 2); cv.line(7, 9, 7, 9, C('#c01010'), 2)
    elif sid == 'quake':
        cv.poly([(0, 8), (15, 8), (15, 15), (0, 15)], C('#8a6038'))
        cv.poly([(0, 8), (15, 8), (15, 9), (0, 9)], C('#5ab040'))
        cv.line(7, 8, 5, 11, C('#2a1a10')); cv.line(5, 11, 8, 13, C('#2a1a10')); cv.line(8, 13, 6, 15, C('#2a1a10'))
        for (x, y) in ((2, 4), (11, 3), (8, 5)):
            cv.line(x, y, x + 1, y, C('#a07850'), 2)
    elif sid == 'pierce':
        cv.line(2, 13, 12, 3, C('#c0c8d0'), 1); cv.poly([(10, 2), (14, 1), (13, 5)], C('#f0f0ff'))
        cv.line(1, 12, 3, 14, C('#40c060')); cv.line(2, 11, 4, 13, C('#40c060'))
    elif sid == 'wind':
        for y, (a, b) in zip((4, 8, 12), ((2, 12), (4, 14), (1, 10))):
            cv.line(a, y, b, y, C('#c8f4ff')); cv.set(b + 1, y - 1, C('#c8f4ff'))
            cv.set(b + 1, y - 2, C('#80d8f0'))
    elif sid == 'rain':
        for x in (3, 7, 11):
            cv.line(x, 1, x, 10, C('#d0d0d8')); cv.poly([(x - 1.5, 10), (x + 2.5, 10), (x + 0.5, 14)], C('#f0f0ff'))
    elif sid == 'wolves':
        cv.disc(7.5, 11, 3.2, C('#e0e0e0'))
        for (x, y) in ((2, 6), (5.5, 3), (9.5, 3), (13, 6)):
            cv.disc(x, y, 1.1, C('#e0e0e0'))
    elif sid == 'golem':
        cv.poly([(3, 2), (12, 2), (12, 13), (3, 13)], C('#c8c8c0'))
        cv.line(5, 6, 6, 6, C('#c02020')); cv.line(9, 6, 10, 6, C('#c02020'))
        cv.line(7, 7, 8, 7, C('#a0a098')); cv.line(7, 8, 8, 10, C('#a0a098'))
        cv.line(3, 2, 12, 2, C('#e0e0d8')); cv.set(4, 11, C('#5a9040')); cv.set(11, 4, C('#5a9040'))
    elif sid == 'stampede':
        cv.ring(7.5, 8, 5.5, C('#b0b0b8'), 2)
        for x in range(0, 16):
            for y in range(9, 16):
                if cv.p[y][x] == C('#b0b0b8') and y > 10:
                    pass
        cv.poly([(4, 12), (11, 12), (11, 16), (4, 16)], C('#000001'))
        for y in range(12, 16):
            for x in range(4, 12):
                cv.p[y][x] = None
        cv.set(3, 8, C('#6a6a70')); cv.set(12, 8, C('#6a6a70')); cv.set(7, 3, C('#6a6a70'))
    elif sid == 'shadow':
        cv.disc(7.5, 7.5, 6, C('#6a30a0')); cv.disc(10, 6, 5, None)
        cv.set(11, 11, C('#c090ff')); cv.set(13, 9, C('#c090ff'))
    elif sid == 'vanish':
        for (x, y, r) in ((5, 9, 3.2), (10, 8, 3.5), (7.5, 5.5, 3)):
            cv.disc(x, y, r, C('#c8c8d8'))
        cv.disc(7, 8, 1.5, C('#f0f0ff'))
    elif sid == 'steal':
        cv.disc(7.5, 10, 4.5, C('#9a6a3a')); cv.poly([(5, 3), (10, 3), (9, 6), (6, 6)], C('#9a6a3a'))
        cv.line(5, 6, 10, 6, C('#ffd040')); cv.disc(11, 11, 2.2, C('#ffd040')); cv.set(11, 11, C('#fff0a0'))
    elif sid == 'dbreath':
        cv.poly([(1, 7), (6, 4), (15, 1), (15, 14), (6, 10)], C('#ff5020'))
        cv.poly([(4, 7), (8, 5), (15, 4), (15, 11), (8, 9)], C('#ffa030'))
        cv.poly([(7, 7), (15, 6), (15, 9)], C('#ffe060'))
    elif sid == 'dive':
        cv.line(7, 0, 7, 11, C('#5070e0'), 2)
        cv.poly([(3, 10), (12, 10), (7.5, 15)], C('#80a0ff'))
        cv.line(2, 2, 5, 5, C('#c03030')); cv.line(13, 2, 10, 5, C('#c03030'))
    elif sid == 'tornado':
        for y, (a, b) in enumerate([(1, 14), (2, 13), (3, 12), (4, 11), (5, 10), (5, 10), (6, 9), (6, 9), (7, 8), (7, 8), (6, 8), (7, 9), (7, 8)]):
            cv.line(a, y + 1, b, y + 1, C('#ff7030' if y % 3 == 0 else '#ffb040'))
    else:
        raise KeyError(sid)
    cv.outline()
    return cv


for sid, *_ in SPELLS:
    put(f'tsumiki_RP/textures/items/tsumiki/sp_{sid}.png', draw_spell(sid).png())


# ================================================================= 魔法陣（白い 線で 描いて、色は 粒子の 側で つける）
def magic_circles():
    N = 128
    R = N / 2

    def shapes(kind):
        rings, segs, dots = [], [], []  # (半径, 太さ) / (x0,y0,x1,y1,太さ) / (cx,cy,半径,太さ)
        rings += [(61, 1.6), (56.5, 1.0), (30, 1.2)]
        for i in range(72):  # 外側の 帯に 文字のような きざみ
            a = math.tau * i / 72
            r0, r1 = (57.5, 60) if i % 3 else (57.5, 60.5)
            if i % 6 == 0:
                continue
            segs.append((r0 * math.cos(a), r0 * math.sin(a), r1 * math.cos(a), r1 * math.sin(a), 0.7))
        for i in range(12):
            a = math.tau * (i + 0.5) / 12
            dots.append((58.8 * math.cos(a), 58.8 * math.sin(a), 1.8, 0.7))
        if kind == 0:  # 六芒星
            for off in (0, math.pi / 3):
                pts = [(56.5 * math.cos(off + math.tau * j / 3 - math.pi / 2), 56.5 * math.sin(off + math.tau * j / 3 - math.pi / 2)) for j in range(3)]
                for j in range(3):
                    segs.append(pts[j] + pts[(j + 1) % 3] + (1.2,))
            for j in range(6):
                a = math.tau * j / 6 - math.pi / 2
                dots.append((43 * math.cos(a + math.pi / 6), 43 * math.sin(a + math.pi / 6), 6, 1.0))
            rings += [(12, 1.0), (8, 0.8)]
        elif kind == 1:  # 五芒星
            pts = [(56.5 * math.cos(math.tau * j / 5 - math.pi / 2), 56.5 * math.sin(math.tau * j / 5 - math.pi / 2)) for j in range(5)]
            for j in range(5):
                segs.append(pts[j] + pts[(j + 2) % 5] + (1.3,))
                dots.append(pts[j] + (7, 1.0))
            rings += [(46, 0.8), (16, 1.0)]
        else:  # 歯車のような 輪と 十字
            rings += [(48, 1.2), (44, 0.7), (18, 1.0)]
            for j in range(8):
                a = math.tau * j / 8
                segs.append((30 * math.cos(a), 30 * math.sin(a), 44 * math.cos(a), 44 * math.sin(a), 1.0))
                dots.append((37 * math.cos(a + math.pi / 8), 37 * math.sin(a + math.pi / 8), 4.5, 0.8))
            for j in range(4):
                a = math.tau * j / 4 + math.pi / 4
                segs.append((0, 0, 30 * math.cos(a), 30 * math.sin(a), 0.9))
        return rings, segs, dots

    def seg_d(px, py, x0, y0, x1, y1):
        dx, dy = x1 - x0, y1 - y0
        t = max(0, min(1, ((px - x0) * dx + (py - y0) * dy) / (dx * dx + dy * dy or 1)))
        return math.hypot(px - x0 - t * dx, py - y0 - t * dy)

    rows = [[(0, 0, 0, 0)] * (N * 3) for _ in range(N)]
    for kind in range(3):
        rings, segs, dots = shapes(kind)
        for y in range(N):
            for x in range(N):
                px, py = x + 0.5 - R, y + 0.5 - R
                rr = math.hypot(px, py)
                if rr > 63.5:
                    continue
                best = 99
                for r, w in rings:
                    best = min(best, abs(rr - r) - w)
                for x0, y0, x1, y1, w in segs:
                    best = min(best, seg_d(px, py, x0, y0, x1, y1) - w)
                for cx, cy, r, w in dots:
                    best = min(best, abs(math.hypot(px - cx, py - cy) - r) - w)
                core = max(0.0, min(1.0, 0.5 - best))
                glow = 0.45 * math.exp(-max(0, best) / 2.2)
                fill = 0.07 if rr < 61 else 0  # 中を うっすら 光らせる
                a = max(core, glow, fill)
                c = int(255 * (0.75 + 0.25 * core))
                rows[y][kind * N + x] = (c, c, c, int(255 * min(1, a)))
    return png(N * 3, N, rows)


put('tsumiki_RP/textures/particle/tsumiki_circle.png', magic_circles())
put('tsumiki_RP/particles/tsumiki_circle.json', {
    'format_version': '1.10.0',
    'particle_effect': {
        'description': {'identifier': f'{NS}:magic_circle',
                        'basic_render_parameters': {'material': 'particles_blend', 'texture': 'textures/particle/tsumiki_circle'}},
        'components': {
            'minecraft:emitter_rate_instant': {'num_particles': 1},
            'minecraft:emitter_lifetime_once': {'active_time': 0.05},
            'minecraft:emitter_shape_point': {'offset': [0, 0, 0], 'direction': [0, 1, 0]},
            'minecraft:particle_lifetime_expression': {'max_lifetime': 'variable.life'},
            'minecraft:particle_initial_speed': 0,
            'minecraft:particle_initial_spin': {'rotation': 'math.random(0, 360)', 'rotation_rate': 'variable.spin'},
            'minecraft:particle_motion_dynamic': {},
            'minecraft:particle_appearance_billboard': {
                'size': ['variable.size * math.min(1, variable.particle_age * 7)', 'variable.size * math.min(1, variable.particle_age * 7)'],
                'facing_camera_mode': 'direction_z',
                'direction': {'mode': 'custom', 'custom_direction': ['variable.dir_x', 'variable.dir_y', 'variable.dir_z']},
                'uv': {'texture_width': 384, 'texture_height': 128, 'uv': ['variable.kind * 128', 0], 'uv_size': [128, 128]}},
            'minecraft:particle_appearance_tinting': {'color': [
                'variable.color.r', 'variable.color.g', 'variable.color.b',
                'math.clamp((variable.particle_lifetime - variable.particle_age) * 3, 0, 1) * 0.95']},
        }}})



def shield_icon():  # お店の 絵：うろこの 盾
    cv = Canvas()
    cv.poly([(3, 2), (13, 2), (13, 8), (8, 14), (3, 8)], rgbt('#3a8a7a'))
    for y in (4, 7, 10):
        for x in range(4, 13, 3):
            cv.set(x + (y // 3) % 2, y, rgbt('#7fd8c0'))
    cv.line(8, 2, 8, 13, rgbt('#d8b040'))
    cv.line(3, 2, 13, 2, rgbt('#d8b040'))
    cv.outline()
    return cv.png()


put('tsumiki_RP/textures/items/tsumiki/shop_shield.png', shield_icon())
put('tsumiki_BP/pack_icon.png', icon_png())
put('tsumiki_RP/pack_icon.png', icon_png())

# ================================================================= 建物（ジャバ版の 構造物 → 統合版の .mcstructure）
import nbtread  # noqa: E402

BLOCKS_META = json.load(open(os.path.join(REF, 'metadata', 'vanilladata_modules', 'mojang-blocks.json')))
BPROPS = {p['name']: [v['value'] for v in p['values']] for p in BLOCKS_META['block_properties']}
BSTATES = {b['name']: [p['name'] for p in b.get('properties', [])] for b in BLOCKS_META['data_items']}
RENAME = {'cobweb': 'web', 'dirt_path': 'grass_path', 'oak_door': 'wooden_door', 'oak_fence_gate': 'fence_gate',
          'melon': 'melon_block', 'snow_block': 'snow', 'snow': 'snow_layer', 'red_bed': 'bed', 'potted_red_tulip': 'flower_pot',
          'oak_pressure_plate': 'wooden_pressure_plate', 'stonecutter': 'stonecutter_block', 'chain': 'iron_chain', 'bricks': 'brick_block'}
COLORS = ['white', 'orange', 'magenta', 'light_blue', 'yellow', 'lime', 'pink', 'gray', 'light_gray', 'cyan', 'purple', 'blue',
          'brown', 'green', 'red', 'black']
CARD = {'south': 'south', 'west': 'west', 'north': 'north', 'east': 'east'}
WEIRDO = {'east': 0, 'west': 1, 'south': 2, 'north': 3}
FACE6 = {'down': 0, 'up': 1, 'north': 2, 'south': 3, 'west': 4, 'east': 5}
BEDDIR = {'south': 0, 'west': 1, 'north': 2, 'east': 3}
THIN = ('fence', 'pane', 'iron_bars', 'wall', 'lantern', 'door', 'ladder', 'torch', 'candle', 'skull', 'rod', 'slab', 'stairs', 'bed',
        'pot', 'campfire', 'carpet', 'snow', 'web', 'air', 'water', 'wheat', 'carrots', 'cluster', 'chest', 'lectern', 'anvil',
        'grindstone', 'brewing', 'composter', 'plate', 'cake', 'cauldron', 'stonecutter', 'chain')


def conv_block(jid, props, nb, get):
    """ジャバ版のブロック → (統合版の名前, 状態, ブロックエンティティ)"""
    n = jid.split(':', 1)[1]
    st, be = {}, None
    bn = RENAME.get(n, n)
    if n.endswith('_bed'):
        bn = 'bed'
    elif n.startswith('potted_'):
        bn = 'flower_pot'
    if n.endswith('_stairs'):
        st['weirdo_direction'] = WEIRDO[props.get('facing', 'north')]
        st['upside_down_bit'] = props.get('half') == 'top'
    elif n == 'barrel':
        st['facing_direction'] = FACE6[props.get('facing', 'up')]
    elif n == 'loom':
        st['direction'] = BEDDIR[props.get('facing', 'south')]
    elif n == 'grindstone':
        st['attachment'] = 'standing'
        st['direction'] = BEDDIR[props.get('facing', 'south')]
    elif n == 'campfire':
        st['minecraft:cardinal_direction'] = CARD[props.get('facing', 'south')]
        st['extinguished'] = props.get('lit') == 'false'
    elif n in ('smoker', 'stonecutter', 'pumpkin', 'carved_pumpkin'):
        st['minecraft:cardinal_direction'] = CARD[props.get('facing', 'south')]
    elif n == 'chest' or n in ('furnace', 'blast_furnace', 'lectern', 'anvil') or n.endswith('fence_gate') or n.endswith('_door'):
        if 'facing' in props:
            st['minecraft:cardinal_direction'] = CARD[props['facing']]
        if n.endswith('_door'):
            st['upper_block_bit'] = props.get('half') == 'upper'
    elif n == 'ladder':
        st['facing_direction'] = FACE6[props.get('facing', 'north')]
    elif n in ('end_rod', 'lightning_rod'):
        st['facing_direction'] = FACE6[props.get('facing', 'up')]
    elif n == 'amethyst_cluster':
        st['minecraft:block_face'] = props.get('facing', 'up')
    elif n.endswith('_slab'):
        st['minecraft:vertical_half'] = 'top' if props.get('type') == 'top' else 'bottom'
    elif n in ('carrots', 'wheat'):
        st['growth'] = int(props.get('age', 7))
    elif n == 'farmland':
        st['moisturized_amount'] = int(props.get('moisture', 7))
    elif n.endswith('candle'):
        st['candles'] = int(props.get('candles', 1)) - 1
        st['lit'] = props.get('lit') == 'true'
    elif n in ('lantern', 'soul_lantern'):
        st['hanging'] = props.get('hanging') == 'true'
    elif n == 'skeleton_skull':
        st['facing_direction'] = 1
        be = {'id': 'Skull', 'SkullType': ('b', 0), 'Rotation': ('f', int(props.get('rotation', 0)) * 22.5), 'MouthMoving': ('b', 0)}
    elif n == 'water':
        st['liquid_depth'] = 0
    elif n == 'snow':
        st['height'] = int(props.get('layers', 1)) - 1
    elif n.endswith('_bed'):
        st['direction'] = BEDDIR[props.get('facing', 'north')]
        st['head_piece_bit'] = props.get('part') == 'head'
        be = {'id': 'Bed', 'color': ('b', COLORS.index(n[:-4]))}
    elif n.startswith('potted_'):
        plant = 'minecraft:' + n[7:]
        assert plant in BSTATES, ('ない植物', plant)
        be = {'id': 'FlowerPot', 'PlantBlock': {'name': plant, 'states': {}, 'version': BLOCK_VERSION}}
    elif n.endswith('_log') or n.endswith('_pillar') or n in ('hay_block', 'chain'):
        st['pillar_axis'] = props.get('axis', 'y')
    if n == 'chest':
        be = {'id': 'Chest', 'Items': [], 'isMovable': ('b', 1)}
        if nb and nb.get('LootTable'):
            be['LootTable'] = 'loot_tables/' + nb['LootTable'].replace(':', '/') + '.json'
            be['LootTableSeed'] = 0
    # まわりと つながる ブロック（さく・いたガラス・かべ）
    conn = None
    if n.endswith('_fence') or n.endswith('_pane') or n == 'iron_bars':
        conn = 'fence'
    elif n.endswith('_wall'):
        conn = 'wall'
    if conn:
        dirs = {'north': (0, -1), 'south': (0, 1), 'west': (-1, 0), 'east': (1, 0)}
        cn = {}
        for dname, (dx, dz) in dirs.items():
            o = get(dx, dz)
            ok = False
            if o:
                on = o.split(':', 1)[1]
                if conn == 'fence' and n.endswith('_fence'):
                    ok = on.endswith('_fence') or on.endswith('fence_gate') or not any(t in on for t in THIN)
                elif conn == 'fence':
                    ok = on.endswith('_pane') or on == 'iron_bars' or on.endswith('_wall') or not any(t in on for t in THIN)
                else:
                    ok = on.endswith('_wall') or on.endswith('fence_gate') or on.endswith('_pane') or on == 'iron_bars' or not any(t in on for t in THIN)
            cn[dname] = ok
        if conn == 'fence':
            for dname, ok in cn.items():
                st[f'minecraft:connection_{dname}'] = ok
        else:
            for dname, ok in cn.items():
                st[f'wall_connection_type_{dname}'] = 'short' if ok else 'none'
            straight = (cn['north'] and cn['south'] and not cn['east'] and not cn['west']) or \
                       (cn['east'] and cn['west'] and not cn['north'] and not cn['south'])
            st['wall_post_bit'] = not straight
    name = 'minecraft:' + bn
    assert name in BSTATES, ('ないブロック', jid, name)
    full = {}
    for s in BSTATES[name]:
        v = st.pop(s) if s in st else BPROPS[s][0]
        assert v in BPROPS[s], (name, s, v)
        full[s] = v
    assert not st, ('使われない状態', name, st)
    return name, full, be


# ---- リトルエンディアン NBT（統合版）
def _le(v):
    if isinstance(v, tuple):
        t, x = v
        tid, fmt = {'b': (1, '<b'), 's': (2, '<h'), 'i': (3, '<i'), 'f': (5, '<f'), 'l': (4, '<q')}[t]
        return tid, struct.pack(fmt, x)
    if isinstance(v, bool):
        return 1, struct.pack('<b', int(v))
    if isinstance(v, int):
        return 3, struct.pack('<i', v)
    if isinstance(v, float):
        return 5, struct.pack('<f', v)
    if isinstance(v, str):
        e = v.encode('utf-8')
        return 8, struct.pack('<H', len(e)) + e
    if isinstance(v, dict):
        return 10, b''.join(_le_tag(k, x) for k, x in v.items()) + b'\0'
    if isinstance(v, list):
        if not v:
            return 9, b'\x0a' + struct.pack('<i', 0)  # 空の リストは コンパウンド型
        t = _le(v[0])[0]
        return 9, bytes([t]) + struct.pack('<i', len(v)) + b''.join(_le(x)[1] for x in v)
    raise TypeError(v)


def _le_tag(name, v):
    t, p = _le(v)
    nm_ = name.encode('utf-8')
    return bytes([t]) + struct.pack('<H', len(nm_)) + nm_ + p


SPOTS_FOUND = {}  # 構造物名 -> [(kind, x, y, z)]
SITE_INFO = {}   # 構造物名 -> 大きさ


def java_blocks(name):
    """ジャバ版の構造物を読んで {位置: (パレット, nbt)}と大きさを返す（仕掛けは仕掛けブロックに）"""
    src = nbtread.read(os.path.join(JAVA_PACK, 'data', NS, 'structure', f'{name}.nbt'))
    pal = src['palette']
    at = {}
    for b in src['blocks']:
        at[tuple(b['pos'])] = (pal[b['state']], b.get('nbt'))
    spots = []
    for e in src['entities']:  # しかけ（マーカー）→ 目に見えない しかけブロック
        kind = [t for t in e['nbt']['Tags'] if t.startswith('tk.sp.')][0][6:]
        x, y, z = e['blockPos']
        spots.append((kind, x, y, z))
        at[(x, y, z)] = ({'id': f'{NS}:sp_{kind}'}, None)
    return tuple(src['size']), at, spots


def build_mcstructure(name, size, at, origin=(0, 0, 0)):
    """{位置: (ジャバ版パレット, nbt)}のうち origin から size の範囲を .mcstructure にする"""
    sx, sy, sz = size
    ox, oy, oz = origin

    def idof(x, y, z):
        v = at.get((x, y, z))
        return v[0]['id'] if v else None
    bpal, bidx, posdata = [], {}, {}
    indices = [-1] * (sx * sy * sz)
    for (wx, wy, wz), (pe, nb) in at.items():
        x, y, z = wx - ox, wy - oy, wz - oz
        if not (0 <= x < sx and 0 <= y < sy and 0 <= z < sz):
            continue
        jid = pe['id']
        if jid.startswith(f'{NS}:'):
            key = (jid, ())
            bname, bst, be = jid, {}, None
        else:
            bname, bst, be = conv_block(jid, pe.get('properties', {}), nb, lambda dx, dz: idof(wx + dx, wy, wz + dz))
            key = (bname, tuple(sorted((k, str(v)) for k, v in bst.items())))
        if key not in bidx:
            bidx[key] = len(bpal)
            bpal.append({'name': bname, 'states': bst, 'version': BLOCK_VERSION})
        i = x * sy * sz + y * sz + z
        indices[i] = bidx[key]
        if be:
            be = dict(be, x=x, y=y, z=z)
            posdata[str(i)] = {'block_entity_data': be}
    root = {'format_version': 1, 'size': [sx, sy, sz],
            'structure': {'block_indices': [indices, [-1] * len(indices)], 'entities': [],
                          'palette': {'default': {'block_palette': bpal, 'block_position_data': posdata}}},
            'structure_world_origin': [0, 0, 0]}
    put(f'tsumiki_BP/structures/{NS}/{name}.mcstructure', _le_tag('', root))


def convert_structure(name):
    size, at, spots = java_blocks(name)
    SPOTS_FOUND[name] = spots
    build_mcstructure(name, size, at)
    SITE_INFO[name] = list(size)


STRUCTS = ['town', 'dungeon', 'ancient', 'treasure', 'icecastle', 'pyramid', 'tower']
for s in STRUCTS:
    convert_structure(s)

# ================================================================= はじまりの王都（復活地点の 大きな 町）
# まんなかに 交易の町を そのまま 入れ、まわりに 家なみ・広場・城壁を 作る。
# 1つの 構造物は 64 ブロックまでなので 2×2 に わけて 置く。
CAP_N, CAP_H, TOWN_OFF = 105, 24, 32
CAP_SPAWN = (48, 1, 24)    # 復活地点（広場の 噴水の 西）
CAP_ELDER = (56, 1, 24)    # 村長ポルカの 立つ 場所


def make_capital():
    import random
    rnd = random.Random(7)
    N, H = CAP_N, CAP_H
    at = {}

    def B(x, y, z, jid, props=None, nb=None):
        at[(x, y, z)] = ({'id': jid if ':' in jid else 'minecraft:' + jid, 'properties': props or {}}, nb)
    road = set()
    for x in range(N):
        for z in range(N):
            B(x, 0, z, 'grass_block')
            for y in range(1, H):
                B(x, y, z, 'air')

    def rect_road(x0, z0, x1, z1):
        for x in range(x0, x1 + 1):
            for z in range(z0, z1 + 1):
                road.add((x, z))
    # 道：門から まんなかへの 大通り・町を かこむ 環状道路・家なみの あいだの 道
    rect_road(50, 14, 54, N - 2)
    rect_road(1, 50, N - 2, 54)
    rect_road(27, 27, 77, 31); rect_road(27, 73, 77, 77); rect_road(27, 27, 31, 77); rect_road(73, 27, 77, 77)
    rect_road(5, 14, 99, 17); rect_road(5, 87, 99, 90); rect_road(14, 18, 17, 86); rect_road(87, 18, 90, 86)
    for (x, z) in road:
        B(x, 0, z, 'dirt_path')
    # はじまりの広場と 噴水
    for x in range(43, 62):
        for z in range(18, 31):
            B(x, 0, z, 'smooth_stone')
            road.add((x, z))
    for x in range(50, 55):
        for z in range(22, 27):
            edge = x in (50, 54) or z in (22, 26)
            B(x, 0, z, 'stone_bricks')
            if edge:
                B(x, 1, z, 'stone_brick_wall')
            else:
                B(x, 1, z, 'water')
    for y in range(1, 4):
        B(52, y, 24, 'quartz_pillar', {'axis': 'y'})
    B(52, 4, 24, 'sea_lantern')
    for (x, z) in ((44, 19), (60, 19), (44, 29), (60, 29)):
        B(x, 1, z, 'oak_fence'); B(x, 2, z, 'oak_fence'); B(x, 3, z, 'lantern')
    # 城壁と 門と 角の 塔
    for i in range(N):
        for (x, z) in ((i, 0), (i, N - 1), (0, i), (N - 1, i)):
            gate = 50 <= i <= 54 and z != 0  # 北は お城なので 門なし
            for y in range(1, 6):
                if gate and y <= 4:
                    continue
                B(x, y, z, 'stone_bricks')
            if i % 2 == 0:
                B(x, 6, z, 'stone_bricks')
            if gate:
                B(x, 0, z, 'stone_bricks')
    for (cx, cz) in ((0, 0), (N - 5, 0), (0, N - 5), (N - 5, N - 5)):
        for x in range(cx, cx + 5):
            for z in range(cz, cz + 5):
                for y in range(1, 9):
                    edge = x in (cx, cx + 4) or z in (cz, cz + 4)
                    if edge or y == 8:
                        B(x, y, z, 'stone_bricks')
                B(x, 9, z, 'stone_bricks' if (x + z) % 2 == 0 else 'air')
        B(cx + 2, 9, cz + 2, 'lantern')
    for (x, z) in ((49, 1), (55, 1), (49, N - 2), (55, N - 2), (1, 49), (1, 55), (N - 2, 49), (N - 2, 55)):
        B(x, 1, z, 'stone_bricks'); B(x, 2, z, 'stone_bricks'); B(x, 3, z, 'lantern')
    XS_ = [5, 16, 27, 38, 60, 71, 82, 93]
    # 街灯
    for t in range(6, N - 6, 8):
        for (x, z) in ((49, t), (55, t), (t, 49), (t, 55)):
            if (x, z) in road or not (27 <= x <= 77 and 27 <= z <= 77) and at[(x, 0, z)][0]['id'] == 'minecraft:grass_block':
                if 32 <= x <= 72 and 32 <= z <= 72:
                    continue
                B(x, 1, z, 'oak_fence'); B(x, 2, z, 'oak_fence'); B(x, 3, z, 'lantern')
    # 家なみ（材料・屋根・階数・中身を 家ごとに かえる）と 北の お城
    import houses
    lots = []
    for x in XS_:
        if x not in (27, 38, 60, 71):
            lots.append((x, 5, 'south'))
        lots.append((x, N - 14, 'north'))
        if x not in (38, 60):
            lots.append((x, 18, 'north'))
        lots.append((x, N - 27, 'south'))
    for z in (32, 41, 56, 64):
        lots += [(5, z, 'east'), (N - 14, z, 'west'), (18, z, 'west'), (N - 27, z, 'east')]
    kinds = (houses.KINDS * (len(lots) // len(houses.KINDS) + 1))[:len(lots)]
    rnd.shuffle(kinds)
    styles = list(houses.STYLES)
    for i, (x, z, d) in enumerate(lots):
        if i % len(styles) == 0:
            rnd.shuffle(styles)
        houses.house(B, rnd, x, z, d, kinds[i], styles[i % len(styles)])
    houses.castle(B, 26, 79, 1, 13)
    # 花
    for x in range(1, N - 1):
        for z in range(1, N - 1):
            if at[(x, 0, z)][0]['id'] == 'minecraft:grass_block' and at[(x, 1, z)][0]['id'] == 'minecraft:air' and rnd.random() < 0.05:
                B(x, 1, z, rnd.choice(['poppy', 'dandelion', 'cornflower', 'oxeye_daisy', 'short_grass', 'short_grass']))
    # まんなかに 交易の町
    tsize, tat, tspots = java_blocks('town')
    for (x, y, z), v in tat.items():
        at[(x + TOWN_OFF, y, z + TOWN_OFF)] = v
    spots = [(k, x + TOWN_OFF, y, z + TOWN_OFF) for (k, x, y, z) in tspots]
    B(*CAP_ELDER, f'{NS}:sp_npc_elder')
    spots.append(('npc_elder',) + CAP_ELDER)
    tiles = []
    half = (N + 1) // 2
    for i, x0 in enumerate((0, half)):
        for j, z0 in enumerate((0, half)):
            w, d = (half if x0 == 0 else N - half), (half if z0 == 0 else N - half)
            nm = f'capital_{i}{j}'
            build_mcstructure(nm, (w, H, d), at, (x0, 0, z0))
            tiles.append([nm, x0, z0])
    SPOTS_FOUND['capital'] = spots
    SITE_INFO['capital'] = [N, H, N]
    return tiles


CAPITAL_TILES = make_capital()

# ================================================================= 宝箱の中身（統合版の ルートテーブル）
POTION_HEAL, POTION_HEAL2 = 21, 22


def it(name, cnt=None, weight=1, nm=None, ench=False, data=None):
    e = {'type': 'item', 'name': name if ':' in name else 'minecraft:' + name, 'weight': weight}
    f = []
    if cnt:
        f.append({'function': 'set_count', 'count': cnt if isinstance(cnt, int) else {'min': cnt[0], 'max': cnt[1]}})
    if data is not None:
        f.append({'function': 'set_data', 'data': data})
    if nm:
        f.append({'function': 'set_name', 'name': nm})
    if ench:
        f.append({'function': 'enchant_randomly'})
    if f:
        e['functions'] = f
    return e


def herb(cnt=1, weight=1):
    return it('potion', cnt, weight, '薬草', data=POTION_HEAL)


def pool(rolls, *entries):
    return {'rolls': rolls if isinstance(rolls, int) else {'min': rolls[0], 'max': rolls[1]}, 'entries': list(entries)}


def empty(w):
    return {'type': 'empty', 'weight': w}


def mapi(k, w):
    return it(f'{NS}:map_{k}', 1, w)


LOOT = {
    'dungeon': [pool((3, 6), it('iron_ingot', (2, 5), 10), it('gold_ingot', (1, 4), 6), it('emerald', (1, 4), 8), it('bread', (2, 5), 8),
                     it('arrow', (8, 16), 6), herb(1, 6), it('book', 1, 4, ench=True), it('diamond', (1, 2), 2), it('golden_apple', 1, 1)),
                pool(1, empty(3), mapi('treasure', 2), mapi('ancient', 1))],
    'dungeon_boss': [pool(1, it('diamond_sword', 1, 1, 'オーガキラー', ench=True)),
                     pool((3, 5), it('diamond', (1, 3), 4), it('emerald', (4, 10), 6), it('golden_apple', (1, 2), 3),
                          it('book', 1, 3, ench=True), it('experience_bottle', (4, 8), 4)),
                     pool(1, mapi('ancient', 1))],
    'ancient': [pool((4, 7), it('gold_ingot', (2, 6), 10), it('gold_nugget', (6, 18), 8, '古代の金貨'), it('diamond', (1, 3), 4),
                     it('emerald', (3, 8), 8), it('book', 1, 5, ench=True), it('amethyst_shard', (2, 6), 5),
                     it('enchanted_golden_apple', 1, 1), it('echo_shard', (1, 2), 2))],
    'treasure': [pool(1, it('diamond', (2, 4))),
                 pool((4, 7), it('gold_ingot', (2, 6), 10), it('emerald', (4, 12), 10), it('golden_apple', 1, 3),
                      it('gold_nugget', (8, 24), 6, '海賊の金貨'), it('book', 1, 4, ench=True), herb((1, 2), 5), it('spyglass', 1, 2)),
                 pool(1, empty(1), mapi('treasure', 1))],
    'ice': [pool((4, 6), it('diamond', (1, 3), 5), it('emerald', (3, 8), 8), it('blue_ice', (4, 12), 6), it('book', 1, 5, ench=True),
                 it('golden_apple', 1, 2), herb((1, 2), 5), it('snowball', 16, 3, '氷のつぶて'))],
    'desert': [pool((5, 8), it('gold_ingot', (3, 8), 10), it('gold_nugget', (8, 24), 8, 'ファラオの金貨'), it('diamond', (1, 3), 4),
                    it('emerald', (4, 10), 8), it('book', 1, 5, ench=True), it('enchanted_golden_apple', 1, 1), it('lapis_lazuli', (6, 16), 4))],
    'tower': [pool((3, 6), it('emerald', (3, 8), 8), it('diamond', (1, 2), 4), it('wind_charge', (4, 12), 6), it('feather', (4, 10), 4),
                   it('book', 1, 5, ench=True), it('golden_apple', 1, 2), it('phantom_membrane', (1, 4), 3)),
              pool(1, empty(2), mapi('ancient', 1))],
}
for k, pools in LOOT.items():
    put(f'tsumiki_BP/loot_tables/{NS}/chests/{k}.json', {'pools': pools})
put(f'tsumiki_BP/loot_tables/{NS}/steal.json', {'pools': [pool(1, it('emerald', (1, 3), 10), it('gold_ingot', (1, 2), 6), it('iron_ingot', (1, 3), 8),
                                                                 it('diamond', 1, 1), herb(1, 4), it('arrow', (4, 8), 5))]})
# 構造物の 中の 宝箱が 正しい 表を さしているか
for s in STRUCTS:
    blob = files[f'tsumiki_BP/structures/{NS}/{s}.mcstructure']
    import re as _re
    for m in _re.findall(rb'loot_tables/tsumiki/chests/[a-z_]+\.json', blob):
        assert 'tsumiki_BP/' + m.decode() in files, m

# ================================================================= 幻想の バイオーム
# 色（草・葉・空・水・きり）は リソースパックの 上書きで、すでに ある 世界にも すぐ 効く。
# かざり（大きな キノコや 水晶など）は スクリプトが プレイヤーの 近くに 置いていく。
FANTASY = {
    'fairy': dict(name='妖精の森', biomes=['forest', 'forest_hills', 'flower_forest'],
                  grass='#6fe8c0', foliage='#ff8fd8', sky='#c8a8ff', water='#6ff0ff', fog='#f0c8ff', fog_se=(0.55, 1.0)),
    'dark': dict(name='魔の森', biomes=['roofed_forest', 'roofed_forest_mutated'],
                 grass='#5a3a8a', foliage='#6a2a9a', sky='#3a1458', water='#7a3ab0', fog='#3a1a50', fog_se=(0.15, 0.7)),
    'silver': dict(name='白銀の森', biomes=['birch_forest', 'birch_forest_hills', 'birch_forest_mutated', 'birch_forest_hills_mutated'],
                   grass='#d0ecff', foliage='#e8f8ff', sky='#a8e8ff', water='#b8f8ff', fog='#e8f8ff', fog_se=(0.45, 1.0)),
    'swamp': dict(name='毒の沼', biomes=['swampland', 'swampland_mutated', 'mangrove_swamp'],
                  grass='#62a020', foliage='#3a7a10', sky='#8aa040', water='#80ff40', fog='#8ab040', fog_se=(0.2, 0.8)),
}
for fk, F in FANTASY.items():
    for b in F['biomes']:
        src = jsonc.load(os.path.join(VANILLA_RP, 'biomes', f'{b}.client_biome.json'))
        c = src['minecraft:client_biome']['components']
        c['minecraft:grass_appearance'] = {'color': F['grass']}
        c['minecraft:foliage_appearance'] = {'color': F['foliage']}
        c['minecraft:sky_color'] = {'sky_color': F['sky']}
        c['minecraft:water_appearance'] = {'surface_color': F['water']}
        c['minecraft:fog_appearance'] = {'fog_identifier': f'{NS}:fog_{fk}'}
        put(f'tsumiki_RP/biomes/{b}.client_biome.json', src)
    put(f'tsumiki_RP/fogs/{fk}_fog_setting.json', {
        'format_version': '1.16.100',
        'minecraft:fog_settings': {
            'description': {'identifier': f'{NS}:fog_{fk}'},
            'distance': {
                'air': {'fog_start': F['fog_se'][0], 'fog_end': F['fog_se'][1], 'fog_color': F['fog'], 'render_distance_type': 'render'},
                'water': {'fog_start': 0.0, 'fog_end': 60.0, 'fog_color': F['water'], 'render_distance_type': 'fixed'},
            }}})


def block_full(name, st=None):
    name = name if ':' in name else 'minecraft:' + name
    assert name in BSTATES, ('ないブロック', name)
    st = dict(st or {})
    full = {}
    for k in BSTATES[name]:
        v = st.pop(k) if k in st else BPROPS[k][0]
        assert v in BPROPS[k], (name, k, v)
        full[k] = v
    assert not st, (name, st)
    return name, full


def make_small(name, size, blocks):
    """blocks: {(x,y,z): 'ブロック名' か ('ブロック名', {状態})}。書いていない所はそのまま（空気で上書きしない）"""
    sx, sy, sz = size
    bpal, bidx = [], {}
    indices = [-1] * (sx * sy * sz)
    for (x, y, z), b in blocks.items():
        assert 0 <= x < sx and 0 <= y < sy and 0 <= z < sz, (name, x, y, z)
        bn, st = (b, None) if isinstance(b, str) else b
        bn, full = block_full(bn, st)
        key = (bn, tuple(sorted((k, str(v)) for k, v in full.items())))
        if key not in bidx:
            bidx[key] = len(bpal)
            bpal.append({'name': bn, 'states': full, 'version': BLOCK_VERSION})
        indices[x * sy * sz + y * sz + z] = bidx[key]
    root = {'format_version': 1, 'size': [sx, sy, sz],
            'structure': {'block_indices': [indices, [-1] * len(indices)], 'entities': [],
                          'palette': {'default': {'block_palette': bpal, 'block_position_data': {}}}},
            'structure_world_origin': [0, 0, 0]}
    put(f'tsumiki_BP/structures/{NS}/{name}.mcstructure', _le_tag('', root))
    DECO_SIZE[name] = [sx, sy, sz]


DECO_SIZE = {}


def big_shroom(name, cap, spot, glow, stem_h=4, r=3):
    n = 2 * r + 1
    c = r
    B = {}
    for y in range(stem_h + 1):
        B[(c, y, c)] = ('mushroom_stem', {'huge_mushroom_bits': 15})
    for y, rr in ((stem_h + 1, r), (stem_h + 2, r - 1), (stem_h + 3, max(1, r - 2))):
        for x in range(c - rr, c + rr + 1):
            for z in range(c - rr, c + rr + 1):
                if abs(x - c) == rr and abs(z - c) == rr:
                    continue
                B[(x, y, z)] = spot if (x * 7 + z * 3 + y) % 5 == 0 else cap
    for dx, dz in ((r - 1, 0), (-(r - 1), 0), (0, r - 1), (0, -(r - 1))):
        B[(c + dx, stem_h, c + dz)] = glow
    make_small(name, (n, stem_h + 4, n), B)


# 妖精の森
big_shroom('fairy_shroom', 'pink_concrete', 'white_concrete', 'shroomlight', 4, 3)
big_shroom('fairy_shroom_s', 'magenta_concrete', 'white_concrete', 'pearlescent_froglight', 2, 2)
B = {}
for (x, z) in ((2, 2), (1, 2), (3, 2), (2, 1), (2, 3)):
    B[(x, 0, z)] = 'calcite'
for y in range(1, 5):
    B[(2, y, 2)] = 'amethyst_block'
for (x, z, h) in ((1, 2, 2), (3, 2, 3), (2, 1, 1), (2, 3, 2)):
    for y in range(1, h + 1):
        B[(x, y, z)] = 'amethyst_block'
B[(2, 5, 2)] = ('amethyst_cluster', {'minecraft:block_face': 'up'})
B[(1, 3, 2)] = ('amethyst_cluster', {'minecraft:block_face': 'up'})
B[(3, 4, 2)] = ('large_amethyst_bud', {'minecraft:block_face': 'up'})
B[(0, 1, 2)] = ('pearlescent_froglight', {})
make_small('fairy_crystal', (5, 6, 5), B)
# 魔の森
B = {}
for x in range(1, 4):
    for z in range(1, 4):
        B[(x, 0, z)] = 'obsidian'
for y in range(1, 7):
    B[(2, y, 2)] = 'crying_obsidian'
for (x, z, h) in ((1, 1, 3), (3, 3, 4), (1, 3, 2), (3, 1, 2), (2, 0, 1), (4, 2, 2)):
    for y in range(0, h + 1):
        B[(x, y, z)] = 'obsidian'
B[(2, 7, 2)] = ('soul_lantern', {'hanging': False})
make_small('dark_spire', (5, 8, 5), B)
big_shroom('dark_shroom', 'purple_concrete', 'crying_obsidian', ('soul_lantern', {'hanging': True}), 4, 3)
# 白銀の森
B = {}
for x in range(5):
    for z in range(5):
        if abs(x - 2) + abs(z - 2) <= 2:
            B[(x, 0, z)] = 'packed_ice'
for y in range(1, 7):
    B[(2, y, 2)] = 'blue_ice'
for (x, z, h) in ((1, 2, 3), (3, 2, 4), (2, 1, 2), (2, 3, 3)):
    for y in range(1, h + 1):
        B[(x, y, z)] = 'packed_ice'
B[(2, 7, 2)] = ('end_rod', {'facing_direction': 1})
B[(0, 0, 2)] = 'sea_lantern'
B[(4, 0, 2)] = 'sea_lantern'
make_small('silver_crystal', (5, 8, 5), B)
B = {(1, 0, 1): 'calcite', (1, 1, 1): 'calcite', (1, 2, 1): 'calcite', (1, 3, 1): 'sea_lantern', (1, 4, 1): ('end_rod', {'facing_direction': 1}),
     (0, 0, 1): 'calcite', (2, 0, 1): 'calcite', (1, 0, 0): 'calcite', (1, 0, 2): 'calcite'}
make_small('silver_lamp', (3, 5, 3), B)
# 毒の沼
B = {}
for z in (0, 2, 4):
    for y in range(0, 4):
        B[(0, y, z)] = ('bone_block', {'pillar_axis': 'y'})
        B[(6, y, z)] = ('bone_block', {'pillar_axis': 'y'})
    B[(1, 4, z)] = ('bone_block', {'pillar_axis': 'x'})
    B[(5, 4, z)] = ('bone_block', {'pillar_axis': 'x'})
    for x in range(2, 5):
        B[(x, 5, z)] = ('bone_block', {'pillar_axis': 'x'})
for x in range(0, 7):
    B[(x, 5, 2)] = ('bone_block', {'pillar_axis': 'x'})
B[(3, 4, 2)] = 'verdant_froglight'
make_small('swamp_bones', (7, 6, 5), B)
big_shroom('swamp_shroom', 'lime_concrete', 'green_concrete', 'ochre_froglight', 3, 2)

# ================================================================= スクリプト用の 表（data.js）
DATA = {
    'jobs': JOBS,
    'build': BUILD_NO,
    'spells': [dict(id=s[0], job=s[1], lv=s[2], name=s[3], mp=s[4], cd=s[5]) for s in SPELLS],
    'mounts': [dict(id=m[0], name=m[1], price=m[3], tex=m[2]) for m in MOUNTS],
    'maps': {k: n for k, n in MAPS},
    'mobs': {k: dict(name=M['name'], hp=M['hp'], base=M['base'], boss=bool(M.get('boss'))) for k, M in MOBS.items()},
    'spots': {s: SPOTS_FOUND.get(s, []) for s in STRUCTS},
    'sizes': SITE_INFO,
    'deco': DECO_SIZE,
    'capital': dict(tiles=CAPITAL_TILES, spawn=CAP_SPAWN, elder=CAP_ELDER),
    'fantasy': {k: dict(name=F['name'], biomes=['minecraft:' + b for b in F['biomes']]) for k, F in FANTASY.items()},
}
put('tsumiki_BP/scripts/data.js', '// gen_bedrock.py が作る表。手で変えないでください。\nexport const DATA = ' +
    json.dumps(DATA, ensure_ascii=False, indent=1) + ';\n')
for f in os.listdir(os.path.join(ROOT, 'scripts')):
    if f.endswith('.js'):
        put(f'tsumiki_BP/scripts/{f}', open(os.path.join(ROOT, 'scripts', f), encoding='utf-8').read())

# ================================================================= 画面の 文字の 位置（お知らせを 左がわに 小さく）
# スクリプトの お知らせは「タイトル」の 文字を つかって 出している。その 表示を 画面の まんなかの 大きな 文字から、
# 左の まんなかより 少し 下に 小さな 文字で 出すように かえる（サブタイトルは 使わないので 消す）
# ================================================================= 魔力ゲージ（黒い 飾り枠と 水色の 中身）
# スクリプトは タイトルの 文字の 先頭 12文字に「tk・量(00〜20)・レベル・魔力・最大魔力」を 入れて 送る。
# 下の 画面設定が それを 読んで ゲージを 描き、残りの 文字を お知らせとして 出す
GAUGE_W, GAUGE_H, BAR_X, BAR_Y, BAR_W, BAR_H = 140, 22, 14, 7, 112, 8


def px_png(rows, scale=2):
    out = []
    for row in rows:
        r2 = [c for c in row for _ in range(scale)]
        out += [r2] * scale
    return png(len(rows[0]) * scale, len(rows) * scale, out)


def gauge_frame():
    W, H = GAUGE_W, GAUGE_H
    g = [[None] * W for _ in range(H)]

    def s(x, y, c):
        if 0 <= x < W and 0 <= y < H:
            g[y][x] = c
    GOLD, LIGHT, DARK, EDGE = rgbt('#2a2c36'), rgbt('#5a6070'), rgbt('#14151c'), rgbt('#000000')  # 黒を 基調に した 枠
    GEM, GEM_L, GEM_D = rgbt('#40d8ff'), rgbt('#d0f8ff'), rgbt('#1070a8')
    x0, x1, y0, y1 = BAR_X - 2, BAR_X + BAR_W + 1, BAR_Y - 2, BAR_Y + BAR_H + 1
    for x in range(x0, x1 + 1):  # 上下の 金の ふち
        s(x, y0, LIGHT); s(x, y0 + 1, GOLD); s(x, y1 - 1, GOLD); s(x, y1, DARK)
    for y in range(y0, y1 + 1):  # 左右
        s(x0, y, LIGHT); s(x0 + 1, y, GOLD); s(x1 - 1, y, GOLD); s(x1, y, DARK)
    for x in range(x0 + 6, x1 - 5, 8):  # ふちの 飾りの 粒
        s(x, y0, GEM_L); s(x, y1, GEM_D)
    for cx, sgn in ((7, -1), (W - 8, 1)):  # 両はしの うずまき
        for y in range(H):
            for x in range(W):
                d = ((x - cx) ** 2 + (y - 11) ** 2) ** 0.5
                if 5.0 <= d <= 6.6:
                    s(x, y, GOLD if y >= 11 else LIGHT)
                elif 2.0 <= d <= 3.2:
                    s(x, y, DARK if (x - cx) * sgn > 0 else GOLD)
                elif d < 2.0:
                    s(x, y, GEM if d > 1 else GEM_L)
    for x in range(56, 85):  # 上の まんなかの 台座と 宝石
        s(x, y0 - 1, LIGHT if abs(x - 70) > 4 else GOLD)
    for dy in range(-4, 5):
        for dx in range(-4, 5):
            m = abs(dx) + abs(dy)
            if m <= 4:
                s(70 + dx, y0 - 2 + dy, GOLD if m == 4 else GEM_L if dx < 0 and dy < 0 else GEM_D if dx > 0 and dy > 0 else GEM)
    src = [row[:] for row in g]  # くろい ふち
    for y in range(H):
        for x in range(W):
            if src[y][x] is None and not (BAR_X <= x < BAR_X + BAR_W and BAR_Y <= y < BAR_Y + BAR_H) and any(
                    0 <= x + dx < W and 0 <= y + dy < H and src[y + dy][x + dx] is not None for dx, dy in ((1, 0), (-1, 0), (0, 1), (0, -1))):
                g[y][x] = EDGE
    return px_png([[(c + (255,)) if c else (0, 0, 0, 0) for c in row] for row in g])


def gauge_fill(back=False):
    cols = ['#10141c', '#0e1219', '#0c1016', '#0b0e14', '#0a0d12', '#090b10', '#08090e', '#07080c'] if back else \
        ['#e8fcff', '#b0f2ff', '#78e4ff', '#50d4fa', '#38c4f2', '#24ace2', '#168ccc', '#0c6cac']
    rows = []
    for y in range(BAR_H):
        c = rgbt(cols[y])
        row = []
        for x in range(BAR_W):
            if not back and y in (2, 3) and x % 14 in (3, 4):  # きらきら
                row.append(rgbt('#ffffff') + (255,))
            else:
                row.append(c + (255,))
        rows.append(row)
    return px_png(rows)


put('tsumiki_RP/textures/ui/tsumiki_gauge_frame.png', gauge_frame())
put('tsumiki_RP/textures/ui/tsumiki_gauge_fill.png', gauge_fill())
put('tsumiki_RP/textures/ui/tsumiki_gauge_back.png', gauge_fill(True))

# ---- ハートと 満腹度の 絵（魔力ゲージと 同じ 黒と 水色の ふちで、色は おさえめ）
HEART = ['.XX...XX.',
         'XooX.XooX',
         'XoooXoooX',
         'XoooooooX',
         '.XoooooX.',
         '..XoooX..',
         '...XoX...',
         '....X....',
         '.........']
MEAT = ['....XXX..',
        '...XoooX.',
        '..XoooooX',
        '..XoooooX',
        '.XoooooX.',
        'XbXXXXX..',
        'XbbX.....',
        '.XX......',
        '.........']


def ui_icon(mask, fill, half=None, line='#05080c', back='#18212a', glint='#9fe9f5', edge='#1e4650', light=None):
    """mask の X=ふち o=中身 b=骨。fill=None なら からっぽ。half='left'/'right' で 半分だけ"""
    rows = []
    for y, r in enumerate(mask):
        row = []
        for x, ch in enumerate(r):
            if ch == '.':
                row.append((0, 0, 0, 0)); continue
            if ch == 'X':
                row.append(rgbt(line) + (255,)); continue
            show = fill is not None and (half is None or (half == 'left' and x <= 4) or (half == 'right' and x >= 4))
            if ch == 'b':
                row.append(rgbt('#cfd6dc' if show else back) + (255,)); continue
            if not show:
                row.append(rgbt(edge if y <= 2 else back) + (255,)); continue
            c = fill[min(y // 3, len(fill) - 1)]
            row.append(rgbt(c) + (255,))
        rows.append(row)
    if fill is not None:  # 左上に 小さな 水色の 光
        for y, r in enumerate(mask):
            x = r.find('o')
            if x >= 0 and (half != 'right' or x >= 4):
                rows[y][x] = rgbt(glint) + (255,)
                break
    if light:
        rows = [[(rgbt(light) + (255,)) if px[3] and mask[y][x] == 'X' else px for x, px in enumerate(row)] for y, row in enumerate(rows)]
    return px_png(rows)


RED = ['#d0444e', '#b0303a', '#86222c']
FOOD = ['#d9a25a', '#b57a38', '#8a5826']
SICK = ['#9cb04c', '#788c34', '#566622']
for nm, args in {
    'heart': (HEART, RED), 'heart_half': (HEART, RED, 'left'), 'heart_background': (HEART, None),
    'heart_flash': (HEART, RED, None, '#05080c', '#18212a', '#ffffff', '#1e4650', '#dff8ff'),
    'heart_flash_half': (HEART, RED, 'left', '#05080c', '#18212a', '#ffffff', '#1e4650', '#dff8ff'),
    'heart_blink': (HEART, None, None, '#05080c', '#18212a', '#9fe9f5', '#1e4650', '#dff8ff'),
    'hunger_full': (MEAT, FOOD), 'hunger_half': (MEAT, FOOD, 'right'), 'hunger_background': (MEAT, None),
    'hunger_flash_full': (MEAT, FOOD, None, '#05080c', '#18212a', '#ffffff', '#1e4650', '#dff8ff'),
    'hunger_flash_half': (MEAT, FOOD, 'right', '#05080c', '#18212a', '#ffffff', '#1e4650', '#dff8ff'),
    'hunger_blink': (MEAT, None, None, '#05080c', '#18212a', '#9fe9f5', '#1e4650', '#dff8ff'),
    'hunger_effect_full': (MEAT, SICK), 'hunger_effect_half': (MEAT, SICK, 'right'),
    'hunger_effect_background': (MEAT, None, None, '#05080c', '#1c2418'),
    'hunger_effect_flash_full': (MEAT, SICK, None, '#05080c', '#18212a', '#ffffff', '#1e4650', '#dff8ff'),
    'hunger_effect_flash_half': (MEAT, SICK, 'right', '#05080c', '#18212a', '#ffffff', '#1e4650', '#dff8ff'),
}.items():
    put(f'tsumiki_RP/textures/ui/{nm}.png', ui_icon(*args))

TITLE = '#hud_title_text_string'
HEAD = f"('%.12s' * {TITLE})"
NOTE = f'({TITLE} - {HEAD})'


def gauge_fill_states():
    out = []
    for i in range(1, 21):
        w = round(BAR_W * i / 20)
        out.append({f'fill_{i}': {
            'type': 'image', 'texture': 'textures/ui/tsumiki_gauge_fill',
            'anchor_from': 'top_left', 'anchor_to': 'top_left', 'offset': [BAR_X, BAR_Y], 'size': [w, BAR_H],
            'uv': [0, 0], 'uv_size': [w * 2, BAR_H * 2], 'layer': 2,
            'bindings': [{'binding_name': TITLE, 'binding_type': 'global'},
                         {'binding_type': 'view', 'source_property_name': f"(('%.4s' * {TITLE}) = 'tk{i:02d}')", 'target_property_name': '#visible'}]}})
    return out


HUD_UI = {
    'namespace': 'hud',
    'root_panel': {'modifications': [{'array_name': 'controls', 'operation': 'insert_back', 'value': [{'tsumiki_mp_gauge@hud.tsumiki_mp_gauge': {}}]}]},
    'tsumiki_mp_gauge': {
        'type': 'panel',
        'anchor_from': 'bottom_middle', 'anchor_to': 'bottom_middle',
        'offset': [0, -54], 'size': [GAUGE_W, GAUGE_H], 'layer': 20,
        'bindings': [{'binding_name': TITLE, 'binding_type': 'global'},
                     {'binding_type': 'view', 'target_property_name': '#visible',
                      'source_property_name': f"((('%.2s' * {TITLE}) = 'tk') and (not (('%.4s' * {TITLE}) = 'tk--')))"}],
        'controls': [
            {'back': {'type': 'image', 'texture': 'textures/ui/tsumiki_gauge_back', 'anchor_from': 'top_left', 'anchor_to': 'top_left',
                      'offset': [BAR_X, BAR_Y], 'size': [BAR_W, BAR_H], 'layer': 1}},
            *gauge_fill_states(),
            {'frame': {'type': 'image', 'texture': 'textures/ui/tsumiki_gauge_frame', 'size': [GAUGE_W, GAUGE_H], 'layer': 3}},
            {'mp_text': {
                'type': 'label', 'anchor_from': 'top_left', 'anchor_to': 'bottom_left', 'offset': [BAR_X, -1],
                'text': '#text', 'color': [1, 1, 1], 'shadow': True, 'localize': False, 'layer': 4,
                'font_size': 'normal', 'font_scale_factor': 0.8,
                'bindings': [{'binding_name': TITLE, 'binding_type': 'global'},
                             {'binding_type': 'view', 'target_property_name': '#text',
                              'source_property_name': f"('§b魔力　§f' + ('%.3s' * ({TITLE} - ('%.6s' * {TITLE}))) + ' / ' + ('%.3s' * ({TITLE} - ('%.9s' * {TITLE}))) + '　§7レベル §f' + ('%.2s' * ({TITLE} - ('%.4s' * {TITLE}))))"}]}},
        ]},

    'hud_title_text': {
        'type': 'stack_panel',
        'orientation': 'vertical',
        'anchor_from': 'left_middle',
        'anchor_to': 'top_left',
        'offset': [6, 20],
        'size': ['45%', '100%c'],
        'layer': 1,
        'alpha': '@hud.anim_title_text_alpha_in',
        'propagate_alpha': True,
        'controls': [{
            'title_frame': {
                'type': 'panel',
                'size': ['100%', '100%cm'],
                'controls': [
                    {'title_background': {
                        'type': 'image',
                        'anchor_from': 'top_left', 'anchor_to': 'top_left',
                        'size': ['100%sm + 8px', '100%sm + 4px'],
                        'texture': 'textures/ui/hud_tip_text_background',
                        'alpha': '@hud.anim_title_background_alpha_in',
                        'bindings': [{'binding_name': TITLE, 'binding_type': 'global'},
                                     {'binding_type': 'view', 'source_property_name': f"(not ({NOTE} = ''))", 'target_property_name': '#visible'}]}},
                    {'title': {
                        'type': 'label',
                        'anchor_from': 'top_left', 'anchor_to': 'top_left',
                        'offset': [4, 2],
                        'color': '$title_command_text_color',
                        'text': '#text',
                        'layer': 31,
                        'localize': False,
                        'font_size': 'normal',
                        'font_scale_factor': 0.8,
                        'shadow': True,
                        'text_alignment': 'left',
                        'bindings': [{'binding_name': TITLE, 'binding_type': 'global'},
                                     {'binding_type': 'view', 'source_property_name': NOTE, 'target_property_name': '#text'}]}},
                ]}}]}
}
put('tsumiki_RP/ui/hud_screen.json', HUD_UI)

# ================================================================= ことば
LANG['pack.name'] = '幻想の森'
LANG['pack.description'] = '幻想のバイオーム・役職と魔法・町とダンジョン'
lang = ''.join(f'{k}={v}\n' for k, v in LANG.items())
for code in ('ja_JP', 'en_US'):
    put(f'tsumiki_RP/texts/{code}.lang', lang)
    put(f'tsumiki_BP/texts/{code}.lang', f'pack.name=幻想の森\npack.description=幻想のバイオーム・役職と魔法・町とダンジョン\n')
put('tsumiki_RP/texts/languages.json', ['ja_JP', 'en_US'])
put('tsumiki_BP/texts/languages.json', ['ja_JP', 'en_US'])

# ================================================================= 書き出し
if os.path.exists(OUT):
    shutil.rmtree(OUT)
for path, body in files.items():
    p = os.path.join(OUT, path)
    os.makedirs(os.path.dirname(p), exist_ok=True)
    with open(p, 'wb') as f:
        f.write(body)
addon = os.path.join(ROOT, 'genso-no-mori.mcaddon')
with zipfile.ZipFile(addon, 'w', zipfile.ZIP_DEFLATED) as z:
    for path in sorted(files):
        z.writestr(zipfile.ZipInfo(path, (2026, 1, 1, 0, 0, 0)), files[path], zipfile.ZIP_DEFLATED)
print(f'{len(files)}ファイル -> {OUT}\n{addon}')
