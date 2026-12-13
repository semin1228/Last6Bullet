import pico2d.pico2d as pico      # 화면 흔들림에 쓸 렌더러 (캔버스를 연 뒤에 생긴다)
from pico2d import *

import config
import effect
import game_framework
import game_world
import pause_mode
import poster_mode
import rating
import sound
from ammo_ledger import AmmoLedger
from bullet import Bullet
from crosshair import Crosshair
from hud import Hud
from boss import Boss
from dog import Dog
from drunk import Drunk
from hint import Hint
from picker import Picker
from player import Player
from train_zone import TrainZone
from zone import ZONES, Zone

ENEMY_KINDS = {'picker': Picker, 'drunk': Drunk, 'dog': Dog, 'boss': Boss}
SPAWN_ENEMIES = True               # 구역 배치(적, 바닥 총알, 결투). 자동 점검에서 플레이어·총알만 볼 때 끈다
SHOW_POSTERS = True                # 구역 시작 때 수배 포스터를 띄운다. 자동 점검·촬영 도구는 끈다

# 모드 상태는 수업 모드 패턴대로 모듈 전역으로 둔다 (설계 판단: docs/CODE_STRUCTURE.md)
zone = None
player = None
ledger = None
enemies = []
zone_index = 0
stats = None                       # 지금 구역의 평가 기록
results = {}                       # 이번 판에서 깬 구역 번호 -> 별 수


def init():
    start_zone(0)


def restart():
    # 게임 오버 뒤 다시 하기: 체력과 현상금도 처음으로
    start_zone(0)


def start_zone(index, keep=None):
    # 구역 하나를 만든다. keep 은 다음 구역으로 넘어갈 때 이어받는 플레이어 (체력, 현상금)
    global zone, player, ledger, enemies, zone_index, stats
    zone_index = index
    effect.reset()
    if keep is None:
        results.clear()
    data = ZONES[index]
    game_world.clear()
    if data.get('kind') == 'train':
        zone = TrainZone(data['obstacles'], data['number'], data['name'], data['ammo'])
        zone.on_fall = fell_off_train
    else:
        zone = Zone(data['obstacles'], data['number'], data['name'], data['ammo'], data['dark'], data.get('style'))
    zone.has_door = not data.get('final')   # 은행은 문 대신 두목을 쓰러뜨리면 끝
    game_world.add_object(zone, 0)
    x, y = data['start']
    player = Player(zone, x, y)
    zone.light = player            # 광산에서는 플레이어가 랜턴을 든다
    if keep is not None:
        player.hp, player.bounty = keep.hp, keep.bounty
        player.mouse = keep.mouse
        player.hold_keys(keep.pressed)   # 문을 지나며 누르던 방향키는 새 구역에서도 이어진다
    game_world.add_object(player, 1)
    # 구역의 총알은 여기서만 만든다. 이후에는 상태만 바뀌므로 총알 수가 늘거나 줄지 않는다.
    # 구역 데이터의 floor 자리에 놓을 만큼은 바닥에, 나머지는 플레이어 손에 쥐고 시작한다.
    bullets = [Bullet(zone) for _ in range(zone.ammo)]
    spots = data.get('floor', []) if SPAWN_ENEMIES else []
    in_hand = len(bullets) - len(spots)
    player.held = bullets[:in_hand]
    game_world.add_collision_pair('player:bullet', player, None)
    for b, (fx, fy) in zip(bullets[in_hand:], spots):
        b.drop(fx, fy)
        b.add_to_world()
    enemies = []
    if SPAWN_ENEMIES:
        for kind, ex, ey in data['enemies']:
            add_enemy(ENEMY_KINDS[kind], ex, ey)
    game_world.add_object(Hud(player, zone), 2)
    game_world.add_object(Hint(player, zone), 2)
    stats = rating.ZoneStats(player, enemies, zone.number)
    ledger = AmmoLedger([player] + enemies, zone.ammo)
    game_world.add_object(ledger, 2)
    game_world.add_object(Crosshair(player), 2)     # UI 중 가장 위에 그린다
    hide_cursor()
    sound.music('music_play')      # 결투 구역은 duel_mode 가 곧바로 멈추므로 그보다 먼저 튼다
    if data.get('duel') and SPAWN_ENEMIES:
        import duel_mode           # duel_mode 도 play_mode 를 불러서, 서로 맨 위에서 부르지 않는다
        game_framework.push_mode(duel_mode)          # 은행: 보스전 전에 정오의 결투 (PRD 9장)
    if SHOW_POSTERS and SPAWN_ENEMIES and poster_mode.prepare(index):
        game_framework.push_mode(poster_mode)        # 처음 나오는 적의 수배 포스터. 결투 위에 올려 먼저 보이게 한다


