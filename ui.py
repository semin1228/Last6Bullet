# 타이틀·포스터·일시정지·안내·엔딩 화면이 함께 쓰는 글자 도우미.
import ctypes

from pico2d import load_font

import config


def load(size):
    try:
        font = load_font(config.UI_FONT, size)
        font.size = size
        return font
    except Exception:
        return None            # 글꼴 파일이 없으면 글자 없이 도형만 그린다


def width(font, text):
    # 실제 글자 너비(px). 못 재면 영어 대문자 한 글자를 글자 크기의 0.55배로 본다
    try:
        from sdl2.sdlttf import TTF_SizeUTF8
        w, h = ctypes.c_int(), ctypes.c_int()
        TTF_SizeUTF8(font.font, text.encode('utf-8'), ctypes.byref(w), ctypes.byref(h))
        return w.value
    except Exception:
        return len(text) * getattr(font, 'size', 20) * 0.55


def draw_center(font, x, y, text, color):
    if font:
        font.draw(x - width(font, text) / 2, y, text, color)
