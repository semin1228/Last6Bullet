# 18. 4주차: 화면 전환 (타이틀, 수배 포스터, 엔딩). 규칙이 아니라 모드 스택이 맞게 쌓이고 풀리는지만 본다.
import sim                       # 먼저 불러야 게임 폴더가 import 경로에 들어간다

import os

import config
import duel_mode
import effect
import ending_mode
import game_framework
import game_world
import gameover_mode
import hint
import pause_mode
import play_mode
import poster_mode
import sound
import title_mode
from pico2d import SDL_KEYDOWN, SDL_MOUSEBUTTONDOWN, SDLK_ESCAPE, SDLK_RETURN, SDLK_d, SDLK_r, SDLK_t
from boss import Boss
from picker import Picker
from zone import ZONES
from checks.common import duel_setup, flying_bullet, fresh, place, test, still_picker


def start_from_title():
    # main.py 와 같게: 타이틀 모드 하나만 쌓고 시작한다 (포스터와 적 배치를 켠다)
    game_framework.running = True
    game_framework.stack = [title_mode]
    play_mode.SPAWN_ENEMIES = True
    play_mode.SHOW_POSTERS = True
    title_mode.init()


def click(mode):
    mode.dispatch(sim.FakeEvent(SDL_MOUSEBUTTONDOWN, button=1))


def finish_flow():
    # 쌓인 모드를 모두 닫고 다음 테스트를 위해 포스터를 다시 끈다
    while game_framework.stack:
        game_framework.stack.pop().finish()
    play_mode.SHOW_POSTERS = False
    title_mode.selected = 'EASY'
    config.set_difficulty('HARD')


@test
def title_click_starts_zone_1_with_a_poster():
    start_from_title()
    click(title_mode)
    assert game_framework.stack == [play_mode, poster_mode], '타이틀 뒤 스택 %s' % game_framework.stack
    assert play_mode.zone.number == 1
    assert poster_mode.kinds == ['picker', 'drunk'], poster_mode.kinds
    click(poster_mode)
    assert game_framework.stack == [play_mode], '포스터 클릭 뒤 스택 %s' % game_framework.stack
    finish_flow()


@test
def title_enter_also_starts():
    start_from_title()
    title_mode.dispatch(sim.FakeEvent(SDL_KEYDOWN, SDLK_RETURN))
    assert game_framework.stack[0] is play_mode
    finish_flow()


@test
def poster_closes_by_itself_after_1_5_seconds():
    start_from_title()
    click(title_mode)
    sim.step(int(poster_mode.SHOW_TIME * 60) - 5)
    assert game_framework.stack[-1] is poster_mode, '1.5초 전에 닫힘'
    sim.step(10)
    assert game_framework.stack == [play_mode]
    finish_flow()


@test
def poster_only_shows_enemies_new_to_the_zone():
    assert poster_mode.new_kinds(0) == ['picker', 'drunk']
    assert poster_mode.new_kinds(1) == ['dog']
    assert poster_mode.new_kinds(2) == []
    assert poster_mode.new_kinds(3) == ['boss']
    assert not poster_mode.prepare(2), '새 적이 없는 기차에서 포스터를 띄움'
    assert poster_mode.WANTED['picker'][1] == 50 and poster_mode.WANTED['boss'][1] == 500


@test
def bank_poster_sits_above_the_duel():
    pm = fresh()
    play_mode.SPAWN_ENEMIES = True
    play_mode.SHOW_POSTERS = True
    pm.start_zone(len(ZONES) - 1)
    assert game_framework.stack == [pm, duel_mode, poster_mode], game_framework.stack
    click(poster_mode)
    assert game_framework.stack[-1] is duel_mode, '포스터를 닫으면 결투가 나와야 함'
    finish_flow()


