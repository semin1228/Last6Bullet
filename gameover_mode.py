# 게임 오버 (PRD 15-1). 체력이 0 이 되면 play_mode 위에 겹쳐 올린다(push_mode).
# 아래의 전투 화면은 멈춘 채로 그대로 그리고, 가운데 띠에 결과를 쓴다.
#   R 또는 Enter: 1구역부터 다시   T: 타이틀   ESC: 종료
from pico2d import (SDL_KEYDOWN, SDL_QUIT, SDLK_ESCAPE, SDLK_RETURN, SDLK_r, SDLK_t, clear_canvas,
                    draw_rectangle, get_events, update_canvas)

import config
import game_framework
import game_world
import play_mode
import ui

title = 'GAME OVER'
big = small = None


def init():
    global big, small
    big = ui.load(56)
    small = ui.load(20)


def finish():
    pass


def handle_events():
    for event in get_events():
        dispatch(event)


def dispatch(event):
    if event.type == SDL_QUIT or (event.type == SDL_KEYDOWN and event.key == SDLK_ESCAPE):
        game_framework.quit()
    elif event.type == SDL_KEYDOWN and event.key in (SDLK_r, SDLK_RETURN):
        game_framework.pop_mode()  # play_mode 로 돌아가서
        play_mode.restart()        # 1구역부터 새로 시작
    elif event.type == SDL_KEYDOWN and event.key == SDLK_t:
        import title_mode          # title_mode 는 play_mode 를 불러서, 맨 위에서 부르지 않는다
        game_framework.pop_mode()
        game_framework.change_mode(title_mode)


def update():
    pass


def render():
    clear_canvas()
    game_world.render()            # 멈춘 전투 화면
    cy = config.HEIGHT // 2
    draw_rectangle(0, cy - 80, config.WIDTH, cy + 80, *config.COLOR_WALL, filled=True)
    cx = config.WIDTH // 2
    ui.draw_center(big, cx, cy + 28, title, config.COLOR_HUD_TEXT)
    ui.draw_center(small, cx, cy - 22, 'BOUNTY $%d' % play_mode.player.bounty, config.COLOR_BULLET_FLOOR)
    ui.draw_center(small, cx, cy - 54, 'R  TRY AGAIN      T  TITLE      ESC  QUIT', config.COLOR_HUD_TEXT)
    update_canvas()


def pause():
    pass


def resume():
    pass
