# 일시정지. 전투(또는 결투) 중 ESC 를 누르면 위에 겹쳐 올린다(push_mode). 처음 하는 사람이 ESC 를 눌러도
# 게임이 바로 꺼지지 않게 한다.
#   ESC / Enter / 클릭: 계속   R: 1구역부터   Q: 종료
from pico2d import (SDL_BUTTON_LEFT, SDL_KEYDOWN, SDL_MOUSEBUTTONDOWN, SDL_QUIT, SDLK_ESCAPE, SDLK_RETURN, SDLK_q,
                    SDLK_r, clear_canvas, draw_rectangle, get_events, hide_cursor, update_canvas)

import config
import game_framework
import game_world
import ui

big = mid = small = None


def init():
    global big, mid, small
    big, mid, small = ui.load(64), ui.load(28), ui.load(22)


def finish():
    hide_cursor()


def handle_events():
    for event in get_events():
        dispatch(event)


def dispatch(event):
    if event.type == SDL_QUIT or (event.type == SDL_KEYDOWN and event.key == SDLK_q):
        game_framework.quit()
    elif event.type == SDL_KEYDOWN and event.key in (SDLK_ESCAPE, SDLK_RETURN):
        game_framework.pop_mode()
    elif event.type == SDL_MOUSEBUTTONDOWN and event.button == SDL_BUTTON_LEFT:
        game_framework.pop_mode()
    elif event.type == SDL_KEYDOWN and event.key == SDLK_r:
        restart()


def restart():
    import play_mode
    while game_framework.stack[-1] is not play_mode:     # 결투 중이었으면 결투까지 닫는다
        game_framework.stack.pop().finish()
    play_mode.restart()


def update():
    pass


def render():
    clear_canvas()
    game_world.render()
    cx, cy = config.WIDTH // 2, config.HEIGHT // 2
    draw_rectangle(cx - 390, cy - 160, cx + 390, cy + 160, *config.COLOR_WALL, filled=True)
    draw_rectangle(cx - 378, cy - 148, cx + 378, cy + 148, *config.COLOR_BULLET_FLOOR)
    ui.draw_center(big, cx, cy + 90, 'PAUSED', config.COLOR_HUD_TEXT)
    ui.draw_center(small, cx, cy + 20, 'WASD MOVE   MOUSE AIM   CLICK SHOOT   SPACE KICK', config.COLOR_HUD_TEXT)
    ui.draw_center(small, cx, cy - 16, 'WALK OVER A BULLET TO PICK IT UP', config.COLOR_HUD_TEXT)
    ui.draw_center(mid, cx, cy - 90, 'ESC  RESUME      R  RESTART      Q  QUIT', config.COLOR_BULLET_FLOOR)
    update_canvas()


def pause():
    pass


def resume():
    pass