@test
def ending_returns_to_title_and_ignores_the_first_click():
    pm = fresh()
    pm.start_zone(len(ZONES) - 1)
    pm.player.bounty = 640
    still_picker(pm, 900, 600).die()
    sim.step(1)
    assert game_framework.stack[-1] is ending_mode and ending_mode.bounty == pm.player.bounty >= 640
    sim.step(10)
    click(ending_mode)
    assert game_framework.stack[-1] is ending_mode, '엔딩이 1초 안에 클릭으로 넘어감'
    sim.step(60)
    click(ending_mode)
    assert game_framework.stack == [title_mode], '엔딩 뒤 스택 %s' % game_framework.stack
    finish_flow()


@test
def game_over_t_goes_to_title_and_r_still_restarts_zone_1():
    pm = fresh()
    pm.player.hp = 0
    pm.start_zone(1, keep=pm.player)
    pm.player.hp = 0
    sim.step(1)
    assert game_framework.stack[-1] is gameover_mode
    gameover_mode.dispatch(sim.FakeEvent(SDL_KEYDOWN, SDLK_t))
    assert game_framework.stack == [title_mode]
    finish_flow()
    pm = fresh()
    pm.start_zone(2)
    pm.player.hp = 0
    sim.step(1)
    gameover_mode.dispatch(sim.FakeEvent(SDL_KEYDOWN, SDLK_RETURN))
    assert game_framework.stack == [pm] and pm.zone.number == 1
    finish_flow()


@test
def pause_resumes_restarts_and_covers_the_duel():
    pm = fresh()
    pm.start_zone(1)
    sim.key_down(SDLK_ESCAPE)
    assert game_framework.stack == [pm, pause_mode], game_framework.stack
    pause_mode.dispatch(sim.FakeEvent(SDL_KEYDOWN, SDLK_ESCAPE))
    assert game_framework.stack == [pm] and pm.zone.number == 2, '계속하기 뒤에 구역이 바뀜'
    pm, duel = duel_setup()
    duel.dispatch(sim.FakeEvent(SDL_KEYDOWN, SDLK_ESCAPE))
    assert game_framework.stack == [pm, duel, pause_mode], game_framework.stack
    pause_mode.dispatch(sim.FakeEvent(SDL_KEYDOWN, SDLK_r))
    assert game_framework.stack == [pm] and pm.zone.number == 1, '다시 하기가 1구역이 아님'
    finish_flow()


@test
def hint_follows_what_the_first_time_player_needs():
    pm = fresh()
    h = next(o for o in game_world.objects() if isinstance(o, hint.Hint))
    assert h.text() == hint.START
    sim.click()
    sim.step(2)
    assert h.text() == hint.AFTER_SHOT, h.text()
    pm.player.held = []
    assert h.text() == hint.EMPTY
    pm.zone.door_open = True
    assert h.text() == hint.DOOR
    pm.zone.stars = 2
    assert h.text().startswith('★★☆') and h.text().endswith(hint.DOOR)
    finish_flow()


@test
def bank_has_no_door_but_other_zones_do():
    pm = fresh()
    assert pm.zone.has_door
    pm.start_zone(len(ZONES) - 1)
    assert not pm.zone.has_door
    finish_flow()


@test
def esc_on_the_poster_closes_it_instead_of_quitting():
    start_from_title()
    click(title_mode)
    game_framework.running = True
    poster_mode.dispatch(sim.FakeEvent(SDL_KEYDOWN, SDLK_ESCAPE))
    assert game_framework.running and game_framework.stack == [play_mode], game_framework.stack
    finish_flow()


@test
def duel_stops_the_music_rings_noon_and_resumes():
    log = []
    saved = sound.play, sound.music, sound.stop_music
    sound.play = lambda name: log.append(name)
    sound.music = lambda name: log.append(name)
    sound.stop_music = lambda: log.append('stop')
    try:
        pm, duel = duel_setup()
        assert log[-3:] == ['music_play', 'stop', 'bell'], '결투 시작 소리 %s' % log
        sim.step(int((config.DUEL_INTRO + config.DUEL_READY[1] + config.DUEL_BOSS_REACT[1]
                      + config.DUEL_RESULT) * 60) + 30)
        assert game_framework.stack == [pm] and 'music_play' in log[log.index('stop'):], log
    finally:
        sound.play, sound.music, sound.stop_music = saved
    finish_flow()


