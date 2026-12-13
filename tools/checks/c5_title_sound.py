# 자동 점검: 4주차: 타이틀 화면과 효과음
import sim                       # 먼저 불러야 게임 폴더가 import 경로에 들어간다

import config
import game_framework
import play_mode
import sound
import title_mode
from pico2d import SDL_KEYDOWN, SDL_MOUSEBUTTONDOWN, SDLK_RETURN
from checks.common import test


# ---------------------------------------------------------------- 17. 4주차: 타이틀과 효과음


@test
def title_starts_the_game_on_enter_or_click():
    for event in (sim.FakeEvent(SDL_KEYDOWN, SDLK_RETURN), sim.FakeEvent(SDL_MOUSEBUTTONDOWN, x=10, y=10, button=1)):
        game_framework.running = True
        game_framework.stack = [title_mode]
        title_mode.init()
        title_mode.dispatch(event)
        assert game_framework.stack == [play_mode], game_framework.stack
        play_mode.finish()
    game_framework.stack = []


@test
def sound_files_exist_and_play_is_safe_when_muted():
    import os
    assert sound.ENABLED is False            # 점검은 소리 없이 돈다 (tools/sim.py)
    sound.play('shot')
    sound.play('no_such_sound')              # 없는 이름도 게임을 멈추지 않는다
    for name in ('shot', 'enemy_shot', 'click', 'pickup', 'kick', 'hurt', 'enemy_hit', 'bounce', 'door',
                 'win', 'lose', 'bell'):
        assert os.path.exists(os.path.join(sound.DIR, name + '.wav')), name


@test
def art_bounds_keep_spawns_and_floor_bullets_inside_the_picture_walls():
    # 술집·은행은 배경 그림의 벽 안쪽(ZONE_INNER)만 걸을 수 있다. 구역 데이터의 모든 자리가 그 안에 있어야 한다.
    import zone as zone_module
    from zone import ZONES, ZONE_INNER
    zone_module.ART_BOUNDS = True
    try:
        for data in ZONES:
            inner = ZONE_INNER.get(data['name'])
            if inner is None:
                continue
            l, b, r, t = inner
            points = [data['start']] + list(data.get('floor', [])) + [(x, y) for _, x, y in data['enemies']]
            if data.get('duel'):
                points += config.DUEL_WIN_FLOOR + [config.DUEL_PLAYER_POS, config.DUEL_BOSS_POS]
            for x, y in points:
                assert l + 20 <= x <= r - 20 and b + 20 <= y <= t - 20, (data['name'], (x, y), inner)
            for ol, ob, o_r, ot in data['obstacles']:
                assert ol >= l and ob >= b and o_r <= r and ot <= t, (data['name'], 'obstacle', (ol, ob, o_r, ot))
        zone = zone_module.Zone([], 1, 'SALOON')
        assert zone.inner == ZONE_INNER['SALOON']
        x, y = zone.push_out(10, 700, 14)       # 그림 벽 밖으로 나가려 하면 안쪽으로 밀려난다
        assert zone.inner[0] <= x - 14 and y + 14 <= zone.inner[3], (x, y)
    finally:
        zone_module.ART_BOUNDS = False


@test
def things_drawn_in_the_background_block_bodies_and_bullets():
    # 배경 그림의 통·상자·창살장·책상은 지나갈 수 없고 총알이 튕긴다. 시작 자리와 문 앞은 막지 않는다
    import math
    import zone as zone_module
    from zone import ZONES, ZONE_PROPS

    def gap(p, rect):
        ol, ob, o_r, ot = rect
        return math.hypot(p[0] - min(max(p[0], ol), o_r), p[1] - min(max(p[1], ob), ot))

    zone_module.ART_BOUNDS = True
    try:
        for data in ZONES:
            points = [data['start']] + list(data.get('floor', [])) + [(x, y) for _, x, y in data['enemies']]
            if data.get('duel'):
                points += config.DUEL_WIN_FLOOR + [config.DUEL_PLAYER_POS, config.DUEL_BOSS_POS]
            for rect in ZONE_PROPS.get(data['name'], []):
                assert all(gap(p, rect) >= 16 for p in points), (data['name'], rect)
        for name, props in ZONE_PROPS.items():
            zone = zone_module.Zone([], 1, name)
            l, b, r, t = zone.inner
            for x in range(l, r + 1, 6):          # 어디에 있든 밀려난 자리는 물건과 겹치지 않는다
                for y in range(b, t + 1, 6):
                    for radius in (4, 14):
                        p = zone.push_out(x, y, radius)
                        assert all(gap(p, q) >= radius - 0.01 for q in props), (name, (x, y), radius, p)
            door = (r - 14, config.HEIGHT // 2)
            assert zone.push_out(*door, 14) == door, (name, '문 앞이 막힘')
        saloon = zone_module.Zone([], 1, 'SALOON')

        class Shot:
            x, y, radius, vx, vy = 130, 120, 4, -300, 0      # 왼쪽 아래 상자를 향해 날아간다
        assert saloon.bounce(Shot) and Shot.vx == 300 and Shot.x >= 127 + 4, (Shot.x, Shot.vx)
    finally:
        zone_module.ART_BOUNDS = False
