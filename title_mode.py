# 타이틀 화면 (PRD 17장 4주차). 현상수배 포스터 느낌: 낡은 종이 바탕에 게임 이름과 탄환 여섯 발.
#   Enter, Space 또는 마우스 클릭: 시작   ESC: 종료
import math

from pico2d import (SDL_BUTTON_LEFT, SDL_KEYDOWN, SDL_MOUSEBUTTONDOWN, SDL_QUIT, SDLK_ESCAPE, SDLK_RETURN,
                    SDLK_SPACE, clear_canvas, draw_circle, draw_rectangle, get_events, update_canvas)

import config
import game_framework
import play_mode
import sound
import ui

PAPER = (222, 196, 150)
PAPER_EDGE = (120, 78, 36)
INK = (62, 36, 12)
RED = (160, 40, 30)

big = mid = small = None
t = 0.0


def init():
    global big, mid, small, t
    t = 0.0
    big, mid, small = ui.load(84), ui.load(34), ui.load(22)
    sound.music('music_title')


def finish():
    pass


def handle_events():
    for event in get_events():
        dispatch(event)


def dispatch(event):
    if event.type == SDL_QUIT or (event.type == SDL_KEYDOWN and event.key == SDLK_ESCAPE):
        game_framework.quit()
    elif (event.type == SDL_KEYDOWN and event.key in (SDLK_RETURN, SDLK_SPACE)) or \
            (event.type == SDL_MOUSEBUTTONDOWN and event.button == SDL_BUTTON_LEFT):
        start()


def start():
    game_framework.change_mode(play_mode)


def update():
    global t
    t += game_framework.frame_time


def render():
    clear_canvas()
    w, h = config.WIDTH, config.HEIGHT
    cx = w // 2
    draw_rectangle(0, 0, w, h, *config.COLOR_WALL, filled=True)
    # 포스터 종이
    draw_rectangle(150, 40, w - 150, h - 40, *PAPER_EDGE, filled=True)
    draw_rectangle(162, 52, w - 162, h - 52, *PAPER, filled=True)
    draw_rectangle(182, 72, w - 182, h - 72, *INK)
    ui.draw_center(mid, cx, h - 120, 'W A N T E D', RED)
    ui.draw_center(big, cx, h - 230, 'LAST 6 BULLET', INK)
    ui.draw_center(small, cx, h - 300, 'ONLY SIX BULLETS IN THE ROOM. SHARE THEM, OR LOSE THEM.', INK)
    # 탄환 여섯 발: 천천히 위아래로 흔들린다
    for i in range(6):
        x = cx - 175 + i * 70
        y = h // 2 - 20 + math.sin(t * 3 + i * 0.7) * 6
        draw_circle(x, y, 22, *config.COLOR_BULLET_EDGE, filled=True)
        draw_circle(x, y, 17, *config.COLOR_BULLET_FLOOR, filled=True)
    if int(t * 2) % 2 == 0:
        ui.draw_center(mid, cx, 190, 'CLICK OR PRESS ENTER', RED)
    ui.draw_center(small, cx, 120, 'WASD MOVE   MOUSE AIM   CLICK SHOOT   SPACE KICK (OR RIGHT CLICK)', INK)
    ui.draw_center(small, cx, 90, 'WALK OVER BULLETS TO PICK THEM UP', INK)
    update_canvas()


def pause():
    pass


def resume():
    pass