@test
def train_jolt_makes_a_sound():
    log = []
    saved = sound.play
    sound.play = lambda name: log.append(name)
    try:
        pm = fresh()
        pm.start_zone(2)
        pm.zone.jolt_in = 0.01
        sim.step(30)
        assert log.count('jolt') == 1, log
    finally:
        sound.play = saved
    assert os.path.exists(os.path.join(sound.DIR, 'jolt.wav'))
    finish_flow()


@test
def title_picks_easy_by_default_and_hard_on_request():
    hard = dict(config.DIFFICULTIES['HARD'])
    start_from_title()
    click(title_mode)
    assert config.difficulty == 'EASY' and play_mode.player.hp == 6, (config.difficulty, play_mode.player.hp)
    finish_flow()
    start_from_title()
    title_mode.dispatch(sim.FakeEvent(SDL_KEYDOWN, SDLK_d))
    title_mode.dispatch(sim.FakeEvent(SDL_KEYDOWN, SDLK_RETURN))
    assert config.difficulty == 'HARD' and play_mode.player.hp == 4
    assert all(getattr(config, k) == v for k, v in hard.items()), 'HARD 값이 원래대로 돌아오지 않음'
    finish_flow()


@test
def clicking_a_difficulty_button_starts_with_it():
    start_from_title()
    name, x, _ = title_mode.BUTTONS[1]
    title_mode.dispatch(sim.FakeEvent(SDL_MOUSEBUTTONDOWN, x=x, y=config.HEIGHT - 1 - title_mode.BUTTON_Y, button=1))
    assert config.difficulty == 'HARD' and game_framework.stack[0] is play_mode
    finish_flow()


@test
def easy_boss_has_less_health_and_kicks_empty_hands():
    pm = fresh()
    config.set_difficulty('EASY')
    pm.start_zone(len(ZONES) - 1)
    boss = pm.add_enemy(Boss, 900, 360)
    assert boss.hp == boss.max_hp == 6
    e = still_picker(pm, 600, 360)
    for b in [pm.player.held.pop(), pm.player.held.pop()]:
        e.held.append(b)
    e.on_kicked(0.0)
    assert not e.held, '쉬움: 발차기에 총알을 모두 떨어뜨려야 함'
    finish_flow()


@test
def last_bullet_kill_slows_time_and_then_opens_the_door():
    pm = fresh()
    p = pm.player
    place(p, 300, 360)
    e = still_picker(pm, 480, 360)
    p.held, spare = p.held[:1], p.held[1:]
    for b in spare:                          # 남는 총알은 구석 바닥에
        b.drop(100, 600)
        b.add_to_world()
    sim.click()
    for _ in range(40):
        sim.step(1)
        if not e.alive:
            break
    assert not e.alive and effect.slow_left > 0, '마지막 한 발에 슬로 모션이 없음'
    assert not pm.zone.door_open, '슬로 모션을 보여 주기 전에 문이 열림'
    sim.step(int(config.SLOW_TIME * 60) + 5)
    assert effect.slow_left <= 0 and pm.zone.door_open and pm.results[1] == 3, (pm.results, pm.zone.door_open)
    finish_flow()


@test
def stars_drop_for_slow_hurt_and_stolen():
    pm = fresh()
    e = still_picker(pm, 900, 600)
    s = pm.stats
    s.update(0.1)
    assert s.stars() == 3
    s.time = config.STAR_TIME[0] + 1
    assert s.stars() == 2
    pm.player.hp -= config.STAR_MAX_HITS + 1
    assert s.stars() == 1
    s.stolen = config.STAR_MAX_STOLEN + 1
    assert s.stars() == 1, '별은 최소 1개'
    s.stolen = 0
    e.held.append(pm.player.held.pop())
    s.update(0.1)
    assert s.stolen == 1, s.stolen
    finish_flow()


