import pico2d.pico2d as canvas
from pico2d import SDL_SetWindowTitle, close_canvas, open_canvas
from sdl2 import SDL_StopTextInput

import config
import game_framework
import title_mode

open_canvas(config.WIDTH, config.HEIGHT)
# pico2d 의 get_events() 는 매 프레임 print_fps() 로 창 제목을 'Pico2D Canvas ... FPS' 로 덮어쓴다.
# 제목은 게임 이름으로 한 번만 정하고, FPS 는 F1 디버그 표시에서 본다.
canvas.print_fps = lambda: None
# 한글 입력 상태에서 WASD 를 누를 때 입력기(IME)가 끼어들지 않게 글자 입력을 끈다 (게임은 글자를 받지 않는다)
SDL_StopTextInput()
SDL_SetWindowTitle(canvas.window, config.TITLE.encode('utf-8'))
game_framework.run(title_mode)
close_canvas()
