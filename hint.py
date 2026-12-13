# 처음 하는 사람을 위한 안내 띠. 화면 아래쪽에 지금 상황에 필요한 한 줄만 띄운다.
# 1구역은 상황(안 쐈음 / 빈손 / 문 열림)에 따라 바뀌고, 다른 구역은 시작할 때 그 구역의 규칙을 잠깐 알려 준다.
from pico2d import draw_rectangle

import config
import game_framework
import rating
import ui

ZONE_TIPS = {
    2: 'IT IS DARK. BULLETS OUTSIDE YOUR LANTERN ONLY GLINT.',
    3: 'THE TRAIN DRAGS EVERYTHING BACK. STAY OFF THE STRIPES!',
    4: 'WIN THE DRAW, THEN KEEP HIS BULLETS AWAY FROM HIM.',
}
TIP_TIME = 5.0                 # 2~4구역 안내를 띄우는 시간 (초)

START = 'MOVE  W A S D      AIM  MOUSE      SHOOT  LEFT CLICK'
AFTER_SHOT = 'SHOT BULLETS STAY ON THE FLOOR. WALK OVER THEM TO RELOAD.'
EMPTY = 'NO BULLETS!  PRESS SPACE TO KICK. KICKED ENEMIES DROP ONE.'
DOOR = 'ALL CLEAR!  GO THROUGH THE DOOR ON THE RIGHT.'


class Hint:
    def __init__(self, player, zone):
        self.player, self.zone = player, zone
        self.time = 0.0
        self.fired = False         # 한 번이라도 쐈는지 (손의 총알이 줄었는지)
        self.start_held = len(player.held)
        self.font = ui.load(20)

    def update(self):
        self.time += game_framework.frame_time
        if len(self.player.held) < self.start_held:
            self.fired = True

    def text(self):
        if self.zone.door_open:
            stars = getattr(self.zone, 'stars', 0)
            return (rating.text(stars) + '   ' if stars else '') + DOOR
        if self.zone.number == 1:
            if not self.player.held:
                return EMPTY
            return AFTER_SHOT if self.fired else START
        return ZONE_TIPS.get(self.zone.number) if self.time < TIP_TIME else None

    def draw(self):
        text = self.text()
        if not text or not self.font:
            return
        w = ui.width(self.font, text)
        cx = config.WIDTH // 2
        draw_rectangle(cx - w / 2 - 16, 34, cx + w / 2 + 16, 66, *config.COLOR_WALL, filled=True)
        ui.draw_center(self.font, cx, 50, text, config.COLOR_HUD_TEXT)