@test
def hits_shake_the_screen_and_stop_time_for_a_moment():
    pm = fresh()
    p = pm.player
    e = pm.add_enemy(Picker, 900, 360)
    effect.reset()
    effect.HITSTOP = True
    assert effect.shake_offset() == (0, 0)
    b = flying_bullet(pm, e.x - 60, e.y, config.BULLET_SPEED, 0, bounces=0)
    while e.hp == e.HP:
        sim.step(1)
    assert effect.stop_left > 0 and effect.shake_left > 0, '맞혔는데 흔들림·멈춤이 없음'
    p.x = 200
    x0 = p.x
    sim.key_down(SDLK_d)
    sim.step(2)                                    # 멈춘 동안에는 거의 움직이지 않는다
    assert p.x - x0 < 1, p.x - x0
    sim.step(30)
    sim.key_up(SDLK_d)
    assert effect.stop_left <= 0 and effect.shake_left == 0 and p.x - x0 > 50
    p.hurt()
    assert effect.shake_offset() != (0, 0) and min(effect.shake_offset()) >= 0   # 음수면 화면이 사라진다
    sim.step(1)                                    # 흔들리는 화면도 그려진다
    pm.start_zone(0)
    assert effect.shake_offset() == (0, 0)
    effect.HITSTOP = False
    pm.finish()


@test
def ricochet_hit_pays_a_bonus_and_direct_hit_does_not():
    pm = fresh()
    p = pm.player
    for bounces, bonus in ((0, 0), (1, config.RICOCHET_BONUS)):
        e = pm.add_enemy(Picker, 900, 360)
        e.hp = 5                                   # 쓰러지지 않게: 처치 현상금과 섞이지 않는다
        money = p.bounty
        flying_bullet(pm, e.x - 60, e.y, config.BULLET_SPEED, 0, bounces=bounces)
        sim.step(8)
        assert e.hp == 4 and p.bounty == money + bonus, (bounces, p.bounty - money)
        e.die(reward=False)
    pm.finish()


@test
def held_keys_carry_into_the_next_zone():
    # 문을 지나며 누르고 있던 방향키가 새 구역에서도 먹어야 한다 (3구역 초반 키 씹힘)
    pm = fresh()
    pm.start_zone(1)
    sim.key_down(SDLK_d)
    pm.next_zone()
    x = pm.player.x
    sim.step(20)
    assert pm.player.x > x + 30, '누르고 있던 키가 새 구역에서 끊김 (%.1f px)' % (pm.player.x - x)
    sim.key_up(SDLK_d)
    x = pm.player.x
    sim.step(20)
    assert pm.player.x <= x, '키를 뗐는데 계속 움직임'
    pm.finish()


@test
def train_stops_pushing_once_the_zone_is_cleared():
    # 3구역의 적을 다 잡으면 뒤로 밀림과 덜컹이 멈춘다
    pm = fresh()
    pm.start_zone(2)
    p = pm.player
    place(p, 700, 360)
    pm.zone.door_open = True
    pm.zone.jolt_in = 0.01
    x = p.x
    sim.step(60)
    assert p.x == x and not pm.zone.jolting() and not pm.zone.warning(), (p.x - x, pm.zone.jolt_left)
    pm.finish()


@test
def duel_result_is_heard():
    # 결투에서 이겼는지 졌는지 소리로 알 수 있어야 한다. 총을 쏜 승패는 탕 소리가 먼저 난다
    log = []
    saved = sound.play
    sound.play = lambda name: log.append(name)
    try:
        for how, expected in (('win', ['shot', 'win']), ('slow', ['shot', 'lose']), ('foul', ['lose'])):
            pm, duel = duel_setup()
            want = 'READY' if how == 'foul' else 'GO'
            while duel.duel.state != want:
                sim.step(1)
            log.clear()
            if how == 'slow':
                sim.step(int(config.DUEL_BOSS_REACT[1] * 60) + 2)
            else:
                duel.duel.click()
            assert log[:len(expected)] == expected, (how, log)
            finish_flow()
    finally:
        sound.play = saved