def fell_off_train(o):
    # 기차 뒤 끝으로 밀려 떨어짐 (PRD 7장)
    if o is player:
        player.hp -= 1             # 무적 시간과 상관없이 체력 -1, 가진 총알은 그대로
        player.invincible = config.INVINCIBLE_TIME
        player.push = (0.0, 0.0)
        effect.spawn(effect.TextPop(player.x + 40, player.y, 'FELL!', config.COLOR_HP, 0.8))
        player.x, player.y = zone.push_out(config.WIDTH // 2, config.HEIGHT // 2, player.radius)
        effect.spawn(effect.hit_ring(player.x, player.y))
    else:
        # 적은 퇴장하며 가진 총알을 짐받이 턱 앞에 흘린다. 차서 떨어뜨린 것도 쓰러뜨린 것으로 친다
        o.cancel_pick()
        for i, b in enumerate(list(o.held)):
            o.held.remove(b)
            x, y = zone.lip_drop_point(o.y + (i - len(o.held) / 2) * 14)
            b.drop(x, y)
            b.add_to_world()
        effect.spawn(effect.TextPop(o.x + 40, o.y, 'FELL!', config.COLOR_BOUNTY, 0.8))
        o.die()


def summon_minions(boss):
    # 두목 2페이즈: 부하 줍줍이를 정해진 자리에 불러낸다. 장부에도 들어가서 총알 수 검사가 이어진다
    return [add_enemy(Picker, x, y) for x, y in config.BOSS_MINION_SPOTS]


def add_enemy(cls, x, y):
    e = cls(zone, player, x, y)
    if isinstance(e, Boss):
        e.on_summon = summon_minions
    enemies.append(e)
    if ledger is not None:
        ledger.holders.append(e)
    game_world.add_object(e, 1)
    game_world.add_collision_pair('enemy:bullet', e, None)
    game_world.add_collision_pair('player:enemy', player, e)
    return e


def handle_events():
    for event in get_events():
        dispatch(event)


def dispatch(event):
    # 이벤트 하나를 처리한다. 자동 점검(tools/check.py)도 같은 경로로 입력을 넣는다.
    if event.type == SDL_QUIT:
        game_framework.quit()
    elif event.type == SDL_KEYDOWN and event.key == SDLK_ESCAPE:
        player.release_all_keys()
        game_framework.push_mode(pause_mode)
    elif event.type == SDL_KEYDOWN and event.key == SDLK_F1:
        ledger.visible = not ledger.visible
    elif event.type == SDL_KEYDOWN and event.key == SDLK_F2:
        next_zone()                # 디버그: 적을 다 쓰러뜨리지 않고 다음 구역으로 (확인·발표 촬영용)
    else:
        player.handle_event(event)


def update():
    effect.slow_down()
    game_world.update()
    game_world.handle_collisions()
    ledger.check()                 # 충돌 처리(줍기 등)까지 끝난 뒤 총알 수를 검사한다
    cleared = bool(enemies) and not zone.door_open and all(not e.alive for e in enemies)
    if enemies and not zone.door_open and not cleared:
        stats.update(game_framework.frame_time)
    if cleared and effect.slow_left <= 0:        # 마지막 한 발이면 슬로 모션을 보여 주고 나서 연다
        results[zone.number] = zone.stars = stats.stars()
        if ZONES[zone_index].get('final'):
            show_ending()               # 은행의 두목을 쓰러뜨리면 클리어 (PRD 10장)
            return
        zone.door_open = True      # 구역의 적을 모두 쓰러뜨리면 오른쪽 문이 열린다 (PRD 4장)
        sound.play('door')
    if zone.at_door(player.x, player.y, player.radius):
        next_zone()
    elif player.hp <= 0 and not (cleared and ZONES[zone_index].get('final')):
        show_result('GAME OVER')


def next_zone():
    if zone_index + 1 < len(ZONES):
        start_zone(zone_index + 1, keep=player)   # 체력과 현상금은 이어진다 (PRD 10장: 구역 사이 회복 없음)
    else:
        show_result('TO BE CONTINUED')            # 마지막 구역(은행)은 문 대신 두목을 쓰러뜨리면 클리어


def show_result(title):
    import gameover_mode           # gameover_mode 도 play_mode 를 불러서, 서로 맨 위에서 부르지 않는다
    gameover_mode.title = title
    sound.stop_music()
    sound.play('lose')
    game_framework.push_mode(gameover_mode)


def show_ending():
    import ending_mode             # ending_mode 는 title_mode 를 거쳐 play_mode 를 불러서, 맨 위에서 부르지 않는다
    ending_mode.bounty = player.bounty
    ending_mode.results = dict(results)
    sound.stop_music()
    sound.play('win')
    game_framework.push_mode(ending_mode)


def render():
    clear_canvas()
    draw_world()
    update_canvas()


def draw_world():
    # 타격 순간에는 바닥·캐릭터 층만 통째로 밀어서 그린다. 위 UI(2층)는 흔들리지 않는다
    dx, dy = effect.shake_offset()
    if dx or dy:
        draw_rectangle(0, 0, config.WIDTH, config.HEIGHT, 0, 0, 0, filled=True)   # 밀려서 드러나는 가장자리
        SDL_RenderSetViewport(pico.renderer, SDL_Rect(dx, dy, config.WIDTH, config.HEIGHT))
    game_world.render(game_world.world[:2])
    if dx or dy:
        SDL_RenderSetViewport(pico.renderer, None)
    game_world.render(game_world.world[2:])


def finish():
    game_world.clear()
    show_cursor()


def pause():
    player.release_all_keys()


def resume():
    # 포스터·일시정지·결투가 걷힌 뒤: 지금 실제로 누르고 있는 방향키를 다시 잡는다 (다시 눌러야 하는 씹힘 방지)
    player.sync_keys()
