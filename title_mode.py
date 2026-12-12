# 타이틀 화면 (PRD 17장 4주차). 현상수배 포스터 느낌: 낡은 종이 바탕에 게임 이름과 탄환 여섯 발.
#   A/D 또는 좌우 키: 난이도 (EASY / HARD)   Enter, Space 또는 클릭: 시작   난이도 버튼 클릭: 그 난이도로 시작   ESC: 종료
import math

from pico2d import (SDL_BUTTON_LEFT, SDL_KEYDOWN, SDL_MOUSEBUTTONDOWN, SDL_QUIT, SDLK_ESCAPE, SDLK_LEFT, SDLK_RETURN,
                    SDLK_RIGHT, SDLK_SPACE, SDLK_a, SDLK_d, clear_canvas, draw_circle, draw_rectangle, get_events,
                    update_canvas)

import config
import game_framework
import play_mode
import sound
import ui

PAPER = (222, 196, 150)
PAPER_EDGE = (120, 78, 36)
INK = (62, 36, 12)
RED = (160, 40, 30)

# 난이도 버튼: 이름, 가운데 x, 설명
BUTTON_Y, BUTTON_W, BUTTON_H = 232, 200, 50
BUTTONS = [('EASY', config.WIDTH // 2 - 120, 'MORE HEALTH, SLOWER ENEMIES. FIRST TIME? PICK THIS.'),
           ('HARD', config.WIDTH // 2 + 120, 'THE REAL SHOWDOWN')]
selected = 'EASY'              # 고른 난이도. 타이틀로 돌아와도 그대로 둔다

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
    elif event.type == SDL_KEYDOWN and event.key in (SDLK_a, SDLK_LEFT):
        select('EASY')
    elif event.type == SDL_KEYDOWN and event.key in (SDLK_d, SDLK_RIGHT):
        select('HARD')
    elif event.type == SDL_KEYDOWN and event.key in (SDLK_RETURN, SDLK_SPACE):
        start()
    elif event.type == SDL_MOUSEBUTTONDOWN and event.button == SDL_BUTTON_LEFT:
        if event.x is not None:
            select(button_at(event.x, config.HEIGHT - 1 - event.y) or selected)
        start()


def button_at(x, y):
    for name, bx, _ in BUTTONS:
        if abs(x - bx) <= BUTTON_W / 2 and abs(y - BUTTON_Y) <= BUTTON_H / 2:
            return name
    return None


def select(name):
    global selected
    selected = name


def start():
    config.set_difficulty(selected)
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
    for name, bx, note in BUTTONS:
        box = bx - BUTTON_W // 2, BUTTON_Y - BUTTON_H // 2, bx + BUTTON_W // 2, BUTTON_Y + BUTTON_H // 2
        if name == selected:
            draw_rectangle(*box, *RED, filled=True)
            ui.draw_center(small, cx, 184, note, INK)
        draw_rectangle(*box, *INK)
        ui.draw_center(mid, bx, BUTTON_Y, name, PAPER if name == selected else INK)
    if int(t * 2) % 2 == 0:
        ui.draw_center(small, cx, 154, 'A / D  CHOOSE      CLICK OR ENTER  START', RED)
    ui.draw_center(small, cx, 120, 'WASD MOVE   MOUSE AIM   CLICK SHOOT   SPACE KICK (OR RIGHT CLICK)', INK)
    ui.draw_center(small, cx, 90, 'WALK OVER BULLETS TO PICK THEM UP', INK)
    update_canvas()


def pause():
    pass


def resume():
    pass
