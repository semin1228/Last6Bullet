# 캐릭터·배경·장애물 그림. tools/prep_sprites.py 가 만든 res/ 의 파일을 처음 쓸 때 읽어 둔다.
# 그림이 없으면 draw 들은 False 를 돌려주고, 부르는 쪽이 기존 도형으로 그린다 (그림 없이도 게임이 돈다).
import math
import os

from pico2d import load_image

import game_framework

RES = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'res')
ENABLED = True                 # 자동 점검 등에서 끌 수 있다
WALK_STEP = 0.14               # 걷는 그림이 바뀌는 간격(초)
SCALE = 4.0                    # 그림 한 칸의 크기 = 몸 반지름 x SCALE (모자와 그림자까지 포함한 크기)
_cache = {}


def _load(path):
    if path not in _cache:
        try:
            _cache[path] = load_image(path) if os.path.exists(path) else None
        except Exception:
            _cache[path] = None
    return _cache[path]


def frame(name, direction, anim):
    # 없는 동작은 가까운 동작으로 대신한다 (kick -> idle, walk2 -> walk1 -> idle)
    chain = {'kick': ['kick', 'idle'], 'walk2': ['walk2', 'walk1', 'idle'], 'walk1': ['walk1', 'idle'],
             'idle': ['idle']}[anim]
    for a in chain:
        img = _load(os.path.join(RES, 'sprites', '%s_%s_%s.png' % (name, direction, a)))
        if img:
            return img
    return None


def direction_of(angle):
    c, s = math.cos(angle), math.sin(angle)
    if abs(c) >= abs(s):
        return 'right', c < 0      # (방향, 좌우 반전 여부) 왼쪽은 오른쪽 그림을 뒤집는다
    return ('up' if s > 0 else 'down'), False


def draw_character(obj, name, angle, radius, kicking=False):
    # obj 가 움직였는지는 직전 그리기 때의 위치와 비교해 알아낸다. 그렸으면 True.
    if not ENABLED:
        return False
    last = getattr(obj, '_spr_last', None)
    moving = last is not None and math.hypot(obj.x - last[0], obj.y - last[1]) > 0.3
    obj._spr_last = (obj.x, obj.y)
    clock = getattr(obj, '_spr_clock', 0.0)
    if moving:
        clock += game_framework.frame_time
    obj._spr_clock = clock
    if kicking:
        anim = 'kick'
    elif moving:
        anim = 'walk1' if int(clock / WALK_STEP) % 2 == 0 else 'walk2'
    else:
        anim = 'idle'
    direction, flip = direction_of(angle)
    img = frame(name, direction, anim)
    if img is None:
        return False
    size = radius * SCALE
    cy = obj.y + size * 0.28      # 그림은 발 기준이라 몸 중심보다 위로 올려 그린다
    if flip:
        img.composite_draw(0, 'h', obj.x, cy, size, size)
    else:
        img.draw(obj.x, cy, size, size)
    return True


def background(name):
    return _load(os.path.join(RES, name + '.png')) if ENABLED else None


def obstacle(name):
    return _load(os.path.join(RES, name + '.png')) if ENABLED else None
