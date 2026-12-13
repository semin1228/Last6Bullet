# 튕김 조준선: 지금 쏘면 총알이 어디로 가서 어느 쪽으로 튕기는지 점선으로 보여 준다.
# 총알과 똑같은 zone.bounce 로 길을 따라가므로 벽·장애물·배경 물건에서의 꺾임이 실제와 같다.
import math

from pico2d import draw_circle

import config

STEP = 4.0                     # 길을 따라가는 간격 (px). 총알 반지름만큼이라 모서리를 건너뛰지 않는다


class _Probe:
    def __init__(self, x, y, angle):
        self.x, self.y = x, y
        self.vx, self.vy = math.cos(angle), math.sin(angle)
        self.radius = config.BULLET_RADIUS


def path(zone, x, y, angle):
    # (튕기기 전 점들, 튕긴 뒤 점들). 첫 벽까지 그리고, 튕긴 뒤에는 GUIDE_AFTER 만큼만 더 그린다.
    probe = _Probe(x, y, angle)
    before, after = [(x, y)], []
    total = config.GUIDE_DARK if zone.dark else config.GUIDE_LENGTH     # 어두운 광산에서는 짧게
    bounced, left = False, config.GUIDE_AFTER
    travelled = 0.0
    while travelled < total and left > 0:
        probe.x += probe.vx * STEP
        probe.y += probe.vy * STEP
        travelled += STEP
        hit = zone.bounce(probe)
        if hit and bounced:
            break                              # 두 번째 튕김부터는 보여 주지 않는다
        point = (probe.x, probe.y)
        if hit:
            bounced = True
            before.append(point)
            after.append(point)
        elif bounced:
            after.append(point)
            left -= STEP
        else:
            before.append(point)
    return before, after


def draw(player, zone):
    if not player.held or player.dazed > 0 or player.hp <= 0:
        return
    before, after = path(zone, player.x, player.y, player.aim)
    skip = int(player.gun_reach() / STEP) + 2                       # 몸과 총 위에는 긋지 않는다
    for x, y in before[skip::4]:
        draw_circle(x, y, 1, *config.COLOR_GUIDE, filled=True)
    for x, y in after[::3]:
        draw_circle(x, y, 1, *config.COLOR_BULLET_BOUNCED, filled=True)   # 튕긴 총알은 나도 맞으므로 위험색
