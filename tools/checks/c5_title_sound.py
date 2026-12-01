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
