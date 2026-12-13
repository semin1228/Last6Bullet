# 구역 평가 별 (PRD 10장): 클리어 시간, 맞은 횟수, 빼앗긴 총알 수로 별 1~3개.
# 별 3개에서 시작해 기준을 못 지킨 항목마다 하나씩 깎고, 깨기만 하면 1개는 받는다.
import config


class ZoneStats:
    def __init__(self, player, enemies, number):
        self.player, self.enemies, self.number = player, enemies, number
        self.start_hp = player.hp
        self.time = 0.0
        self.stolen = 0            # 적이 손에 넣은 총알 수
        self.held = None           # 직전 프레임에 적들이 쥐고 있던 수 (결투의 총알 배분은 세지 않는다)

    def update(self, dt):
        self.time += dt
        held = sum(len(e.held) for e in self.enemies)
        if self.held is not None and held > self.held:
            self.stolen += held - self.held
        self.held = held

    def stars(self):
        lost = (self.time > config.STAR_TIME[self.number - 1],
                self.start_hp - self.player.hp > config.STAR_MAX_HITS,
                self.stolen > config.STAR_MAX_STOLEN)
        return max(1, 3 - sum(lost))


def text(stars):
    return '★' * stars + '☆' * (3 - stars)
